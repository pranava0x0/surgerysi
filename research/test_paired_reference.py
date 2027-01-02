import json
import unittest

import paired_reference as pr


def report_rows(data):
    counts, effects = [], []
    for kind, group in data['results'].items():
        label = '| '+('inlet' if kind == 'ports' else 'ring')+' | '
        for case in pr.CASES:
            for method in pr.METHODS:
                if case not in ('exchange', 'invert') and method not in ('current', 'corrected'):
                    continue
                early, late = [group['table'][f'{case}/{method}/{k}'] for k in (8, 9)]
                vals = [early[k] for k in ('assigned', 'correct', 'wrong')]
                vals.extend(late[k] for k in ('issued', 'hit', 'false'))
                counts.append(label+case+' | '+method+' | '+' | '.join(map(str, vals))+' |')
        for a, b, slot, field in pr.CONTRASTS:
            v = group['effects'][f'{a}/{slot}/{field}']
            effects.append(label+f'{slot} | {field} | {a} | {b} | '+('%.2f [%.2f, %.2f]' % tuple(v))+' |')
    return counts, effects


class Reference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (pr.ROOT/'reports/paired-reference.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_reproduce(self):
        self.assertEqual(pr.run(), self.data)
        self.assertEqual((pr.ROOT/'docs/paired-reference-data.js').read_text(),
                         'const referenceStudy = '+self.raw+';\n')

    def test_tables(self):
        text = (pr.ROOT/'reports/paired-reference.md').read_text()
        self.assertEqual(sum(report_rows(self.data), []), [s for s in text.splitlines()
                                                           if s.startswith(('| ring', '| inlet'))])

    def test_prefixes(self):
        for kind, seed in pr.BASES.items():
            rates = pr.pc.po.du.speeds(seed)
            frames = pr.pc.po.du.pv.render(kind, seed, rates)
            inputs = pr.pc.po.source(seed)
            for c in pr.CASES:
                packets, truth = pr.capture(frames, rates, seed, inputs, c)
                for m in pr.METHODS:
                    picks, snapshots = pr.replay(packets, truth, m, 20, 22.5, .75)
                    for slot in (6, 7, 8):
                        end = 2*(slot-1)
                        early, records = pr.replay(packets[:end], truth[:end], m, 20, 22.5, .75)
                        self.assertEqual(early, picks[:slot-5])
                        self.assertEqual(records, {k: v for k, v in snapshots.items() if k <= slot})

    def test_identical_observations(self):
        for group in self.data['examples'].values():
            for a, b in [('exchange', 'invert'), ('steady', 'both')]:
                for i, (x, y) in enumerate(zip(group[a]['packets'], group[b]['packets'])):
                    self.assertEqual(set(x), {'side', 'row', 'cols', 'tags', 'ref'})
                    self.assertEqual({**x, 'ref': y['ref']}, y)
                    self.assertEqual(x['ref'], 3-y['ref'] if i >= 4 else y['ref'])
                self.assertNotEqual(group[a]['labels'][2:], group[b]['labels'][2:])
                for m in ('running', 'current'):
                    self.assertEqual(group[a]['readers'][m]['picks'], group[b]['readers'][m]['picks'])

    def test_missing_and_opposed_votes(self):
        a = dict(tags=[3, 0], ref=0)
        b = dict(tags=[2, 1], ref=2)
        missing = dict(tags=[0, 3], ref=None)
        self.assertIsNone(pr.choose([a, b], 'unanimous', 0))
        self.assertEqual(pr.choose([a, b], 'corrected', 0), 1)
        self.assertEqual(pr.choose([b, missing], 'corrected', 0), 0)
        self.assertIsNone(pr.choose([missing]*2, 'corrected', 5))
        self.assertIsNone(pr.choose([a, missing], 'current', 5))
        self.assertEqual(pr.choose([a, missing], 'running', 5), 0)

    def test_matched_controls(self):
        for group in self.data['results'].values():
            table = group['table']
            for m in pr.METHODS:
                for case in set(pr.CASES)-{'warp'}:
                    self.assertEqual(table[f'{case}/{m}/7'], table[f'steady/{m}/7'])
                for slot in pr.DEADLINES:
                    for field in ('correct', 'wrong', 'assigned'):
                        self.assertEqual(table[f'exchange/{m}/{slot}'][field], table[f'clock/{m}/{slot}'][field])
            self.assertEqual(table['glare/corrected/8']['assigned'], 0)
            self.assertEqual(table['glare/unanimous/8']['assigned'], 0)

    def test_counts(self):
        for group in self.data['results'].values():
            self.assertEqual(len(group['table']), 120)
            self.assertEqual(len(group['effects']), 11)
            for key, row in group['table'].items():
                self.assertTrue(0 <= row['correct']+row['wrong'] == row['assigned'] <= pr.N)
                self.assertTrue(0 <= row['hit'] <= row['issued'] <= pr.N)
                self.assertTrue(0 <= row['false'] <= pr.N)
                if '/known/' in key:
                    self.assertEqual(row['correct'], pr.N)
                    self.assertEqual(row['false'], 0)
