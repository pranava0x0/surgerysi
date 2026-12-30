"""Recompute PV2 and verify its evidence boundaries without remote data."""
import base64
import hashlib
import json
import math
import unittest

import paired_signal as ps


class SignalTest(unittest.TestCase):
    def test_design_and_replay(self):
        path = ps.ROOT/'reports/paired-signal-plan.md'
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), ps.PLAN)
        expected = json.loads((ps.ROOT/'reports/paired-signal.json').read_text())
        browser = json.loads((ps.ROOT/'docs/paired-signal-data.js').read_text()
                             .split(' = ', 1)[1].strip().rstrip(';'))
        receipt, demos = ps.run()
        self.assertEqual(receipt, expected)
        self.assertEqual(browser, dict(**expected, demos=demos))

    def test_sources_disjoint_and_support(self):
        seen = set()
        for kind, base in ps.BASES.items():
            for split in ps.pv.SPLITS:
                for s in ps.pv.seeds(kind, split):
                    seen.update((s, s+50000))
            for s in [*range(base, base+ps.COUNT), *range(base+1000, base+1005)]:
                self.assertNotIn(s, seen)
                seen.add(s)
                times, ref, signals = ps.timing(s)
                self.assertEqual(signals['partial'][:2], signals['normal'][:2])
                self.assertEqual(signals['partial'][2:], [None]*3)
                for i, t in enumerate(times[1:]):
                    self.assertEqual(signals['delayed'][i] ^ ref[t-2], signals['normal'][i] ^ ref[t])
                for jump in ps.JUMPS:
                    for fit in ps.JUMPS:
                        projected = [times[0]]+[t+jump-fit for t in times[1:]]
                        self.assertEqual(projected, sorted(set(projected)))
                        self.assertLess(projected[0], min(ps.QUERIES))
                        self.assertGreaterEqual(projected[-1], max(ps.QUERIES))
                        self.assertTrue(all(0 <= t < len(ref) for t in projected))

    def test_exact_signal_and_tie(self):
        times = [4, 9, 13, 16, 19, 23]
        ref = [t % 8 for t in range(32)]
        for jump in ps.JUMPS:
            stamps = [4]+[t+jump for t in times[1:]]
            shift, tie, _ = ps.decode(stamps, ref, [ref[t] for t in times[1:]])
            self.assertFalse(tie)
            self.assertEqual(shift, jump)
            self.assertEqual(ps.decode(stamps, [0]*32, [0]*5), (0, True, [0, 0, 0]))
            self.assertEqual(ps.decode(stamps, ref, [None]*5), (0, True, [0, 0, 0]))

    def test_rejection_and_spatial_mapping(self):
        points = [dict(local=(t, 10), saturated=i == 0) for i, t in enumerate((4, 10, 14))]
        self.assertFalse(ps.estimate(points, [4, 10, 14], 10, 'local')[1])
        self.assertTrue(ps.estimate(points, [4, 10, 14], 9, 'local')[1])
        with self.assertRaises(ValueError):
            ps.estimate(points, [4, 10, 14], 15, 'local')
        self.assertEqual(ps.segment([4, 16], [-2, 4], 10), 1)
        self.assertEqual(ps.segment([4, 16], [-2, 4], 2), -2)

    def test_matched_perturbations(self):
        for kind, base in ps.BASES.items():
            for seed in range(base+1000, base+1005):
                example = {}
                results = ps.parent(kind, seed, example)
                self.assertEqual(len(results), 36)
                frames = example['frames']
                for a, b in [('clean', 'glare'), ('bend', 'both')]:
                    self.assertEqual(sum(x != y for x, y in zip(frames[a], frames[b])), 1)
                    for x, y in zip(frames[a], frames[b]):
                        self.assertEqual(x[1], y[1])
                for jump in ps.JUMPS:
                    for channel in ps.CHANNELS:
                        conditions = [example['trials'][f'{channel}/{jump}/{s}'] for s in ps.SCENES]
                        self.assertEqual(len({tuple(c['costs']) for c in conditions}), 1)
                for scene in ps.SCENES:
                    rows = [v['rows'] for k, v in example['trials'].items() if k.endswith('/'+scene)]
                    for tick in zip(*rows):
                        self.assertEqual(len({r['positions']['known'] for r in tick}), 1)

    def test_independent_pixel_and_bit_replay(self):
        # Decode the browser's byte planes and pulse words directly, without the reader.
        data = json.loads((ps.ROOT/'docs/paired-signal-data.js').read_text()
                          .split(' = ', 1)[1].strip().rstrip(';'))
        for demo in data['demos'].values():
            for key, trial in demo['trials'].items():
                channel, jump, scene = key.split('/')
                recorded = [t+int(jump) for t in demo['times'][1:]]
                costs = []
                for d in (-2, 0, 2):
                    words = zip(demo['signals'][channel], recorded)
                    costs.append(sum(a != b for word, stamp in words if word is not None
                                     for a, b in zip(f'{word:03b}', f"{demo['ref'][stamp-d]:03b}")))
                self.assertEqual(costs, trial['costs'])
                winners = [j for j, c in zip((-2, 0, 2), costs) if c == min(costs)]
                shift = winners[0] if len(winners) == 1 else 0
                self.assertEqual(shift, trial['shift'])
                corrected = [4]+[s-shift for s in recorded]
                locations = []
                for plane, markers in demo['frames'][scene]:
                    values = base64.b64decode(plane, validate=True)
                    rail = base64.b64decode(markers, validate=True)
                    self.assertEqual((len(values), len(rail)), (4480, 840))
                    y, x = divmod(values.index(max(values)), 80)
                    dots = [divmod(i, 15) for i, v in enumerate(rail) if v]
                    self.assertEqual(len(dots), 5)
                    a, u = max((p for p in dots if p[0] <= y), default=dots[0])
                    b, v = min((p for p in dots if p[0] >= y), default=dots[-1])
                    offset = u-7 if a == b else ((b-y)*u+(y-a)*v)/(b-a)-7
                    locations.append((x-offset, y))
                for t, row in enumerate(trial['rows'], 10):
                    i = next(i for i, c in enumerate(corrected) if c >= t)
                    lo, hi = corrected[i-1:i+1]
                    estimate = [((hi-t)*u+(t-lo)*v)/(hi-lo)
                                for u, v in zip(locations[i-1], locations[i])]
                    self.assertLess(math.dist(estimate, row['positions']['local']), 1e-7)
