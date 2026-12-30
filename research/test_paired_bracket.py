"""PV9. Matched clocks, fixed trajectories, interpolation and glare controls."""
import hashlib
import json
import math
import unittest

import paired_bracket as pb
import paired_near as near


class BracketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pb.ROOT/'reports/paired-bracket.json').read_text())
        cls.follow = json.loads((pb.ROOT/'reports/paired-near.json').read_text())
        text = (pb.ROOT/'docs/paired-bracket-data.js').read_text()
        cls.browser = json.loads(text.split(' = ', 1)[1].strip().rstrip(';'))

    def test_plans_and_seeds(self):
        seen = set()
        for key, study in [('bracket', pb), ('near', near)]:
            plan = (pb.ROOT/f'reports/paired-{key}-plan.md').read_bytes()
            self.assertEqual(hashlib.sha256(plan).hexdigest(), study.PLAN)
            for base in study.BASES.values():
                seeds = set(range(base, base+study.N)) | set(range(base+1000, base+1005))
                self.assertFalse(seen & seeds)
                seen.update(seeds)

    def test_regeneration(self):
        report, demos = pb.run()
        self.assertEqual(report, self.report)
        self.assertEqual(self.browser, dict(**report, demos=demos))
        self.assertEqual(near.run(), self.follow)

    def test_control_pairs(self):
        for kind, base in pb.BASES.items():
            seed = base+1000
            ref = pb.scan.camera(kind, seed)('opposed')
            for offsets in pb.OFFSETS.values():
                capture = pb.acquisition(kind, seed, offsets)
                data = {c: capture(c) for c in pb.CASES}
                for side, stream in enumerate(data['clean']):
                    for i, (stamp, image, strip) in enumerate(stream):
                        t, pair = ref[i]
                        self.assertEqual(stamp, t+offsets[side])
                        self.assertEqual(list(strip), [v+8*offsets[side] for v in pair[side][1]])
                        if offsets[side] == 0:
                            self.assertEqual(image, pair[side][0])
                        jump = 2 if side and i >= 4 else 0
                        self.assertEqual(data['jump'][side][i], (stamp+jump, image, strip))
                        copy = bytes(v+8*jump for v in strip)
                        self.assertEqual(data['copied'][side][i], (stamp+jump, image, copy))
                        glare = data['glare'][side][i][1]
                        if side and i == 4:
                            self.assertEqual(max(glare), 240)
                        else:
                            self.assertEqual(image, glare)
                        self.assertEqual(data['both'][side][i], (stamp+jump, glare, copy))
                        self.assertEqual(data['warp'][side][i][2], strip)

    def test_interpolation_and_removal(self):
        self.assertEqual(pb.curve([(1, (0, 1)), (1, (2, 3)), (27, (27, 28))]),
                         [[t, t+1] for t in pb.TARGETS])
        with self.assertRaises(ValueError):
            pb.curve([(6.5, (0, 1)), (26, (0, 2))])
        for value, expected in [(8, None), (8.01, 1)]:
            stream = [dict(row=i, p=(i, value if i in (1, 4) else 0)) for i in range(6)]
            self.assertEqual(pb.outlier(stream), expected)

    def test_replay_from_combined_detections(self):
        for kind, cells in self.browser['demos'].items():
            for g in cells.values():
                for t, truth in zip(pb.TARGETS, g['truth']):
                    self.assertLess(math.dist(truth, pb.scan.pv.shape(kind, pb.BASES[kind], t)[0]), 1e-7)
                for m in ('pool', 'check'):
                    samples = [(o['row'], o['p']) for s, series in enumerate(g['obs'])
                               for i, o in enumerate(series) if m == 'pool' or g['dropped'][s] != i]
                    for t, p in zip(pb.TARGETS, g['paths'][m]):
                        left = max(u for u, _ in samples if u <= t)
                        right = min(u for u, _ in samples if u >= t)
                        w = (t-left)/(right-left) if right != left else 0
                        for axis in (0, 1):
                            def at(time):
                                xs = [q[axis] for u, q in samples if time == u]
                                return sum(xs)/len(xs)
                            self.assertAlmostEqual((1-w)*at(left)+w*at(right), p[axis], places=5)

    def test_near_distractor(self):
        for kind, base in near.BASES.items():
            for seed in range(base+1000, base+1005):
                image = pb.acquisition(kind, seed, pb.OFFSETS['early'])('clean')[1][4][1]
                y, x = divmod(image.index(max(image)), 80)
                for d in near.DISTANCES:
                    changed = near.distract(image, d)
                    if d == 0:
                        self.assertEqual(changed, image)
                        continue
                    v, u = divmod(changed.index(240), 80)
                    self.assertEqual(v, y)
                    self.assertEqual(u-x, d if x < 40 else -d)
                    self.assertEqual(changed[y*80+x], image[y*80+x])

    def test_totals_and_visual_copy(self):
        script = (pb.ROOT/'docs/paired-bracket.js').read_text()
        for kind, g in self.report['results'].items():
            for key, r in g['table'].items():
                for a, b, gain in [('row', 'pool', 'pool_gain'), ('pool', 'check', 'check_gain')]:
                    self.assertAlmostEqual(r['error'][a]-r['error'][b], r[gain][0])
                self.assertLessEqual(r['hit'], min(pb.N, r['removed']))
                self.assertLessEqual(r['removed'], 2*pb.N)
                self.assertTrue(all(0 <= n <= 7*pb.N for n in r['misses'].values()))
                if key.endswith('/jump'):
                    ref = g['table'][key.split('/')[0]+'/clean']
                    for m in pb.METHODS[1:]:
                        self.assertEqual(r['error'][m], ref['error'][m])
            f = self.follow['results'][kind]
            counts = [f[str(d)]['fifth'] for d in near.DISTANCES]
            self.assertIn(kind+':'+json.dumps(counts, separators=(',', ':')), script)
            for d in ('12', '0' if kind == 'ports' else '4'):
                self.assertIn('from %.2f to %.2f px' % (f[d]['pool'], f[d]['check']), script)

    def test_report_tables(self):
        text = (pb.ROOT/'reports/paired-bracket.md').read_text()
        rows = [[c.strip() for c in line.strip('|').split('|')]
                for line in text.splitlines() if line.startswith('| ')]
        self.assertEqual(len(rows), 48)
        kinds = {'Ring': 'ring', 'Inlet': 'ports'}
        schedules = {'On target': 'zero', 'Both ¼ early': 'quarter', 'Both ½ early': 'half',
                     'A first': 'early', 'B first': 'late'}
        cases = {'Downward': 'same', 'All rows at once': 'global', 'Recorder jump': 'jump',
                 'Copied jump': 'copied', 'Glare': 'glare', 'Distortion': 'warp', 'Copied jump + glare': 'both'}

        def fmt(v):
            return ('%.3f' % v).replace('-0.000', '0.000')

        def interval(v):
            return '{} [{}, {}]'.format(*map(fmt, v))

        data = self.report['results']
        self.assertEqual(len({tuple(r[:2]) for r in rows[1:11]+rows[12:26]+rows[27:35]}), 32)
        for name, schedule, *values in rows[1:11]:
            r = data[kinds[name]]['table'][schedules[schedule]+'/clean']
            self.assertEqual(values, [fmt(r['error'][m]) for m in pb.METHODS[1:]]+[interval(r['pool_gain'])])
        for name, case, *values in rows[12:26]:
            r = data[kinds[name]]['table']['early/'+cases[case]]
            self.assertEqual(values[:4], [fmt(r['error'][m]) for m in ('stamp', 'row', 'pool', 'check')])
            self.assertEqual(values[4:], [str(r['removed']), interval(r['check_gain'])])
        for name, gap, *values in rows[27:35]:
            r = self.follow['results'][kinds[name]]['0' if gap == 'Clean' else gap.split()[0]]
            self.assertEqual(values, [str(r['fifth']), str(r['other']), fmt(r['pool']), fmt(r['check']),
                                      interval(r['gain']), interval(r['change'])])
        keys = (*pb.OFFSETS, 'change', 'stagger_early', 'stagger_late', 'jump', 'copied', 'glare', 'warp')
        for row, key in zip(rows[36:], keys):
            self.assertEqual(row[1:], [interval(data[k]['contrasts'][key]) for k in ('ring', 'ports')])
