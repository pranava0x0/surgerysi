"""Offline regression checks for the physical mitral reference comparison."""
from copy import deepcopy
from fractions import Fraction
from itertools import permutations
import json
import unittest

import mitral_reference as mr


def rows(n):
    return [[i/1000, i, None, None, i/1000, 7] for i in range(1, n+1)]


class MitralReference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = json.loads(mr.DEV.read_bytes())
        cls.data = json.loads(mr.INPUT.read_bytes())
        cls.out = json.loads(mr.OUTPUT.read_bytes())

    def test_frozen_replay(self):
        self.assertEqual(mr.digest(mr.DEV.read_bytes()),
                         'cc414694d1e65082d21ef589553fc5b5a29dd09d44394fb087561ced29159109')
        self.assertEqual(mr.develop(self.dev['conditions']), mr.DEV.read_bytes())
        self.assertEqual(mr.receipt(self.dev, self.data), mr.OUTPUT.read_bytes())
        self.assertEqual(self.out['order'], list(mr.TEST))

    def test_partition_and_rule_must_match(self):
        self.assertFalse(set(mr.TRAIN) & set(mr.TEST))
        with self.assertRaisesRegex(ValueError, 'partition'):
            mr.calibrate(self.data, 'forward')
        with self.assertRaisesRegex(ValueError, 'partition'):
            mr.receipt(self.dev, self.dev['conditions'])
        dev = deepcopy(self.dev)
        dev['rules']['forward']['correction'] = '0'
        with self.assertRaisesRegex(ValueError, 'lock'):
            mr.receipt(dev, self.data)

    def test_time_and_window_edges(self):
        r = rows(101)
        r[-1][4:] = [None, None]
        r[-1][1] = 10000
        n, targets = mr.pressure(r)
        self.assertEqual(n, [101, 100, 100])
        self.assertEqual(targets, dict(forward=93, opposite=6, p99=92, mean20=83.5, mean50=68.5))
        self.assertEqual(mr.pressure(rows(50))[1]['mean50'], 18.5)
        with self.assertRaises(ValueError):
            mr.pressure(rows(49))

    def test_malformed_channels_rejected(self):
        for pair in ([.025, 1], [.027, 1], [.0265, 1], [None, None], [.026, None], [None, 1]):
            r = rows(52)
            r[25][:2] = pair
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                mr.pressure(r)

    def test_controls_and_permutations(self):
        for ref, r in self.out['results'].items():
            self.assertEqual(r['estimates']['lookup'][1], r['estimates']['lookup'][2])
            self.assertEqual(set(r['permutations']), {''.join(p) for p in permutations('123')})
            self.assertEqual(r['permutations']['123']['mae'], r['mae']['corrected'])
            self.assertFalse(r['permutations']['132']['passed'])
            for key, p in r['permutations'].items():
                err = [abs(r['target'][i]-r['estimates']['corrected'][int(j)-1]) for i,j in enumerate(key)]
                self.assertAlmostEqual(sum(err)/3, p['mae'], places=8)
        self.assertEqual(self.out['results']['identity']['mae']['corrected'], 0)
        with self.assertRaisesRegex(ValueError, 'permutation'):
            mr.score(self.data, 'forward', self.dev['rules']['forward'], [mr.TEST[0]]*3)

    def test_matched_output_and_tie(self):
        r = deepcopy(self.data)
        r['Hard-4.4']['speed'] = r['Soft-4.4']['speed']
        out = mr.score(r, 'forward', self.dev['rules']['forward'])
        self.assertEqual(out['ranking'], 0)
        self.assertFalse(out['passed'])
        self.assertEqual(mr.sign(Fraction(-1, 10**9)), 0)

    def test_endpoint_dependence(self):
        r = self.out['results']
        self.assertAlmostEqual(r['forward']['advantage'], .148565345)
        self.assertEqual(r['forward']['wins'], 2)
        self.assertTrue(r['forward']['passed'])
        self.assertAlmostEqual(r['forward']['drop'][2], -.944630705)
        self.assertAlmostEqual(self.out['advantage_gap'], 2.481477909)
        self.assertFalse(r['opposite']['passed'])
        self.assertTrue(all(r[k]['drop'][2] < 0 for k in ('mean20','mean50','p99')))


if __name__ == '__main__':
    unittest.main()
