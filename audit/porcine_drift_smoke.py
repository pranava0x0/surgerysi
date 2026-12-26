"""Offline PE2 controls. No video, network or decoder required."""
import contextlib
import io
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import porcine_drift as d
from porcine_smoke import png


class Controls(unittest.TestCase):
    def test_sampling(self):
        for count in range(2,601):
            samples = d.indices(count)
            self.assertEqual(samples,sorted(set(range(0,count,5)) | {count-1}))
            order = d.swap_order(len(samples))
            self.assertEqual((order[0],order[-1]), (0,len(samples)-1))
            self.assertEqual(sorted(order),list(range(len(samples))))
        self.assertEqual(d.swap_order(7),[0,2,1,4,3,5,6])
        self.assertEqual(d.swap_order(6),[0,2,1,4,3,5])
        for n in (1,601):
            with self.assertRaises(ValueError):
                d.indices(n)

    def test_motion_and_failed_link(self):
        a = d.np.random.default_rng(17).normal(size=(256,320))
        self.assertEqual(d.motion([a]*4)['travel_px'],0)
        frames = [d.np.roll(a,(i,-2*i),(0,1)) for i in range(5)]
        vectors = d.motion(frames)
        self.assertEqual(vectors['chain'],[(-8*i,4*i) for i in range(5)])
        self.assertEqual(vectors['direct'],vectors['chain'])
        self.assertEqual(vectors['swapped'],(-32,16))
        frames[2] *= 0
        partial = d.motion(frames)
        self.assertEqual(partial['chain'][2:],[None]*3)
        self.assertIsNone(partial['travel_px'])
        self.assertEqual(d.predict((4,7),partial),
                         dict(fixed=(4,7),direct=(-28,23),chain=None,swapped=None))

    def test_prediction_lock_and_unobservable_identity(self):
        seen = []
        a = d.np.random.default_rng(8).normal(size=(64,64))

        def read(name):
            seen.append(name)
            if name in d.SELECTED:
                return b'fake'
            if name.endswith('endseg.png'):
                self.assertIn('Pre-score digest',log.getvalue())
                return png([(5,0),(5,10)])
            return png([(0,5),(10,5)])

        with contextlib.redirect_stderr(io.StringIO()) as log:
            r = d.evaluate(read,lambda _: (6,[a,a]))
        self.assertEqual(seen,[item for v in d.SELECTED for item in (d.mask_name(v,'start'),v)]
                         +[d.mask_name(v,'end') for v in d.SELECTED])
        for row in r['scores'].values():
            self.assertEqual(list(row['px_pct'].values()),[[0,0]]*4)
        self.assertEqual(d.digest(r['estimates']),r['pre_score_sha256'])
        r['estimates'][d.SELECTED[1]]['predictions']['chain'] = None
        self.assertNotEqual(d.digest(r['estimates']),r['pre_score_sha256'])

    def test_range_and_subset_limits(self):
        get = d.Ranges()
        with patch.object(d.subprocess,'check_output') as call:
            call.return_value = b'HTTP/2 200 OK\r\n\r\nxx'
            with self.assertRaises(ValueError):
                get.get(0,2)
            call.return_value = f'HTTP/2 206\r\nContent-Range: bytes 1-2/{d.SIZE}\r\n\r\nxx'.encode()
            with self.assertRaises(ValueError):
                get.get(0,2)
            self.assertEqual(get.get(1,2),b'xx')
            get.used = 21500000
            with self.assertRaises(ValueError):
                get.get(1,1)
            self.assertEqual(call.call_count,3)
        with self.assertRaises(ValueError):
            d.directory(lambda *_: b'wrong')
        with self.assertRaises(ValueError):
            d.member(None,{},d.SELECTED[1].replace('left','right'))
        candidates = dict(zip(d.SELECTED,[(0,3207366),(0,17640747)]))
        for s in ('07','08','11','02'):
            candidates[d.SELECTED[0].replace('/03/',f'/{s}/')] = (0,1 if s=='02' else 28000000)
        self.assertEqual(tuple(d.selection(candidates)),d.SELECTED)
        candidates[d.SELECTED[1]] = (0,20000000)
        with self.assertRaises(ValueError):
            d.selection(candidates)

    def test_receipt(self):
        r = json.loads((ROOT/'reports/porcine-drift-receipt.json').read_text())
        old = json.loads((ROOT/'reports/porcine-endpoint-receipt.json').read_text())
        self.assertEqual(r['pre_score_sha256'],'816eca0cf479268bca3ef07f2f5499c4023724ab9697f6030831d28e39389a9c')
        self.assertEqual(d.digest(r['estimates']),r['pre_score_sha256'])
        for key,path in [('plan',ROOT/'reports/porcine-drift-plan.md'),('program',Path(d.__file__)),
                         ('baseline',Path(d.pe1.__file__)),('decoder',d.DECODER)]:
            self.assertEqual(r[key+'_sha256'],d.sha(path.read_bytes()))
        self.assertEqual(r['directory_sha256'],d.INDEX)
        self.assertEqual(r['plan_sha256'],d.PLAN)
        self.assertEqual(r['range_bytes']+122030,21095875)
        self.assertFalse(set(old['member_sha256'].values()) & set(r['member_sha256'].values()))
        self.assertEqual(set(r['member_sha256']),set(d.SELECTED) |
                         {d.mask_name(v,w) for v in d.SELECTED for w in ['start','end']})
        for v,n in zip(d.SELECTED,(68,363)):
            row = r['estimates'][v]
            self.assertTrue(r['scores'][v]['reference_available'])
            self.assertEqual(row['count'],n)
            self.assertEqual(row['samples'],d.indices(n))
            vec = row['vectors']
            for key in ['direct','chain']:
                self.assertEqual(len(vec[key]),len(row['samples']))
            self.assertAlmostEqual(vec['travel_px'],sum(map(math.dist,vec['chain'],vec['chain'][1:])))
            pred = row['predictions']
            self.assertEqual(d.digest(d.predict(pred['fixed'],vec)),d.digest(pred))
            # Distances must be consistent with one common endpoint, within rounding.
            scores = r['scores'][v]['px_pct']
            self.assertEqual(set(scores),set(pred))
            delta = d.np.array(list(pred.values())) - pred['fixed']
            errors = d.np.array([scores[k][0] for k in pred])
            rhs = (delta**2).sum(axis=1) + errors[0]**2 - errors**2
            target = d.np.linalg.lstsq(2*delta,rhs,rcond=None)[0]
            d.np.testing.assert_allclose(d.np.linalg.norm(delta-target,axis=1),errors,atol=0.00001)
            for px,pct in scores.values():
                self.assertAlmostEqual(px*100/math.hypot(1280,1024),pct,places=5)


if __name__ == '__main__':
    unittest.main()
