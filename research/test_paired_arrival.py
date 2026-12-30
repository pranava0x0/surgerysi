"""PV10. Check causal inputs, held-out evaluation and displayed receipts."""
import hashlib
import json
import unittest

import paired_arrival as pa


class ArrivalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pa.ROOT/'reports/paired-arrival.json').read_text())
        data = (pa.ROOT/'docs/paired-arrival-data.js').read_text()
        cls.browser = json.loads(data.split(' = ', 1)[1].strip().rstrip(';'))

    def test_plans_and_splits(self):
        plan = (pa.ROOT/'reports/paired-arrival-plan.md').read_bytes()
        self.assertEqual(hashlib.sha256(plan).hexdigest(), pa.PLAN)
        seen = set()
        for base in pa.BASES.values():
            for start, n in ((0, pa.FIT), (1000, pa.N), (2000, 5)):
                group = set(range(base+start, base+start+n))
                self.assertFalse(group & seen)
                seen.update(group)

    def test_regeneration(self):
        report, demos = pa.run()
        self.assertEqual(report, self.report)
        self.assertEqual(self.browser, dict(**report, demos=demos))

    def test_training_equations(self):
        xs, ys = pa.training()
        self.assertEqual(len(xs), 2*64*4*2)
        w = pa.ridge(xs, ys)
        residual = [sum(a*b for a, b in zip([1]+x, w))-y for x, y in zip(xs, ys)]
        self.assertAlmostEqual(sum(residual), 0, places=7)
        for v, col in zip(w[1:], zip(*xs)):
            self.assertAlmostEqual(sum(r*x for r, x in zip(residual, col))+10*v, 0, places=7)
        self.assertEqual(pa.scan.pv.rounded(w), self.report['weights']['fit'])

    def test_delivery_cutoff(self):
        for kind, base in pa.BASES.items():
            frames = pa.packets(kind, base+2000)
            for i in range(3, 7):
                prompt, target = pa.receive(frames, i, 'prompt')
                late, same = pa.receive(frames, i, 'late')
                self.assertIs(target, same)
                self.assertEqual(prompt[0:3], late[1:])
                self.assertEqual([(o['slot'], o['side']) for o in prompt],
                                 [(i-2, 1), (i-1, 0), (i-1, 1), (i, 0)])
                self.assertEqual((late[0]['slot'], late[0]['side']), (i-2, 0))
                self.assertAlmostEqual(target['delivered']-frames[2*i]['delivered'], 1.5)
                # A delayed or future packet cannot even be decoded here.
                for schedule, history in [('prompt', prompt), ('late', late)]:
                    blocked = [dict(f, strip=None, image=None) if j > 2*i+1 or
                               (schedule == 'late' and j == 2*i) else f for j, f in enumerate(frames)]
                    self.assertEqual(pa.receive(blocked, i, schedule), (history, target))
                    d = pa.predict(history, pa.image_pair(target, 'glare', -1), self.report['weights'])
                    left, right = [pa.choose(d, x)[0] for x in (-20, 100)]
                    self.assertNotEqual(left.pop('offline'), right.pop('offline'))
                    self.assertEqual(left, right)

    def test_peak_and_strip_controls(self):
        for kind, base in pa.BASES.items():
            for seed in range(base+2000, base+2005):
                for warp in (False, True):
                    frames = pa.packets(kind, seed, warp)
                    for i in range(3, 7):
                        prior, f = pa.receive(frames, i, 'prompt')
                        truth = pa.observe(f)
                        for sign in (-1, 1):
                            raw = pa.image_pair(f, 'glare', sign)
                            for case in pa.CASES:
                                image, stamp, strip = pa.image_pair(f, case, sign)
                                y, choices = pa.peaks(image)
                                expected = [truth['x']]
                                if case != 'single':
                                    expected.append(truth['x']+sign*(10 if case == 'wide' else 6))
                                self.assertEqual([p for p, _ in choices], sorted(expected))
                                self.assertEqual(y, f['image'].index(max(f['image']))//80)
                                self.assertLess(max(image), 255)
                                if case not in ('single', 'equal', 'wide'):
                                    self.assertEqual(image, raw[0])
                                diff = 2 if case in ('jump', 'copied', 'both') else 0
                                self.assertEqual(stamp-f['stamp'], diff)
                                self.assertAlmostEqual(pa.clock(strip, y)-truth['row'], 0 if case == 'jump' else diff)

    def test_independent_demo(self):
        w = self.report['weights']['fit']
        for cells in self.browser['demos'].values():
            for key, d in cells.items():
                # Re-extract peaks by suppressing columns across the whole image.
                pixels = d['pixels']
                found = []
                while pixels and len(found) < len(d['choices']):
                    i, v = max(pixels, key=lambda item: item[1])
                    found.append([i % 104-12, v])
                    pixels = [(k, value) for k, value in pixels if abs(k % 104-i % 104) >= 4]
                self.assertEqual(sorted(found), d['choices'])
                p = d['prior']
                ratio = lambda x: max(.75, min(x, 3))
                h = ratio(d['row']-p[-1]['row'])
                predicted = p[-1]['x']+w[0]
                for i, (a, b) in enumerate(zip(p, p[1:])):
                    predicted += (w[i+1]+w[i+4]*h)*(b['x']-a['x'])*h/ratio(b['row']-a['row'])
                self.assertAlmostEqual(predicted, d['forecasts']['fit'], places=5)
                self.assertEqual(min(found, key=lambda c: (abs(predicted-c[0]), c[0]))[0], d['calls']['fit'])
                if key.startswith('prompt/'):
                    alt = cells[key.replace('prompt/', 'late/')]
                    for name in ('pixels', 'choices', 'stamp', 'row', 'truth', 'deadline', 'offline'):
                        self.assertEqual(d[name], alt[name])

    def test_paired_accounting(self):
        for g in self.report['results'].values():
            for s in pa.SCHEDULES:
                table = g['table']
                self.assertEqual(sum(r['n'] for r in g['splits'].values()), pa.N)
                for m in pa.METHODS:
                    ref = table[s+'/glare'][m]
                    self.assertEqual([sum(r[s][m][i] for r in g['splits'].values()) for i in range(3)], ref)
                    self.assertEqual(table[s+'/single'][m][0], pa.N)
                    if m != 'stamp':
                        self.assertEqual(table[s+'/jump'][m], ref)
                    if m != 'bright':
                        self.assertEqual(table[s+'/equal'][m], ref)
                for c in pa.CASES:
                    self.assertEqual(table['prompt/'+c]['offline'], table['late/'+c]['offline'])
                    for m, (both, matches, ties) in table[s+'/'+c].items():
                        self.assertTrue(0 <= ties <= pa.N*2)
                        if c == 'single':
                            self.assertEqual((matches, ties), (pa.N, 0))
                        elif m == 'bright' and c != 'equal':
                            self.assertEqual((both, matches, ties), (0, 0, 0))
                        else:
                            # A fixed forecast must pick the original on at least one side.
                            self.assertEqual(matches, pa.N+both)

    def test_report(self):
        text = (pa.ROOT/'reports/paired-arrival.md').read_text()
        rows = [[c.strip() for c in line.strip('|').split('|')]
                for line in text.splitlines() if line.startswith('| ')]
        self.assertEqual(len(rows), 57)
        data = self.report['results']
        kinds = {'Ring': 'ring', 'Inlet': 'ports'}
        schedule = {'On time': 'prompt', 'Late': 'late'}
        conditions = {'One peak': 'single', 'Brighter': 'glare', 'Equal': 'equal', 'Wide': 'wide',
                      'Stamp jump': 'jump', 'Strip jump': 'copied', 'Distortion': 'warp',
                      'Jump + distortion': 'both'}
        self.assertEqual(len({tuple(r[:3]) for r in rows[1:33]+rows[34:42]}), 40)
        for point, delivery, case, *counts in rows[1:33]:
            r = data[kinds[point]]['table'][schedule[delivery]+'/'+conditions[case]]
            self.assertEqual(list(map(int, counts)), [r[m][0] for m in pa.METHODS])
        for point, delivery, turn, n, *counts in rows[34:42]:
            r = data[kinds[point]]['splits'][{'Reversal': 'turn', 'Other': 'steady'}[turn]]
            self.assertEqual(int(n), r['n'])
            self.assertEqual(list(map(int, counts)), [r[schedule[delivery]][m][0] for m in pa.METHODS])
        keys = [s+'_'+m for s in pa.SCHEDULES for m in ('nearest', 'row', 'shuffle', 'offline')]
        keys += ['glare', 'wide', 'jump_stamp', 'copied_row', 'copied_fit', 'warp_fit']
        for row, key in zip(rows[43:], keys):
            self.assertEqual(row[1:], ['%.2f [%.2f, %.2f]' % tuple(data[k]['contrasts'][key])
                                       for k in ('ring', 'ports')])
