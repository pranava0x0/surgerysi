"""RP2 controls. NumPy is only needed for the experiment."""
import json
import sys
import unittest
try:
    import numpy as np
except ImportError:
    np = None
if np is not None:
    import ring_reject as r


@unittest.skipIf(np is None,'NumPy required for RP2')
class Rejection(unittest.TestCase):
    def test_disjoint_sources_and_pose_streams(self):
        seeds = set()
        for part,(start,n) in r.SPLIT.items():
            for j,key in enumerate(r.STRATA):
                for extra in (0,5000,1000000):
                    base = start+10000*j+extra
                    block = set(range(base,base+(1 if extra==1000000 else n)))
                    self.assertFalse(seeds&block)
                    seeds.update(block)
                y,_ = r.poses(part,key)
                low,high = ((9,10) if part=='test' else (12,18)) if key=='outside' else (0,8)
                self.assertTrue(np.all((abs(y[:,2])>=low)&(abs(y[:,2])<=high)))

    def test_reconstruction_and_pose(self):
        y = r.POSE[r.INSIDE]
        z = r.rng(71).normal(size=(len(y),2,40,2))
        for mix in (r.rp.MIX,r.REMIX):
            bg = r.rng(72).normal(size=(len(y),2,2,40,2))
            a = z[:,None] @ mix[None,:,None]+bg @ r.BG
            f,pred = r.evidence(r.rp.observe(a,y),r.inverse(mix))
            np.testing.assert_array_equal(y,pred)
            np.testing.assert_allclose(f[:,0],1,atol=1e-10)
            self.assertTrue((f[:,4]>0).all())
            y2 = y.copy()
            y2[:,2] = -9
            f,_ = r.evidence(r.rp.observe(a,y2),r.inverse(mix))
            np.testing.assert_allclose(f[:,3],1,atol=1e-10)
            self.assertTrue((f[:,4]<0).all())

    def test_independent_rim_substitution(self):
        a = np.zeros((6,2,2,40,8))
        b = np.ones_like(a)
        ix = np.arange(6)
        out = r.combine(a,b,'partial',ix%2)
        self.assertFalse(out[:,0].any())
        self.assertTrue(out[ix,1,ix%2].all())
        self.assertFalse(out[ix,1,1-ix%2].any())
        self.assertFalse(a.any())
        self.assertTrue(r.combine(a,b,'unrelated',ix%2)[:,1].all())

    def test_weighted_gradient(self):
        x = r.rng(56).normal(size=(16,10))
        y = np.arange(16)<4
        weight = np.where(y,2.,2/3)
        w = r.init()
        def loss():
            p = r.forward(x,w)[0]
            return -np.mean(weight*np.log(np.where(y,p,1-p)))
        for v,g in zip(w,r.grads(x,y,weight,w)):
            i = np.unravel_index(np.argmax(abs(g)),g.shape)
            old = v[i]
            v[i] = old+1e-5
            hi = loss()
            v[i] = old-1e-5
            lo = loss()
            v[i] = old
            self.assertAlmostEqual(g[i],(hi-lo)/2e-5,places=7)

    def test_quantile_and_strict_boundary(self):
        rows = {k:{'learned':(np.arange(20)+i,)} for i,k in enumerate(r.STRATA)}
        cuts,q = r.calibrate(rows)
        self.assertAlmostEqual(cuts['learned'],3+.95*19)
        self.assertAlmostEqual(q['learned']['ordinary'],.2*19)
        for k in rows:
            t = np.ones(20,dtype=bool)
            rows[k] = {m:(np.full(20,cuts['learned']),t,t) for m in ('learned','robust')}
        cuts['robust'] = cuts['learned']
        a = r.evaluate(rows,cuts)['policies']['learned']['rows']['ordinary']
        self.assertEqual(a['calls'],0)
        self.assertIsNone(a['risk'])

    def test_full_replay(self):
        text,js = r.build()
        a = json.loads(text)
        old = (r.ROOT/'reports/ring-reject-receipt.json').read_text()
        b = json.loads(old)
        self.assertEqual(a['unique_base_strips'],24576)
        self.assertFalse(a['transfer'])
        for k in r.STRATA:
            self.assertEqual(a['hashes']['test/new/'+k],a['hashes']['test/stale/'+k])
        for s in r.SENSORS:
            for k in ('erased','mirror'):
                self.assertEqual(a['results'][s]['policies']['learned']['rows'][k]['calls'],0)
        self.assertEqual(r.chart(text),(r.ROOT/'docs/reject-data.js').read_text())
        if (sys.version.split()[0],np.__version__)==(b['python'],b['numpy']):
            self.assertTrue(text==old,'Receipt differs')
            self.assertTrue(js==(r.ROOT/'reports/ring-reject-weights.js').read_text(),'Weights differ')
