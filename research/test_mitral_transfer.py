"""Offline integrity and negative controls for MT1."""
import hashlib
import subprocess
import sys
import unittest
from fractions import Fraction as Q

import mitral_transfer as mt


class MitralTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = mt.INPUT.read_bytes()
        cls.results = mt.audit(cls.raw)['metrics']

    def test_cli_replays_frozen_bytes(self):
        report = (mt.ROOT/'reports/mitral-transfer-receipt.json').read_bytes()
        self.assertEqual(hashlib.sha256(report).hexdigest(),
                         'f01ac47e30962f119afe4728f6ca3783ec8743028755c70fbf1c7aa4b4777cd7')
        self.assertEqual(subprocess.check_output([sys.executable, '-B', mt.__file__]), report)

    def test_labels_and_digest(self):
        for broken in (self.raw.replace(b'v1,f2', b'v1,f1'), self.raw.replace(b'f4', b'f5'),
                       self.raw.replace(b'real,', b'other,'), self.raw[:self.raw.rfind(b'v2,')]):
            with self.assertRaises(ValueError):
                mt.read(broken)
        with self.assertRaisesRegex(ValueError, 'digest'):
            mt.audit(self.raw.replace(b'0.4540', b'0.4541'))

    def test_missing_harmonic_factor_rejected(self):
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            mt.read(self.raw.replace(b'0.4540', b'0.2270'))
        with self.assertRaises(ValueError):
            mt.read(self.raw.replace(b'67.83', b'6783'))

    def test_equal_weights_and_duality(self):
        p, r = Q(2, 3), Q(1, 3)
        self.assertEqual(mt.score(p, r, 1), Q(4, 9))
        self.assertEqual(mt.score(p, r, 2), mt.score(r, p, Q(1, 2)))
        self.assertGreater(mt.score(p, r, Q(1, 2)), mt.score(p, r, 2))

    def test_identical_rows_and_order(self):
        rows = mt.read(self.raw)
        for beta in mt.METRICS.values():
            self.assertEqual(mt.contrast(rows['v1'], rows['v1'], beta)['by_column'], [0]*4)
        rev = dict(reversed(list(rows['v2'].items())))
        self.assertEqual(mt.contrast(rev, rows['v1'], 1)['by_column'],
                         [0.0436, 0.0316, -0.0297, -0.0202])

    def test_real_only_control_and_fusion(self):
        c = self.results['F1']['comparisons']
        self.assertEqual(c['cycle_minus_real']['mean'], -0.01045)
        self.assertEqual(c['cycle_minus_real']['omit_each'][0], 0.0292)
        self.assertEqual(c['v1_minus_real']['mean'], 0.05175)
        self.assertEqual(c['v2_minus_real']['mean'], 0.058075)
        self.assertGreater(min(c['v2_minus_real']['by_column']), 0)

    def test_rounding_vs_column_sensitivity(self):
        for name, direction, wins in [('F0.5', -1, 0), ('F1', 1, 2), ('F2', 1, 2)]:
            diff = self.results[name]['comparisons']['v2_minus_v1']
            lo, hi = diff['rounding_bounds']
            self.assertTrue(lo < diff['mean'] < hi)
            self.assertTrue(lo*direction > 0 and hi*direction > 0)
            self.assertEqual(sum(d > 0 for d in diff['by_column']), wins)
            self.assertEqual(sum(d*direction < 0 for d in diff['omit_each']),
                             2 if name == 'F1' else 0)
