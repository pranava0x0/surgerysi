"""AP1 checks on disposable layouts and the numerical receipt."""
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import annular_points as ap
import phantom_margin as pe7

np = ap.np
receipt = json.loads((ROOT/'reports/annular-points-receipt.json').read_text())


class Controls(unittest.TestCase):
    def test_seeds(self):
        ids = set(ap.CHECK) | set(ap.DEV) | set(ap.TEST)
        self.assertEqual(len(ids), 60)
        for p in (pe7.pe4, pe7.pe5, pe7.pe6, pe7):
            self.assertTrue(ids.isdisjoint(set(p.CHECK) | set(p.DEV) | set(p.TEST)))
        hashes = receipt['noise_sha256']
        self.assertEqual(set(map(int, hashes)), set(ap.DEV) | set(ap.TEST))
        self.assertEqual(len(set(hashes.values())), 56)

    def test_matched_chords(self):
        for seed in ap.CHECK:
            singles = {}
            for _, cell, refs, pixels in ap.layout(seed):
                self.assertEqual(pixels.shape, (288, 512, 3))
                if len(refs) == 1:
                    singles[cell] = refs[0], pixels
                else:
                    first, one = singles[cell]
                    self.assertEqual(first, refs[0])
                    self.assertAlmostEqual(math.dist(*refs), cell[0])
                    self.assertTrue(np.array_equal(one[:, :, ::2], pixels[:, :, ::2]))
                    self.assertTrue(np.all(one[:, :, 1] <= pixels[:, :, 1]))
            self.assertEqual(len(singles), 24)

    def test_distance_and_greedy_trap(self):
        self.assertEqual(ap.assign([(0, 0)], [(6, 0)]), (None,))
        self.assertEqual(ap.assign([(0, 0)], [(5.999, 0)]), (0,))
        self.assertEqual(ap.assign([(0, 0), (7, 0)], [(2, 0), (-3, 0)]), (1, 0))
        self.assertEqual(ap.assign([(0, 0), (5, 0)], [(4, 0), (1, 0)]), (1, 0))

    def test_merge_is_not_exact(self):
        row = ap.score([(0, 0), (9, 0)], [(4, 0)])
        self.assertEqual([row[k] for k in ('matches','missed','merge','exact')], [1,1,1,0])
        self.assertEqual(ap.score([(0, 0), (9, 0)], [(0, 0)])['merge'], 0)

    def test_extras(self):
        row = ap.score([(0, 0)], [(1, 0), (-4, 0), (9, 0)])
        self.assertEqual([row[k] for k in ('split','exact','extras','near_extras')], [1,0,2,1])
        self.assertEqual(ap.score([(0, 0)], [])['abstain'], 1)
        self.assertEqual(ap.score([(0, 0), (9, 0)], [(0, 0),(9, 0),(50, 0)])['exact'], 0)

    def test_neutral_image_and_no_count_oracle(self):
        image = np.full((60, 60, 3), 90, dtype=np.uint8)
        self.assertEqual(ap.read(image), dict(fine=[], broad=[]))
        for i in (10, 30, 50):
            image[i-1:i+2, i-1:i+2, 1] = 255
        for points in ap.read(image).values():
            self.assertEqual([p for _, p in points], [(10,10), (30,30), (50,50)])

    def test_non_maximum_suppression(self):
        z = np.zeros((30, 30))
        z[3, 3] = z[3, 4] = z[3, 7] = 12
        self.assertEqual(ap.peaks(z), [(12, (3, 3)), (12, (7, 3))])

    def test_locked_inputs_and_cuts(self):
        for key, path in [('script', Path(ap.__file__)), ('plan', ROOT/'reports/annular-points-plan.md')]:
            self.assertEqual(receipt['meta'][key], ap.digest(path.read_bytes()))
        grid = {r: {int(c): v for c, v in row.items()} for r, row in receipt['dev_exact'].items()}
        self.assertEqual(ap.select(grid), receipt['cutoffs'])
        tied = {r: dict.fromkeys(ap.CUTS, 0) for r in ap.RULES}
        self.assertEqual(set(ap.select(tied).values()), {max(ap.CUTS)})

    def test_every_cell(self):
        cells = receipt['cells']
        self.assertEqual(len(set(tuple(c[k] for k in ('gap','light','cover','kind','reader'))
                                 for c in cells)), 96)
        for c in cells:
            self.assertEqual(c['images'], 40)
            self.assertEqual(c['predictions'], c['matches'] + c['extras'])
            self.assertEqual(c['references'], c['matches'] + c['missed'])
            self.assertEqual(c['exact'] + c['abstain'] + c['other'] +
                             c.get('one', c.get('split')), 40)
            self.assertLessEqual(c.get('merge', 0), c.get('one', 0))
        for rule, summary in receipt['summary'].items():
            for kind in ('pair', 'single'):
                for key, total in summary[kind].items():
                    self.assertAlmostEqual(sum(c[key] for c in cells if c['reader'] == rule
                                               and c['kind'] == kind), total)
            self.assertFalse(summary['passes'])

    def test_paired_interval(self):
        close = np.array(receipt['close_exact_per_layout'])
        self.assertEqual(close.shape, (40, 2))
        self.assertEqual(close.sum(axis=0).tolist(), [220, 117])
        diff = (close[:, 0]-close[:, 1])/12
        self.assertAlmostEqual(receipt['difference_pp'], 100*diff.mean())
        draws = np.random.default_rng(760300).integers(0, 40, (5000, 40))
        np.testing.assert_allclose(receipt['interval_pp'], np.percentile(diff[draws].mean(1)*100, [2.5,97.5]))


if __name__ == '__main__':
    unittest.main()
