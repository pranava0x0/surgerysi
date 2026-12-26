import unittest
import landmark_return as lr


class ReturnTests(unittest.TestCase):
    def test_pairs_and_denominators(self):
        for cell in lr.CELLS:
            visible = 0
            for seed in lr.SEEDS:
                a, b = [list(lr.episode(seed, *cell, flag)) for flag in (True, False)]
                n = 3 if seed % 2 else 7
                self.assertEqual(a[:n], b[:n])
                self.assertEqual(len(a), len(b))
                self.assertEqual(len(b), 12)
                self.assertTrue(all(len(p) == 2 and j is None for _, p, j in b))
                self.assertTrue(all(len(p) == 2 and j in (0, 1) for _, p, j in a[n:]))
                visible += len(a) - n
            self.assertEqual(visible, 112)

    def test_controls(self):
        for d in (False, True):
            self.assertEqual(lr.evaluate(False, d, False), lr.evaluate(False, d, True))
            self.assertEqual(lr.evaluate(False, d, True), lr.evaluate(True, d, True))
        for cell in lr.CELLS:
            for corrected in (False, True):
                self.assertEqual(lr.evaluate(*cell, corrected)[0]["calls"], 84)
        with self.assertRaises(ValueError):
            lr.matched_cutoff([0]*112)

    def test_first_call_and_miss(self):
        rows = [(1, 0, None), (1, 0, 1), (5, 1, 1), (2, 0, 0)]
        self.assertEqual(lr.score(rows, 2), dict(false=1, absent=1, calls=2, wrong=1,
                                               first=False, delay=2))
        self.assertIsNone(lr.score(rows, 1)["delay"])
        self.assertIsNone(lr.score(rows[:1], 1)["first"])
        self.assertEqual(lr.score(rows, 0)["calls"], 0)

    def test_absence_extremes(self):
        for back in (True, False):
            for seed in lr.SEEDS:
                rows = [(*lr.read(delta, p, True), key)
                        for delta, p, key in lr.episode(seed, True, True, back)]
                for limit, take in ((-1, 0), (float("inf"), 1)):
                    r = lr.score(rows, limit)
                    self.assertEqual(r["false"], take*r["absent"])
                    self.assertEqual(r["calls"], take*(12-r["absent"]))
                    if not back:
                        self.assertIsNone(r["delay"])

    def test_primary_counts(self):
        a, b = [lr.evaluate(True, True, flag)[0] for flag in (False, True)]
        self.assertEqual([(r["by_third"], r["wrong"], r["missed"], r["never"], r["affected"])
                          for r in (a, b)], [(4, 69, 12, 161, 16), (10, 24, 0, 98, 16)])
