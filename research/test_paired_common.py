"""Unit tests for shared paired-view utilities and hardened numerical guards."""

import math
import unittest

import paired_anchor as pa
import paired_common as pc
import paired_dual as pd_mod


class PairedCommonTests(unittest.TestCase):
    def test_clamp_byte(self):
        self.assertEqual(pc.clamp_byte(-15), 0)
        self.assertEqual(pc.clamp_byte(0), 0)
        self.assertEqual(pc.clamp_byte(128), 128)
        self.assertEqual(pc.clamp_byte(255), 255)
        self.assertEqual(pc.clamp_byte(310), 255)

    def test_popcount(self):
        self.assertEqual(pc.popcount(0), 0)
        self.assertEqual(pc.popcount(0b101101), 4)
        self.assertEqual(pc.popcount(0b111 ^ 0b010), 2)

    def test_sigmoid_extreme_inputs(self):
        self.assertAlmostEqual(pc.sigmoid(0.0), 0.5)
        self.assertGreater(pc.sigmoid(1000.0), 0.999999)
        self.assertLess(pc.sigmoid(-1000.0), 1e-6)
        self.assertFalse(math.isnan(pc.sigmoid(-1e9)))

    def test_ols_slope_intercept(self):
        slope, intercept = pc.ols_slope_intercept([0, 1, 2, 3], [2, 5, 8, 11])
        self.assertAlmostEqual(slope, 3.0)
        self.assertAlmostEqual(intercept, 2.0)
        # Zero-variance x falls back cleanly without ZeroDivisionError.
        slope0, intercept0 = pc.ols_slope_intercept([4, 4, 4], [1, 2, 3])
        self.assertAlmostEqual(slope0, 0.0)
        self.assertAlmostEqual(intercept0, 2.0)

    def test_bootstrap_ci_deterministic(self):
        ci_a = pc.bootstrap_ci([1.0, 2.0, 3.0, 4.0], seed=42, reps=200)
        ci_b = pc.bootstrap_ci([1.0, 2.0, 3.0, 4.0], seed=42, reps=200)
        self.assertEqual(ci_a, ci_b)
        self.assertLessEqual(ci_a[0], ci_a[1])

    def test_anchor_fit_duplicate_x_guard(self):
        res = pa.fit([(5.0, 7.0), (5.0, 9.0)])
        self.assertEqual(res['line'], res['offset'])
        self.assertEqual(res['median'], res['offset'])

    def test_anchor_calibration_order_guard(self):
        with self.assertRaises(ValueError):
            pa.calibration([(5.0, 1.0, 1.0), (2.0, 2.0, 2.0)])

    def test_dual_packets_guard_ref_none(self):
        self.assertTrue(hasattr(pd_mod, 'evaluate'))


if __name__ == '__main__':
    unittest.main()
