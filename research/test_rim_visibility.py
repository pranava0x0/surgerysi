"""Regression and independent controls for static synthetic stereo."""
import json
import unittest
from base64 import b64decode

import numpy as np

import rim_center
import rim_order
import rim_visibility as r


class RimTest(unittest.TestCase):
    def test_receipts(self):
        result, demo = r.run()
        for name, data in [('visibility', result), ('center', rim_center.run()),
                           ('order', rim_order.run())]:
            saved = json.loads((r.REPORT/f'rim-{name}.json').read_text())
            if 'model' in data:
                np.testing.assert_allclose(np.concatenate(data.pop('model')),
                                           np.concatenate(saved.pop('model')), atol=1e-9)
            for key in ('threshold', 'thresholds'):
                if key in data:
                    np.testing.assert_allclose(data.pop(key), saved.pop(key), atol=1e-9)
            self.assertEqual(r.encode(data), r.encode(saved))
        code = (r.ROOT/'docs/rim-visibility-data.js').read_text()
        saved = json.loads(code.split('=', 1)[1].strip()[:-1])
        self.assertAlmostEqual(saved.pop('threshold'), demo.pop('threshold'))
        self.assertEqual(r.encode(demo), r.encode(saved))

    def test_anchors(self):
        data = r.anchor()
        self.assertEqual(data['increased'], [11, 13])
        self.assertEqual(data['median_pp'], [2.70, 2.82])
        self.assertEqual([[sum(v[k]) for k in ('direct', 'split')]
                          for v in data['search'].values()], [[1, 1], [1, 2], [2, 3]])

    def test_projection(self):
        for kind in r.KINDS:
            layout = r.scene(kind, 886002)
            q, d, texture, noise, cx = layout
            x, y = q
            # Rebuild the closest depth per ray by enumeration.
            for case in ('clear', 'shared', 'bias', 'glare'):
                _, images, visible, truth = r.render(layout, case)
                for i, sign in enumerate((-1, 1)):
                    offset = 3 if case == 'shared' or (case == 'bias' and not i) else 0
                    for j, (a, b) in enumerate(q.T):
                        col = a+sign*(truth[j]+offset)
                        candidates = [z for u, z in enumerate(d[b]) if u+sign*(z+offset) == col]
                        ok = max(candidates) == truth[j] and images[i][b, col] != 255
                        self.assertEqual(ok, visible[i, j])

    def test_patch(self):
        rng = np.random.default_rng(313)
        src = rng.integers(0, 220, size=r.X.shape, dtype=np.int16)
        for sign in (-1, 1):
            pred, f, _ = r.match(src, np.roll(src, sign*9, axis=1),
                                 r.scene('ports', 1)[0], sign)
            self.assertTrue(np.all(pred == 9))
            self.assertTrue(np.all(f[:, [0, 2]] == 0))

    def test_selection(self):
        pred = np.array([[8, 7, 9, 8], [8, 9, 10, 12]])
        scores = np.array([[.1, .9, .7, .1], [.2, .8, .7, .5]])
        chosen = r.choose(pred, scores, .5)
        np.testing.assert_array_equal(chosen, [-1, -1, 0, 1])
        counts, errors = r.measure(chosen, pred, scores > .5, np.array([8, 8, 12, 12]))
        self.assertEqual(counts, dict(issued=2, hit=0, wrong=1, unsupported=1,
                                      hidden=2, hidden_calls=1))
        self.assertEqual(len(errors), 1)

    def test_panel_pixels(self):
        raw = (r.ROOT/'docs/rim-visibility-data.js').read_text()
        for kind, cases in json.loads(raw.split('=', 1)[1].strip()[:-1])['surfaces'].items():
            for panel in cases.values():
                q = np.array(panel['points']).T
                src, *targets = [np.frombuffer(b64decode(im), np.uint8).reshape(68, 112)
                                 .astype(np.int16) for im in panel['images']]
                for eye, sign in enumerate((-1, 1)):
                    d, _, costs = r.match(src, targets[eye], q, sign)
                    self.assertEqual(d.tolist(), panel['pred'][eye])
                    self.assertEqual(costs.tolist(), panel['costs'][eye])

    def test_pair_order(self):
        truth = np.repeat([11, 8, 7, 12], 8)
        ok = np.ones(32, bool)
        for kind in r.KINDS:
            counts = rim_order.compare(kind, truth+3, ok, truth, 2)
            self.assertEqual(counts['hit'], 16)
            counts = rim_order.compare(kind, 20-truth, ok, truth, 2)
            self.assertEqual(counts['wrong'], 16)
            self.assertEqual(rim_order.compare(kind, truth, ok, truth, 5)['held'], 16)
            self.assertEqual(rim_order.compare(kind, truth, ~ok, truth, 2)['unsupported'], 16)

    def test_outcome_partitions(self):
        for name in ('visibility', 'center', 'order'):
            saved = json.loads((r.REPORT/f'rim-{name}.json').read_text())
            for cases in saved['surfaces'].values():
                for result in cases.values():
                    for method, layouts in result['layouts'].items():
                        self.assertEqual(len(layouts), 32)
                        for row in layouts:
                            n = row['hit']+row['wrong']+row['unsupported']
                            if name == 'order':
                                self.assertEqual(n+row['held'], 16)
                            else:
                                self.assertEqual(n, row['issued'])
                                self.assertLessEqual(row['hidden_calls'], row['unsupported'])
                                self.assertLessEqual(n, 32)
                        for field in layouts[0]:
                            self.assertEqual(sum(v[field] for v in layouts),
                                             result['totals'][method][field])


if __name__ == '__main__':
    unittest.main()
