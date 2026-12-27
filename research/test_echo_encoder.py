"""EE1. NumPy tests. Includes a finite difference through both convolutional branches."""
import json
import sys
import unittest

try:
    import echo_encoder as ee
    import echo_width
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    np=None


@unittest.skipIf(np is None,'EE1 requires NumPy')
class EncoderChecks(unittest.TestCase):
    def test_gradient(self):
        xs=ee.inputs(ee.materialize('demo')[0])
        y=np.tile([1.,0.],(6,1))
        w=ee.initialize()
        def loss():
            z=ee.learned(xs,w)
            return (np.logaddexp(0,z)-y*z).mean()
        g=ee.gradient(xs,w,y)
        for i in range(2):
            for j in range(3):
                idx=np.unravel_index(np.argmax(abs(g[i][j])),g[i][j].shape)
                w[i][j][idx]+=1e-5
                upper=loss()
                w[i][j][idx]-=2e-5
                lower=loss()
                w[i][j][idx]+=1e-5
                self.assertAlmostEqual((upper-lower)/2e-5,g[i][j][idx],places=7)

    def test_replay(self):
        body, js=ee.build()
        r=json.loads(body)
        saved=(ee.ROOT/'reports/echo-encoder-receipt.json').read_text()
        old=json.loads(saved)
        if (old['numpy'],old['python'])==(np.__version__,sys.version.split()[0]):
            self.assertEqual(body,saved)
            self.assertEqual(js,(ee.ROOT/'docs/echo-weights.js').read_text())
        for k in ['results','primary','timing','contrast','families','plan','script']:
            self.assertEqual(r[k],old[k])
        self.assertFalse(r['primary'])
        self.assertEqual(r['unique_base_images'],4888)
        self.assertEqual(r['results']['ordinary']['paired']['complete'],254)
        self.assertEqual(r['results']['reverse']['paired']['wrong'],470)
        self.assertEqual(echo_width.run()['scores'],json.loads(
            (ee.ROOT/'reports/echo-width-receipt.json').read_text())['scores'])

    def test_no_order_shortcut(self):
        a=ee.materialize('demo')[0]
        xs=ee.inputs(a)
        w=ee.initialize()
        np.testing.assert_allclose(ee.learned(xs,w),-ee.learned([xs[0],xs[1][:,::-1]],w))
        for name in ['projection','echo','blank']:
            gap=ee.scores(a,dict(paired=w))[name]
            r=ee.metrics(*ee.decide(gap,0))
            self.assertEqual(r['complete'],0)
            self.assertEqual(r['hits'],12)
        ok, keep=ee.decide(np.zeros((6,2)),0)
        self.assertFalse(keep.any())
        self.assertEqual(ok.sum(),12)

    def test_index_boundary(self):
        ok=np.ones((3,2,2),dtype=bool)
        t=ee.timing(ok,ok)
        self.assertEqual(t['stale77']['periodic']['wrong'],12)
        self.assertEqual(t['clean']['index']['calls'],12)
        self.assertEqual(t['missing']['index']['calls'],0)
        self.assertEqual(t['stale77']['index']['calls'],0)
        for case in ['signError','receiptCopy']:
            self.assertEqual(t[case]['index']['wrong'],12)

    def test_disjoint_and_independent_noise(self):
        self.assertEqual(len(set().union(*ee.SPLITS.values())),1222)
        raw=ee.materialize('demo')
        shifted=ee.corrupt(raw,'shift')
        np.testing.assert_array_equal(raw[0][:,:,0],shifted[:,:,0])
        for i,n in enumerate(raw[2]):
            self.assertFalse(shifted[i,:,1,:,slice(0,n) if n>0 else slice(n,None)].any())
        for views in raw[0]:
            self.assertFalse(np.array_equal(views[0,0],views[1,0]))
