"""Offline ME1 receipt checks. Only synthetic header fixtures, never pixels."""
import io
import json
import struct
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import motion_evidence as m


def fixture():
    b = bytearray(192)
    for offset, value in [(0,b'RIFF'), (8,b'AVI LIST'), (20,b'hdrlavih'),
                          (88,b'LIST'), (96,b'strlstrh'), (108,b'vids'), (164,b'strf')]:
        b[offset:offset+len(value)] = value
    for i, v in [(4,992),(16,192),(28,56),(32,40000),(48,500),(56,1),(92,116),(104,56),
                 (128,1000),(132,25000),(140,500),(168,40),(172,40)]:
        struct.pack_into('<I', b, i, v)
    return b


class Evidence(unittest.TestCase):
    def setUp(self):
        self.saved = json.loads(m.RECEIPT.read_text())

    def test_pins(self):
        self.assertEqual(m.sha(m.RECEIPT.read_bytes()),
                         '706022742aec294a9423e11aea4f75daf95e3fe4fc4ace156618064b9c15f590')
        self.assertEqual(self.saved['code_sha256'],
                         '166d625e62f8f15fa215d9c070d22d617bf0a0df7d96505fac863e348d2730a1')
        m.verify_receipt(self.saved, self.saved['source'])
        self.assertEqual(set(self.saved['source']['scripts']), set(m.SCRIPTS))

    def test_revised_verifier_is_pinned_separately(self):
        manifest = {'files':[{'path':'research/motion_evidence.py', 'sha256':'0'*64}]}
        with patch.object(m, 'MANIFEST') as file:
            file.read_text.return_value = json.dumps(manifest)
            with self.assertRaisesRegex(ValueError,'Verifier or receipt mismatch'):
                m.verify_receipt(self.saved, self.saved['source'])

    def test_member_lineage(self):
        source = self.saved['source']
        catalog = source['catalogs'][m.CARDIAC]['files']
        self.assertEqual(len(catalog), 9)
        a, b = m.LONG
        self.assertEqual(source['headers'][a], source['headers'][b])
        self.assertNotEqual(catalog[a]['published_md5'], catalog[b]['published_md5'])
        for name, fields in source['headers'].items():
            self.assertEqual(fields['riff_bytes']+fields['bytes_beyond_riff'], catalog[name]['bytes'])
            self.assertEqual(fields['length'], 5578)
            self.assertEqual(fields['main_count'], 5578 if name==m.SHORT else 0xffffffff)

    def test_scale_and_clock(self):
        r = self.saved['results']
        self.assertAlmostEqual(r['difference_seconds'],120-3600*120/5578)
        self.assertAlmostEqual(r['scaled_bin_ms']*180/1000, r['scaled_seconds'], places=6)
        for name in m.LONG:
            self.assertTrue(r['members'][name]['beyond_one_step'])
            self.assertAlmostEqual(r['members'][name]['nominal_seconds'],5578/30)
        self.assertNotIn('delta_from_120_s', r['members'][m.SHORT])
        self.assertAlmostEqual(r['members'][m.SHORT]['nominal_seconds'],5578/47)

    def test_null_and_incomplete_set(self):
        source = self.saved['source']
        for name in m.LONG:
            source['headers'][name].update(scale=120,rate=5578)
        self.assertFalse(m.calculate(source)['members'][m.LONG[0]]['beyond_one_step'])
        del source['headers'][m.SHORT]
        with self.assertRaises(ValueError):
            m.calculate(source)

    def test_exact_range_only(self):
        class Reply(io.BytesIO):
            status = 206
            headers = {'Content-Range':'bytes 0-191/1000'}
        self.assertEqual(m.read_prefix(Reply(fixture()),1000),fixture())
        for status, span, length in [(200,'bytes 0-191/1000',192),(206,'bytes 1-192/1000',192),
                                     (206,'bytes 0-191/999',192),(206,'bytes 0-191/1000',193)]:
            response = Reply(fixture())
            response.status = status
            response.headers = {'Content-Range':span,'Content-Length':str(length)}
            with self.assertRaises(ValueError):
                m.read_prefix(response,1000)
            self.assertEqual(response.tell(),0)
        with self.assertRaises(ValueError):
            m.read_prefix(Reply(fixture()[:-1]),1000)

    def test_bad_layout_timebase_and_counts(self):
        self.assertEqual(m.parse(fixture(),1000)['length'],500)
        for offset,value in [(0,0),(4,2000),(8,0),(20,0),(28,1),(32,1),(48,499),(56,2),
                             (88,0),(96,0),(104,99),(108,0),(128,0),(132,0),(136,1),
                             (140,0),(164,0)]:
            data = fixture()
            struct.pack_into('<I',data,offset,value)
            with self.subTest(offset=offset),self.assertRaises(ValueError):
                m.parse(data,1000)

    def test_nested_chunk_bounds(self):
        # The minimum valid lists and format all end at byte 212, beyond
        # this prefix. Only declared sizes, never body data, are required.
        self.assertEqual(m.parse(fixture(),1000)['length'],500)
        for offset, value in [(4,202), (16,0), (16,190), (16,982), (16,193), (16,194),
                              (92,0), (92,114), (92,118), (92,117),
                              (168,0), (168,39), (168,41), (168,0xffffffff),
                              (172,0), (172,39), (172,41)]:
            data = fixture()
            struct.pack_into('<I', data, offset, value)
            with self.subTest(offset=offset, value=value), self.assertRaises(ValueError):
                m.parse(data,1000)

    def test_short_riff_tails_after_hdrl(self):
        # A bare LIST/size/movi fits in 12 bytes. One additional chunk
        # takes 8 bytes plus its word-padded payload (inside or alongside).
        # These are possible extents only. The prefix stops before movi.
        possible = {12, 20, 22, 24, 26, 28, 30, 32}
        for hdrl_size in (192, 1216, 65792):
            data = fixture()
            struct.pack_into('<I', data, 16, hdrl_size)
            hdrl_end = 20 + hdrl_size
            for space in range(33):
                end = hdrl_end + space
                struct.pack_into('<I', data, 4, end - 8)
                with self.subTest(hdrl_size=hdrl_size, space=space):
                    if space in possible:
                        self.assertEqual(m.parse(data, 70008)['riff_bytes'], end)
                    else:
                        # Extra file bytes outside RIFF cannot fill a gap.
                        with self.assertRaisesRegex(ValueError, 'mandatory movi LIST'):
                            m.parse(data, 70008)

    def test_minimum_list_extent_without_reading_movi(self):
        data = fixture()
        # Only the 192-byte prefix is available. hdrl ends at 212, leaving
        # exactly 12 bytes for LIST, size and type inside the declared RIFF.
        struct.pack_into('<I', data, 4, 224 - 8)
        self.assertEqual(m.parse(data, 224)['riff_bytes'], 224)
        with self.assertRaises(ValueError):
            m.parse(data, 223)

    def test_observed_list_shapes_and_padding(self):
        # Preserve extra children after strf or strl and odd payload padding.
        for hdrl, strl, strf in [(1216,1140,1064), (65792,164,40), (194,118,41)]:
            data = fixture()
            for offset, value in [(4,70000),(16,hdrl),(92,strl),(168,strf)]:
                struct.pack_into('<I', data, offset, value)
            with self.subTest(hdrl=hdrl):
                self.assertEqual(m.parse(data,70008)['length'],500)

    def test_unapproved_member(self):
        with patch.object(m,'build_opener') as mock:
            for record, name in [(m.CARDIAC,'occl_110917.csv'), ('10117609',m.SHORT),
                                 ('unknown',None), (m.CARDIAC,'../../x.avi')]:
                with self.assertRaises(ValueError):
                    m.get(record,name,100)
            mock.assert_not_called()

    def test_license_change(self):
        item = dict(id=m.CARDIAC,pids={'doi':{'identifier':'10.5281/zenodo.'+m.CARDIAC}},
                    metadata={'rights':[{'id':'unknown'}]},access={'files':'public'})
        with patch.object(m,'get',return_value=("data-record='"+json.dumps(item)+"'").encode()):
            with self.assertRaisesRegex(ValueError,'Terms changed'):
                m.catalog(m.CARDIAC)


if __name__ == '__main__':
    unittest.main()
