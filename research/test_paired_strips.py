import cmath
import json
import math
import unittest

import paired_strips as ps


def report_rows(data):
    counts, calls, times = [], [], []
    for kind, g in data['results'].items():
        for side in 'AB':
            label = '| '+('ring' if kind == 'ring' else 'inlet')+' | '+side+' | '
            for case in ('jump', 'slew', 'small', 'speed', 'both', 'stable', 'warp'):
                cells = []
                for mask in ps.MASKS:
                    row = g['table'][side+'/'+case+'/'+mask]
                    cells.append('{calls} / {skip} / {wrong}'.format(**row))
                counts.append(label+case+' | '+' | '.join(cells)+' |')
            for metric, cases, lines in [('calls', ('jump', 'small', 'slew'), calls),
                                         ('time', ('jump', 'speed', 'both'), times)]:
                vals = [g['effects'][side+'/'+case+'/'+metric] for case in cases]
                lines.append(label+' | '.join('%.4f [%.4f, %.4f]' % tuple(v) for v in vals)+' |')
    return counts, calls, times


class Strips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ps.ROOT/'reports/paired-strips.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_reproduce(self):
        self.assertEqual(ps.run(), self.data)
        self.assertEqual((ps.ROOT/'docs/paired-strips-data.js').read_text(),
                         'const stripStudy = '+self.raw+';\n')

    def test_tables(self):
        report = (ps.ROOT/'reports/paired-strips.md').read_text()
        self.assertEqual(sum(report_rows(self.data), []),
                         [line for line in report.splitlines() if line.startswith(('| ring', '| inlet'))])

    def test_slew_quadrature(self):
        for period in (5, 10):
            for sign in (-1, 1):
                for t in (2.9, 3.35, 3.7, 4, 4.48, 4.6, 5):
                    times = [t-.3+(j+.5)*.0001 for j in range(6000)]
                    phases = (u+sign*min(1, max(0, (u-3.4)/1.2)) for u in times)
                    numeric = sum(cmath.rect(90, math.tau*v/period) for v in phases)/len(times)
                    self.assertLess(abs(ps.slew(t, 4, sign, period)-numeric), 1e-6)

    def test_boundaries(self):
        self.assertEqual([ps.classify(r) for r in (.04499, .045, .08, .08001)],
                         ['steady', 'skip', 'skip', 'jump'])

    def test_mask_invariance(self):
        for rows in ps.MASKS.values():
            self.assertEqual(len(set(rows)), 8)
            self.assertEqual(sum(rows), 8*27.5)
            channels = ps.pr.light_stream(123, [15], [-1.35], 15.1, 1)[0]
            signals = [ps.pr.pv.signals(p) for p in channels]
            cropped = [[(i, z if i in rows else 100j) for i, z in c] for c in signals]
            self.assertEqual(ps.measure(signals, rows, 15), ps.measure(cropped, rows, 15))

    def test_control_counts(self):
        for kind, group in self.data['results'].items():
            table = group['table']
            self.assertEqual(len(table), 42)
            for key, row in table.items():
                side, case, mask = key.split('/')
                wrong = 64-row['calls']-row['skip'] if case in ps.JUMPS else row['calls']
                self.assertEqual(row['wrong'], wrong)
                self.assertTrue(0 <= wrong <= 64-row['skip'])
                self.assertEqual(row['truth'], 0)
                self.assertEqual(row['truth_hits'], table[side+'/'+case+'/edge']['truth_hits'])
                for m in ps.METHODS:
                    self.assertTrue(0 <= row[m+'_hits'] <= 320)
                if case == 'warp':
                    jump = table[side+'/jump/'+mask]
                    for m in ('alarm', 'calls', 'wrong', 'skip'):
                        self.assertEqual(row[m], jump[m])

    def test_examples(self):
        for examples in self.data['examples'].values():
            for key, e in examples.items():
                self.assertAlmostEqual(e['rms'], math.sqrt(sum(x*x for x in e['residuals'])/8))
                self.assertEqual(e['decision'], ps.classify(e['rms']))
                if '/warp/' in key:
                    self.assertEqual(e, examples[key.replace('/warp/', '/jump/')])
