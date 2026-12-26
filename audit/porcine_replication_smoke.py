"""PE3 offline controls. No network calls, clinical material or stored frames."""
import contextlib
import io
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import porcine_replication as p
from porcine_smoke import png

np = p.pe1.np


class Replication(unittest.TestCase):
    def test_eligibility_and_order(self):
        candidates = {p.VIDEO.replace('/11/',f'/{s}/'): (0,n) for s,n in
                      [('07',27098901),('08',33904637),('11',28256946),('03',123),('05',234)]}
        candidates[p.VIDEO.replace('/left/', '/right/')] = (0,1234)
        candidates[p.VIDEO.replace('/seq01/', '/seq02/')] = (0,31000000)
        p.select(candidates)
        candidates[p.VIDEO] = (0,32000000)
        with self.assertRaises(ValueError):
            p.select(candidates)

    def test_transfer_guards(self):
        archive = object.__new__(p.Archive)
        archive.hashes = {}
        archive.used = p.LIMIT-2
        with patch.object(p.pe2.Ranges,'get',return_value=b'x') as get:
            self.assertEqual(archive.fetch(0,1),b'x')
            with self.assertRaises(ValueError):
                archive.fetch(1,1)
            get.assert_called_once()
        for invalid in [p.END,p.VIDEO,p.START.replace('/11/','/05/')]:
            with self.assertRaises(ValueError):
                archive.read(invalid)

    def test_member_integrity_and_prior_exclusion(self):
        archive = object.__new__(p.Archive)
        raw = io.BytesIO()
        with zipfile.ZipFile(raw,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr(p.START,b'test')
            h = z.getinfo(p.START)
        archive.entries = {p.START:(0,h.compress_size,h.file_size,8,h.CRC),'next':(z.start_dir,)}
        archive.hashes = {}
        archive.used = 0
        archive.prior = {p.pe2.sha(b'test')}
        archive.fetch = lambda offset,n: raw.getvalue()[offset:offset+n]
        with self.assertRaisesRegex(ValueError,'duplicate'):
            archive.read(p.START)
        archive.prior = set()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(archive.read(p.START),b'test')
        archive.hashes.clear()
        archive.entries[p.START] = (0,h.compress_size,h.file_size,8,h.CRC^1)
        with self.assertRaisesRegex(ValueError,'integrity'):
            archive.read(p.START)

    def test_development_boundary_and_missingness(self):
        prior, cutoff = p.history()
        self.assertEqual((len(prior),cutoff),(15,160))
        vectors = dict(chain=[(0,0),(4,12),(0,0)],direct=[(0,0)]*3)
        self.assertIsNone(p.gate([0,5,10],vectors,cutoff))
        for odd in [None,(8,12)]:
            vectors['chain'][1] = odd
            self.assertEqual(p.gate([0,5,10],vectors,cutoff),5)

    def test_ten_frame_chain_and_flat_link(self):
        a = np.random.default_rng(33).normal(size=(128,160))
        for count in (2,11,12,16,21,23):
            frames = [np.roll(a,(-i,i),(0,1)) for i in range(len(p.pe2.indices(count)))]
            r = p.estimate((100,50),count,frames,160)
            self.assertEqual(r['ten_samples'],sorted(set(range(0,count,10)) | {count-1}))
            self.assertEqual(r['ten_chain'][-1],(4*(len(frames)-1),-4*(len(frames)-1)))
            self.assertEqual(r['predictions']['chain'],r['predictions']['ten'])
        frames[1] *= 0
        q = p.estimate((100,50),count,frames,160)['predictions']
        self.assertIsNone(q['chain'])
        self.assertIsNone(q['guarded'])
        self.assertIsNotNone(q['ten'])

    def test_lock_tie_and_unscorable_reference(self):
        a = np.random.default_rng(8).normal(size=(64,64))
        for endpoint, verdict in [(png([(3,4)]),False),(png([]),None)]:
            calls = []
            def read(key):
                calls.append(key)
                if key == p.END:
                    self.assertIn('Pre-score digest',log.getvalue())
                    return endpoint
                return png([(3,4)]) if key == p.START else b'fake'
            with contextlib.redirect_stderr(io.StringIO()) as log:
                r = p.evaluate(read,160,lambda _: (7,[a]*3))
            self.assertEqual(calls,[p.START,p.VIDEO,p.END])
            self.assertIs(r['scores'][p.VIDEO]['chain_wins'],verdict)
            self.assertEqual(p.pe2.digest(r['estimates'][p.VIDEO]),r['pre_score_sha256'])

    def test_receipt_and_geometry(self):
        r = json.loads((p.REPORTS/'porcine-replication-receipt.json').read_text())
        prior, cutoff = p.history()
        self.assertEqual(r['plan_sha256'],p.PLAN)
        self.assertEqual(r['prior_sha256'],p.PRIOR)
        self.assertEqual(r['directory_sha256'],p.pe2.INDEX)
        self.assertEqual(set(r['member_sha256']),{p.START,p.VIDEO,p.END})
        self.assertFalse(prior.intersection(r['member_sha256'].values()))
        self.assertEqual(r['range_bytes_including_scout'],2*122008+627+28257077+902)
        for file in (Path(p.__file__),Path(p.pe1.__file__),Path(p.pe2.__file__),p.pe2.DECODER):
            self.assertEqual(r['program_sha256'][file.name],p.pe2.sha(file.read_bytes()))
        row = r['estimates'][p.VIDEO]
        self.assertEqual(p.pe2.digest(row),r['pre_score_sha256'])
        self.assertEqual(r['pre_score_sha256'],'4b46a7027f2f75f2d5ec4451f96a398230e473892d912c81f7809c7ab6f8b26e')
        self.assertEqual(row['samples'],list(range(0,528,5))+[527])
        self.assertEqual(row['ten_samples'],list(range(0,528,10))+[527])
        v = row['vectors']
        self.assertEqual(row['cutoff_squared'],cutoff)
        gap = [math.dist(a,b) for a,b in zip(v['chain'],v['direct'])]
        self.assertEqual(row['samples'][next(i for i,x in enumerate(gap) if x>math.sqrt(cutoff))],
                         row['first_breach'])
        self.assertEqual(row['first_breach'],15)
        self.assertEqual(row['samples'][gap.index(max(gap))],445)
        pred = row['predictions']
        self.assertEqual({k for k,xy in pred.items() if xy is None},{'guarded'})
        self.assertEqual({k for k,xy in pred.items() if xy and not
                          (0 <= xy[0] < 1280 and 0 <= xy[1] < 1024)}, {'direct','swapped'})
        scores = r['scores'][p.VIDEO]
        self.assertTrue(scores['reference_available'])
        self.assertIs(scores['chain_wins'],False)
        errors = scores['px_pct']
        self.assertIsNone(errors['guarded'])
        offsets = dict(fixed=[0,0],direct=v['direct'][-1],chain=v['chain'][-1],
                       ten=row['ten_chain'][-1],swapped=v['swapped'])
        # Recover a common reference displacement using only the three primary
        # distances. Predict the distances of the two controls as a cross-check.
        for k,xy in offsets.items():
            np.testing.assert_allclose(np.subtract(pred[k],pred['fixed']),xy)
        a = np.array([offsets['direct'],offsets['chain']])
        b = (a*a).sum(axis=1)+errors['fixed'][0]**2-np.square([errors[k][0] for k in ('direct','chain')])
        target = np.linalg.solve(2*a,b)
        for k,xy in offsets.items():
            px,pct = errors[k]
            self.assertAlmostEqual(px,math.dist(xy,target),delta=0.00001)
            self.assertAlmostEqual(pct,px*100/math.hypot(1280,1024),delta=0.000001)


if __name__ == '__main__':
    unittest.main()
