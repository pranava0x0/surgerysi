"""Run with python3 -B research/test_surgical_expansion_controls.py -v."""
import itertools
import unittest
from collections import Counter
from fractions import Fraction

import surgical_expansion_controls as controls


class ExpansionTests(unittest.TestCase):
    def test_margins(self):
        self.assertEqual(controls.residuals(controls.PAPER), ((0,) * 4, (0,) * 8))
        self.assertEqual(controls.residuals(controls.PAGE),
                         ((5, 9, 20, 7), (0, 10, 17, 0, 0, 0, 0, 0)))
        self.assertEqual(controls.residuals(controls.MASKS),
                         ((0,) * 9 + (-50,), (0, 50, 0, 0)))
        self.assertEqual(sum(r[1] for r in controls.MASKS[:-1]), 1177)
        self.assertEqual(sum(controls.PHASES), 429494)
        self.assertEqual(controls.PHASES.index(max(controls.PHASES)), 9)
        with self.assertRaises(ValueError):
            controls.residuals(((1, 1), (1,)))

    def test_key_order(self):
        keys = [("001", 0), ("002", 0), ("010", 0)]
        self.assertEqual(controls.positional_mismatches(keys, sorted(keys)), 0)
        bare = [(k.lstrip("0"), t) for k, t in keys]
        self.assertEqual(controls.positional_mismatches(bare, sorted(bare)), 2)
        # A within-role permutation preserves every class count.
        labels = ["left", "right", "static"]
        self.assertEqual(Counter(labels), Counter(labels[::-1]))
        self.assertNotEqual(dict(zip(keys, labels)), dict(zip(keys, labels[::-1])))
        self.assertEqual(controls.positional_mismatches(keys, keys[::-1]), 2)
        frames = [("a", 1), ("a", 2), ("b", 1)]
        self.assertEqual(controls.positional_mismatches(frames, [frames[1], frames[0],
                                                                  frames[2]]), 2)

    def test_key_rejection(self):
        keys = [("a", 0), ("b", 0)]
        for other in ([], keys[:1], keys[:1] * 2, [("a", 0), ("c", 0)],
                      [("a", 0), ("", 0)], [("a", None), ("b", 0)]):
            with self.assertRaises(ValueError):
                controls.positional_mismatches(keys, other)

    def test_bad_shapes_even_when_both_inputs_match(self):
        for invalid in ("abc", ["abc"], [" "], [("  ",)], [(" x", 1)],
                        [("x\t",)], [("x", " ")], [("x", True)], [("x", -1)],
                        [("x", 1.0)], [("x", 1, 2)], [("x",), ("y", 1)],
                        [(None,)], [[]], [()], [(1,)], [("x", [])], None):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                controls.positional_mismatches(invalid, invalid)
        self.assertEqual(controls.positional_mismatches([("x",)], [("x",)]), 0)

    def test_random_slot_formula_by_exhaustion(self):
        roles = set(itertools.permutations("TTTVEE"))
        # Two independent runs of 3 windows each. No edge across the cut.
        observed = Counter()
        for order in roles:
            for i in (0, 1, 3, 4):
                observed[frozenset(order[i:i+2])] += 1
        means = tuple(Fraction(observed[frozenset(k)], len(roles))
                      for k in ("TV", "TE", "VE"))
        self.assertEqual(controls.expected_crossings(4, (3, 1, 2)), means)

    def test_grouped_and_fragmented(self):
        self.assertEqual(controls.crossing_count(["TTT", "V", "EE"]), 0)
        self.assertEqual(controls.crossing_count(["TET", "V", "TE"]), 3)
        self.assertEqual(controls.expected_crossings(0, (3, 1, 2)), (0, 0, 0))
        with self.assertRaises(ValueError):
            controls.expected_crossings(6, (3, 1, 2))

    def test_calibration(self):
        total, kept, hits, error, ece, brier = controls.score(controls.TOY, 90)
        self.assertEqual((total, kept, hits, ece, brier), (200, 100, 90, 0, .09))
        self.assertAlmostEqual(error, .1)
        self.assertEqual(controls.score(controls.TOY, 0)[4:], (0, .1692))
        group_b = [r for r in controls.TOY if r[0] == "B"]
        self.assertEqual(controls.score(group_b, 80), (100, 10, 0, 1, .9, .81))
        # Identical calibration and coverage in both groups as a null.
        for group in ("A", "B"):
            self.assertEqual(controls.score([(group, 90, 10, 9)], 80)[4:], (0, .09))

    def test_empty_and_invalid_scores(self):
        self.assertEqual(controls.score(controls.TOY, 91), (200, 0, 0, None, None, None))
        for rows in ([], [("A", 105, 10, 9)], [("A", 80, 9, 10)]):
            with self.assertRaises(ValueError):
                controls.score(rows, 80)


if __name__ == "__main__":
    unittest.main()
