"""PV6. Counterfactual images, withheld labels and replay checks."""
import hashlib
import json
import math
import unittest

import paired_partial as pp


class PartialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pp.ROOT/'reports/paired-partial.json').read_text())
        script = (pp.ROOT/'docs/paired-partial-data.js').read_text()
        cls.browser = json.loads(script.split(' = ', 1)[1].strip().rstrip(';'))

    def test_exact_rebuild(self):
        plan = (pp.ROOT/'reports/paired-partial-plan.md').read_bytes()
        self.assertEqual(hashlib.sha256(plan).hexdigest(), pp.PLAN)
        receipt, demos = pp.run()
        self.assertEqual(receipt, self.report)
        self.assertEqual(self.browser, dict(**receipt, demos=demos))

    def test_counterfactuals(self):
        for kind, base in pp.BASES.items():
            for seed in range(base+1000, base+1005):
                design = pp.schedule(seed)
                for motion in pp.pr.MOTIONS:
                    def render(scene, visibility):
                        return pp.images(kind, seed, design, motion, scene, visibility)
                    regular, truth = render('clean', 'fixed')
                    switched, target = render('clean', 'switch')
                    glare, labels = render('glare', 'switch')
                    self.assertEqual(target, labels)
                    self.assertEqual([i for i in range(6) if switched[i] != glare[i]], [3])
                    self.assertEqual(max(glare[3]), 255)
                    self.assertEqual([i for i in range(6) if regular[i] != switched[i]],
                                     list(range(2+design['switch'], 5)))
                    self.assertEqual([truth[j] for j in (0, 1, 5)], [target[j] for j in (0, 1, 5)])
                    for frame, pair in zip(switched, target):
                        positions = {(i % 80, i//80) for i, v in enumerate(frame) if v == 210}
                        self.assertEqual(positions, {p for p in pair if p is not None})
                    self.assertEqual([len(p) for p in pp.observations(switched)], [2, 2, 1, 1, 1, 2])
                    self.assertEqual(pp.observations(glare)[3], [complex(*design['glare'])])

    def test_time_separation(self):
        for base in pp.BASES.values():
            for i in range(pp.N):
                s = pp.schedule(base+i)
                self.assertTrue(s['slots'][1] < s['slots'][5])
                self.assertTrue(s['log'][-1] > s['log'][1])
                for j, index in enumerate(s['slots']):
                    self.assertEqual(s['step'][j]-s['accurate'][j], 6*int(index >= s['jump']))
                    self.assertLessEqual(abs(s['log'][j]-s['accurate'][j]), 1)
        for group in self.report['results'].values():
            tables = group['tables']
            for key, row in tables.items():
                actual = tables[key.rsplit('/', 1)[0]+'/accurate']
                for method in ('nearest', 'fixed', 'log', 'logged'):
                    self.assertEqual(row[method], actual[method])
                for method in ('recorded', 'log', 'nearest'):
                    other = tables[key.replace('/switch/', '/fixed/')]
                    self.assertEqual(row[method]['correct'], other[method]['correct'])

    def test_known_switch_and_tied_stamps(self):
        a, b = 1+0j, -1+0j
        points = [[b, a], [b, a], [a], [b], [b], [b, a]]
        ts = [0, 0, 1, 2, 3, 4]
        r = pp.read(points, (1, 0), ts, ts)
        self.assertEqual(r['recorded'], r['nearest'])
        self.assertEqual(r['fixed']['point'], [-1, 0])
        self.assertEqual(r['logged']['point'], [1, 0])
        points[3] = [0j]
        self.assertEqual(pp.read(points, (1, 0), ts, ts)['axis']['margin'], 0)

    def test_independent_demo_axes(self):
        # Rebuild the axis using coordinate arithmetic and nearest oriented tips.
        for demo in self.browser['demos'].values():
            for movie in demo['movies'].values():
                frames = []
                for frame in movie['pixels']:
                    peak = max(v for _, v in frame)
                    frames.append([[i % 80, i//80] for i, v in frame if v == peak])
                first = movie['labels'][1][0]
                last = movie['labels'][-1][0]
                left, right = [tuple((a+b)/2 for a, b in zip(*frames[i])) for i in (1, 5)]
                for clock in pp.CLOCKS:
                    for method, timestamps in [('axis', demo[clock]), ('logged', demo['log'])]:
                        vector = [x-y for x, y in zip(first, left)]
                        margins = []
                        for i in range(2, 6):
                            t = (timestamps[i]-timestamps[1])/(timestamps[5]-timestamps[1])
                            relative = [p-(lo*(1-t)+hi*t) for p, lo, hi in zip(frames[i][0], left, right)]
                            reverse = [-x for x in relative]
                            turn = math.dist(relative, vector) > math.dist(reverse, vector)+1e-10
                            inner = sum(x*y for x, y in zip(vector, relative))
                            norm = math.hypot(*vector)*math.hypot(*relative)
                            margins.append(abs(inner)/norm if norm else 0)
                            vector = reverse if turn else relative
                        answer = movie['trials'][clock][method]
                        self.assertEqual(answer['point'], frames[5][int(turn)])
                        self.assertEqual(answer['correct'], answer['point'] == last)
                        self.assertAlmostEqual(answer['margin'], min(margins), places=7)

    def test_retained_counts_and_ties(self):
        # Same priority and margins imply identical accepted sets.
        ranks = [{m: dict(margin=0, correct=i % 2 == 0) for m in pp.METHODS} for i in range(pp.N)]
        tied = pp.summarize(ranks)
        for v in tied.values():
            self.assertEqual(v['tied'], [True, True])
            self.assertEqual(v['overlap'], [96, 0, 0])
        for data in self.report['results'].values():
            groups = list(data['exploratory'].values())
            self.assertEqual(sum(g['n'] for g in groups), pp.N)
            for m in pp.METHODS:
                self.assertEqual(sum(g['correct'][m] for g in groups),
                                 data['tables']['reverse/clean/switch/step'][m]['correct'][2])
            for table in data['tables'].values():
                for method in table.values():
                    a, b, c = method['correct']
                    self.assertTrue(0 <= a <= 64 and 0 <= b-a <= 32 and 0 <= c-b <= 32)
                    n, w, loss = method['overlap']
                    self.assertTrue(64 <= n <= 96 and 0 <= w+loss <= n)
                    diff = table['logged']['correct'][1]-b
                    self.assertLessEqual(abs(diff-(w-loss)), 96-n)

    def test_report_tables(self):
        text = (pp.ROOT/'reports/paired-partial.md').read_text()
        parts = text.split('\n|---')
        self.assertEqual(len(parts), 5)
        data = self.report['results']
        kind = {'Ring': 'ring', 'Inlets': 'ports'}
        motion = {'Continued': 'turn', 'Reversal': 'reverse'}
        scene = {'Clear': 'clean', 'Glare': 'glare', 'Distortion': 'bend'}
        groups = {'By last full view': 'before', 'During partial views': 'inside',
                  'From return onward': 'after'}

        def rows(part):
            body = part.split('\n', 1)[1].split('\n\n', 1)[0]
            return [[v.strip().replace('−', '-') for v in line.split('|')[1:-1]]
                    for line in body.splitlines()]

        full, matched, contrasts, subsets = map(rows, parts[1:])
        self.assertEqual([len(t) for t in (full, matched, contrasts, subsets)], [16, 6, 7, 6])
        self.assertEqual(len({tuple(r[:4]) for r in full}), 16)
        for geo, turn, image, cover, *counts in full:
            key = '/'.join((motion[turn], scene[image], cover.lower(), 'step'))
            table = data[kind[geo]]['tables'][key]
            self.assertEqual(list(map(int, counts)), [table[m]['correct'][2] for m in pp.METHODS])
        for geo, image, *counts in matched:
            table = data[kind[geo]]['tables']['reverse/'+scene[image]+'/switch/step']
            self.assertEqual(list(map(int, counts)), [table['logged']['correct'][1],
                                                      table['log']['correct'][1], *table['log']['overlap']])
        keys = ('fixed', 'log', 'visibility', 'glare', 'bend', 'recorded', 'axis')
        for row, key in zip(contrasts, keys):
            self.assertEqual(row[1:], ['%.2f [%.2f, %.2f]' % tuple(data[g]['effects'][key])
                                       for g in ('ring', 'ports')])
        for geo, group, n, *counts in subsets:
            section = data[kind[geo]]['exploratory'][groups[group]]
            self.assertEqual(int(n), section['n'])
            self.assertEqual(list(map(int, counts)), [section['correct'][m] for m in ('nearest', 'log', 'logged')])
