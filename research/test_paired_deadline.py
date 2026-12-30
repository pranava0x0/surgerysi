import json
import unittest

import paired_deadline as pd


class DeadlineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pd.ROOT/'reports/paired-deadline.json').read_text())
        cls.frames = pd.pa.packets('ring', 30105000)
        cls.other = pd.pa.packets('ring', 30205000)
        cls.weights = pd.pf.weights()

    def test_replay(self):
        self.assertEqual(pd.run(), self.report)
        script = (pd.ROOT/'docs/paired-deadline-data.js').read_text()
        self.assertEqual(script, 'const deadlineStudy = '+json.dumps(self.report, separators=(',', ':'))+';\n')

    def test_deadline_and_prefix(self):
        for side in range(2):
            events, labels, _ = pd.prepare(self.frames, self.other, side, 'moving', 1)
            self.assertEqual(len(labels), 5)
            for delay in pd.DELAYS.values():
                def arrival(e):
                    return e['arrival']+(delay if 'peaks' in e else 0)
                for m in pd.METHODS:
                    seq = pd.track(events, delay, m, self.weights)
                    self.assertEqual(len(seq), 5)
                    for i, k in enumerate(range(6+side, 16+side, 2)):
                        prefix = [e for e in events if arrival(e) <= arrival(events[k])]
                        self.assertEqual(events[k+1] in prefix, delay > 1.5)
                        self.assertEqual(pd.track(prefix, delay, m, self.weights), seq[:i+1])
                        self.assertNotIn('x', events[k])
                        self.assertIn(seq[i], events[k]['peaks'])

    def test_clocks_do_not_reschedule(self):
        for side in range(2):
            for case in ('fixed', 'jump', 'copied'):
                events, labels, offsets = pd.prepare(self.frames, self.other, side, case, -1)
                self.assertEqual(offsets, [-6]*5)
                for j, (r, f) in enumerate(zip(events, self.frames)):
                    original = pd.pa.observe(f)
                    step = 2 if j in range(8+side, 16+side, 2) and case != 'fixed' else 0
                    self.assertEqual(r['arrival'], f['delivered'])
                    self.assertEqual(r['stamp'], original['stamp']+step)
                    self.assertAlmostEqual(r['row'], original['row']+(step if case == 'copied' else 0))
                    if 'peaks' in r:
                        self.assertEqual(r['peaks'], [original['x']-6, original['x']])

    def test_collisions(self):
        events, truth, offsets = pd.prepare(self.frames, self.frames, 0, 'moving', 1)
        self.assertEqual(offsets, [0]*5)
        self.assertEqual([r['peaks'] for r in events if 'peaks' in r], [[x] for x in truth])

    def test_interpolation(self):
        a, b = dict(x=1, row=2), dict(x=9, row=6)
        for t, expected in [(0, 1), (3, 3), (9, 9)]:
            self.assertEqual(pd.interpolate(a, b, dict(row=t), 'row'), expected)
            self.assertEqual(pd.interpolate(b, a, dict(row=t), 'row'), 5)

    def test_controls(self):
        for rows in self.report['results'].values():
            for key, row in rows.items():
                self.assertEqual(row['early']['fit'], row['late']['prior'])
                self.assertEqual(row['early']['mid'], row['early']['latest'])
                for t in pd.DELAYS:
                    for m, counts in row[t].items():
                        self.assertLessEqual(counts['hits'], 480-row['absent'])
                        self.assertLessEqual(counts['full'], counts['final'])
                        self.assertLessEqual(counts['final'], 96)
                        if key.endswith('/clean'):
                            self.assertEqual(counts, dict(hits=480, full=96, final=96))
                        if key.endswith('/jump') and m != 'stamp':
                            self.assertEqual(counts, rows[key[0]+'/fixed'][t][m])
                        if key.endswith('/copied') and m in ('mid', 'latest', 'stamp'):
                            self.assertEqual(counts, rows[key[0]+'/jump'][t][m])

    def test_report(self):
        lines = (pd.ROOT/'reports/paired-deadline.md').read_text().splitlines()
        rows = [[v.strip() for v in s.split('|')[1:-1]] for s in lines if s.startswith(('| ring', '| ports'))]
        self.assertEqual(len(rows), 36)
        self.assertEqual(len({tuple(r[:3]) for r in rows[8:]}), 28)
        self.assertEqual(len({tuple(r[:3]) for r in rows[:8]}), 8)
        for i, (kind, side, case, *values) in enumerate(rows):
            r = self.report['results'][kind][side+'/'+case]
            if i < 8:
                expected = ['%.2f [%.2f, %.2f]' % tuple(v) for v in r['effects'].values()]
            else:
                expected = ['%d → %d' % (r['early'][m]['hits'], r['late'][m]['hits']) for m in pd.METHODS]
                expected += [str(r['absent']), str(r['coincident'])]
            self.assertEqual(values, expected)
