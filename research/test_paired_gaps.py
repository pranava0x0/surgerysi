import json
import unittest

import paired_gaps as pg


class GapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = pg.pd.pf.weights()
        cls.report = json.loads((pg.ROOT/'reports/paired-gaps.json').read_text())
        cls.seed = 31105000
        cls.frames = pg.pd.pa.packets('ring', cls.seed)

    def test_replay(self):
        self.assertEqual(pg.run(), self.report)
        js = (pg.ROOT/'docs/paired-gaps-data.js').read_text()
        self.assertEqual(js, 'const gapStudy = '+json.dumps(self.report, separators=(',', ':'))+';\n')

    def test_sign_and_magnitude(self):
        for horizon in (False, True):
            for dt in (0, .1, 1.5, 8):
                for m in pg.GAPS:
                    self.assertEqual(pg.gap(dt, m, horizon), pg.pd.pa.gap(dt))
            for dt in (-.1, -1.5, -8):
                values = [pg.gap(dt, m, horizon) for m in pg.GAPS]
                h = -.75 if horizon else .75
                mag = pg.pd.pa.gap(-dt)
                self.assertEqual(values, [.75, h, -h, -.75, mag, -mag])

    def test_matched_history(self):
        for side in (0, 1):
            events, _, _ = pg.pd.prepare(self.frames, None, side, 'both', -1)
            for schedule in ('jitter', 'late', 'early'):
                queue = pg.queue(events, self.seed, schedule)
                calls, _, _ = pg.play(queue, self.w)
                past = []
                for i, r in enumerate(queue):
                    if 'peaks' in r:
                        j = r['slot']-3
                        self.assertNotIn('x', r)
                        prefix = pg.play(queue[:i+1], self.w)[0]
                        for m, seq in calls.items():
                            self.assertEqual(prefix[m], seq[:j+1])
                            self.assertIn(seq[j], r['peaks'])
                        x = pg.pd.pf.forecast(past[-4:], r, 'fit', self.w)
                        self.assertEqual(x, pg.predict(past[-4:], r, 'fit', self.w))
                        for mode in pg.GAPS:
                            pred = pg.predict(past[-4:], r, mode, self.w)
                            chosen = min(r['peaks'], key=lambda p: (abs(pred-p), p))
                            self.assertEqual(chosen, calls['shared/'+mode][j])
                        r = dict(r, x=calls['own/fit'][j])
                    past.append(r)

    def test_fixed_schedule_vs_deadline(self):
        for side in (0, 1):
            events, _, _ = pg.pd.prepare(self.frames, None, side, 'fixed', 1)
            for schedule, delay in pg.pd.DELAYS.items():
                calls, later, _ = pg.play(pg.queue(events, self.seed, schedule), self.w)
                self.assertEqual(later, 5 if schedule == 'late' else 0)
                for m in ('latest', 'row', 'fit', 'prior'):
                    self.assertEqual(calls['own/'+m], pg.pd.track(events, delay, m, self.w))
                self.assertEqual(calls['own/switch'], calls['own/row' if later else 'own/prior'])

    def test_jitter(self):
        for side in (0, 1):
            reference = None
            for case in pg.CASES:
                events, _, _ = pg.pd.prepare(self.frames, None, side, case, 1)
                queue = pg.queue(events, self.seed, 'jitter')
                delays = []
                for r in queue:
                    delay = r['delivered']-r['arrival']-1.5*('peaks' in r)
                    self.assertTrue(0 <= delay <= .8)
                    delays.append(delay)
                self.assertEqual(len(set(delays)), len(events))
                if reference is None:
                    reference = delays
                self.assertEqual(delays, reference)

    def test_counts(self):
        for table in self.report['results'].values():
            for key, row in table.items():
                c = row['counts']
                self.assertEqual(c['own/fit'], c['shared/fit'])
                self.assertEqual(len(c), 16)
                if '/jump/' in key:
                    self.assertEqual(c, table[key.replace('/jump/', '/fixed/')]['counts'])
                for counts in c.values():
                    self.assertEqual(counts['hits'], c['own/fit']['hits']+counts['gained']-counts['lost'])
                    if '/clean/' in key:
                        self.assertEqual(counts['hits'], 480)
                if 'effects' in row:
                    for a, b in pg.PAIRS:
                        effect = row['effects'][a+'-'+b]
                        self.assertAlmostEqual(effect[0], (c[a]['hits']-c[b]['hits'])/4.8)
                        self.assertLessEqual(effect[1], effect[2])

    def test_tables(self):
        md = (pg.ROOT/'reports/paired-gaps.md').read_text()
        lines = [[v.strip() for v in line.split('|')[1:-1]] for line in md.splitlines()
                 if line.startswith(('| ring', '| ports'))]
        self.assertEqual(len(lines), 68)
        for i, line in enumerate(lines):
            table = self.report['results'][line[0]]
            if i < 4:
                effects = table[line[1]+'/fixed/jitter']['effects']
                self.assertEqual(line[2:], ['%.2f [%.2f, %.2f]' % tuple(v) for v in effects.values()])
            else:
                r = table['/'.join(line[1:4])]
                prefix = 'shared/' if i < 36 else 'own/'
                expected = [r['later'], r['negative']] if i < 36 else []
                expected += [v['hits'] for k, v in r['counts'].items() if k.startswith(prefix)]
                self.assertEqual(list(map(int, line[4:])), expected)
        for start in (4, 36):
            self.assertEqual(len({tuple(line[:4]) for line in lines[start:start+32]}), 32)
