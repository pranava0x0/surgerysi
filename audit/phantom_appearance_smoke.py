"""Offline PE5 controls. Render only disposable layouts."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'research'))
import phantom_appearance as p

np = p.np


class Controls(unittest.TestCase):
    def test_separation_and_pairing(self):
        ids = set(p.CHECK)|set(p.DEV)|set(p.TEST)
        self.assertEqual(len(ids),100)
        self.assertFalse(ids & (set(p.pe4.CHECK)|set(p.pe4.DEV)|set(p.pe4.TEST)))
        starts = set()
        for i in p.CHECK:
            s = p.Scene(i)
            for kind in ('plain','copy'):
                pairs = {p.sha(s.raster(0,v,s.state(0,a)[1],False).tobytes())
                         for a in p.ARMS for v in p.VARIANTS if v.endswith(kind)}
                self.assertEqual(len(pairs),1)
                starts.update(pairs)
        self.assertEqual(len(starts),8)

    def test_truth_and_absence(self):
        for i in p.CHECK:
            s = p.Scene(i)
            for t in p.TIMES:
                (z,d,label),motion = s.state(t,'cover')
                self.assertEqual(label=='hidden',35<=t<=65)
                im = s.raster(t,'stable-copy',motion,label=='hidden')
                x,y = z[0]//4,z[1]//4
                dx,dy = d[0]//4,d[1]//4
                self.assertEqual(im[y-7:y+8,x-7:x+8].std()==0,label=='hidden')
                self.assertGreater(im[dy-7:dy+8,dx-7:dx+8].std(),0)
                if t>=65:
                    self.assertEqual(s.state(t,'exit')[0][2],'out')
                self.assertEqual(s.state(t,'open')[0][2],'seen')

    def test_correlation_scale_and_orientation(self):
        s = p.Scene(p.CHECK[0])
        first = s.raster(0,'stable-plain',(0,0,0,0),False)
        q = (s.x*4,s.y*4)
        tmpl = p.Template(q,first)
        image = np.roll(first,(-6,8),(0,1))*1.7 + 20
        values = tmpl.scores(image)
        self.assertEqual(p.peak(values),((q[0]+32,q[1]-24),-1.))
        a = first[s.y-7:s.y+8,s.x-7:s.x+8].ravel()
        for x,y in [(0,0),(305,241),(s.x+1,s.y-13),(100,60)]:
            b = image[y:y+15,x:x+15].ravel()
            self.assertAlmostEqual(values[y,x],np.corrcoef(a,b)[0,1],places=8)
        self.assertEqual(p.peak(tmpl.scores(image*0+127.5)),(None,None))
        self.assertIsNone(p.Template(q,first*0).scores(image))

    def test_ambiguity_and_restriction(self):
        values = np.zeros((50,50))
        values[7,7] = values[7,40] = 1
        self.assertEqual(p.peak(values),(None,None))
        self.assertEqual(p.peak(values,(56,56)),((56,56),-1))
        self.assertEqual(p.peak(values,(-100,0)),(None,None))

    def test_missing_and_tie(self):
        a = np.random.default_rng(p.CHECK[-1]).random((256,320))
        rows = list(p.read((160,160),iter([a,a*0,a])))
        self.assertIsNone(rows[-1][3][1])
        self.assertEqual(rows[-1][5][0],(160,160))
        cuts = {'guarded':(16,'a',5)}
        self.assertEqual(p.call('guarded',((0,0),16),'a',5,cuts),(0,0))
        self.assertIsNone(p.call('guarded',((0,0),16),'a',10,cuts))
        self.assertIsNone(p.call('guarded',((0,0),16),'b',5,cuts))

    def test_false_calls_and_return(self):
        cells = defaultdict(p.blank)
        recovery = defaultdict(lambda:[0]*6)
        records = [(t,((100,120),(80,0),state),[(point,0)]*6) for t,state,point in
                   [(35,'hidden',(80,0)),(40,'hidden',(1300,1)),
                    (70,'seen',(80,0)),(75,'seen',(100,120))]]
        p.score(records,'cover','a',{},cells,recovery)
        self.assertEqual(cells['local','hidden'],[2,2,1,0,0,1,0,1])
        self.assertEqual(recovery['local'],[1,0,0,0,1,5])


class Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads((ROOT/'reports/phantom-appearance-receipt.json').read_text())

    def test_freeze(self):
        self.assertEqual(self.r['cut_sha256'],'3cc5b7d5cbd3eb68249285edfbf5808bf09710403f4066603686be5bafc54081')
        self.assertEqual(p.digest(self.r['cuts']),self.r['cut_sha256'])
        self.assertEqual(self.r['plan_sha256'],p.sha((ROOT/'reports/phantom-appearance-plan.md').read_bytes()))
        self.assertEqual(self.r['calibration'],{k:[2560,2048] for k in p.RULES[3:]})
        for name,h in self.r['code_sha256'].items():
            self.assertEqual(h,p.sha((ROOT/'research'/name).read_bytes()))
        self.assertEqual(p.sha((ROOT/'reports/phantom-duration-receipt.json').read_bytes()),
                         '72370b7702d912cc9397f4ff618662c6c1fff82a6aa72e88bf6901f850063f49')

    def test_counts(self):
        for rule in p.RULES:
            cells = [c for c in self.r['cells'] if c[1]==rule]
            self.assertEqual(sum(c[3] for c in cells),15360)
            for variant in p.VARIANTS:
                group = {c[2]:c[3:] for c in cells if c[0]==variant}
                self.assertEqual(group['open'][0],1280)
                self.assertEqual(group['hidden'][0],448)
                self.assertEqual(group['cover'][0],832)
                self.assertEqual(group['exit'][0]+group['out'][0],1280)
                for n,c,o,e,h,d,m,a in group.values():
                    self.assertTrue(0<=o<=c<=n and 0<=a<=64 and h+d<=c and m<=n-c)
                r = next(x[2:] for x in self.r['returns'] if x[:2]==[variant,rule])
                self.assertTrue(0<=r[3]<=r[2]<=r[4]<=r[0]<=64)

    def test_layout_replay(self):
        rows = self.r['layouts']
        self.assertEqual(len(rows),64)
        for rule in p.RULES:
            cells = defaultdict(p.blank)
            returns = defaultdict(lambda:[0]*6)
            for _,k,group,*counts in self.r['cells']:
                if rule==k:
                    p.add(cells[rule,group],counts)
            for _,k,*counts in self.r['returns']:
                if rule==k:
                    p.add(returns[rule],counts)
            np.testing.assert_allclose(p.row_for(cells,returns,rule),
                                       np.sum([layout[rule] for layout in rows],axis=0))
        stats = p.analyze(rows)
        for key,r in stats.items():
            for label,val in r.items():
                np.testing.assert_allclose(val,self.r['stats'][key][label],atol=1e-10)
        self.assertEqual(p.verdict(stats,sum(row['hybrid'][3]>0 for row in rows)),self.r['decision'])


if __name__=='__main__':
    unittest.main()
