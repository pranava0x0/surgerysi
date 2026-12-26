"""Post-review metadata and numerical regressions, without inference or network."""
import math
import unittest
import specialty_checks as checks


class Review(unittest.TestCase):
    def test_split_required(self):
        self.assertEqual(checks.metadata(), ({"Validation": (12, 7, 41, 1413),
                                              "Test": (20, 4, 14, 147)}, 32, 56, 45))

    def test_near_tie_rule(self):
        # A strict winner in the archive becomes an abstention under the proposed rule.
        cols = [[1 + 5e-10]*5, [1.0]*5, [2.0]*5, [3.0]*5]
        self.assertEqual(checks.mf.decode([sum(v) for v in cols]), (1, 0))
        self.assertEqual(checks.next_tie(cols), (0, True))
        cols[0] = [1 + 2e-9]*5
        self.assertEqual(checks.next_tie(cols), (1, False))
        self.assertEqual(checks.next_tie([[1e-9], [0]]), (0, True))
        self.assertEqual(checks.next_tie([[math.nextafter(1e-9, math.inf)], [0]]), (1, False))
        with self.assertRaises(ValueError):
            checks.next_tie([[float("nan")], [1]])

    def test_unmatched_slot_and_stable_sum(self):
        c = checks.sensitivity()
        self.assertEqual((c["forced"], c["oracle"], c["n"]), (140, 0, 768))
        for method, count, hits in (("fixed", 420, 524), ("symmetry", 406, 539)):
            for rule in ("fsum", "next"):
                self.assertEqual(c[method, "five", rule, "tie"], count)
                self.assertEqual(c[method, "five", rule, "hit"], hits)
