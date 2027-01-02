"""Deterministic offline checks. No network or raw footage required."""
import json
import unittest

import numpy as np

import crcd_motion as source
import stereo_delay as timing
import stereo_geometry as geometry


class DelayTests(unittest.TestCase):
    def test_limit_before_network(self):
        with self.assertRaises(ValueError):
            source.fetch('', 1, 3, [[0, source.LIMIT-1, '']])

    def test_shift_sign_no_wrap_and_gate(self):
        x = np.random.default_rng(2).uniform(size=(99, 12))
        y = x.sum(1)
        model = timing.train([dict(joints=x, eyes=np.column_stack([y, y]))])
        for d in timing.SHIFTS:
            r = timing.read(x[5:-5], y[5-d:94-d], model)
            self.assertEqual((r['zero'], r['ridge'], r['correlation']), (0, d, d))
        missing = y.copy()
        missing[48] = np.nan
        for a, b in [(x, missing), (x*0, y), (x, y*0)]:
            self.assertTrue(all(v is None for v in timing.read(a, b, model).values()))

    def test_recount_from_native(self):
        report = json.loads((timing.ROOT/'reports/stereo-delay.json').read_text())
        self.assertEqual(report['revision'], source.REV)
        self.assertEqual(len(set(r[2] for r in report['ranges'])), 22)
        self.assertLess(sum(r[1] for r in report['ranges']), source.LIMIT)
        for method, summary in report['summary'].items():
            self.assertEqual(timing.summarize(report['test'], method), summary)
            self.assertEqual(summary['issued'], 50)
            self.assertEqual(summary['recovered'], sum(summary['by_shift'])-10)
            self.assertEqual(len(report['mismatch']), 9)

    def test_matching_ranks(self):
        rng = np.random.default_rng(584)
        features = rng.uniform(size=(10, 99, 12))
        windows = [dict(eyes=np.column_stack([x.sum(1)]*2), joints=x) for x in features]
        model = timing.train(windows)
        self.assertEqual(timing.identify(windows, model)['correlation']['first'], 10)
        self.assertEqual(timing.identify(windows[:1]*2, model)['ridge']['ranks'], [2, 2])
        report = json.loads((timing.ROOT/'reports/stereo-delay.json').read_text())
        for r in report['identification'].values():
            self.assertEqual(r['ranks'], [sum(v >= row[i] for v in row)
                                          for i, row in enumerate(r['scores'])])
            self.assertEqual(r['first'], r['ranks'].count(1))

    def test_vertical_control(self):
        for kind in geometry.SEEDS:
            for case in ('steady', 'late', 'bend', 'glare'):
                row = geometry.vertical_study(kind, case)
                self.assertEqual(row['corrected'], row['recentered'])
                for scores in row.values():
                    self.assertEqual(scores['issued'], geometry.N*(68 if case == 'glare' else 80))
                    self.assertTrue(all(scores['steps']))
                if case == 'steady':
                    self.assertEqual(row['vertical']['flagged'], 0)
                    self.assertGreater(row['offset']['flagged'], 0)

    def test_known_motion(self):
        x = np.random.default_rng(4).normal(size=128)
        for cut in [30, 65, 99]:
            for d in [1, 4, 6]:
                y = x[geometry.TIME-d*(geometry.TIME >= cut)]
                # The repeated section admits d equivalent seams. Earliest wins.
                self.assertEqual(geometry.locate(x, y), (cut-d+1, d))
        self.assertEqual(geometry.locate(x, x), (128, 0))
        self.assertIsNone(geometry.locate(x, x*0))

    def test_projection_identity(self):
        for kind, seed in geometry.SEEDS.items():
            xyz = geometry.surface(kind, seed, 'bend')[:, 0]
            disparity = geometry.project(xyz, -1)-geometry.project(xyz, 1)
            np.testing.assert_allclose(geometry.F*geometry.BASELINE/disparity, xyz[:, 2])

    def test_only_intended_inputs_change(self):
        for kind, seed in geometry.SEEDS.items():
            xyz, time, left, right = geometry.observe(kind, seed, 'jump')
            other, t, x, y = geometry.observe(kind, seed, 'glare')
            for a, b in [(xyz, other), (time, t), (left, x)]:
                np.testing.assert_array_equal(a, b)
            self.assertEqual(np.flatnonzero(np.isnan(y)).tolist(), list(range(85, 97)))
            np.testing.assert_array_equal(right[np.isfinite(y)], y[np.isfinite(y)])
            _, _, _, still = geometry.observe(kind, seed, 'still')
            self.assertEqual(geometry.schedule(still, still), [None]*3)

    def test_plot_vertices(self):
        for kind, start in geometry.SEEDS.items():
            seed = start+100000
            xyz = geometry.surface(kind, seed, 'bend')
            _, e, _ = geometry.trial(kind, seed, 'bend', True)
            w = np.asarray(e['mix'])[:, None]
            for t in [13, 50, 87, 115]:
                near, far = [xyz[t, i]-xyz[0, i] for i in (0, 18)]
                np.testing.assert_allclose(e['base']+far+w*(near-far), xyz[t], atol=.002)

    def test_regenerate_cohorts_and_display(self):
        data = json.loads((timing.ROOT/'reports/stereo-geometry.json').read_text())
        self.assertEqual(data.pop('pilot'), geometry.run(True)['scores'])
        self.assertEqual(data, json.loads(json.dumps(geometry.run())))
        js = (timing.ROOT/'docs/stereo-data.js').read_text()
        view = json.loads(js.split('=', 1)[1].rstrip(';\n'))
        report = json.loads((timing.ROOT/'reports/stereo-delay.json').read_text())
        self.assertEqual(view.pop('ranks'), {k: v['ranks'] for k, v in report['identification'].items()})
        self.assertEqual(view.pop('windows'), [w['estimates'] for w in report['test']])
        for method, (hits, wrong, raw) in view.pop('recovery').items():
            self.assertEqual(hits, report['summary'][method]['recovered'])
            self.assertEqual(raw, report['summary'][method]['raw_hits'])
            self.assertEqual(wrong, sum(row[method]['recovered'] for row in report['mismatch']))
        self.assertEqual(view, data)
