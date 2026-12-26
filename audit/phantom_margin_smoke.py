"""Offline PE7 checks. Render only disposable layouts."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'research'))
import phantom_margin as p

np = p.np


class Controls(unittest.TestCase):
    def test_seeds_and_pairing(self):
        ids = set(p.CHECK)|set(p.DEV)|set(p.TEST)
        self.assertEqual(len(ids),100)
        for module in (p.pe4,p.pe5,p.pe6):
            self.assertFalse(ids & (set(module.DEV)|set(module.TEST)|set(module.CHECK)))
        starts = set()
        for i in p.CHECK:
            scene = p.Scene(i)
            for factor in p.FACTORS:
                if factor.endswith('aligned'):
                    images = {p.sha(scene.image(scene.sample(0,f,a)[1]).tobytes())
                              for a in p.ARMS for f in (factor,factor.replace('aligned','biased'))}
                    self.assertEqual(len(images),1)
                    starts.update(images)
        self.assertEqual(len(starts),16)

    def test_independent_reference_and_support(self):
        for i in p.CHECK:
            scene = p.Scene(i)
            for t in p.TIMES:
                for arm in p.ARMS:
                    samples = [scene.sample(t,f,arm) for f in p.FACTORS]
                    self.assertEqual(len({s[0][0] for s in samples}),1)
                    for (z,copies,label),(_,_,x,y,hidden,pts,_) in samples:
                        self.assertEqual((4*x,4*y),z)
                        self.assertEqual(copies,[(4*a,4*b) for a,b in pts])
                        self.assertEqual(hidden,arm=='cover' and 35<=t<=65)
                        if arm=='exit' and t>=65:
                            self.assertEqual(label,'out')
                        self.assertGreaterEqual(math.floor(x)-max(math.floor(a) for a,b in pts),14)
                        self.assertGreaterEqual(math.floor(pts[1][1])-math.floor(pts[0][1]),14)

    def test_margin_edges_and_temporal_cap(self):
        values = np.zeros((60,60))
        values[20,20] = .9
        values[20,27] = .89  # 28 px, suppressed
        values[20,28] = .7   # 32 px, included
        values[20,37] = .88  # outside radius
        center = (108,108)
        winner = p.pe5.peak(values,center)
        for residual,expected in ((0,-.2),(32,-.05),(80,.1)):
            previous = (104-residual,108)
            m,t = p.alternatives(values,center,winner,previous,(4,0))
            self.assertAlmostEqual(m[1],-.2)
            self.assertAlmostEqual(t[1],expected)
        self.assertEqual(p.alternatives(values,center,winner,None,(0,0))[1],p.MISSING)
        values[20,28] = .9
        self.assertEqual(p.pe5.peak(values,center),p.MISSING)
        values[:,:] = -np.inf
        values[20,20] = .8
        self.assertEqual(p.alternatives(values,center,winner,center,(0,0)),(p.MISSING,p.MISSING))

    def test_frozen_candidates_and_causality(self):
        s = p.Scene(p.CHECK[1])
        def images():
            return (s.image(s.sample(t,p.PRIMARY[0],'cover')[1]) for t in p.TIMES)
        q = s.x*4,s.y*4
        prior = list(p.pe5.read(q,images()))
        current = list(p.read(q,images()))
        for a,(_,b) in zip(prior,current,strict=True):
            self.assertEqual(a[4:],b[:2])
            self.assertEqual(b[1][0],b[2][0])
            self.assertEqual(b[1][0],b[3][0])
        self.assertEqual(next(p.read(q,iter(list(images())[:2]))),current[0])

    def test_first_call_and_late_correct(self):
        cells,rec = defaultdict(p.pe5.blank),defaultdict(lambda:[0]*6)
        paired = defaultdict(lambda:[0,0])
        cuts = {k:(0,'b',0) for k in p.RULES}
        records = []
        z,d = (120,120),[(120,60),(160,80)]
        for t,xy in [(35,d[0]),(70,d[1]),(75,z)]:
            truth = z,d,'hidden' if t==35 else 'seen'
            records.append((t,truth,(z,[(xy,0),(xy,0),(xy,1 if t!=75 else 0),(xy,0)])))
        p.score(records,'cover','a',cuts,cells,rec,paired,[0]*4)
        self.assertEqual(rec['hybrid'],[1,0,0,0,1,5])
        self.assertEqual(rec['margin'],[1,5,1,1,1,5])
        self.assertEqual(paired['margin','prompt'],[0,1])
        self.assertEqual(paired['margin','hidden'],[1,0])
        self.assertEqual(paired['margin','substitute'],[1,0])

    def test_undefined_contrasts(self):
        row = {k:[40,0,0,0,0,0,14,0,18,0,0,0,0,0,0,0] for k in p.RULES}
        stats = p.analyze([row]*3)
        self.assertIsNone(stats['margin/error']['point'])
        self.assertIsNone(stats['temporal/delay']['ci'])
        self.assertFalse(p.decide(stats)['benefit']['margin'])


class Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads((ROOT/'reports/phantom-margin-receipt.json').read_text())

    def test_locks(self):
        r = self.r
        self.assertEqual(r['plan_sha256'],p.sha((ROOT/'reports/phantom-margin-plan.md').read_bytes()))
        self.assertEqual(r['cut_sha256'],p.digest(r['cuts']))
        self.assertEqual(r['cut_sha256'],'db56062c5f4d9d05f5014e3edd73f9724b869c2807622e4e710cab37574eedb7')
        for k in p.RULES:
            self.assertEqual(r['calibration'][k]['calls'],4096)
        for path,h in r['code_sha256'].items():
            self.assertEqual(h,p.sha((ROOT/'research'/path).read_bytes()))
        self.assertEqual(p.sha((ROOT/'reports/phantom-radius-receipt.json').read_bytes()),
                         '37a9b81a77de0bd8f4b557b10edbf8ac6e89dc23722b97ccae02aac67b57afb5')

    def test_paired_denominators(self):
        r = self.r
        for f in p.FACTORS:
            self.assertEqual(sum(r['geometry'][f]),3840)
            cells = {(k,g):v for a,k,g,*v in r['cells'] if a==f}
            events = {}
            for k in p.RULES:
                self.assertEqual(cells[k,'open'][0],1280)
                self.assertEqual(cells[k,'hidden'][0],448)
                self.assertEqual(cells[k,'cover'][0],832)
                self.assertEqual(cells[k,'exit'][0]+cells[k,'out'][0],1280)
                for n,c,o,e,h,d,m,a in [v for (rule,_),v in cells.items() if rule==k]:
                    self.assertTrue(0<=o<=c<=n and h+d<=c and 0<=a<=64 and m<=n-c)
                recovery = next(v for i,b,*v in r['returns'] if (i,b)==(f,k))
                self.assertTrue(0<=recovery[3]<=recovery[2]<=recovery[4]<=recovery[0]<=64)
                visible = [sum(cells[k,arm][j] for arm in p.ARMS) for j in (1,4,5)]
                events[k] = dict(zip(('visible','correct','substitute'),visible))
                events[k].update(hidden=cells[k,'hidden'][1],out=cells[k,'out'][1],prompt=recovery[3])
            for k in ('margin','temporal'):
                for event in events[k]:
                    lost,gained = next(v for a,b,c,*v in r['paired'] if (a,b,c)==(f,k,event))
                    self.assertEqual(events[k][event],events['hybrid'][event]-lost+gained)
                    self.assertTrue(lost<=events['hybrid'][event] and gained<=events[k][event])

    def test_primary_reconstruction(self):
        r = self.r
        self.assertEqual(len(r['layouts']),64)
        for k in p.RULES:
            cells = defaultdict(p.pe5.blank)
            recovery = defaultdict(lambda:[0]*6)
            for a,b,g,*v in r['cells']:
                if b==k and a in p.PRIMARY:
                    p.pe5.add(cells[k,g],v)
            for a,b,*v in r['returns']:
                if b==k and a in p.PRIMARY:
                    p.pe5.add(recovery[k],v)
            np.testing.assert_allclose(p.primary_row(cells,recovery,k),
                                       np.sum([row[k] for row in r['layouts']],axis=0))
        stats = p.analyze(r['layouts'])
        self.assertEqual(p.decide(stats),r['decision'])
        for key,entry in stats.items():
            for label,val in entry.items():
                expected = r['stats'][key][label]
                if val is None:
                    self.assertIsNone(expected)
                else:
                    np.testing.assert_allclose(val,expected,atol=1e-10)


if __name__=='__main__':
    unittest.main()
