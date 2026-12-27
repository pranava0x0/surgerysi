"""RP1 coordinate, gradient, rejection and provenance checks."""
import json
import sys
import unittest
try:
    import numpy as np
except ImportError:
    np = None
if np is not None:
    import ring_pose as r


@unittest.skipIf(np is None,'NumPy required for RP1')
class RingTest(unittest.TestCase):
    def test_all_68_coordinate_conventions(self):
        y = np.array([[b,d,s] for b in (0,1) for d,s in r.POSE])
        p = r.rng(10).integers(256,size=(68,2,40,2))
        x,z = r.inputs(r.observe(np.stack([p,p],axis=1),y))
        for f in (r.corr,r.phase):
            found,_,valid = r.read(r.joint(f(x,z)))
            np.testing.assert_array_equal(y,found)
            self.assertTrue(valid.all())

    def test_scores_against_direct_loop(self):
        a = r.generate('demo')
        p,e = r.inputs(r.observe(a,r.poses('demo')))
        c = r.joint(r.corr(p,e))
        check = [sum(np.sum(p[0,i]*e[0,i^b,(d*r.X+s)%40]) for i in range(2))/2
                 for b in [0,1] for d,s in r.POSE]
        np.testing.assert_allclose(c[0],check,atol=1e-9)

    def test_gradients(self):
        xs = r.inputs(r.observe(r.generate('demo'),r.poses('demo')))
        w = r.init()
        targets = np.arange(8)*9
        _,g = r.objective(xs,w,targets)
        for arm in (0,1):
            for i in [(arm,0,2),(arm,6,3)]:
                v = w[i]
                w[i] = v+1e-5
                hi = r.objective(xs,w,targets)[0]
                w[i] = v-1e-5
                lo = r.objective(xs,w,targets)[0]
                w[i] = v
                self.assertAlmostEqual(g[i],(hi-lo)/2e-5,places=6)

    def test_symmetry_and_tie(self):
        y = r.poses('demo')
        for mode in ('mirror','erased'):
            a = r.observe(r.generate('demo'),y,mode)
            scored = r.scores(a,r.init())
            for key in ('known','phase','learned'):
                self.assertFalse(r.read(scored[key])[2].any())
        z = np.zeros((2,68))
        z[:,1] = [1e-10,1e-8]
        np.testing.assert_array_equal(r.read(z)[2],[False,True])

    def test_splits_and_ranges(self):
        seeds = []
        for part,(start,n) in r.SPLITS.items():
            seeds.extend(range(start,start+n))
            s = abs(r.poses(part)[:,2])
            if part in ('train','cal'):
                self.assertTrue((s<=4).all())
            else:
                self.assertTrue(((s>=5)&(s<=8)).all())
        self.assertEqual(len(set(seeds)),len(seeds))
        self.assertFalse(set(seeds)&{s+100000 for s in seeds})

    def test_replay(self):
        receipt,js = r.build()
        saved = (r.ROOT/'reports/ring-pose-receipt.json').read_text()
        obj = json.loads(receipt)
        old = json.loads(saved)
        self.assertEqual(obj['unique'],6432)
        self.assertEqual(obj['results'],old['results'])
        self.assertTrue(obj['ordinary'])
        self.assertFalse(obj['advantage'])
        self.assertFalse(obj['rejection'])
        if (sys.version.split()[0],np.__version__)==(old['python'],old['numpy']):
            self.assertTrue(receipt==saved,'Receipt changed')
            self.assertTrue(js==(r.ROOT/'docs/ring-weights.js').read_text(),'Export changed')
