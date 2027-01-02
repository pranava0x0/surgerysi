"""Offline replay of the matched trials and workbench data export."""
from hashlib import sha256
import json
import unittest

import numpy as np

import workbench as b


class Workbench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = json.loads((b.REPORT/'workbench.json').read_text())
        cls.replay = b.run()

    def test_splits(self):
        seen = set()
        for _, start, n in b.SPLITS.values():
            seeds = set(range(start, start+n))
            self.assertTrue(seen.isdisjoint(seeds))
            seen.update(seeds)
        self.assertEqual(self.saved['plan'], sha256((b.REPORT/'workbench-plan.md').read_bytes()).hexdigest())
        self.assertEqual(self.saved['splits'], json.loads(json.dumps(b.SPLITS)))

    def test_matching(self):
        for shape in ('ring', 'ports'):
            raw = b.samples(shape)
            self.assertTrue(np.isfinite(raw).all())
            np.testing.assert_array_equal(raw[:, 0, 0], raw[:, 1, 0])
            np.testing.assert_array_equal(raw[:, 0, 0], raw[:, 2, 0])
            local = b.intervene(raw, 'local')
            np.testing.assert_array_equal(local[:, 0], local[:, 1])
            frozen = b.intervene(raw, 'frozen')
            np.testing.assert_array_equal(frozen[:, 2, 2], raw[:, 0, 2])
            np.testing.assert_array_equal(frozen[:, :, :2], raw[:, :, :2])
            self.assertTrue(np.isnan(b.intervene(raw, 'missing')[:, :, 1:]).all())

    def test_refit(self):
        for key in ('weights', 'cuts'):
            np.testing.assert_allclose(self.saved[key], self.replay[key], atol=1e-8)
        for shape, cases in self.saved['results'].items():
            for case, row in cases.items():
                got = self.replay['results'][shape][case]
                for k in ('calls', 'summary'):
                    self.assertEqual(row[k], got[k])
                for k in ('features', 'logits'):
                    if row[k] is not None:
                        np.testing.assert_allclose(row[k], got[k], atol=2e-8)

    def test_rejection(self):
        for cases in self.saved['results'].values():
            for case, row in cases.items():
                calls = np.asarray(row['calls'])
                self.assertEqual(calls.shape, (7, 100, 3))
                self.assertTrue((calls[0] == 0).all())
                if case == 'local':
                    np.testing.assert_array_equal(calls[:, :, 0], calls[:, :, 1])
                if case == 'missing':
                    self.assertTrue((calls[1:] == -1).all())
                for previous, current in zip(calls[2:], calls[3:]):
                    self.assertTrue(((current == previous) | (current == -1)).all())

    def test_counts_and_grids(self):
        data = b.display(self.saved)
        self.assertEqual(data, (b.ROOT/'docs/workbench-data.js').read_text())
        grids = json.loads(data.split('=', 1)[1].rstrip(';\n'))['grids']
        for shape, cases in self.saved['results'].items():
            for case, row in cases.items():
                for i, (calls, counts) in enumerate(zip(row['calls'], row['summary'])):
                    self.assertEqual(counts['complete'], calls.count([1, 0, 0]))
                    self.assertEqual(counts['issued'], sum(v >= 0 for x in calls for v in x))
                    self.assertEqual(counts['correct'], sum(v == (j == 0) for x in calls for j, v in enumerate(x)))
                    if i >= 2:
                        decoded = [[{'H': -1, 'T': 1, 'N': 0}[x] for x in col]
                                   for col in grids[shape][case][i-2]]
                        np.testing.assert_array_equal(np.array(decoded).T, calls)


if __name__ == '__main__':
    unittest.main()
