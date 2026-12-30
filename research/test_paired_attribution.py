import json
import unittest

import paired_attribution as pa


def report_rows(data):
    counts, effects = [], []
    for kind, group in data['results'].items():
        label = '| '+('inlet' if kind == 'ports' else 'ring')+' | '
        for key, row in group['table'].items():
            if key.endswith('/ridge') or key.startswith(('both/', 'copy/')):
                vals = [str(row[m]) for m in ('correct', 'used', 'perfect', 'issued', 'inside',
                                             'hit', 'false', 'copy_hit')]
                counts.append(label+key.replace('/', ' | ')+' | '+' | '.join(vals)+' |')
        for case, method, control, baseline, field in pa.CONTRASTS:
            v = group['effects'][case+'/'+method]
            effects.append(label+f'{field} | {case} {method} | {control} {baseline} | '+
                           ('%.3f [%.3f, %.3f]' % tuple(v))+' |')
    return counts, effects


class Attribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (pa.ROOT/'reports/paired-attribution.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_reproduce(self):
        self.assertEqual(pa.run(), self.data)
        self.assertEqual((pa.ROOT/'docs/paired-attribution-data.js').read_text(),
                         'const attributionStudy = '+self.raw+';\n')

    def test_tables(self):
        text = (pa.ROOT/'reports/paired-attribution.md').read_text()
        self.assertEqual(sum(report_rows(self.data), []), [line for line in text.splitlines()
                                                           if line.startswith(('| ring', '| inlet'))])

    def test_no_future_or_labels(self):
        weights = pa.pf.weights()
        for kind, seed in pa.BASES.items():
            rates = pa.po.du.speeds(seed)
            frames = pa.po.du.pv.render(kind, seed, rates)
            for warp in (False, True):
                obs, labels = pa.observe(frames, rates, seed, warp)
                packets = pa.receive(obs, pa.po.source(seed), 'step')
                for i, p in enumerate(packets):
                    self.assertEqual(set(p), {'row', 'peaks'})
                    self.assertEqual(len(p['peaks']), 1+(i >= 6))
                    self.assertIn(labels[i], [x for x, _ in p['peaks']])
                for m in pa.METHODS[:-1]:
                    picks = pa.track(packets, m, weights)
                    for n in range(6, 18):
                        self.assertEqual(pa.track(packets[:n], m, weights), picks[:n])

    def test_forecast_uses_last_four(self):
        # A stale early step would move the prediction left of the true stationary mark.
        weights = [0, 1, 0, 0, 0, 0, 0]
        for first in (10, 60):
            history = [dict(row=i, peaks=[(x, 80)]) for i, x in enumerate([first, 10, 10, 10, 10, 10])]
            now = dict(row=6, peaks=[(4, 81), (10, 80)])
            for method in ('ridge', 'select'):
                self.assertEqual(pa.track(history+[now], method, weights)[-1], (10, True))

    def test_selection_boundary(self):
        # Constant predictions at 10. A tie selects the left point but omits the reading.
        history = [dict(row=i, peaks=[(10, 90)]) for i in range(6)]
        for peaks, expected in [([(7, 70), (13, 71)], (7, False)),
                                ([(8, 70), (14, 71)], (8, True))]:
            picks = pa.track(history+[dict(row=6, peaks=peaks)], 'select', [0]*7)
            self.assertEqual(picks[-1], expected)

    def test_activation_controls(self):
        for group in self.data['results'].values():
            table = group['table']
            for m in pa.METHODS:
                main = table['both/'+m]
                for c in ('target', 'copy', 'off', 'glare', 'half'):
                    for key in ('correct', 'perfect'):
                        self.assertEqual(main[key], table[c+'/'+m][key])
                self.assertEqual(table['off/'+m]['issued'], 0)
                self.assertEqual(table['copy/'+m]['issued'], table['copy/'+m]['false'])
            self.assertEqual(table['both/known']['inside'], pa.N)
            self.assertEqual(table['copy/known']['issued'], 0)
            self.assertEqual(table['both/bright']['correct'], 0)
            self.assertEqual(table['glare/ridge']['used'], 6*pa.N)

    def test_denominators(self):
        for group in self.data['results'].values():
            self.assertEqual(len(group['table']), 50)
            for row in group['table'].values():
                self.assertTrue(0 <= row['perfect']*12 <= row['correct'] <= 12*pa.N)
                self.assertTrue(0 <= row['used'] <= 12*pa.N)
                self.assertTrue(0 <= row['hit']+row['copy_hit'] <= row['issued'] <= pa.N)
                self.assertTrue(0 <= row['inside']+row['false'] <= row['issued'])

    def test_example_selection(self):
        for kind, base in pa.BASES.items():
            examples = self.data['examples'][kind]
            first = self.data['indices'][kind]
            for i in range(first):
                self.assertEqual(pa.path(kind, base+i, pa.pf.weights())['both/ridge']['perfect'], 1)
            self.assertNotEqual(examples['both/ridge']['selected'], examples['both/ridge']['labels'])
            for case in pa.CASES:
                ridge, select = [examples[case+'/'+m] for m in ('ridge', 'select')]
                self.assertEqual(ridge['selected'], select['selected'])
                self.assertTrue(all(x in pair for x, pair in zip(ridge['selected'], ridge['peaks'])))
