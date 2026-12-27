"""EE2 contracts. Run under the recorded NumPy environment for byte replay."""
import json
import sys
import unittest
try:
    import numpy as np
except ImportError:
    np = None
if np is not None:
    import internal_echo as ee


@unittest.skipIf(np is None, 'EE2 requires NumPy')
class InternalEchoTests(unittest.TestCase):
    def test_moments_and_actual_width(self):
        a = ee.generate('demo')
        self.assertFalse(np.array_equal(a[:,0], a[:,1]))
        widths = ee.baseline.width(a)
        np.testing.assert_allclose(widths[:,0], widths[:,1], rtol=0, atol=1e-12)
        for side in range(2):
            for k in range(3):
                self.assertFalse((ee.filters(15,side) @ (ee.Y**k)).any())
        a[0,0,0,15,14] += 1
        with self.assertRaisesRegex(ValueError, 'Moment'):
            ee.audit(a)

    def test_gradients(self):
        xs = ee.features(ee.generate('demo'))
        params = ee.init()
        targets = np.tile([1.,0.],(8,1))
        def loss():
            p,e = [ee.encode(x,w)[0] for x,w in zip(xs,params)]
            logits = 10*ee.gap(p,e,False)
            return (np.logaddexp(0,logits)-targets*logits).mean()
        for arm,gs in zip(params,ee.gradients(xs,params,targets)):
            for w,g in zip(arm,gs):
                i = np.unravel_index(np.argmax(abs(g)),g.shape)
                start = w[i]
                w[i] = start+1e-5
                high = loss()
                w[i] = start-1e-5
                low = loss()
                w[i] = start
                self.assertAlmostEqual(g[i],(high-low)/2e-5,places=6)

    def test_order_and_orientation(self):
        p,e = [ee.encode(x,w)[0] for x,w in zip(ee.features(ee.generate('demo')),ee.init())]
        np.testing.assert_allclose(ee.gap(p,e),-ee.gap(p,e[:,::-1]),atol=1e-12)
        np.testing.assert_allclose(ee.gap(p,e),ee.gap(p,e[:,:,::-1]),atol=1e-12)

    def test_both_directions_of_impossible_pairs(self):
        a = ee.generate('test')
        data = json.loads((ee.ROOT/'docs/internal-weights.js').read_text().split(' = ')[1][:-2])
        weights = [[np.array(w) for w in arm] for arm in data['weights']]
        for mode in ['mirror','erased']:
            for flip in [False,True]:
                x = ee.scene(a,mode,np.full(len(a),flip))
                g = ee.scores(x,dict(learned=weights))['learned']
                self.assertFalse(g.any())
                self.assertFalse(ee.old.decide(g,data['cut'])[1].any())

    def test_partition_and_replay(self):
        self.assertEqual(len(set().union(*ee.SPLITS.values())),1448)
        receipt,js = ee.build()
        r = json.loads(receipt)
        self.assertEqual(r['unique_base_images'],5792)
        self.assertTrue(r['primary'] and r['mirror'])
        self.assertFalse(r['results']['roll']['all']['learned']['gate'])
        saved = (ee.ROOT/'reports/internal-echo-receipt.json').read_text()
        expected = json.loads(saved)
        for mode in ee.MODES:
            self.assertEqual(r['results'][mode]['all'],expected['results'][mode]['all'])
        if (sys.version.split()[0],np.__version__) == (expected['python'],expected['numpy']):
            self.assertTrue(receipt==saved, 'Numerical receipt differs')
            self.assertTrue(js==(ee.ROOT/'docs/internal-weights.js').read_text(), 'Demo differs')
