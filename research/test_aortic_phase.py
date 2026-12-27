"""AF1 offline tests. No network or media."""
from copy import deepcopy
from itertools import product
import json
import struct
import unittest
from unittest.mock import patch

import aortic_phase as af


class Phase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = json.loads(af.DEV.read_bytes())
        cls.test = json.loads(af.INPUT.read_bytes())
        cls.results = json.loads(af.OUTPUT.read_bytes())

    def test_replay(self):
        self.assertEqual(af.develop(self.dev['source']), af.DEV.read_bytes())
        self.assertEqual(af.evaluate(self.dev, self.test), af.OUTPUT.read_bytes())
        self.assertEqual(self.dev['collapsed'], ['support'])

    def test_inventory_and_range_budget(self):
        size = 0
        hashes = set()
        for key, record in [('M', self.dev['source']), *self.test.items()]:
            size += af.TAIL
            self.assertEqual(len(record['fields']), 8)
            spans = []
            for field in record['fields']:
                size += field['length']
                self.assertNotIn(field['npy_sha256'], hashes)
                hashes.add(field['npy_sha256'])
                self.assertTrue(field['path'].startswith(af.FILES[key][0][:-4]+'/SOV/'))
                spans.append((field['offset'], field['offset']+field['length']))
                self.assertLess(spans[-1][1], record['size']-af.TAIL)
                self.assertTrue(all(0 <= x <= y for x, y in zip(field['slab_valid'], field['valid'])))
            spans.sort()
            # Allow small overlaps of the 256-byte header allowance.
            self.assertTrue(all(a[1]-256 <= b[0] for a, b in zip(spans, spans[1:])))
        self.assertEqual(len(hashes), 32)
        self.assertLess(size, 20_000_000)

    def test_missing_duplicate_and_moved(self):
        for issue in ['missing', 'duplicate', 'moved', 'nonfinite', 'tamper']:
            bad, dev = deepcopy(self.test), deepcopy(self.dev)
            group = bad['L']['fields']
            if issue == 'missing':
                group.pop()
            if issue == 'duplicate':
                group[0]['npy_sha256'] = dev['source']['fields'][0]['npy_sha256']
            if issue == 'moved':
                group[0]['path'] = bad['NS']['fields'][0]['path']
            if issue == 'nonfinite':
                group[0]['features']['speed'][0] = float('nan')
            if issue == 'tamper':
                dev['templates']['volume'][0][0] *= -1
            with self.assertRaises(ValueError):
                af.evaluate(dev, bad)

    def test_grid(self):
        data = [(x, y, z, x*x, y-1, z-1) for x, y, z in product(range(3), repeat=3)]
        d = af.reduce_field(data)
        self.assertEqual(d, af.reduce_field(list(reversed(data))))
        self.assertEqual(d['features']['pooled'], [round(5/3, 10), 0, 0])
        self.assertEqual(d['features']['volume'][:3], [round(5/3, 10), -1, -1])
        self.assertEqual(d['features']['narrow'][:3], [1, -1, -1])
        self.assertEqual(d['features']['slab'], d['features']['projected'])
        self.assertEqual(d['features']['support'], [1]*9)
        with self.assertRaises(ValueError):
            af.reduce_field(data[:-1]+data[:1])
        with self.assertRaises(ValueError):
            af.reduce_field(data[:-1])
        data[9] = (1, 0, 0, float('nan'), 1, 1)
        d = af.reduce_field(data)
        self.assertEqual(d['features']['support'][0], round(2/3, 10))
        self.assertEqual(d['slab_valid'][0], 0)
        self.assertEqual(d['features']['slab'][:2], [0, 0])

    def test_ties_and_rotation(self):
        centers = [[1, 0], [0, 1]]
        self.assertIsNone(af.predict([1, 1+1e-10], centers)[0])
        self.assertIsNone(af.predict([0, 0], centers)[0])
        self.assertEqual(af.predict([1, 1+1e-7], centers)[0], 1)
        self.assertEqual(af.predict([1], [[1], [3]], True), (0, -2))
        vec = list(range(18))
        self.assertEqual(af.rotate(vec)[:2], [-16, -17])
        self.assertEqual(af.rotate(af.rotate(vec)), vec)

    def test_predictions_do_not_follow_labels(self):
        bad = deepcopy(self.test)
        for group in bad.values():
            for f in group['fields']:
                other = '027' if f['phase'] == '012' else '012'
                f['path'] = f['path'].replace('/t'+f['phase']+'/', '/t'+other+'/')
                f['phase'] = other
        switched = json.loads(af.evaluate(self.dev, bad))['results']
        for k in af.TEST:
            for name, item in switched[k]['readers'].items():
                old = self.results['results'][k]['readers'][name]
                self.assertEqual(old['wrong'], item['correct'])
                self.assertEqual([d['prediction'] for d in old['decisions']],
                                 [d['prediction'] for d in item['decisions']])

    def test_bounded_reads(self):
        client = af.Ranges()
        with patch.object(af, 'urlopen') as request:
            for n in (0, 900000):
                with self.assertRaises(ValueError):
                    client.read('S', 0, n)
            request.assert_not_called()
            response = request.return_value.__enter__.return_value
            response.status = 200
            with self.assertRaises(ValueError):
                client.read('S', 0, 64)
            response.read.assert_not_called()
            client.total = 20000000
            with self.assertRaises(ValueError):
                client.read('S', 0, 1)
            request.assert_called_once()

    def test_numeric_format(self):
        def array(dtype):
            header = repr(dict(descr=dtype, fortran_order=False, shape=(1, 6))).encode()
            return b"\x93NUMPY\x01\x00"+struct.pack("<H", len(header))+header+bytes(48)
        self.assertEqual(af.vectors(array('<f8')), [(0.,)*6])
        for b in (array('<f8')[:-1], array('|O'), array('>f8')):
            with self.assertRaises(ValueError):
                af.vectors(b)

    def test_reject_bad_compressed_member(self):
        import io
        import zipfile
        raw = b'bounded test vector'
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('x.npy', raw)
            info = z.getinfo('x.npy')
        data = buf.getvalue()
        self.assertEqual(af.unpack(data, info), raw)
        for i in (0, 6, 8, 14, 18, 22, 26, 28, 30):
            altered = bytearray(data)
            altered[i] ^= 1
            with self.assertRaises((ValueError, af.zlib.error)):
                af.unpack(altered, info)
        with self.assertRaises(ValueError):
            af.unpack(data[:36], info)

    def test_locked_endpoints(self):
        self.assertFalse(self.results['primary'])
        self.assertTrue(self.results['stress'])
        for method, scores in {'volume': [5, 8, 8], 'slab': [4, 5, 7],
                               'speed': [7, 7, 7], 'support': [0, 0, 0]}.items():
            for g, n in zip(af.TEST, scores):
                item = self.results['results'][g]['readers'][method]
                self.assertEqual(item['correct'], n)
                self.assertEqual(item['withheld'], 8 if method == 'support' else 0)
                self.assertEqual(self.results['omit_correct_of_16'][method][g], sum(scores)-n)
