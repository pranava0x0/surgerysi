"""Offline PE6 checks. Render only disposable layouts."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'research'))
import phantom_radius as p

np = p.np


class Controls(unittest.TestCase):
    def test_separation(self):
        ids = set(p.DEV)|set(p.TEST)|set(p.CHECK)
        self.assertEqual(len(ids),100)
        for m in (p.pe4,p.pe5):
            self.assertFalse(ids & (set(m.CHECK)|set(m.DEV)|set(m.TEST)))
        starts = set()
        for i in p.CHECK:
            s = p.Scene(i)
            for distance in ('near','far'):
                images = {p.sha(s.image(s.state(0,f,a)[2]).tobytes()) for f in p.FACTORS
                          if f.startswith(distance) for a in p.ARMS}
                self.assertEqual(len(images),1)
                starts.update(images)
        self.assertEqual(len(starts),8)

    def test_subcell_rendering(self):
        for x,y in [(42.75,33.125),(61.11,79.52)]:
            image = np.zeros((256,320))
            p.blend(image,np.ones((13,13)),x,y)
            self.assertAlmostEqual(image.sum(),169)
            for axis,z in enumerate((x,y)):
                w = image.sum(axis=axis)
                self.assertAlmostEqual(np.average(np.arange(len(w)),weights=w),z)
        im = np.zeros((256,320))
        p.blend(im,np.ones((13,13)),330,100)
        self.assertEqual(im.sum(),0)

    def test_independent_manipulation(self):
        for i in p.CHECK:
            s = p.Scene(i)
            for arm in p.ARMS:
                for t in p.TIMES:
                    a,b,c,d = [s.state(t,f,arm) for f in p.FACTORS]
                    self.assertEqual(a[:2],c[:2])
                    self.assertEqual(b[:2],d[:2])
                    self.assertEqual(a[0][0],b[0][0])
                    self.assertAlmostEqual(a[2][0]-c[2][0],11*min(t/20,1))
                    self.assertAlmostEqual(b[0][1][0]-a[0][1][0],100)
                    self.assertTrue(math.dist(b[0][1],b[1])<64<math.dist(a[0][1],a[1]))
                    self.assertEqual(a[0][2]=='hidden',arm=='cover' and 35<=t<=65)
                    if arm=='exit' and t>=65:
                        self.assertEqual(a[0][2],'out')

    def test_search_edge(self):
        scores = np.zeros((60,60))
        scores[10,26],scores[10,27] = .8,.99
        self.assertEqual(p.pe5.peak(scores,(68,68)),((132,68),-.8))
        self.assertEqual(p.pe5.peak(scores),((136,68),-.99))
        self.assertIsNone(p.pe5.call('hybrid',(None,None),'a',5,{}))
        cuts = {'guarded':(0,'key',5)}
        self.assertEqual(p.pe5.call('guarded',((12,4),0),'key',5,cuts),(12,4))
        self.assertIsNone(p.pe5.call('guarded',((12,4),0),'key',10,cuts))

    def test_disposable_summary(self):
        row = {}
        s = p.Scene(p.CHECK[0])
        for f in p.FACTORS:
            cells,returns = defaultdict(p.pe5.blank),defaultdict(lambda:[0]*6)
            counts = Counter()
            for arm in p.ARMS:
                records,states = p.episode(s,f,arm)
                p.geometry(records,states,counts)
                p.pe5.score(records,arm,'test',{},cells,returns)
            self.assertEqual(counts['after'],51)
            row[f] = {k:p.row_for(cells,returns,k) for k in p.RULES}
            row[f]['geometry'] = [counts[k] for k in ('inside','total','distance','after')]
        stats = p.analyze([row]*3)
        json.dumps(p.decide(stats),allow_nan=False)
        self.assertEqual(stats['near-aligned/fixed/hidden']['point'],1)
        self.assertEqual(stats['near-aligned/fixed/hidden_copy']['point'],0)


class Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads((ROOT/'reports/phantom-radius-receipt.json').read_text())

    def test_freeze(self):
        r = self.r
        self.assertEqual(r['plan_sha256'],p.sha((ROOT/'reports/phantom-radius-plan.md').read_bytes()))
        self.assertEqual(r['cut_sha256'],p.digest(r['cuts']))
        self.assertEqual(r['cut_sha256'],'8a65c9374c41251c7c20774ed231b7280ccc0618ad615bb7808614d635342567')
        for k in p.RULES[3:]:
            self.assertEqual(r['calibration'][k]['calls'],2048)
        for path,sha in r['code_sha256'].items():
            self.assertEqual(sha,p.sha((ROOT/'research'/path).read_bytes()))
        self.assertEqual(p.sha((ROOT/'reports/phantom-appearance-receipt.json').read_bytes()),
                         '235987a5353acff57eee89eecc0ab3ad1490284b5295fff35e4016367762018b')

    def test_counts_and_layouts(self):
        r = self.r
        self.assertEqual(len(r['layouts']),64)
        for f in p.FACTORS:
            self.assertEqual(r['geometry'][f]['total'],3840)
            self.assertEqual(r['geometry'][f]['after'],3264)
            for k in p.RULES:
                cells = {(k,g):v for a,b,g,*v in r['cells'] if (a,b)==(f,k)}
                returns = {k:v for a,b,*v in r['returns'] if (a,b)==(f,k)}
                self.assertEqual(cells[k,'open'][0],1280)
                self.assertEqual(cells[k,'hidden'][0],448)
                self.assertEqual(cells[k,'cover'][0],832)
                self.assertEqual(cells[k,'exit'][0]+cells[k,'out'][0],1280)
                for n,c,o,e,h,d,m,a in cells.values():
                    self.assertTrue(0<=o<=c<=n and h+d<=c and 0<=a<=64 and m<=n-c)
                v = returns[k]
                self.assertTrue(0<=v[3]<=v[2]<=v[4]<=v[0]<=64)
                np.testing.assert_allclose(p.row_for(cells,returns,k),
                                           np.sum([q[f][k] for q in r['layouts']],axis=0))

    def test_bootstrap_and_decisions(self):
        stats = p.analyze(self.r['layouts'])
        self.assertEqual(p.decide(stats),self.r['decision'])
        for key,entry in stats.items():
            for label,val in entry.items():
                expected = self.r['stats'][key][label]
                if val is None:
                    self.assertIsNone(expected)
                else:
                    np.testing.assert_allclose(val,expected,atol=1e-10)


if __name__=='__main__':
    unittest.main()
