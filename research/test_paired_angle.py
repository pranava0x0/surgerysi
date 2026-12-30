"""PV7. Matched controls, angle inversion and independent demo replay."""
import hashlib
import json
import math
import unittest

import paired_angle as pa


class AngleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pa.ROOT/'reports/paired-angle.json').read_text())
        script = (pa.ROOT/'docs/paired-angle-data.js').read_text()
        cls.browser = json.loads(script.split(' = ', 1)[1].strip().rstrip(';'))

    def test_regeneration(self):
        self.assertEqual(hashlib.sha256((pa.ROOT/'reports/paired-angle-plan.md').read_bytes()).hexdigest(),
                         pa.PLAN)
        results, demos = pa.run()
        self.assertEqual(results, self.report)
        self.assertEqual(self.browser, dict(**results, demos=demos))

    def test_matched_layouts_and_reversal(self):
        seen = set()
        for kind, base in pa.BASES.items():
            for i in range(pa.N):
                seed = base+i
                self.assertNotIn(seed, seen)
                seen.add(seed)
                cases = [pa.geometry(kind, seed, k, False) for k in pa.TIMINGS]
                slots = cases[0]['slots']
                self.assertLess(cases[0]['reversal'], slots[1])
                self.assertIn(cases[1]['reversal'], slots[2:5])
                self.assertGreater(cases[2]['reversal'], slots[5])
                for g in cases:
                    self.assertEqual(g['slots'], slots)
                    self.assertEqual(g['visible'], cases[0]['visible'])
                    self.assertEqual(g['times'], cases[0]['times'])
                    self.assertNotEqual(g['visible'][0], g['visible'][-1])
                    self.assertEqual(len(set(g['visible'])), 2)
                self.assertEqual(cases[1]['world'][:3], cases[2]['world'][:3])

    def test_isolated_perturbations(self):
        for kind, base in pa.BASES.items():
            for seed in range(base+1000, base+1005):
                g = pa.geometry(kind, seed, 'inside', False)
                s = g['switch']
                trials = {c: pa.capture(seed, g, c) for c in pa.CASES if c != 'bend'}
                front, views, angle, times, anchor = trials['aligned']
                for k, (pair, xs, theta, stamps, initial) in trials.items():
                    self.assertEqual(front, pair)
                    if k not in ('step', 'both'):
                        self.assertEqual(stamps, times)
                    else:
                        self.assertEqual([x-y for x, y in zip(stamps, times)], [0]*3+[6]*3)
                    if k == 'parallel':
                        self.assertEqual(theta, 0)
                        continue
                    self.assertEqual(theta, 35)
                    self.assertEqual(initial == anchor, k != 'anchor')
                    for j, (left, right) in enumerate(xs):
                        self.assertEqual(left, views[j][0])
                        if j != s or k in ('aligned', 'step', 'anchor'):
                            self.assertEqual(right, views[j][1])
                        elif k in ('previous', 'both'):
                            self.assertEqual(right, views[j-1][1])
                        elif k == 'late':
                            mark = g['visible'][j]
                            self.assertEqual(pa.detect(right)[0].imag, g['world'][j+1][mark][1])
                        elif k == 'glare':
                            self.assertEqual(max(right), 255)
                self.assertEqual(trials['both'][1], trials['previous'][1])

    def test_known_geometry_and_check_boundary(self):
        for x, y, z in [(40, 21, 8), (55, 25, -4), (32, 10, 0)]:
            pair = [pa.project((x, y, z), t, 0) for t in (35, -35)]
            pts, flags = pa.reconstruct([pair], 35)
            self.assertLess(abs(pts['pair'][0]-complex(x, y)), .62)
            self.assertEqual(flags, [False])
        views = [(pa.project((32, 18, 2), 35, 0), pa.project((32, j, 2), -35, 0))
                 for j in (16, 20, 15, 21)]
        self.assertEqual(pa.reconstruct(views, 35)[1], [False, False, True, True])

    def test_independent_demo_replay(self):
        for demo in self.browser['demos'].values():
            for g in demo.values():
                c = math.cos(math.radians(g['angle']))
                # Extract peaks directly from saved pixel offsets.
                def peaks(raster):
                    top = max(v for _, v in raster)
                    return sorted((i % 80, i//80) for i, v in raster if v == top)
                start, end = [peaks(f) for f in g['complete'][1:]]
                times = g['stamps']
                a = start.index(tuple(g['initial']))
                for name in ('pair', 'single', 'checked', 'nearest'):
                    vec = [x-y for x, y in zip(start[a], start[1-a])]
                    if name != 'nearest':
                        for i, (left, right) in enumerate(g['views']):
                            u, y = peaks(left)[0]
                            v, z = peaks(right)[0]
                            bad = abs(y-z) > 2 or any(b == 255 for _, b in right)
                            self.assertEqual(g['flags'][i], bad)
                            if name == 'single' or (name == 'checked' and bad):
                                v, z = u, y
                            xy = [39.5+(u+v-79)/(2*c), (y+z)/2]
                            self.assertLess(math.dist(xy, g['estimates'][name][i]), 1e-7)
                            dt = (times[i+2]-times[1])/(times[-1]-times[1])
                            axis = [xy[k]-sum((1-dt)*start[j][k]+dt*end[j][k] for j in (0, 1))/2
                                    for k in (0, 1)]
                            sign = -1 if sum(p*q for p, q in zip(axis, vec)) < -1e-9 else 1
                            vec = [sign*v for v in axis]
                    proj = [sum(p*q for p, q in zip(pt, vec)) for pt in end]
                    self.assertEqual(list(end[int(proj[1] > proj[0]+1e-9)]), g['calls'][name])

    def test_accounting(self):
        for results in self.report['results'].values():
            for case, total in results['pooled'].items():
                tables = [results['tables'][t+'/'+case] for t in pa.TIMINGS]
                for m in pa.METHODS:
                    self.assertEqual(total['correct'][m], sum(row['correct'][m] for row in tables))
                for a, b in (('pair', 'nearest'), ('pair', 'single'), ('checked', 'pair')):
                    w, loss = total['wins'][a+'-'+b]
                    self.assertEqual(w-loss, total['correct'][a]-total['correct'][b])
                for m in pa.METHODS[1:]:
                    self.assertAlmostEqual(total['error'][m], sum(t['error'][m] for t in tables)/3)
            pooled = results['pooled']
            for c in ('step', 'anchor'):
                self.assertEqual(pooled['aligned']['error'], pooled[c]['error'])
            self.assertEqual(pooled['glare']['fallback'], pa.N*3)
            self.assertEqual(pooled['aligned']['fallback'], 0)

    def test_report_tables(self):
        text = (pa.ROOT/'reports/paired-angle.md').read_text()
        rows = [[cell.strip() for cell in line.strip('|').split('|')]
                for line in text.splitlines() if line.startswith('| ')]
        self.assertEqual(len(rows), 3+6+18+11)
        data = self.report['results']
        geometries = {'Ring': 'ring', 'Inlets': 'ports'}
        turns = {'Before cover': 'before', 'During cover': 'inside', 'After return': 'after'}
        cases = {'Aligned views': 'aligned', 'Parallel views': 'parallel', 'Late same mark': 'late',
                 'Late neighbor': 'previous', 'Clock jump': 'step', 'Glare': 'glare',
                 'Distortion': 'bend', 'Wrong label': 'anchor', 'Late neighbor + jump': 'both'}
        self.assertEqual(len({tuple(r[:2]) for r in rows[1:7]+rows[8:26]}), 24)
        for name, timing, *counts in rows[1:7]:
            result = data[geometries[name]]['tables'][turns[timing]+'/aligned']
            self.assertEqual(list(map(int, counts)), [result['correct'][m] for m in pa.METHODS])
        for name, case, *values in rows[8:26]:
            r = data[geometries[name]]['pooled'][cases[case]]
            self.assertEqual(values[:3], ['%.2f' % r['error'][m] for m in pa.METHODS[1:]])
            self.assertEqual(list(map(int, values[3:])), [r['correct']['pair'], r['correct']['checked'],
                                                          r['fallback'], *r['wins']['checked-pair']])
        keys = (*pa.TIMINGS, 'projection', 'localization', 'stale', 'neighbor', 'step',
                'check', 'check_error', 'anchor')
        for row, key in zip(rows[27:], keys):
            self.assertEqual(row[1:], ['%.2f [%.2f, %.2f]' % tuple(data[k]['contrasts'][key])
                                       for k in ('ring', 'ports')])

    def test_nearest_endpoint_ties(self):
        # Independently minimize total squared displacement. Count equal costs
        # before resolving them by the reader's column-then-row order.
        for kind, base in pa.BASES.items():
            for turn in pa.TIMINGS:
                for bend in (False, True):
                    ties = correct = 0
                    for seed in range(base, base+pa.N):
                        world = pa.geometry(kind, seed, turn, bend)['world']
                        a, b = [p[:2] for p in world[1]]
                        x, y = sorted(p[:2] for p in world[-1])

                        def cost(u, v):
                            return sum((p-q)**2 for p, q in zip(a+b, u+v))

                        first, second = cost(x, y), cost(y, x)
                        target = world[-1][0][:2]
                        if first == second:
                            ties += 1
                            self.assertEqual(x, target)
                        correct += (x if first <= second else y) == target
                    case = 'bend' if bend else 'aligned'
                    table = self.report['results'][kind]['tables'][turn+'/'+case]
                    self.assertEqual(correct, table['correct']['nearest'])
                    expected = turn != 'inside' if kind == 'ring' else turn == ('before' if bend else 'after')
                    self.assertEqual(ties, int(expected))
