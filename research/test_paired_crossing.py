import json
import unittest

import paired_crossing as pc


def report_rows(data):
    counts, effects = [], []
    for kind, group in data['results'].items():
        label = '| '+('inlet' if kind == 'ports' else 'ring')+' | '
        for case in pc.CASES:
            for method in pc.METHODS:
                if case != 'noisy' and method not in ('pool', 'agree'):
                    continue
                row = group['table'][case+'/'+method]
                vals = [str(row[k]) for k in ('used', 'correct', 'perfect', 'issued', 'hit', 'false')]
                counts.append(label+case+' | '+method+' | '+' | '.join(vals)+' |')
        for a, b, field in pc.CONTRASTS:
            v = group['effects'][a+'/'+field]
            effects.append(label+f'{field} | {a} | {b} | '+('%.3f [%.3f, %.3f]' % tuple(v))+' |')
    return counts, effects


class Crossing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (pc.ROOT/'reports/paired-crossing.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_reproduce(self):
        self.assertEqual(pc.run(), self.data)
        self.assertEqual((pc.ROOT/'docs/paired-crossing-data.js').read_text(),
                         'const crossingStudy = '+self.raw+';\n')

    def test_tables(self):
        text = (pc.ROOT/'reports/paired-crossing.md').read_text()
        self.assertEqual(sum(report_rows(self.data), []), [s for s in text.splitlines()
                                                           if s.startswith(('| ring', '| inlet'))])

    def test_hidden_identity(self):
        for examples in self.data['examples'].values():
            for case in pc.CASES:
                a, b = [examples[t+'/'+case] for t in pc.TWINS]
                self.assertEqual(a['packets'][:8], b['packets'][:8])
                self.assertEqual(a['readers']['motion']['picks'], b['readers']['motion']['picks'])
                for i, (p, q) in enumerate(zip(a['packets'][8:], b['packets'][8:])):
                    self.assertEqual(set(p), {'row', 'cols', 'side', 'tags'})
                    self.assertEqual((p['cols'], p['row']), (q['cols'], q['row']))
                    self.assertNotEqual(a['labels'][i], b['labels'][i])
                    if p['tags'] is not None:
                        self.assertEqual(p['tags'], [3-v for v in q['tags']])

    def test_clock_and_tag_controls(self):
        for examples in self.data['examples'].values():
            for twin in pc.TWINS:
                e = {c: examples[twin+'/'+c]['packets'] for c in pc.CASES}
                for i in range(8, 16):
                    ref = e['noisy'][i]
                    self.assertEqual(ref['tags'], e['clock'][i]['tags'])
                    self.assertAlmostEqual(abs(ref['row']-e['clock'][i]['row']), 1)
                    self.assertEqual(e['glare'][i]['tags'], None if i < 12 else ref['tags'])
                    self.assertEqual(e['invert'][i]['tags'], e['shared'][i]['tags'] if i%2 else ref['tags'])
                    self.assertEqual(e['shared'][i]['tags'], [3-v for v in ref['tags']])

    def test_abstain(self):
        blank = [dict(side=i%2, tags=None) for i in range(16)]
        for m in ('pool', 'agree'):
            self.assertEqual(pc.choose(blank, m, []), [None]*8)
        blank[8]['tags'] = [3, 0]
        blank[9]['tags'] = [0, 1]
        self.assertEqual(pc.choose(blank, 'pool', []), [0]*8)
        self.assertEqual(pc.choose(blank, 'agree', []), [None]*8)

    def test_causal_choices(self):
        w = pc.pf.weights()
        for kind, base in pc.BASES.items():
            rates = pc.po.du.speeds(base)
            frames = pc.po.du.pv.render(kind, base, rates)
            packets, _ = pc.capture(frames, rates, base, pc.po.source(base), 'cross', 'glare')
            for m in ('motion', 'local'):
                all_picks = pc.choose(packets, m, w)
                for n in range(1, 9):
                    self.assertEqual(pc.choose(packets[:8+n], m, w), all_picks[:n])

    def test_counts_and_symmetry(self):
        for group in self.data['results'].values():
            table = group['table']
            for case in pc.CASES:
                self.assertEqual(table[case+'/motion']['correct'], pc.N*8)
                for m in pc.METHODS:
                    key = case+'/'+m
                    r = table[key]
                    for field, value in r.items():
                        self.assertEqual(value, sum(table[t+'/'+key][field] for t in pc.TWINS))
                    self.assertTrue(0 <= 8*r['perfect'] <= r['correct'] <= r['used'] <= 16*pc.N)
                    self.assertTrue(0 <= r['hit'] <= r['issued'] <= 2*pc.N)
                    self.assertTrue(0 <= r['false'] <= 2*pc.N)
            for method in ('pool', 'agree'):
                self.assertEqual(table['perfect/'+method], table['perfect/known'])
                self.assertEqual(table['none/'+method]['used'], 0)
                self.assertEqual(table['none/'+method]['false'], 0)
