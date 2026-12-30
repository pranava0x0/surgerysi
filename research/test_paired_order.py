"""PV4 checks for twin identity, order, training boundaries and browser observations."""
import base64
import hashlib
import json
import unittest

import paired_order as po


class OrderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = (po.ROOT/'docs/paired-order-data.js').read_text()
        cls.browser = json.loads(source.split(' = ', 1)[1].strip().rstrip(';'))
        cls.report = json.loads((po.ROOT/'reports/paired-order.json').read_text())

    def test_exact_regeneration(self):
        plan = (po.ROOT/'reports/paired-order-plan.md').read_bytes()
        self.assertEqual(hashlib.sha256(plan).hexdigest(), po.PLAN)
        weights = po.train()
        self.assertEqual(weights, self.report['weights'])
        receipt, demos = po.run(weights)
        self.assertEqual(receipt, self.report)
        self.assertEqual(self.browser, dict(**receipt, demos=po.pv.rounded(demos), edits=po.pv.rounded(po.PAIRS)))

    def test_split_and_twins(self):
        seen = set()
        for kind, base in po.BASES.items():
            for i in [*po.TRAIN, *po.TEST, *range(2000, 2005)]:
                seed = base+i
                self.assertNotIn(seed, seen)
                seen.add(seed)
                one, two = [po.movie(kind, seed, twin, 'clean') for twin in po.TWINS]
                self.assertEqual(one[0][::6], two[0][::6])
                self.assertEqual(one[1], two[1])
                self.assertNotEqual(one[2], two[2])
                self.assertNotEqual(one[0][1:6], two[0][1:6])
                self.assertEqual(len(set(one[0][1:6])), 5)
                self.assertEqual(len(set(two[0][1:6])), 5)

    def test_isolated_controls(self):
        for kind, base in po.BASES.items():
            for seed in range(base+2000, base+2005):
                info = po.design(seed)
                for twin in po.TWINS:
                    clean, glare, bend = [po.movie(kind, seed, twin, scene)[0] for scene in po.SCENES]
                    self.assertEqual([i for i in range(7) if clean[i] != glare[i]], [info['flash']])
                    self.assertEqual(bend[::6], clean[::6])
                    self.assertEqual(max(glare[info['flash']]), 255)
                    cases = [po.present(clean, info, c) for c in po.CASES]
                    (a, t), (b, u), (c, v), (d, w), (e, z) = cases
                    self.assertEqual(a, b)
                    self.assertEqual(c, d)
                    self.assertEqual(t, v)
                    self.assertEqual(z, t)
                    self.assertEqual(u, w)
                    self.assertEqual(sorted(set(u)), u)
                    self.assertNotEqual(t, u)
                    self.assertEqual(po.exchange(c, info['swap']), a)
                    self.assertEqual([x[6:] for x in c], [x[6:] for x in e])
                    self.assertEqual([x[:6] for x in a], [x[:6] for x in e])

    def test_identity_and_order_accounting(self):
        for result in self.report['results'].values():
            tables = result['tables']
            for scene in po.SCENES:
                self.assertEqual(tables[scene+'/intact'], tables[scene+'/jump'])
                self.assertEqual(tables[scene+'/swap'], tables[scene+'/both'])
                for case in po.CASES:
                    table = tables[scene+'/'+case]
                    self.assertEqual(table['endpoints'], dict(identity=96, twins=0))
                    self.assertEqual(table['known']['order'], 192)
                    self.assertEqual(table['known'], tables[scene+'/intact']['recorded'])
                    for key, counts in table.items():
                        self.assertLessEqual(counts['twins']*2, counts['identity'])
                        self.assertLessEqual(counts['identity'], 96+counts['twins'])
                        if key != 'endpoints':
                            self.assertLessEqual(counts['joint'], min(counts['identity'], counts['order']))
                            self.assertGreaterEqual(counts['joint'], counts['identity']+counts['order']-192)

    def test_independent_browser_decoding(self):
        # Decode the saved rasters and recompute rank and path without the training functions.
        for demo in self.browser['demos'].values():
            for key, trial in demo['examples'].items():
                motion, scene, case = key.split('/')
                order = list(range(7))
                if case in ('swap', 'both', 'repaint'):
                    a, b = self.browser['edits'][demo['swap']]
                    order[a], order[b] = b, a
                points = []
                words = []
                for i, index in enumerate(order):
                    field = base64.b64decode(demo['frames'][motion+'/'+scene][index], validate=True)
                    self.assertEqual(len(field), 80*56)
                    peaks = [(value, j) for j, value in enumerate(field) if value]
                    candidates = []
                    for _, j in sorted(peaks, key=lambda p: -p[0]):
                        xy = [j % 80, j//80]
                        if all(sum((a-b)**2 for a, b in zip(xy, p)) > 4 for p in candidates):
                            candidates.append(xy)
                        if len(candidates) == 2:
                            break
                    points.append(sorted(candidates))
                    words.append(demo['strip'][i if case == 'repaint' else index])
                self.assertEqual(points, trial['points'])
                initial = trial['calls']['recorded']['ids'][0]
                scores = []
                paths = []
                for a, b in self.browser['edits']:
                    slots = list(range(7))
                    slots[a], slots[b] = b, a
                    bits = sum(bin(words[j] ^ demo['words'][i]).count('1') for i, j in enumerate(slots))
                    path = [initial]
                    movement = 0
                    direction = []
                    for i, j in enumerate(slots):
                        x, y = (complex(*p) for p in points[j])
                        axis = x-y
                        direction.append((axis/abs(axis))**2)
                        if i:
                            old = points[slots[i-1]]
                            u, v = (complex(*p) for p in old)
                            costs = [abs(u-x)**2+abs(v-y)**2, abs(u-y)**2+abs(v-x)**2]
                            path.append(path[-1] ^ int(round(costs[1]) < round(costs[0])))
                            movement += min(costs)/(abs(u-v)**2+abs(x-y)**2)
                    curve = sum(abs(w-2*v+u)**2 for u, v, w in zip(direction, direction[1:], direction[2:]))
                    weights = self.report['weights']
                    scores.append(sum(x*w for x, w in zip([bits/3, movement, curve/4, int(a != b)], weights)))
                    paths.append(path)
                winner = scores.index(max(scores))
                self.assertEqual(trial['calls']['model'], dict(edit=winner, ids=paths[winner]))

    def test_published_counts_and_intervals(self):
        text = (po.ROOT/'reports/paired-order.md').read_text()
        tables = text.split('\n|---')
        self.assertEqual(len(tables), 4)
        kinds = {'Ring': 'ring', 'Inlets': 'ports'}
        methods = dict(zip(('Camera only', 'Recorded', 'Optical code', 'Motion', 'Learned', 'True order'),
                           po.METHODS))
        cases = dict(zip(('Intact', 'Jump alone', 'Swap and jump', 'Code added late',
                          'Glare and swap', 'Distortion and swap'),
                         ('clean/intact', 'clean/jump', 'clean/both', 'clean/repaint',
                          'glare/swap', 'bend/swap')))

        def rows(table):
            body = table.split('\n', 1)[1].split('\n\n', 1)[0]
            return [[x.strip() for x in line.split('|')[1:-1]] for line in body.splitlines()]

        for i in (1, 2):
            entries = rows(tables[i])
            self.assertEqual(len(entries), 12)
            self.assertEqual(len({tuple(row[:2]) for row in entries}), 12)
            for name, label, *cells in entries:
                data = self.report['results'][kinds[name]]['tables']
                values = data['clean/swap'][methods[label]] if i == 1 else data[cases[label]]['model']
                self.assertEqual(cells, [str(values.get(k, '—')) for k in ('order', 'identity', 'joint', 'twins')])
        effects = rows(tables[3])
        keys = ['clean/swap/recorded', 'clean/swap/bits', 'clean/swap/smooth', 'clean/intact/model',
                'clean/repaint/model', 'glare/swap/model', 'bend/swap/model']
        self.assertEqual(len(effects), len(keys))
        for (_, ring, ports), key in zip(effects, keys):
            for name, cell in [('ring', ring), ('ports', ports)]:
                values = self.report['results'][name]['effects'][key]
                self.assertEqual(cell.replace('−', '-'), '%.2f [%.2f, %.2f]' % tuple(values))
