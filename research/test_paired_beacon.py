import json
import unittest

import paired_beacon as pb


class BeaconTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pb.ROOT/'reports/paired-beacon.json').read_text())
        cls.weights = pb.pg.pd.pf.weights()

    def test_replay(self):
        self.assertEqual(pb.run(), self.report)
        script = (pb.ROOT/'docs/paired-beacon-data.js').read_text()
        self.assertEqual(script, 'const beaconStudy = '+json.dumps(self.report, separators=(',', ':'))+';\n')

    def test_phase_ambiguity_and_wrap(self):
        for t in (-4.25, -.01, 0, 4.99, 7.5, 23.5):
            for period in (4, 5):
                z = pb.encode(t, period, (0, 0, 0, True))
                for d in (-2, 2):
                    self.assertEqual(pb.candidates(t+d, z, period), (-2, 2) if period == 4 else (d,))
                    pair, v = pb.resolve(t+d, t, z, period)
                    self.assertEqual(pair, None if period == 4 else (d, 0))
                    self.assertEqual(v['agree'], d)
                    self.assertEqual(v['beacon'], None if period == 4 else d)
                    self.assertEqual(pb.candidates(t+3*period, z, period), (0,))

    def test_missing_reference(self):
        z = pb.encode(7, 5, (0, 0, 0, True))
        self.assertIsNone(pb.encode(7, 5, (0, 0, 0, False)))
        for log, samples, trigger, beacon in [(None, z, None, 2), (7, None, 2, None), (None, None, None, None)]:
            pair, choices = pb.resolve(9, log, samples, 5)
            self.assertIsNone(pair)
            self.assertEqual(choices, dict(raw=0, trigger=trigger, beacon=beacon, agree=None))

    def test_shared_offset_and_reference_fault(self):
        correct = pb.encode(10, 5, (0, 0, 0, True))
        faulty = pb.encode(12, 5, (0, 0, 0, True))
        self.assertEqual(pb.resolve(12, 12, correct, 5), ((2, 2), dict(raw=0, trigger=0, beacon=2, agree=None)))
        self.assertEqual(pb.resolve(10, 10, faulty, 5)[0], (-2, -2))
        self.assertEqual(pb.resolve(12, 12, faulty, 5)[0], (0, 0))

    def test_capture_and_deadlines(self):
        for kind, base in pb.BASES.items():
            seed = base+1000
            shifts = [-.5, .5, .5]*3
            frames = pb.render(kind, seed, shifts)
            for side in (0, 1):
                stamps = [f['stamp'] for f in frames[False][side::2]]
                self.assertEqual({b-a for a, b in zip(stamps, stamps[1:])}, {2, 3, 4})
                for f, warped in zip(frames[False], frames[True]):
                    self.assertEqual(f['strip'], warped['strip'])
                    self.assertAlmostEqual(sum(f['strip'])/448, f['stamp'], delta=.12)
                events, _, _ = pb.pg.pd.prepare(frames[False], None, side, 'fixed', 1)
                q = [r for r in pb.pg.queue(events, seed, 'jitter') if r['slot'] < 8 or r['side'] != side]
                self.assertEqual([r['slot'] for r in q if 'peaks' in r], list(range(3, 8)))
                for offsets in ([0]*5, [-2, 0, 2, 0, 2]):
                    calls = pb.pr.decide(q, offsets, [], self.weights)
                    for i, r in enumerate(q):
                        if 'peaks' in r:
                            n = r['slot']-2
                            self.assertEqual(pb.pr.decide(q[:i+1], offsets[:n], [], self.weights), calls[:n])

    def test_accounting(self):
        for result in self.report['results'].values():
            t = result['table']
            for key, r in t.items():
                side, case, period = key.split('/')
                self.assertEqual(r['right']+r['wrong']+r['unresolved'], 480)
                for m in pb.METHODS:
                    v = r[m]
                    self.assertLessEqual(v['false'], v['errors'])
                    self.assertLessEqual(v['errors'], v['accepted'])
                    self.assertLessEqual(v['accepted']-v['errors'], v['exact'])
                    self.assertLessEqual(v['exact'], 480-v['errors'])
                    if case == 'clear':
                        self.assertEqual(v['hits'], 480)
                    if m in ('raw', 'trigger'):
                        self.assertEqual(v, t[side+'/'+case+'/5'][m])
                if case in ('stable', 'trigger', 'beacon', 'warp'):
                    self.assertEqual(r['clean'], r['raw']['hits'])
                if case == 'shared':
                    self.assertEqual(r['trigger']['hits'], r['raw']['hits'])
                if case == 'strip' and period == '4':
                    self.assertEqual(r['beacon']['hits'], r['raw']['hits'])
            for side in 'AB':
                for case, a, b in pb.CONTRASTS:
                    k = side+'/'+case+'/'
                    def hits(rule):
                        return t[k+rule[0]][rule[2:]]['hits']
                    self.assertAlmostEqual(result['effects'][k+a+'-'+b][0], (hits(a)-hits(b))/4.8)

    def test_report(self):
        text = (pb.ROOT/'reports/paired-beacon.md').read_text()
        rows = [[v.strip() for v in s.split('|')[1:-1]] for s in text.splitlines()
                if s.startswith(('| ring', '| ports'))]
        self.assertEqual(len(rows), 84)
        self.assertEqual(len({tuple(r[:4]) for r in rows[4:]}), 80)
        for i, (kind, side, *vals) in enumerate(rows):
            result = self.report['results'][kind]
            if i < 4:
                self.assertEqual(vals, ['%.2f [%.2f, %.2f]' % tuple(v)
                                        for k, v in result['effects'].items() if k.startswith(side+'/')])
                continue
            r = result['table']['/'.join([side]+vals[:2])]
            expected = [r[k] for k in ('right', 'wrong', 'unresolved')]
            self.assertEqual(list(map(int, vals[2:])), expected+[r[m]['hits'] for m in pb.METHODS]+[r['clean']])
