"""BE2 controls on disposable layouts and checks of the derived receipt."""
from collections import Counter
import itertools
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import pulse_evidence as p
import annular_points as ap
import phantom_margin as pe7

np = p.np
raw = (ROOT/'reports/pulse-evidence-receipt.json').read_bytes()
receipt = json.loads(raw)


class PulseEvidence(unittest.TestCase):
    def test_fingerprints(self):
        self.assertEqual(p.be1.digest(raw), 'b851206ccf477443fd2a07e8706f18d8462be9e620007ddb58b65e86b861ffff')
        for name, path in [('script', Path(p.__file__)), ('reader', Path(p.be1.__file__)),
                           ('plan', ROOT/'reports/pulse-evidence-plan.md')]:
            self.assertEqual(p.be1.digest(path.read_bytes()), receipt['meta'][name])

    def test_partitions(self):
        seeds = set(p.CHECK)|set(p.DEV)|set(p.TEST)
        self.assertEqual(len(seeds), 60)
        for other in (p.be1, ap, pe7.pe4, pe7.pe5, pe7.pe6, pe7):
            self.assertTrue(seeds.isdisjoint(set(other.CHECK)|set(other.DEV)|set(other.TEST)))
        self.assertEqual(set(receipt['initial_sha256'].values()), set(p.DEV)|set(p.TEST))

    def test_matched_optics(self):
        for seed, field in zip(p.CHECK, p.FIELDS):
            state = p.scene(seed)
            streams = [p.images(seed, state, field, arm) for arm in p.ARMS]
            changed = []
            for t, (motion, zero, weak, clear) in enumerate(zip(*streams)):
                self.assertTrue(np.array_equal(motion, zero))
                self.assertTrue(np.array_equal(motion[0], clear[0]))
                self.assertTrue(np.all(motion <= weak) and np.all(weak <= clear))
                if np.any(motion != clear):
                    changed.append(t)
                    self.assertTrue(np.any(motion != weak) and np.any(weak != clear))
            self.assertEqual(changed, list(range(state['onset'], state['onset']+6)))

    def test_constant_change_and_appearance(self):
        image = np.zeros((2, 80, 96), dtype=np.uint8)
        image[0, 39:42, 23:26] = image[0, 39:42, 71:74] = 200
        image[1] = 140
        intensity, contrast = p.response(image)
        self.assertEqual(intensity, (140, None))
        self.assertEqual(contrast, (0, None))
        image[1][(p.X-24)**2+(p.Y-40)**2 <= 16] = 220
        self.assertEqual(p.response(image)[1], (80, (24,40)))
        image[0] = 0
        self.assertEqual(p.response(image), ((0.,None),(0.,None)))

    def test_be1_time_equivalence_and_prefix(self):
        seed = p.CHECK[-1]
        state = p.scene(seed)
        for field in p.FIELDS:
            features = [p.response(im) for im in p.images(seed, state, field, 'clear')]
            original = p.be1.features(state['centers'][0], p.images(seed, state, field, 'clear'))
            times = [t for t, _ in p.be1.triggers(original, 95)]
            self.assertEqual(times, [t for t, _ in p.detect(features, 'count', 95)])
            for rule, cut in receipt['thresholds'].items():
                full = p.detect(features, rule, cut)
                self.assertEqual(p.detect(features[:27], rule, cut), [x for x in full if x[0] < 27])

    def test_control_coincidence_and_extras(self):
        state = dict(port=0, onset=10, centers=[[(4, 4), (34, 34)]]*48)
        hit = (10, (10, 4))
        other = (15, (34, 34))
        self.assertEqual(p.score(state,'clear',[hit],[])['strict'],1)
        self.assertEqual(p.score(state,'clear',[hit],[other])['lost_control'],1)
        self.assertEqual(p.score(state,'clear',[hit,other],[other])['lost_extra'],1)
        self.assertEqual(p.score(state,'clear',[hit],[(16, None)])['strict'],1)
        self.assertEqual(p.score(state,'clear',[(10, (10.01,4))],[])['miss'],1)
        self.assertEqual(p.score(state,'zero',[hit],[hit])['incidental'],1)
        self.assertEqual(p.score(state,'zero',[hit],[hit])['strict'],0)

    def test_development_rule(self):
        self.assertEqual(p.select({10:[38,0],20:[39,17],30:[40,17]}),30)
        self.assertEqual(p.select({10:[38,18],20:[37,0],30:[38,18]}),30)
        grids = receipt['development']
        self.assertLess(max(a for a,_ in grids['recut'].values())/48, .8)
        for rule, grid in grids.items():
            self.assertEqual(p.select({int(k):v for k,v in grid.items()}), receipt['thresholds'][rule])

    def test_cells(self):
        rows = receipt['records']
        self.assertEqual(len(rows),120)
        self.assertEqual({(r['seed'],r['field']) for r in rows},set(itertools.product(p.TEST,p.FIELDS)))
        for r in rows:
            self.assertEqual(r['hashes']['motion'], r['hashes']['zero'])
            self.assertEqual(len(set(r['hashes'].values())),3)
            for outputs in r['calls'].values():
                self.assertEqual(outputs['motion'], outputs['zero'])
        for key, result in p.summarize(rows).items():
            self.assertEqual(result, receipt[key])

    def test_call_accounting(self):
        for key, row in receipt['cells'].items():
            d = Counter(row)
            self.assertEqual(d['clips'],120 if key.startswith('all/') else 40)
            self.assertEqual(d['answered']+d['empty'],d['clips'])
            if key.endswith('/motion'):
                continue
            self.assertEqual(d['calls'],sum(d[x] for x in
                ('early','late','wrong','duplicates','raw','incidental')))
            if not key.endswith('/zero'):
                self.assertEqual(d['raw']+d['miss'],d['clips'])
                self.assertEqual(d['raw'],d['strict']+d['lost_control']+d['lost_extra'])

    def test_independent_endpoint_and_bootstrap(self):
        # Rebuild per-layout outcomes directly from the stored triggers.
        by_seed = {}
        for r in receipt['records']:
            s = r['seed']
            state = p.scene(s)
            self.assertEqual((r['onset'],r['port']), (state['onset'],state['port']))
            window = range(r['onset'],r['onset']+6)
            counts = by_seed.setdefault(s,Counter())
            for rule, outputs in r['calls'].items():
                counts['motion/'+rule] += int(bool(outputs['motion']))
                if len(outputs['clear'])!=1 or any(t in window for t,_ in outputs['motion']):
                    continue
                t, xy = outputs['clear'][0]
                counts['clear/'+rule] += int(t in window and xy is not None and
                    math.dist(xy,state['centers'][t][r['port']]) <= 6)
        draws = np.random.default_rng(780300).choice(list(p.TEST), (5000,40))
        for arm in ('motion','clear'):
            for rule in ('count','recut'):
                diff = {s: (d[arm+'/contrast']-d[arm+'/'+rule])/3 for s,d in by_seed.items()}
                samples = [sum(diff[i] for i in draw)*2.5 for draw in draws]
                actual = [sum(diff.values())*2.5, *np.quantile(samples,[.025,.975])]
                np.testing.assert_allclose(actual,receipt['estimates'][arm+'/contrast-'+rule])
        self.assertFalse(receipt['claim'])
        self.assertFalse(any(receipt['gates'].values()))


if __name__ == '__main__':
    unittest.main()
