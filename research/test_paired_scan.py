"""PV8. Verify exposure controls, clocks, held-out scoring and browser evidence."""
import hashlib
import json
import math
import statistics
import unittest

import paired_phase as phase
import paired_scan as scan


class ScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary = json.loads((scan.ROOT/'reports/paired-scan.json').read_text())
        cls.follow = json.loads((scan.ROOT/'reports/paired-phase.json').read_text())
        script = (scan.ROOT/'docs/paired-scan-data.js').read_text()
        cls.browser = json.loads(script.split(' = ', 1)[1].strip().rstrip(';'))

    def test_plans_and_splits(self):
        seeds = set()
        for module, name in [(scan, 'scan'), (phase, 'phase')]:
            plan = scan.ROOT/f'reports/paired-{name}-plan.md'
            self.assertEqual(module.PLAN, hashlib.sha256(plan.read_bytes()).hexdigest())
            for base in module.BASES.values():
                block = set(range(base, base+module.N)) | set(range(base+1000, base+1005))
                self.assertFalse(block & seeds)
                seeds.update(block)

    def test_regeneration(self):
        report, demos = scan.run()
        self.assertEqual(report, self.primary)
        self.assertEqual(self.browser, dict(**report, demos=demos))
        self.assertEqual(phase.run(), self.follow)

    def test_isolated_perturbations(self):
        for kind, base in scan.BASES.items():
            for seed in range(base+1000, base+1005):
                collect = scan.camera(kind, seed)
                data = {k: collect(k) for k in scan.CASES}
                for i, (t, pair) in enumerate(data['opposed']):
                    for a, b in [('opposed', 'jump'), ('glare', 'glare_jump'), ('warp', 'warp_jump')]:
                        self.assertEqual(data[b][i], (t+2*int(i >= 4), data[a][i][1]))
                    self.assertEqual(pair[0], data['same'][i][1][0])
                    for j, (image, strip) in enumerate(pair):
                        picture, late = data['post'][i][1][j]
                        self.assertEqual(picture, image)
                        for y, v in enumerate(strip):
                            actual = t+1.2*(1-2*j)*(2*y/55-1)
                            self.assertLessEqual(abs(v-8*actual), 1.5)
                            self.assertEqual(v-round(8*actual), late[y]-8*data['post'][i][0])
                        for case, level in [('bright', 255), ('glare', 240)]:
                            altered, clock = data[case][i][1][j]
                            self.assertEqual(clock, strip)
                            if i == 4 and j == 1:
                                self.assertEqual(max(altered), level)
                                ref = pair[0][0]
                                self.assertEqual(altered.index(level)//80, ref.index(max(ref))//80)
                            else:
                                self.assertEqual(altered, image)
                self.assertNotEqual(data['warp'], data['opposed'])

    def test_clock_fit_and_centroid(self):
        for x, y in [(0, 0), (48, 22), (79, 55)]:
            field = bytearray(80*56)
            field[x+80*y] = 215
            for sign in (-1, 0, 1):
                strip = bytes(120+sign*r for r in range(56))
                d = scan.detect(field, strip)
                self.assertEqual(d['p'], (x, y))
                self.assertAlmostEqual(d['center'], (120+27.5*sign)/8)
                self.assertAlmostEqual(d['row'], (120+y*sign)/8)

    def test_sparse_pixel_replay(self):
        for cases in self.browser['demos'].values():
            for case, g in cases.items():
                for images, obs in zip(g['views'], g['obs']):
                    for frame, o in zip(images, obs):
                        pixels = frame['pixels']
                        top, level = max(pixels, key=lambda p: p[1])
                        self.assertEqual(o['peak'], level)
                        points = [(k % 80, k//80, v) for k, v in pixels
                                  if abs(k % 80-top % 80) <= 2 and abs(k//80-top//80) <= 2]
                        for i in (0, 1):
                            centroid = sum(p[i]*p[2] for p in points)/sum(p[2] for p in points)
                            self.assertAlmostEqual(centroid, o['p'][i])
                        xs = range(56)
                        mx = 27.5
                        my = statistics.mean(frame['strip'])
                        m = sum((x - mx) * (y - my) for x, y in zip(xs, frame['strip'])) / sum((x - mx) ** 2 for x in xs)
                        b = my - m * mx
                        self.assertAlmostEqual((m*o['p'][1]+b)/8, o['row'])
                        self.assertAlmostEqual((m*27.5+b)/8, o['center'])
                for method in ('center', 'row'):
                    for t, p in zip(scan.T[1:-1], g['paths'][method]):
                        v = phase.predict(g['obs'], scan.directions(case), t, 'fitted', method)
                        self.assertLess(math.dist(p, v), 1e-6)

    def test_phase_controls(self):
        for kind, base in phase.BASES.items():
            scores = phase.layout(kind, base+1000)
            for case in phase.CASES:
                _, paths = scan.read(scan.camera(kind, base+1000)(case))
                for m in ('center', 'row'):
                    err = [math.dist(p, scan.pv.shape(kind, base+1000, t)[0])
                           for p, t in zip(paths[m], scan.T[1:-1])]
                    self.assertAlmostEqual(statistics.mean(err), scores[case+'/fitted']['center_'+m])
            for grid in phase.GRIDS:
                self.assertEqual(scores['global/exact'][grid+'_difference'], 0)

    def test_matching_controls(self):
        for g in self.primary['results'].values():
            table = g['table']
            for clean, changed in [('opposed', 'jump'), ('warp', 'warp_jump'), ('glare', 'glare_jump')]:
                for m in ('center', 'row', 'check'):
                    self.assertEqual(table[clean]['error'][m], table[changed]['error'][m])
            for k, row in table.items():
                if k != 'bright':
                    self.assertEqual(row['error']['row'], row['error']['check'])
                self.assertTrue(all(0 <= n <= 672 for n in row['misses'].values()))
            self.assertEqual(table['jump']['error']['pair'], table['post']['error']['pair'])

    def test_report_and_replay_copy(self):
        text = (scan.ROOT/'reports/paired-scan.md').read_text()
        script = (scan.ROOT/'docs/paired-scan.js').read_text()
        rows = [[c.strip() for c in line.strip('|').split('|')]
                for line in text.splitlines() if line.startswith('| ')]
        self.assertEqual(len(rows), 3+12+22+12)
        kinds = {'Ring': 'ring', 'Inlet': 'ports'}
        cases = {'Opposite': 'opposed', 'Simultaneous': 'global', 'Downward': 'same',
                 'Reversed': 'reverse', 'Jump': 'jump', 'Late stamp': 'post', 'Glare': 'glare',
                 'Saturated': 'bright', 'Glare + jump': 'glare_jump', 'Distortion': 'warp',
                 'Distortion + jump': 'warp_jump'}

        def fmt(x):
            return ('%.3f' % x).replace('-0.000', '0.000')

        def interval(x, lo, hi):
            return f'{fmt(x)} [{fmt(lo)}, {fmt(hi)}]'

        self.assertEqual(len({tuple(r[:3]) for r in rows[1:13]}), 12)
        self.assertEqual(len({tuple(r[:2]) for r in rows[14:36]}), 22)
        for geom, case, source, *values in rows[1:13]:
            r = self.follow['results'][kinds[geom]][cases[case]+'/'+source.lower()]
            numbers = [r[g+'_'+m] for g in phase.GRIDS for m in ('center', 'row')]
            self.assertEqual(values[:-1], list(map(fmt, numbers)))
            self.assertEqual(values[-1], interval(r['change'], *r['interval']))
            if case == 'Opposite' and source == 'Fitted':
                for i in (0, 2):
                    self.assertIn('from %.2f to %.2f px' % tuple(numbers[i:i+2]), script)
        for geom, case, *values in rows[14:36]:
            r = self.primary['results'][kinds[geom]]['table'][cases[case]]
            self.assertEqual(values[:5], [fmt(r['error'][m]) for m in scan.METHODS])
            self.assertEqual(values[5:], [str(r['misses']['row']), fmt(r['time'])])
        for row, key in zip(rows[37:], scan.CONTRASTS):
            self.assertEqual(row[1:], [interval(*self.primary['results'][k]['contrasts'][key])
                                       for k in ('ring', 'ports')])
