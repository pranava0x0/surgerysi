"""RP4 controls, matched-boundary rules and receipt replay."""
import json
import sys
import unittest
try:
    import numpy as np
except ImportError:
    np = None
if np is not None:
    import exposure_gap as g


@unittest.skipIf(np is None,'RP4 needs NumPy')
class ExposureTest(unittest.TestCase):
    def test_disjoint_balanced_parent_design(self):
        used = set()
        for part in g.BLOCK:
            d = g.design(part)
            ids = set(d[:,0])|set(d[:,0]+10000)|{d[0,0]+1000000}
            self.assertFalse(used&ids)
            used.update(ids)
            if part!='demo':
                _,counts = np.unique(d[:,1:4],axis=0,return_counts=True)
                np.testing.assert_array_equal(counts,np.full(18,len(d)//18))

    def test_records_and_padding(self):
        src = g.sources('demo',set())
        v,t = g.observe(src,'valid')
        self.assertTrue(g.witness(t)[0])
        for case in g.TIMING:
            a,t = g.observe(src,case)
            self.assertFalse(g.witness(t)[0])
            self.assertTrue(g.check(t,'arrival')[0])
            self.assertEqual(g.check(t,'coarse')[0],case=='half')
            self.assertFalse(g.check(t,'missing')[0])
            self.assertEqual(g.check(t,'fallback')[0],case!='tail')
            if case in ('pad','both'):
                np.testing.assert_array_equal(a[:,2,1],a[:,1,1])
            if case=='both':
                np.testing.assert_array_equal(a[:,2,0],a[:,1,0])
            if case in ('slip','half'):
                np.testing.assert_array_equal(v[:,:2],a[:,:2])
                np.testing.assert_array_equal(v[:,3:],a[:,3:])
                self.assertFalse(np.array_equal(v[:,2],a[:,2]))

    def test_impossible_twins_and_spatial_donor(self):
        src = g.sources('demo',set())
        for case,mode in [('slip','missing'),('half','coarse'),('slip','arrival')]:
            a,t = g.observe(src,'valid',True)
            b,u = g.observe(src,case,True)
            np.testing.assert_array_equal(a,b)
            np.testing.assert_array_equal(g.metadata(t,mode),g.metadata(u,mode))
            self.assertFalse(np.array_equal(t,u))
        a,t = g.observe(src,'valid')
        b,u = g.observe(src,'donor')
        np.testing.assert_array_equal(t,u)
        self.assertTrue(g.witness(u)[0])
        self.assertEqual((a!=b).any(axis=(0,1,4,5)).sum(),1)

    def test_local_score_brute_force(self):
        src = g.sources('demo',set())
        a,_ = g.observe(src,'valid')
        pose = src[0][:,4:7]
        b,d,s = pose[0]
        residuals = []
        for pair in a[0]:
            for i in range(2):
                p = pair[0,i].astype(float)
                e = pair[1,i^b,(d*np.arange(40)+s)%40].astype(float)
                diff = p @ g.INV[0]-e @ g.INV[1]
                residuals.append(np.sqrt(np.mean((diff-diff.mean(0))**2)))
        self.assertAlmostEqual(g.local(a,pose)[0],-max(residuals),places=11)

    def test_matched_boundary_and_no_fill(self):
        a = np.ones(8)
        tags = np.broadcast_to(np.array(g.SCHEDULES['valid']),(8,2,6))
        row = dict(scores={'paired':a},valid=a.astype(bool),exact=a.astype(bool),tags=tags)
        rows = dict(valid=row,other={**row,'scores':{'paired':np.full(8,2.)}})
        calls,_ = g.decisions(rows,'spatial','equal',{})
        np.testing.assert_array_equal(calls['valid'],np.arange(8)<6)
        self.assertTrue(calls['other'].all())
        self.assertIsNone(g.decisions(rows,'missing','equal',{})[0])
        calls,_ = g.decisions(rows,'spatial','cal',{'paired':1.})
        self.assertFalse(calls['valid'].any())

    def test_replay(self):
        text = g.build()
        r = json.loads(text)
        self.assertEqual(r['unique_movies'],864)
        self.assertFalse(r['primary'])
        self.assertEqual(r['equal']['missing'],{'incomplete':True})
        for key,row in r['equal'].items():
            if key!='missing':
                self.assertEqual(row['valid'],216)
                self.assertEqual(row['missed'],row['wrong']+row['withheld'])
        old = (g.ROOT/'reports/exposure-gap-receipt.json').read_text()
        expected = json.loads(old)
        # Different numerical builds can differ in the last bits of the fitted
        # cutoff. All decisions, counts, rates and subgroup results stay exact.
        self.assertEqual(expected['prospective'].keys(), r['prospective'].keys())
        for key, reference in expected['prospective'].items():
            recorded = reference.copy()
            observed = r['prospective'][key].copy()
            self.assertAlmostEqual(recorded.pop('cut'), observed.pop('cut'), delta=1e-13)
            self.assertEqual(recorded, observed, key)
        if (expected['python'],expected['numpy'])==(sys.version.split()[0],np.__version__):
            self.assertTrue(old==text,'Numerical receipt changed')
            self.assertTrue((g.ROOT/'docs/exposure-data.js').read_text()==g.demo(),'Practice changed')
