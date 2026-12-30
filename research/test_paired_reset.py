import cmath
import json
import math
import unittest

import paired_reset as pr


def report_rows(data):
    event, effects, outcomes = [], [], []
    for kind, group in data['results'].items():
        for side in 'AB':
            label = '| '+('ring' if kind == 'ring' else 'inlet')+' | '+side+' | '
            row = []
            for case in ('light', 'full', 'speed', 'combined'):
                c = group['table'][side+'/'+case]
                row.append('%.3f / %.3f / %d' % (c['current']['event'], c['guard']['event'], c['flag']))
            event.append(label+' | '.join(row)+' |')
            values = ['%.3f [%.3f, %.3f]' % tuple(group['effects'][side+'/'+case+'/'+field])
                      for case, field, _, _ in pr.CONTRASTS]
            effects.append(label+' | '.join(values[:4])+' |')
            outcomes.append(label+' | '.join(values[4:])+' |')
    return event, effects, outcomes


class Reset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (pr.ROOT/'reports/paired-reset.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_reproduce(self):
        self.assertEqual(pr.run(), self.data)
        self.assertEqual((pr.ROOT/'docs/paired-reset-data.js').read_text(), 'const resetStudy = '+self.raw+';\n')

    def test_tables(self):
        lines = (pr.ROOT/'reports/paired-reset.md').read_text().splitlines()
        self.assertEqual(sum(report_rows(self.data), []), [s for s in lines if s.startswith(('| ring', '| inlet'))])

    def test_integral(self):
        for period in (5, 10):
            for step in (-1, 1):
                for onset in (3.7, 3.85, 4, 4.21, 4.3):
                    times = [3.7+(j+.5)*.0001 for j in range(6000)]
                    numeric = sum(cmath.rect(90, math.tau*(t+step*(t >= onset))/period)
                                  for t in times)/len(times)
                    self.assertLess(abs(pr.integrate(4, onset, step, period)-numeric), 1e-6)

    def test_control_pixels(self):
        seed = pr.BASES['ring']
        speeds = pr.du.speeds(seed)
        frames = pr.pv.render('ring', seed, speeds)
        long = pr.du.long_light(frames, seed, speeds)
        times = [f[0] for f in frames]
        clean = pr.light_stream(seed, times, speeds*9, 13, 0)
        self.assertEqual(clean, [(f[2][1], ref[1]) for f, ref in zip(frames, long)])
        changed = pr.light_stream(seed, times, speeds*9, 13, 1)
        for t, a, b in zip(times, clean, changed):
            if t+2 <= 13:
                self.assertEqual(a, b)
            elif t-2 >= 13:
                self.assertNotEqual(a, b)

    def test_guard_threshold_and_dropout(self):
        result, flag = pr.read(11, None, 12, 1.25, 1, 55)
        self.assertFalse(flag)
        self.assertEqual(result['guard'], 12.75)
        result, flag = pr.read(11, None, 12, 1.26, 1, 55)
        self.assertTrue(flag)
        self.assertEqual(result['guard'], 12)
        self.assertEqual(result['current'], 12.76)

    def test_controls_and_counts(self):
        self.assertEqual(len(set(pr.FAULTS.values())), 8)
        for kind, group in self.data['results'].items():
            for key, r in group['table'].items():
                side, case = key.split('/')
                self.assertTrue(0 <= r['flag'] <= 96 and 0 <= r['outside'] <= 384)
                self.assertTrue(192 <= r['after'] <= 288)
                self.assertEqual(r['truth']['time'], 0)
                self.assertEqual(r['truth']['interval'], 0)
                if case == 'clear':
                    self.assertTrue(all(r[m]['hits'] == 480 for m in pr.METHODS))
                if case in ('light', 'witness', 'light_witness', 'dropout', 'missing'):
                    self.assertEqual(r['camera'], group['table'][side+'/stable']['camera'])
                e = self.data['examples'][kind][key]
                self.assertEqual(e['seed'], pr.BASES[kind])
                self.assertTrue(abs(e['offset']) < abs(e['actual']))
                self.assertEqual(e['flag'], abs(e['warm']-e['estimated']) > .25)
                # The visibility mask applies during warm-up as well as scoring.
                mask = case if case in ('full', 'inner') else 'outer'
                for pixels in e['pixels']:
                    self.assertEqual(len(pixels), 224)
                    rows = [i for i in range(56) if pixels[i*4:i*4+4] != [255]*4]
                    visible = dict(full=list(range(56)), outer=[*range(4), *range(52, 56)],
                                   inner=[*range(4, 8), *range(48, 52)])
                    self.assertEqual(rows, visible[mask])
                if mask == 'outer':
                    self.assertEqual(e['warm'], self.data['examples'][kind][side+'/stable']['warm'])

    def test_decision_prefixes(self):
        seed = pr.BASES['ports']
        event, offset, jump = pr.design(seed)
        speeds = pr.du.speeds(seed)
        frames = pr.pv.render('ports', seed, speeds)
        times = [f[0] for f in frames]
        onset = times[2*event]+offset
        patches = pr.light_stream(seed, times, speeds*9, onset, jump)
        marks = pr.pv.prepare(frames, seed, 'warp')
        q, _, _ = pr.prepare(marks, speeds*9, patches, seed, 'warp', 0, event, onset, jump, None)
        weights = pr.pa.pg.pd.pf.weights()
        for side in (0, 1):
            ids = [p['index'] for p in q if p['side'] == side]
            self.assertEqual(ids, sorted(ids))
        for m in pr.METHODS[:-1]:
            full = pr.track(q, m, weights)
            for i, p in enumerate(q):
                if 'peaks' in p:
                    self.assertNotIn('x', p)
                    prefix = pr.track(q[:i+1], m, weights)
                    self.assertEqual(prefix, full[:len(prefix)])
