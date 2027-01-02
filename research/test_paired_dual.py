import cmath
import json
import math
import unittest
from html.parser import HTMLParser
from unittest.mock import patch

import paired_dual as du


def rows(data):
    primary, effects, faults = [], [], []
    for kind, group in data['results'].items():
        for side in 'AB':
            label = '| '+('ring' if kind == 'ring' else 'inlet')+' | '+side+' | '
            base = group['table'][side+'/'+du.PRIMARY]
            scores = ['%.3f / %d' % (base[m]['time'], base[m]['hits']) for m in du.METHODS[:5]]
            primary.append(label+' | '.join(scores)+' |')
            values = ['%.3f [%.3f, %.3f]' % tuple(entry) for entry in group['effects'][side]]
            effects.append(label+' | '.join(values[:3])+' |')
            faults.append(label+' | '.join(values[3:])+' |')
    return primary, effects, faults


class Dual(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (du.ROOT/'reports/paired-dual.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_site_controls(self):
        class Controls(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids = []
                self.options = {}
                self.current = None

            def handle_starttag(self, tag, attrs):
                fields = dict(attrs)
                if 'id' in fields:
                    self.ids.append(fields['id'])
                if tag == 'select':
                    self.current = fields.get('id')
                if tag == 'option' and self.current in ('pdu-case', 'pdu-limit'):
                    self.options.setdefault(self.current, []).append(fields['value'])

            def handle_endtag(self, tag):
                if tag == 'select':
                    self.current = None

        page = Controls()
        page.feed((du.ROOT/'docs/index.html').read_text())
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertIn('pdu-chart', page.ids)
        self.assertCountEqual(page.options['pdu-case'], du.CASES)
        self.assertCountEqual(page.options['pdu-limit'], du.CHECKS.keys())

    def test_replay(self):
        self.assertEqual(self.data, du.run())
        self.assertEqual((du.ROOT/'docs/paired-dual-data.js').read_text(), 'const dualStudy = '+self.raw+';\n')

    def test_tables(self):
        report = (du.ROOT/'reports/paired-dual.md').read_text()
        self.assertEqual([s for s in report.splitlines() if s.startswith(('| ring', '| inlet'))],
                         sum(rows(self.data), []))

    def test_factors(self):
        self.assertEqual(len(set(du.FACTORS)), 8)
        for g in self.data['results'].values():
            self.assertEqual(set(g['table']), {s+'/'+c for s in 'AB' for c in du.CASES})
            for side in 'AB':
                base = g['table'][side+'/'+du.PRIMARY]
                for case in du.CASES:
                    cell = g['table'][side+'/'+case]
                    self.assertEqual(cell['truth']['time'], 0)
                    self.assertEqual(cell['truth']['interval'], 0)
                    if case in ('short', 'slow', 'long', 'both', 'missing'):
                        self.assertEqual(cell['center'], base['center'])
                        self.assertEqual(cell['truth'], base['truth'])
                    if case == 'clear':
                        self.assertTrue(all(r['hits'] == 480 for r in cell.values()))
                    if case == 'missing':
                        self.assertEqual(cell['quarter']['accepted'], 288)
                    self.assertLessEqual(cell['quarter']['accepted'], cell['half']['accepted'])
                    for m in du.CHECKS:
                        r = cell[m]
                        self.assertTrue(0 <= r['kept_misses'] <= min(r['accepted'], r['misses']))
                        self.assertEqual(r['kept_time'] is None, r['accepted'] == 0)

    def test_alias_both_directions(self):
        for sign in (-1, 1):
            slope = sign*1.6/27.5
            def signal(period):
                return [(i, cmath.rect(150, math.tau*(8.3+i*slope)/period))
                        for i in (*range(4), *range(52, 56))]
            coarse = du.fit(signal(10), 10)
            self.assertLess(du.fit(signal(5), 5)*sign, 0)
            self.assertAlmostEqual(coarse, slope)
            self.assertAlmostEqual(du.fit(signal(5), 5, coarse), slope)

    def test_absent_reference(self):
        seed = du.BASES['ring']
        frames = du.pv.render('ring', seed, du.speeds(seed))
        pixels = du.pv.visible(frames[0][2][1], 'outer')
        times, accept = du.read(pixels, bytes(len(pixels)), 4, 18)
        self.assertFalse(any(accept.values()))
        self.assertEqual(times['dual'], times['within'])
        for method in ('long', *du.CHECKS):
            self.assertEqual(times[method], 4)

    def test_common_drift(self):
        for g in self.data['results'].values():
            for side in 'AB':
                common = g['table'][side+'/both']['quarter']
                self.assertEqual(common['accepted'], 480)
                self.assertGreater(common['kept_misses'], 0)
                self.assertLess(common['interval'], common['time'])

    def test_decision_prefixes(self):
        seed = du.BASES['ports']
        weights = du.pv.pb.pg.pd.pf.weights()
        original = du.pv.pb.pr.decide
        with patch.object(du.pv.pb.pr, 'decide', wraps=original) as spy:
            du.path('ports', seed, weights)
        for call in spy.call_args_list:
            events = call.args[0]
            labels = original(*call.args)
            self.assertEqual(len(labels), 5)
            for i, packet in enumerate(events):
                if 'peaks' in packet:
                    self.assertNotIn('x', packet)
                    calls = original(events[:i+1], *call.args[1:])
                    self.assertEqual(calls, labels[:len(calls)])
                    self.assertTrue(all(p['delivered'] <= packet['delivered'] for p in events[:i]))
