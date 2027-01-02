"""Independent reconstruction and negative controls for PV3."""
import hashlib
import json
import math
import unittest

import paired_log as pl


class ExposureTest(unittest.TestCase):
    def test_exact_regeneration(self):
        receipt, demos = pl.run()
        self.assertEqual(receipt, json.loads((pl.ROOT/'reports/paired-log.json').read_text()))
        self.assertEqual(receipt['plan_sha256'],
                         hashlib.sha256((pl.ROOT/'reports/paired-log-plan.md').read_bytes()).hexdigest())
        browser = (pl.ROOT/'docs/paired-log-data.js').read_text().split(' = ', 1)[1]
        self.assertEqual(dict(**receipt, demos=demos), json.loads(browser.strip().rstrip(';')))

    def test_support_and_independence(self):
        seen = set()
        for kind, base in pl.BASES.items():
            for split in pl.pv.SPLITS:
                seen.update(pl.pv.seeds(kind, split))
            pv2 = pl.ps.BASES[kind]
            seen.update(range(pv2, pv2+pl.ps.COUNT))
            seen.update(range(base+1000, base+1005))
        for base in pl.BASES.values():
            for seed in range(base, base+pl.N):
                self.assertNotIn(seed, seen)
                seen.add(seed)
                data = pl.acquisition(seed)
                for key, trace in data['traces'].items():
                    jump, delay = key.split('/')
                    self.assertEqual(trace['clocks']['log'],
                                     data['traces'][jump+'/none']['clocks']['log'])
                    self.assertEqual(trace['words'], data['traces']['0/'+delay]['words'])
                    if delay == 'none':
                        self.assertEqual(trace['clocks']['stale'], trace['clocks']['log'])
                    for c in trace['clocks'].values():
                        self.assertEqual(c['times'], sorted(set(c['times'])))
                        self.assertLess(c['times'][0], min(pl.TICKS))
                        self.assertGreaterEqual(c['times'][-1], max(pl.TICKS))

    def test_negative_jump_with_delayed_receiver(self):
        times = list(range(4, 45, 4))
        ref = [t % 8 for t in range(64)]
        for onset in pl.STARTS:
            stamps = times[:onset]+[t-2 for t in times[onset:]]
            words = [ref[t] for t in stamps]
            trial = pl.read(stamps, ref, words, times, stamps)
            for name in ('pulse', 'stale'):
                self.assertEqual(trial[name], dict(times=stamps, tie=False))
            self.assertEqual(trial['log'], dict(times=times, tie=False))
            # With the same observed words and stamps, an accurate clock can
            # produce the exact same pulse decision.
            other = pl.read(stamps, ref, words, stamps, stamps)
            self.assertEqual(trial['pulse'], other['pulse'])
            self.assertNotEqual(trial['log'], other['log'])

    def test_uninformative_channels(self):
        stamps = list(range(4, 45, 4))
        flat = [0]*11
        trial = pl.read(stamps, [0]*64, flat, [None]*11, [None]*11)
        for name in ('pulse', 'log', 'stale'):
            self.assertEqual(trial[name], dict(times=stamps, tie=True))

    def test_pixel_controls(self):
        for kind, base in pl.BASES.items():
            for seed in range(base+1000, base+1005):
                frames = pl.frames(kind, seed, pl.acquisition(seed)['times'])
                self.assertEqual([f[0] for f in frames['shared']], [f[0] for f in frames['stationary']])
                for name in ('stationary', 'glare', 'dim'):
                    self.assertEqual([f[1] for f in frames['clean']], [f[1] for f in frames[name]])
                self.assertEqual(sum(a != b for a, b in zip(frames['glare'], frames['dim'])), 1)
                for a, b in zip(frames['glare'], frames['dim']):
                    self.assertEqual(a[0].index(max(a[0])), b[0].index(max(b[0])))
                    if a != b:
                        self.assertEqual((max(a[0]), max(b[0])), (255, 240))

    def test_reconstruct_browser_decisions(self):
        browser = (pl.ROOT/'docs/paired-log-data.js').read_text().split(' = ', 1)[1]
        for kind, demo in json.loads(browser.strip().rstrip(';'))['demos'].items():
            expected = pl.parent(kind, demo['seed'])
            for key, row in demo['traces'].items():
                stamps = row['clocks']['recorded']['times']
                candidates = [stamps]+[stamps[:i]+[s+d for s in stamps[i:]]
                                       for d in (-2, 2) for i in range(3, 8) if stamps[i]+d > stamps[i-1]]
                for name, values in [('pulse', row['words']), ('log', demo['log']), ('stale', row['stale'])]:
                    costs = []
                    for times in candidates:
                        if name == 'pulse':
                            costs.append(sum(bin(demo['ref'][t] ^ x).count('1') for t, x in zip(times, values)))
                        else:
                            costs.append(sum(abs(t-x) for t, x in zip(times, values) if x is not None))
                    winners = [c for c, cost in zip(candidates, costs) if cost == min(costs)]
                    fitted = winners[0] if len(winners) == 1 else stamps
                    self.assertEqual(row['clocks'][name], dict(times=fitted, tie=len(winners) != 1))
                    for scene, points in demo['points'].items():
                        errors = []
                        for tick, label in enumerate(demo['truth'], 8):
                            k = next(i for i, t in enumerate(fitted) if t >= tick)
                            u, v = fitted[k-1:k+1]
                            a, b = (p['local'] for p in points[k-1:k+1])
                            point = [((v-tick)*x+(tick-u)*y)/(v-u) for x, y in zip(a, b)]
                            errors.append(math.dist(label, point))
                        self.assertAlmostEqual(sum(errors)/24, expected[key]['spatial'][scene][name]['error'])

    def test_report_tables(self):
        results = json.loads((pl.ROOT/'reports/paired-log.json').read_text())['results']
        tables = (pl.ROOT/'reports/paired-log.md').read_text().split('\n|---')
        self.assertEqual(len(tables), 4)

        def rows(table):
            body = table.split('\n', 1)[1].split('\n\n', 1)[0]
            return [[v.strip().replace('−', '-') for v in line.split('|')[1:-1]]
                    for line in body.splitlines()]

        kinds = {'Ring': 'ring', 'Inlets': 'ports'}
        delays = {'Matched': 'same', 'None': 'none', 'Independent draw': 'separate'}
        scenes = {'Clean': 'clean', 'Both bend': 'shared', 'Only target bends': 'stationary',
                  'Glare at 255': 'glare', 'Glare at 240': 'dim'}
        clocks, motion, contrasts = map(rows, tables[1:])
        self.assertEqual((len(clocks), len(motion), len(contrasts)), (18, 10, 7))
        self.assertEqual(len({tuple(row[:3]) for row in clocks}), 18)
        self.assertEqual(len({tuple(row[:2]) for row in motion}), 10)
        for name, jump, delay, *cells in clocks:
            test = results[kinds[name]]['tests'][f'{int(jump)}/{delays[delay]}']
            stats = [test['timing'][method] for method in ('pulse', 'log', 'stale')]
            counts = [f"{x['exact']} ({x['ties']})" for x in stats]
            means = [format(test['errors']['clean'][k], '.2f') for k in ('recorded', 'pulse', 'log')]
            self.assertEqual(cells, counts+means)
        for name, image, *cells in motion:
            result, scene = results[kinds[name]], scenes[image]
            errors = result['tests']['0/none']['errors'][scene]
            counts = result['coverage'][scene]
            self.assertEqual(cells, [format(errors['raw'], '.2f'), format(errors['known'], '.2f'),
                                     str(counts['kept']), str(counts['misses'])])
        keys = ('2/none/pulse', '0/same/pulse', '-2/same/pulse', '0/same/stale',
                'shared', 'stationary', 'misses')
        for row, key in zip(contrasts, keys):
            self.assertEqual(row[1:], ['%.2f [%.2f, %.2f]' % tuple(results[k]['effects'][key])
                                       for k in ('ring', 'ports')])
