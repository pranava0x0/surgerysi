"""PE4 offline checks. Only disposable seeds are rendered."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import phantom_duration as p

np = p.np


class Phantom(unittest.TestCase):
    def test_separation_and_pairing(self):
        self.assertEqual(len(set(p.DEV) | set(p.TEST) | set(p.CHECK)),103)
        starts = set()
        for seed in p.CHECK:
            scene = p.layout(seed)
            hashes = {p.sha(scene.raster(scene.latent(0,n,a)).tobytes())
                      for n in p.LENGTHS for a in p.ARMS}
            self.assertEqual(len(hashes),1)
            starts.update(hashes)
        self.assertEqual(len(starts),len(p.CHECK))
        self.assertEqual([len(p.pe3.pe2.indices(n)) for n in p.LENGTHS],[15,107])
        self.assertNotIn(67,p.pe3.pe2.indices(528))

    def test_latent_center_and_visibility(self):
        scene = p.layout(810001)
        scene.bg.fill(0)
        scene.tile.fill(255)
        for n in p.LENGTHS:
            for arm in p.ARMS:
                states = set()
                for t in p.pe3.pe2.indices(n):
                    motion = scene.latent(t,n,arm)
                    (x,y), state = scene.reference(motion)
                    states.add(state)
                    if state == 'hidden':
                        self.assertEqual(scene.raster(motion).max(),85)
                    if state == 'out':
                        self.assertGreaterEqual(x,1280)
                    if state == 'seen' and x+scene.h < 1280 and t % 15 == 0:
                        image = scene.raster(motion)
                        for axis, truth in [(0,x),(1,y)]:
                            weights = image.sum(axis=axis)
                            centroid = np.average(np.arange(len(weights))*4+1.5, weights=weights)
                            self.assertAlmostEqual(centroid,truth,delta=.05)
                self.assertEqual(states,{'open':{'seen'},'exit':{'seen','out'},
                                         'cover':{'seen','hidden'}}[arm])
        self.assertTrue(p.inside((1279,1023)))
        self.assertFalse(p.inside((1280,1023)))

    def test_ties_and_missing(self):
        dev = {(i,n):16 for i in p.CHECK[:4] for n in p.LENGTHS}
        cuts = p.calibrate(dev)
        for key in ['pool','68','528']:
            self.assertEqual(sum((16,p.tie(i,n))<=cuts[key] for i,n in dev
                                 if key in ('pool',str(n))),6 if key=='pool' else 3)
        a = np.random.default_rng(910010).normal(size=(64,64))
        rows = p.track((7,8),iter([a,a,a*0,a,a]))
        self.assertEqual(rows[1][-1],0)
        self.assertEqual(rows[-1][1],(7,8))
        self.assertEqual(p.policies(rows[-1],cuts,'',68)[2:],[None]*5)

    def test_counterfactual(self):
        gaps = [160]*107
        def result():
            return p.opportunity([(g,None) for g in gaps])
        self.assertEqual(result(),[1,1,1,0])
        gaps[1] = 161
        self.assertEqual(result(),[1,1,0,1])
        gaps[-1] = 161
        self.assertEqual(result(),[1,0,0,0])
        gaps[1] = None
        self.assertEqual(result(),[0,0,0,0])

    def test_arms_and_bootstrap(self):
        cells, absence, recovery = defaultdict(p.blank),defaultdict(list),defaultdict(list)
        scene = p.layout(910000)
        cuts = {k:(10**10,'') for k in ('68','528','pool')}
        for n in p.LENGTHS:
            for arm in p.ARMS:
                records = p.episode(scene,n,arm)
                p.digest(records)
                p.score(910000,n,arm,records,cuts,cells,absence,recovery)
            self.assertEqual(absence[n,'cover','fixed'],[1])
            self.assertEqual(absence[n,'exit','fixed'],[1])
            self.assertEqual(recovery[n,'fixed'][0][0],0)
        row = p.layout_stats(cells,[1,1,1,0])
        self.assertEqual(sum(v[0] for k,v in cells.items() if k[-1]=='chain'),360)
        stats = p.summarize([row]*4)
        self.assertEqual(stats['delta_pool_coverage']['ci'],[0.,0.])
        self.assertFalse(p.decide(stats,[64,64])['primary'])
        self.assertEqual(p.decide(stats,[64,64])['visibility'],{'68':False,'528':False})
        json.dumps(stats,allow_nan=False)

    def test_outside_and_undefined(self):
        cell = p.blank()
        p.observe(cell,(1300,1),(1200,1),'seen')
        self.assertEqual(cell,[1,1,1,100])
        p.observe(cell,None,(1200,1),'seen')
        self.assertEqual(cell,[2,1,1,100])
        self.assertIsNone(p.average([]))
        self.assertTrue(math.isnan(p.ratio(np.array([0]),np.array([0]))[0]))


class Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads((ROOT/'reports/phantom-duration-receipt.json').read_text())

    def test_freeze(self):
        r = self.r
        self.assertEqual(tuple(r['environment']),p.ENV)
        self.assertEqual(r['plan_sha256'],p.sha((ROOT/'reports/phantom-duration-plan.md').read_bytes()))
        for path,value in r['code_sha256'].items():
            self.assertEqual(value,p.sha((ROOT/'research'/path).read_bytes()))
        dev = {(i,n):v for i,n,v in r['development']}
        self.assertEqual(set(dev),{(i,n) for i in p.DEV for n in p.LENGTHS})
        self.assertEqual(r['cut_sha256'],p.digest(p.calibrate(dev)))
        self.assertEqual(r['cut_sha256'],'59dd25c63218a0780b98a6701665c9be5bfff35932ac2ddbe4aca2cd2a87d800')
        for k in ('pool','68','528'):
            self.assertEqual(sum([g,p.tie(i,n)]<=r['cuts'][k] for (i,n),g in dev.items()
                                 if k in ('pool',str(n))),48 if k=='pool' else 24)

    def test_all_denominators(self):
        r = self.r
        for rule in p.RULES:
            rows = [c for c in r['cells'] if c[4]==rule]
            self.assertEqual(sum(c[5] for c in rows),23040)
            for n in p.LENGTHS:
                for arm in p.ARMS:
                    for period,count in [('end',64),('mid',64*(len(p.pe3.pe2.indices(n))-2))]:
                        self.assertEqual(sum(c[5] for c in rows if c[:3]==[n,arm,period]),count)
            for _,_,_,state,_,obs,calls,out,error,pct in rows:
                self.assertTrue(0<=out<=calls<=obs)
                if state=='seen' and calls:
                    self.assertAlmostEqual(error*100/math.hypot(1280,1024),pct)
                else:
                    self.assertIsNone(error)
            for n in p.LENGTHS:
                for state,arm in [('hidden','cover'),('out','exit')]:
                    episodes, affected = next(a[3:] for a in r['absence'] if a[:3]==[n,arm,rule])
                    self.assertEqual(episodes,64)
                    self.assertLessEqual(affected,sum(c[6] for c in rows if c[0]==n and c[3]==state))
                self.assertEqual(next(a[2] for a in r['recovery'] if a[:2]==[n,rule]),64)

    def test_stats_from_layouts_and_cells(self):
        r = self.r
        rows = r['layouts']
        self.assertEqual(len(rows),64)
        stats = p.summarize(rows)
        for name,entry in stats.items():
            for key,val in entry.items():
                if val is None:
                    self.assertIsNone(r['stats'][name][key])
                else:
                    np.testing.assert_allclose(val,r['stats'][name][key],atol=1e-10)
        calls = []
        for rule in ('matched','pool','chain'):
            entry = next(c for c in r['cells'] if c[:5]==[528,'open','end','seen',rule])
            self.assertAlmostEqual(entry[6]/entry[5],stats[rule+'_coverage']['point'])
            self.assertAlmostEqual(entry[8],stats[rule+'_error']['point'])
            calls.append(entry[6])
        self.assertEqual(p.decide(stats,calls[:2]),r['decision'])
        for n in p.LENGTHS:
            for label,which in [('hidden','hidden'),('out','out'),('visible','seen'),('outside','seen')]:
                selected = [c for c in r['cells'] if c[0]==n and c[3:5]==[which,'matched']
                            and (label!='visible' or c[2]=='mid')]
                j = 6 if label=='outside' else 5
                self.assertAlmostEqual(sum(c[j+1] for c in selected)/sum(c[j] for c in selected),
                                       stats[f'{n}_{label}']['point'])


if __name__ == '__main__':
    unittest.main()
