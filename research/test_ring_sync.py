"""RP3 locked sequence controls and independent numerical checks."""
import json
import sys
import unittest
try:
    import numpy as np
except ImportError:
    np = None
if np is not None:
    import ring_sync as s


@unittest.skipIf(np is None,'RP3 requires NumPy')
class RingSync(unittest.TestCase):
    def test_separation(self):
        occupied = {14400000}
        for part in s.BLOCK:
            for k in s.GROUPS:
                seeds,y,_,lag = s.plan(part,k)
                identifiers = set(seeds)|set(seeds+5000)|{seeds[0]+1000000}
                self.assertFalse(occupied&identifiers)
                occupied.update(identifiers)
                self.assertEqual(set(abs(y[:,2])),{9,10} if k=='outside' else {7,8})
                self.assertEqual(set(lag),{-1,1})

    def test_exact_pose_and_direct_lag_computation(self):
        y = np.array([[0,1,-8],[1,-1,7],[0,-1,-7],[1,1,8]])
        a = s.rng(901).normal(size=(len(y),6,2,40,2))
        e = np.empty_like(a)
        for n,(b,d,shift) in enumerate(y):
            for i in range(2):
                for j in range(40):
                    e[n,:,i^b,(d*j+shift)%40] = a[n,:,i,j]
        pose,free,_,_ = s.propose(s.correlations(a,e))
        np.testing.assert_array_equal(pose,y)
        self.assertTrue(free.all())
        e = np.roll(e,1,axis=1)
        lag = s.motion(a,e,y)
        np.testing.assert_allclose(lag[:,5],1,atol=1e-12)
        v = a-a.mean(1,keepdims=True)
        for tick in range(6):
            other = np.roll(v,tick+1,axis=1)
            expected = (v*other).sum((1,3,4))/(v*v).sum((1,3,4))
            np.testing.assert_allclose(lag[:,tick],expected,atol=1e-12)

    def test_cyclic_twins(self):
        a,_,lag,_ = s.make('cal','valid',s.rp.MIX)
        a,lag = a[:10],lag[:10]
        b = s.delay(a,lag)
        np.testing.assert_array_equal(a[:,:,0],b[:,:,0])
        for x,v,t in zip(a,b,lag):
            np.testing.assert_array_equal(np.roll(x[:,1],t,axis=0),v[:,1])
        inv = s.rr.inverse(s.rp.MIX)
        f = s.features(a,inv)
        delayed = s.features(b,inv)
        np.testing.assert_array_equal(f['blind'],delayed['blind'])
        np.testing.assert_array_equal(f['blind_pose'],delayed['blind_pose'])
        joint = s.features(np.roll(a,1,axis=1),inv)
        np.testing.assert_allclose(f['x'],joint['x'],atol=1e-12)
        still = np.repeat(a[:,:1],6,axis=1)
        np.testing.assert_array_equal(s.delay(still,lag),still)

    def test_partial_substitution(self):
        seeds,y,choice,_ = s.plan('fit','partial')
        a,_,_,_ = s.make('fit','partial',s.rp.MIX)
        for i in range(8):
            def original(offset):
                source = s.source(seeds[i]+offset,('smooth','ridge')[i%2])
                return s.rp.observe(s.movie(*source,s.rp.MIX),np.tile(y[i],(6,1)))
            ref,donor = original(0),original(5000)
            j = int(choice[i]^y[i,0])
            np.testing.assert_array_equal(a[i,:,0],ref[:,0])
            np.testing.assert_array_equal(a[i,:,1,j],donor[:,1,j])
            np.testing.assert_array_equal(a[i,:,1,1-j],ref[:,1,1-j])

    def test_strict_cutoff_and_gate(self):
        row = dict(x=np.zeros((40,len(s.NAMES))),valid=np.ones(40,bool),
                   blind_valid=np.ones(40,bool),ok=np.ones(40,bool),blind_ok=np.ones(40,bool),
                   mag=np.tile([7,8,9,10],10))
        rows = {k:dict(row) for k in s.CASES}
        for k in rows:
            for method in ['paired','blind','consistency']:
                rows[k][method] = np.full(40,.5 if k!='valid' else 1.)
        model = (0,1,{m:np.zeros(len(s.NAMES)+1) for m in ['learned','shuffled']})
        cuts = {m:.5 for m in s.score(rows['valid'],model)}
        self.assertTrue(s.evaluate(rows,model,cuts)['gates']['consistency'])
        rows['delay']['consistency'][:3] = 1
        self.assertFalse(s.evaluate(rows,model,cuts)['gates']['consistency'])

    def test_replay(self):
        text = s.build()
        r = json.loads(text)
        self.assertEqual(r['unique_base_movies'],3936)
        self.assertFalse(r['primary'])
        for k in s.CASES:
            self.assertEqual(r['hashes']['test/updated/'+k],r['hashes']['test/stale/'+k])
        for k in s.VIEWS:
            data = r['test'][k]
            self.assertEqual(data['gates']['learned'],k!='stale')
            self.assertFalse(data['gates']['consistency'])
            for control in data['controls'].values():
                self.assertEqual(control['joint_changes'],0)
        saved = (s.ROOT/'reports/ring-sync-receipt.json').read_text()
        expected = json.loads(saved)
        if (sys.version.split()[0],np.__version__)==(expected['python'],expected['numpy']):
            self.assertTrue(saved==text,'Receipt changed')
            self.assertTrue((s.ROOT/'docs/sync-data.js').read_text()==s.demo(text),'Practice changed')
