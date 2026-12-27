"""BF1 controls and independent checks for the physical phantom summaries."""
from fractions import Fraction as F
from itertools import combinations, permutations
import json
import math
import unittest

import bladder_factor as bf


def consistent(cells, factors, d):
    """Independent log difference constraints, one node per row and per target."""
    nodes = set(x for key in cells for x in key)
    values = {x: 0.0 for x in nodes}
    # y(row) = -log(scale), x(column) = log(base)
    edges = [(a, b, weight) for (r, t), (lo, hi) in cells.items()
             for a, b, weight in [(r, t, math.log(hi*(1+d))), (t, r, -math.log(lo*(1-d)))]]
    if factors:
        values[0] = 0.0
        for r in nodes.intersection(factors):
            edges.extend([(0, r, -math.log(factors[r])), (r, 0, math.log(factors[r]))])
    for _ in range(len(values)):
        changed = False
        for a, b, w in edges:
            if values[b] > values[a]+w+1e-13:
                values[b] = values[a]+w
                changed = True
        if not changed:
            return True
    return False


class Factor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x, cls.c = bf.intervals()
        cls.record = json.loads(bf.OUTPUT.read_bytes())
        cls.results = cls.record["results"]

    def test_exact_replay(self):
        self.assertEqual(bf.receipt(), bf.OUTPUT.read_bytes())
        self.assertEqual(len(self.x), 15)
        self.assertEqual([r["compatible"] for r in self.results.values()], [False, False])
        self.assertEqual(sum(x["status"] == "inside" for r in self.record["band"].values()
                             for x in r.values()), 5)

    def test_rounded_positive_and_perturbation(self):
        base = {50: F("71.367"), 150: F("218.692"), 300: F("441.005")}
        y = {}
        for (r, t) in self.x:
            v = round(self.c[r]*base[t], 2)
            y[r, t] = v-F("0.005"), v+F("0.005")
        for factors in (self.c, None):
            self.assertTrue(bf.analyze(y, factors)["compatible"])
        y["Unknown", 50] = (F(55), F(55))
        for factors in (self.c, None):
            self.assertFalse(bf.analyze(y, factors)["compatible"])

    def test_only_three_way_cycle_fails(self):
        # A requires 2/1 >= 2, B requires 3/2 >= 2, C requires 1/3 >= 2.
        cells = {(r, t): (F(v), F(v)) for r, i, j in [('a', 1, 2), ('b', 2, 3), ('c', 3, 1)]
                 for t, v in ((i, 1), (j, 2))}
        for omit in (1, 2, 3):
            self.assertTrue(bf.analyze({k: v for k, v in cells.items() if k[1] != omit},
                                       None)["compatible"])
        r = bf.analyze(cells, None, True)
        self.assertEqual((r['power'], r['slack'], r['omissions']['count']), (3, 0.333333333334, 1))

    def test_closed_boundary(self):
        y = {('x', 1): (F(1), F(2)), ('y', 1): (F(2), F(3))}
        c = {'x': F(1), 'y': F(1)}
        self.assertTrue(bf.analyze(y, c)['compatible'])
        y['y', 1] = F(2)+F('0.000000000000001'), F(3)
        self.assertFalse(bf.analyze(y, c)['compatible'])

    def test_scaling_and_order(self):
        scaled = {(r, t): tuple(x*self.c[r]*t for x in interval)
                  for (r, t), interval in reversed(list(self.x.items()))}
        self.assertEqual(bf.analyze(scaled, None)['slack'], self.results['free']['slack'])
        swapped = {(r, 500-t): v for (r, t), v in reversed(list(self.x.items()))}
        for model, c in [('fixed', self.c), ('free', None)]:
            self.assertEqual(bf.analyze(swapped, c)['slack'], self.results[model]['slack'])

    def test_witness_and_optimality(self):
        for mode, factors in [('fixed', self.c), ('free', None)]:
            result = self.results[mode]
            w = result['witness']
            d = F(str(result['slack']))
            for (r, t), (lo, hi) in self.x.items():
                fit = F(w['rows'][r])*F(w['targets'][str(t)])
                self.assertTrue((1-d)*lo <= fit <= (1+d)*hi)
            for name, record in [('', result), ('wide', result['wider']), *result['drop'].items()]:
                cells = bf.intervals(F(1, 20))[0] if name == 'wide' else {
                    k: v for k, v in self.x.items() if name not in (k[0], str(k[1]))}
                self.assertTrue(consistent(cells, factors, record['slack']+1e-8))
                self.assertFalse(consistent(cells, factors, record['slack']-1e-8))

    def test_all_short_cycles_conflict(self):
        # Alternate products around simple bipartite cycles. No solver calls.
        count = 0
        for n in (2, 3):
            for rows in combinations(bf.NAMES, n):
                for targets in permutations(bf.TARGETS, n):
                    if n == 2 and targets[0] > targets[1]:
                        continue
                    one = [self.x[r, t] for r, t in zip(rows, targets)]
                    two = [self.x[r, t] for r, t in zip(rows, targets[1:]+targets[:1])]
                    self.assertTrue(any(math.prod(a[0] for a in A) > math.prod(b[1] for b in B)
                                        for A, B in [(one, two), (two, one)]))
                    count += 1
        self.assertEqual(count, 90)
        for mode, expected in [('fixed', (12, 125)), ('free', (8, 2025))]:
            r = self.results[mode]['omissions']
            self.assertEqual((r['count'], r['ways']), expected)
            sub = {k: v for k, v in self.x.items() if list(k) not in r['first']}
            self.assertTrue(consistent(sub, self.c if mode == 'fixed' else None, 0))

    def test_omissions_against_every_subset(self):
        # Independent of the cycle solver. Fixing a row factor lets us
        # divide it out, then constrain every row to a common unit scale.
        for mode in ('fixed', 'free'):
            pairs = []
            for (r, t), (lo, hi) in self.x.items():
                c = self.c[r] if mode == 'fixed' else 1
                u = 'unit' if mode == 'fixed' else r
                pairs.append(((u, t, math.log(hi/c)), (t, u, -math.log(lo/c))))

            def possible(subset):
                dist = dict.fromkeys((*bf.NAMES, *bf.TARGETS, 'unit'), 0.0)
                for _ in range(len(dist)):
                    changed = False
                    for pair in subset:
                        for u, v, w in pair:
                            if dist[v] > dist[u]+w+1e-12:
                                dist[v] = dist[u]+w
                                changed = True
                    if not changed:
                        return True
                return False

            counts = [sum(possible(sub) for sub in combinations(pairs, n)) for n in range(16)]
            largest = max(i for i, count in enumerate(counts) if count)
            expected = self.results[mode]['omissions']
            self.assertEqual((15-largest, counts[largest]), (expected['count'], expected['ways']))
