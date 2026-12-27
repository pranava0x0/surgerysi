"""SC1 offline controls. All label allocations below are invented."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import comb
import subprocess
import sys
import unittest

import sling_clusters as sc


class SlingClusters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (sc.ROOT/'reports/sling-clusters-receipt.json').read_bytes()
        cls.signals = json.loads(cls.raw)['signals']

    def test_byte_replay(self):
        self.assertEqual(sha256(self.raw).hexdigest(),
                         '416126a11b38240901e66c2875f3936c2fb91cf3d795e4d1d5061ab1d53669b0')
        self.assertEqual(subprocess.check_output([sys.executable, '-B', sc.__file__]), self.raw)

    def test_totals_and_mutation(self):
        raw = sc.INPUT.read_bytes()
        self.assertEqual(sc.read_counts(raw), {'hand': (8,16,4,18), 'head': (8,16,3,17),
                                               'force': (8,16,6,25)})
        with self.assertRaises(ValueError):
            sc.read_counts(raw.replace(b'25', b'24'))

    def test_unshared_and_ubiquitous(self):
        self.assertEqual(sc.split_histogram([{i} for i in range(16)]), {0:6435})
        self.assertEqual(sc.split_histogram([[0,0,0] for _ in range(16)]), {1:6435})
        self.assertEqual(sc.crossing(16, 2), Fraction(8,15))
        self.assertEqual(sc.crossing(16, 8), Fraction(6434,6435))

    def test_invalid_margins(self):
        for args in [(16,18,1), (16,2,3), (15,17,2), (16,0,0)]:
            with self.assertRaises(ValueError):
                sc.support_sizes(*args, 'spread')
        for sizes in ([17,15], [0,16], [3,7]):
            with self.assertRaises(ValueError):
                sc.witness(16, sizes)
        with self.assertRaises(ValueError):
            sc.split_histogram([{1}]*3)

    def test_permutation_and_duplicate_measurements(self):
        rows = sc.witness(16, [2]*14+[1]*4)
        baseline = sc.split_histogram(rows)
        self.assertEqual(baseline, sc.split_histogram([list(row)*3 for row in rows[::-1]]))
        self.assertEqual(sum(baseline.values()), 6435)
        self.assertEqual(sum(k*v for k,v in baseline.items()), 48048)

    def test_half_mean_identity_and_denominators(self):
        for result in self.signals.values():
            k = result['novice_clusters']
            self.assertEqual(result['floor_gap'], k/2-result['expert_clusters'])
            self.assertTrue(result['exceeds_expert_total'])
            for budget, modes in result['scenarios'].items():
                for record in modes.values():
                    margins = record['labels_by_support']
                    self.assertEqual(sum(margins.values()), k)
                    self.assertEqual(sum(int(d)*v for d,v in margins.items()), 16*int(budget))
                    hist = record['splits_by_shared_count']
                    self.assertEqual(sum(hist.values()), 6435)
                    shared = Fraction(sum(int(d)*v for d,v in hist.items()), 6435)
                    self.assertEqual(shared, Fraction(record['mean_shared_exact']))
                    self.assertGreaterEqual((k+shared)/2, result['novice_half_mean_floor'])

    def test_separate_occupancy_calculation(self):
        # Directly count individual halves on a tiny universe, including a
        # tie at the K/2 floor, without the complementary-pair implementation.
        for sizes in ([1]*6, [2]*3, [1,2,3], [6]):
            rows = sc.witness(6, sizes)
            occupied = [len(set.union(*half)) for half in combinations(rows, 3)]
            total = sum(sc.crossing(6, d) for d in sizes)
            self.assertEqual(Fraction(sum(occupied),len(occupied)), (len(sizes)+total)/2)
            if sizes == [1]*6:
                self.assertEqual(sum(occupied), 3*len(occupied))

    def test_sharp_endpoints_by_integer_optimization(self):
        # Independent DP over supports. A label occupying d slots crosses
        # on all partitions except those with all d on one side.
        ways = {d: 6435 - comb(16-d,8) for d in range(1,17)}
        limits = {0:(0,0)}
        for k in range(1,26):
            following = {}
            for count, (lo,hi) in limits.items():
                for d,crossed in ways.items():
                    new = count + d
                    if new <= 48:
                        low,high = following.get(new,(lo+crossed,hi+crossed))
                        following[new] = (min(low,lo+crossed),max(high,hi+crossed))
            limits = following
            for result in self.signals.values():
                if result['novice_clusters'] != k:
                    continue
                for budget, modes in result['scenarios'].items():
                    endpoints = tuple(Fraction(modes[key]['mean_shared_exact'])*6435
                                      for key in ('concentrated','spread'))
                    self.assertEqual(endpoints, limits[16*int(budget)])
                    self.assertLess(*endpoints)

    def test_order_can_reverse(self):
        def shared(signal, mode):
            return Fraction(self.signals[signal]['scenarios']['2'][mode]['mean_shared_exact'])
        self.assertLess(shared('force','spread'), shared('hand','spread'))
        self.assertGreater(shared('force','spread'), shared('hand','concentrated'))
