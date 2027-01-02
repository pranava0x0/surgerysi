import json
import unittest

import paired_onset as po


def cells(group, case, method):
    row = group['table'][case+'/'+method]
    vals = [case, method, str(row['issued']), str(row['inside']), str(row['hit'])]
    vals.extend('—' if row[m] is None else '%.3f' % row[m] for m in ('error', 'width'))
    return ' | '.join(vals)


def report_rows(data):
    scores, effects = [], []
    for kind, group in data['results'].items():
        label = '| '+('inlet' if kind == 'ports' else 'ring')+' | '
        for c in po.CASES:
            for m in po.READERS if c == 'clean' else ['joint']:
                scores.append(label+cells(group, c, m)+' |')
        for case, _, field, baseline, other in po.CONTRASTS:
            v = group['effects']['/'.join((case, field, other))]
            effects.append(label+f'{case} | {field} | {baseline} {other} | '+('%.3f [%.3f, %.3f]' % tuple(v))+' |')
    return scores, effects


class Onset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (po.ROOT/'reports/paired-onset.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_replay(self):
        self.assertEqual(po.run(), self.data)
        self.assertEqual((po.ROOT/'docs/paired-onset-data.js').read_text(),
                         'const onsetStudy = '+self.raw+';\n')

    def test_tables(self):
        report = (po.ROOT/'reports/paired-onset.md').read_text()
        rows = [line for line in report.splitlines() if line.startswith(('| ring', '| inlet'))]
        self.assertEqual(sum(report_rows(self.data), []), rows)

    def test_projection(self):
        self.assertEqual(po.project((11, 11), (13, 13)), (10, 10))
        self.assertEqual(po.project((11, 11), (11, 11)), (11, 11))
        self.assertEqual(po.project((11, 12), (13, 14)), (9.5, 11.5))
        self.assertIsNone(po.project((4, 5), (2, 3)))
        self.assertIsNone(po.project((4, 5), (9, 10)))
        self.assertIsNone(po.project(None, (3, 4)))

    def test_saturation_and_noise(self):
        self.assertIsNone(po.limits([]))
        self.assertIsNone(po.limits([(3, 24), (4, 24)]))
        self.assertIsNone(po.limits([(3, 204), (4, 24)]))
        for n in range(-3, 4):
            for j in range(-50, 51):
                for jitter in (-.04, .04):
                    t = 5+j/100
                    v = po.exposure(t, 5, 1, n)
                    lo, hi = po.limits([(3, 24), (t+jitter, v), (7, 204)])
                    self.assertLessEqual(lo, 5+1e-10)
                    self.assertGreaterEqual(hi, 5-1e-10)

    def test_matched_inputs(self):
        for examples in self.data['examples'].values():
            for i, p in enumerate(examples['clean']['packets']):
                for c in ('step', 'shared'):
                    r = examples[c]['packets'][i]
                    self.assertEqual(p['values'], r['values'])
                    stepped = i >= 8 and (p['side'] or c == 'shared')
                    self.assertAlmostEqual(abs(p['stamp']-r['stamp']), int(stepped))
                for c in ('glare', 'off', 'warp', 'follow', 'late', 'bright'):
                    self.assertEqual(p['stamp'], examples[c]['packets'][i]['stamp'])
                self.assertEqual(examples['glare']['packets'][i]['values'] is None, 6 <= i < 12)
                self.assertEqual(examples['late']['packets'][i]['values'][0], p['values'][0])
                self.assertEqual(examples['warp']['packets'][i]['shift'], examples['follow']['packets'][i]['shift'])

    def test_no_command_input(self):
        for examples in self.data['examples'].values():
            for sample in examples.values():
                packets = sample['packets']
                for p in packets:
                    self.assertEqual(set(p), {'stamp', 'side', 'shift', 'values'})
                for method in po.READERS:
                    self.assertEqual(po.read(packets, method), po.read(packets[::-1], method))
                self.assertEqual(po.read(packets, 'single'), po.read(packets[::2], 'joint'))

    def test_denominators(self):
        for group in self.data['results'].values():
            for key, r in group['table'].items():
                self.assertTrue(0 <= r['hit'] <= r['issued'] <= po.N)
                self.assertTrue(0 <= r['inside'] <= r['issued'])
                self.assertEqual(r['width'] is None, not r['issued'])
                if key.startswith('off/'):
                    self.assertEqual(r['issued'], 0)
                if key in ('clean/joint', 'clean/single', 'glare/joint', 'follow/joint'):
                    self.assertEqual(r['inside'], po.N)
