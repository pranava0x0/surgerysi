"""Offline reproduction, temporal support and evidence boundaries for PV1."""
import base64
import itertools
import json
import math
import unittest

import paired_view as pv


class Replay(unittest.TestCase):
    def test_partitions(self):
        seen = set()
        for kind in pv.KINDS:
            for split in pv.SPLITS:
                for seed in pv.seeds(kind, split):
                    for value in (seed, seed+50000):
                        self.assertNotIn(value, seen)
                        seen.add(value)
        self.assertEqual(len(seen), 2*2*(32+24+64))

    def test_linear_alignment(self):
        camera = [(20+t, 16, 230) for t in range(8)]
        points = [(20+t, 16, 230) for t in pv.TIMES]
        for shift in range(-3, 4):
            delta, rows = pv.predict(camera, points, [t+shift for t in pv.TIMES])
            self.assertEqual(shift, delta)
            for t, (guess, _, _) in zip(pv.GAP, rows):
                self.assertEqual(guess['fit'], (20+t, 16))
                self.assertEqual(guess['recorded'], (20+t-shift, 16))
                self.assertEqual(guess['linear'], [20+t, 16])
        with self.assertRaises(ValueError):
            pv.interpolate(points, pv.TIMES, -9)

    def test_occlusion_and_clock_controls(self):
        for seed in (201, 202):
            for t in range(14):
                pixel = pv.detect(pv.render('ports', seed, t, False), False)
                self.assertEqual(pixel is None, t in pv.GAP)
            for key in pv.CASES:
                stamps = pv.schedule(key, seed)
                self.assertEqual(stamps, sorted(set(stamps)))
            result = pv.sequence('ports', seed)
            for a, b in zip(result['accurate'], result['offset']):
                self.assertEqual(a[1]['capture'], b[1]['capture'])
                self.assertEqual(a[1]['capture'], a[1]['recorded'])
                self.assertEqual(a[1]['linear'], b[1]['linear'])

    def test_tight_bounds(self):
        for n in range(1, 6):
            sets = [set(j for j in range(n) if j in items)
                    for r in range(n+1) for items in itertools.combinations(range(n), r)]
            sizes = {}
            for a, b in itertools.product(sets, repeat=2):
                sizes.setdefault((len(a), len(b)), []).append(len(a-b))
            for margins, values in sizes.items():
                self.assertEqual([min(values), max(values)], pv.bounds(n, *margins))
        self.assertEqual(len(pv.archived()), 8)
        with self.assertRaises(ValueError):
            pv.bounds(2, 3, 1)

    def test_replay(self):
        results, demos = pv.run()
        receipt = json.loads((pv.ROOT/'reports/paired-view.json').read_text())
        self.assertEqual(pv.rounded(results), receipt)
        data = (pv.ROOT/'docs/paired-data.js').read_text().split(' = ', 1)[1]
        browser = json.loads(data.strip().rstrip(';'))
        self.assertEqual(browser['tests'], receipt['tests'])
        self.assertEqual(browser['cutoff'], receipt['thresholds']['learned'])
        self.assertEqual(browser['demos'], pv.rounded(demos))

    def test_browser_pixels(self):
        data = (pv.ROOT/'docs/paired-data.js').read_text().split(' = ', 1)[1]
        browser = json.loads(data.strip().rstrip(';'))
        for kind, demo in browser['demos'].items():
            self.assertEqual(demo['seed'], pv.seeds(kind, 'test')[0])
            for key, count in [('camera', 14), ('section', 15), ('unpaired', 15)]:
                self.assertEqual(len(demo[key]), count)
                for encoded in demo[key]:
                    self.assertEqual(len(base64.b64decode(encoded, validate=True)), 80*56)
            for case in pv.CASES:
                trial = demo[case]
                frames = demo['unpaired' if case == 'donor' else 'section']
                for t, row in zip(pv.GAP, trial['replay']):
                    k = row['right']
                    a, b = trial['stamps'][k-1:k+1]
                    w = (t+trial['delta']-a)/(b-a)
                    self.assertTrue(0 <= w <= 1)
                    def point(i):
                        frame = base64.b64decode(frames[i])
                        y, x = divmod(frame.index(max(frame)), 80)
                        return (79-x, y)
                    xy = [(1-w)*x+w*y for x, y in zip(point(k-1), point(k))]
                    self.assertLess(math.dist(xy, row['positions']['fit']), 1e-6)
