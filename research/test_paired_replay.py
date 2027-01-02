import json
import unittest

import paired_replay as pr


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pr.ROOT/'reports/paired-replay.json').read_text())
        cls.seed = 32105000
        cls.frames = pr.pg.pd.pa.packets('ring', cls.seed)
        cls.w = pr.pg.pd.pf.weights()

    def packets(self, case, side=0, setting=None):
        events, _, _ = pr.pg.pd.prepare(self.frames, None, side, 'fixed', -1)
        inputs, log, truth = pr.instrument(events, self.frames, setting or pr.design(self.seed), case)
        return pr.pg.queue(inputs, self.seed, 'jitter'), log, truth

    def test_regenerate(self):
        self.assertEqual(pr.run(), self.report)
        text = (pr.ROOT/'docs/paired-replay-data.js').read_text()
        self.assertEqual(text, 'const replayStudy = '+json.dumps(self.report, separators=(',', ':'))+';\n')

    def test_threshold(self):
        self.assertEqual([pr.estimate(x) for x in (-1.01, -1, 0, 1, 1.01)], [-2, 0, 0, 0, 2])

    def test_deadlines(self):
        for side in range(2):
            for case in ('immediate', 'delayed', 'sparse', 'brief', 'trigger'):
                q, log, _ = self.packets(case, side)
                issued, applied, revised = pr.track(q, log, self.w)
                for i, r in enumerate(q):
                    if 'peaks' not in r:
                        continue
                    self.assertNotIn('x', r)
                    n = r['slot']-2
                    records = [item for item in log if item[0] <= r['slot']]
                    calls, offsets, changes = pr.track(q[:i+1], records, self.w)
                    self.assertEqual(calls, {k: v[:n] for k, v in issued.items()})
                    self.assertEqual(offsets, applied[:n])
                    self.assertEqual(changes, revised[:n])
                    for v in calls.values():
                        self.assertIn(v[-1], r['peaks'])

    def test_update_and_hold(self):
        for step in (-2, 2):
            setting = (3, step, [(.35, True), (-.35, False), (0, True), (0, True), (0, False)])
            for case, offsets in [('immediate', [step]*5), ('sparse', [0]+[step]*4),
                                  ('brief', [0, step, step, 0, 0]), ('common', [0]*5),
                                  ('trigger', [0]+[step]*4)]:
                q, log, _ = self.packets(case, setting=setting)
                self.assertEqual(pr.track(q, log, self.w)[1], offsets)
                calls, missing, revised = pr.track(q, [], self.w)
                self.assertEqual(missing, [0]*5)
                self.assertEqual(revised, [0]*5)
                for v in calls.values():
                    self.assertEqual(v, calls['raw'])

    def test_ambiguity(self):
        for side in range(2):
            for step in (-2, 2):
                setting = (4, step, [(.25, True)]*5)
                runs = {case: self.packets(case, side, setting) for case in pr.CASES}
                q, log, truth = runs['sparse']
                for other, _, _ in runs.values():
                    for a, b in zip(q, other):
                        self.assertEqual(a['delivered'], b['delivered'])
                        self.assertEqual(a.get('peaks'), b.get('peaks'))
                clean, _, stable = runs['trigger']
                self.assertNotEqual(truth, stable)
                self.assertEqual(pr.track(q, log, self.w)[1], pr.track(clean, runs['trigger'][1], self.w)[1])
                self.assertEqual(pr.track(q, runs['common'][1], self.w)[1], [0]*5)

    def test_score_invariants(self):
        for t in self.report['results'].values():
            for side in 'AB':
                def get(case):
                    return t[side+'/'+case]
                self.assertEqual(get('stable'), get('stamp'))
                self.assertEqual(get('immediate')['exact'], 480)
                self.assertEqual(get('delayed')['exact'], 384)
                self.assertEqual(get('common')['flagged'], 0)
                self.assertEqual(get('trigger')['flagged'], get('sparse')['flagged'])
                self.assertEqual(get('trigger')['changed'], 0)
                for case in pr.CASES:
                    r = get(case)
                    c = r['counts']
                    for m, v in c.items():
                        self.assertEqual(v['hits'], c['raw']['hits']+v['gained']-v['lost'])
                        if case in ('stable', 'warp', 'clear', 'immediate') and m != 'raw':
                            self.assertEqual(v, c['clean'])
                    if case == 'sparse':
                        for a, b in pr.PAIRS:
                            self.assertAlmostEqual(r['effects'][a+'-'+b][0], (c[a]['hits']-c[b]['hits'])/4.8)

    def test_report(self):
        text = (pr.ROOT/'reports/paired-replay.md').read_text()
        rows = [[x.strip() for x in line.split('|')[1:-1]] for line in text.splitlines()
                if line.startswith(('| ring', '| ports'))]
        self.assertEqual(len(rows), 48)
        self.assertEqual(len({tuple(r[:3]) for r in rows[4:]}), 44)
        for i, (kind, side, *data) in enumerate(rows):
            table = self.report['results'][kind]
            if i < 4:
                effects = table[side+'/sparse']['effects']
                self.assertEqual(data, ['%.2f [%.2f, %.2f]' % tuple(x) for x in effects.values()])
                continue
            r = table[side+'/'+data[0]]
            expected = [r[k] for k in ('changed', 'flagged', 'exact', 'revisions')]
            expected += [r['counts'][m]['hits'] for m in pr.METHODS]
            expected += [r['counts']['replay'][k] for k in ('gained', 'lost')]
            self.assertEqual(list(map(int, data[1:])), expected)
