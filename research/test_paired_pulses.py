from itertools import combinations
import json
import random
import unittest
from unittest.mock import patch

import paired_pulses as pp


def report_rows(data):
    primary, recovery, timing, probes = [], [], [], []
    for kind, study in data['results'].items():
        name = 'ring' if kind == 'ring' else 'inlet'

        def fmt(key):
            return '%.5f [%.5f, %.5f]' % tuple(study['effects'][key])

        for side in 'AB':
            label = '| '+name+' | '+side+' | '
            cell = study['table'][side+'/jump']
            scores = ['%d / %.3f / %d' % (cell[m]['exact'], cell[m]['time'], cell[m]['hits'])
                      for m in ('time', 'coded', 'known')]
            primary.append(label+' | '.join(scores)+' |')
            for metric, output in [('exact', recovery), ('time', timing)]:
                values = [fmt(side+'/'+c+'/'+metric) for c in ('loss', 'random', 'jump')]
                output.append(label+' | '.join(values)+' |')
        probes.append('| '+name+' | '+fmt('loss/probe')+' | '+fmt('jump/probe')+' |')
    return primary, recovery, timing, probes


class Pulses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (pp.ROOT/'reports/paired-pulses.json').read_text().strip()
        cls.data = json.loads(cls.raw)

    def test_reproduction(self):
        self.assertEqual(pp.run(), self.data)
        self.assertEqual((pp.ROOT/'docs/paired-pulses-data.js').read_text(), 'const pulseStudy = '+self.raw+';\n')

    def test_report(self):
        lines = (pp.ROOT/'reports/paired-pulses.md').read_text().splitlines()
        self.assertEqual(sum(report_rows(self.data), []), [s for s in lines if s.startswith(('| ring', '| inlet'))])

    def test_training_split(self):
        used = set(pp.TRAIN)
        for base in pp.BASES.values():
            block = range(base, base+pp.N)
            self.assertTrue(used.isdisjoint(block))
            used.update(block)
        with patch.object(pp, 'simulate', wraps=pp.simulate) as sim:
            model = pp.train()
        self.assertEqual([c.args for c in sim.call_args_list], [(i, 'loss') for i in pp.TRAIN])
        self.assertEqual(pp.pa.pv.scan.pv.rounded(model), self.data['model'])

    def test_global_optimum(self):
        rng = random.Random(201)
        self.assertEqual(pp.align([]), ())
        self.assertEqual(pp.align([[], []]), ())
        self.assertEqual(pp.align([[1], [1]]), ((0, 0),))
        for _ in range(30):
            matrix = [[rng.randrange(-3, 5) for _ in range(5)] for _ in range(4)]
            pairs = pp.align(matrix)
            best = max(sum(matrix[i][j] for i, j in zip(a, b)) for n in range(5)
                       for a in combinations(range(4), n) for b in combinations(range(5), n))
            self.assertEqual(best, sum(matrix[i][j] for i, j in pairs))
            self.assertTrue(all(matrix[i][j] > 0 for i, j in pairs))

    def test_deadline_and_hidden_labels(self):
        streams = pp.simulate(pp.BASES['ring'], 'echo')
        weights = self.data['model']['weights']
        current = pp.at_deadline(streams, weights)
        for due in (0, 15, 8, 30, 11):
            prefix = [[p for p in s if p[0] <= due] for s in streams]
            self.assertEqual(current(due), pp.at_deadline(prefix, weights)(due))
            hidden = [[(*p[:3], k) for p in s] for k, s in enumerate(prefix)]
            masked, example = pp.at_deadline(hidden, weights)(due)
            for m in pp.READERS[:-1]:
                self.assertEqual(masked[m], current(due)[0][m])
                self.assertEqual(example['links'][m], current(due)[1]['links'][m])

    def test_controls(self):
        for kind, study in self.data['results'].items():
            for key, rows in study['table'].items():
                side, case = key.split('/')
                self.assertEqual(rows['known']['exact'], 480)
                for m in pp.READERS:
                    row = rows[m]
                    self.assertLessEqual(row['correct'], min(row['inferred'], row['available']))
                    self.assertEqual(row['available'], rows['known']['available'])
                if case == 'clear':
                    self.assertTrue(all(r['hits'] == 480 for r in rows.values()))
                if case in ('clean', 'random'):
                    for m in ('rank', 'fixed', 'time', 'known'):
                        self.assertEqual(rows[m], study['table'][side+'/loss'][m])
                example = self.data['examples'][kind][key]
                for pairs in example['links'].values():
                    for axis in (0, 1):
                        ids = [p[axis] for p in pairs]
                        self.assertEqual(ids, sorted(set(ids)))

    def test_probe_separation(self):
        seed = pp.BASES['ports']
        pairs, probes = pp.pa.events(seed, 'drift')
        weights = self.data['model']['weights']
        tracker = pp.pa.pg.pd.pf.weights()
        normal = pp.path('ports', seed, weights, tracker)
        with patch.object(pp.pa, 'events', return_value=(pairs, [(d, x+5, t) for d, x, t in probes])):
            changed = pp.path('ports', seed, weights, tracker)
        self.assertEqual(normal[0], changed[0])
        self.assertNotEqual(normal[1], changed[1])
