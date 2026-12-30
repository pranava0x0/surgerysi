import json
import unittest
from unittest.mock import patch

import paired_anchor as pa


def report_rows(data):
    primary, history, events = [], [], []
    for kind, study in data['results'].items():
        name = 'ring' if kind == 'ring' else 'inlet'
        effects = study['effects']

        def fmt(keys):
            return ' | '.join('%.3f [%.3f, %.3f]' % tuple(effects[k]) for k in keys)+' |'

        for side in 'AB':
            label = '| '+name+' | '+side+' | '
            primary.append(label+fmt(side+'/'+case+'/time' for case in ('drift', 'step_only', 'copied')))
            history.append(label+fmt(side+'/'+case+'/'+metric for case in ('drift', 'single')
                                     for metric in ('interval', 'hits')))
        events.append('| '+name+' | '+fmt(['single/probe', 'persistent/probe']))
    return primary, history, events


class Anchor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (pa.ROOT/'reports/paired-anchor.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_reproduction(self):
        self.assertEqual(pa.run(), self.data)
        self.assertEqual((pa.ROOT/'docs/paired-anchor-data.js').read_text(), 'const anchorStudy = '+self.raw+';\n')

    def test_report(self):
        lines = (pa.ROOT/'reports/paired-anchor.md').read_text().splitlines()
        self.assertEqual(sum(report_rows(self.data), []), [s for s in lines if s.startswith(('| ring', '| inlet'))])

    def test_affine_and_outlier(self):
        clean = [(x, x*.95+.3) for x in range(8)]
        for m in ('line', 'median'):
            self.assertAlmostEqual(pa.convert(20, pa.fit(clean)[m]), 19.3)
        clean[3] = (3, 4.15)
        self.assertAlmostEqual(pa.convert(20, pa.fit(clean)['median']), 19.3)
        self.assertNotAlmostEqual(pa.convert(20, pa.fit(clean)['line']), 19.3)

    def test_no_future_pairs(self):
        pairs, probes = pa.events(pa.BASES['ring'], 'drift')
        current = pa.calibration(pairs)
        with patch.object(pa, 'fit', wraps=pa.fit) as spy:
            self.assertEqual(current(0)['median'], (1, 0))
            at = current(pairs[0][0])
            self.assertEqual(at['median'], at['offset'])
            self.assertEqual(spy.call_args.args[0], [pairs[0][1:]])
            for deadline, _, _ in probes:
                self.assertEqual(current(deadline), pa.calibration([p for p in pairs if p[0] <= deadline])(deadline))
        self.assertEqual(current(0)['line'], (1, 0))

    def test_withheld_events(self):
        for base in pa.BASES.values():
            pairs, probes = pa.events(base, 'drift')
            self.assertEqual((len(pairs), len(probes)), (8, 5))
            self.assertTrue(set(x for _, x, _ in probes).isdisjoint(x for _, x, _ in pairs))
            for case in ('late', 'early', 'absent', 'single', 'copied', 'persistent'):
                self.assertEqual(pa.events(base, case)[1], probes)
            self.assertEqual(len(pa.events(base, 'early')[0]), 2)
            self.assertEqual(len(pa.events(base, 'absent')[0]), 0)

    def test_decision_prefixes(self):
        seed = pa.BASES['ports']
        weights = pa.pg.pd.pf.weights()
        original = pa.track
        with patch.object(pa, 'track', wraps=original) as spy:
            pa.path('ports', seed, weights)
        for call in spy.call_args_list:
            queue, current, method, w, truth = call.args
            if method != 'truth':
                self.assertIsNone(truth)
            calls = original(*call.args)
            self.assertEqual(len(calls), 5)
            for i, p in enumerate(queue):
                if 'peaks' in p:
                    self.assertNotIn('x', p)
                    prefix = original(queue[:i+1], current, method, w, truth)
                    self.assertEqual(prefix, calls[:len(prefix)])
                    self.assertTrue(all(r['delivered'] <= p['delivered'] for r in queue[:i]))

    def test_metrics(self):
        for study in self.data['results'].values():
            for key, cell in study['table'].items():
                self.assertEqual(cell['median']['frames'], cell['reapply']['frames'])
                for m in cell.values():
                    self.assertAlmostEqual(sum(m['frames'])/5, m['time'])
                    self.assertAlmostEqual(sum(m['gaps'])/5, m['interval'])
                if key.endswith('/absent'):
                    for m in (*pa.READERS, 'reapply'):
                        self.assertEqual(cell[m], cell['raw'])
                if key.endswith('/clear'):
                    self.assertTrue(all(row['hits'] == 480 for row in cell.values()))
                if key.endswith('/no_step'):
                    self.assertEqual(cell['raw'], study['table'][key[0]+'/drift']['raw'])
