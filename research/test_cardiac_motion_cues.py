"""CM1 offline controls. Independently certify moments and assignment ranges."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import json
from math import ceil
from statistics import mean, variance
import unittest

import cardiac_motion_cues as cm


def assignment_range(a,b,sign):
    # Independent subset dynamic program. Each mask gives all possible correct
    # counts after assigning that subset of the higher-rate observations.
    possible = {0:{0}}
    for x in a:
        upcoming = {}
        for mask,counts in possible.items():
            for j,y in enumerate(b):
                bit = 1 << j
                if not mask & bit:
                    upcoming.setdefault(mask|bit,set()).update(
                        n+int(sign*(y-x)>0) for n in counts)
        possible = upcoming
    values, = possible.values()
    return min(values),max(values)


class CardiacMotionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(cm.INPUT.read_bytes())
        cls.report = json.loads(cm.OUTPUT.read_bytes())

    def test_replay_and_denominators(self):
        self.assertEqual(cm.receipt(self.data), cm.OUTPUT.read_bytes())
        self.assertEqual(self.report["patterns"],32)
        self.assertEqual(sum(len(y) for x in self.data.values() for y in x.values()),32)
        self.assertFalse(self.report["passed"])

    def test_missing_or_bad_values_stop(self):
        d = deepcopy(self.data)
        del d["VNCpc"]["volume"]["100"]
        with self.assertRaisesRegex(ValueError,"rates"):
            cm.validate(d)
        for bad in ([0,-1], [None,2], [True,1], [3.1,2], [1]):
            d = deepcopy(self.data)
            d["VNCconv"]["background"]["80"] = bad
            with self.assertRaisesRegex(ValueError,"tenths"):
                cm.validate(d)

    def test_frozen_direction_and_abstention(self):
        for cues in self.data.values():
            for cells in cues.values():
                altered = deepcopy(cells)
                altered["80"],altered["100"] = [1,1],[99999,1]
                self.assertEqual(cm.direction(cells),cm.direction(altered))
        self.assertEqual(cm.direction({"0":[10,1],"60":[11,1]}),0)
        self.assertEqual(cm.direction({"0":[10,1],"60":[9,1]}),0)
        self.assertEqual(cm.direction({"0":[10,1],"60":[8,1]}),-1)

    def test_separation_and_negative_control(self):
        cells = dict(zip(cm.RATES,[[1,0],[30,0],[10,0],[90,0]]))
        r = cm.evaluate(cells)
        self.assertEqual((r['guaranteed'],r['reversed'],r['constructed']),(9,0,None))
        cells["100"] = [10,0]
        r = cm.evaluate(cells)
        self.assertEqual((r["guaranteed"],r["reversed"]),(0,0))
        self.assertEqual(cm.minimum([0,0],[1,0],1),0)

    def test_tie_aware_pairing_bruteforce(self):
        for a in product(range(3),repeat=3):
            for b in product(range(3),repeat=3):
                for sign in (-1,1):
                    scores = [sum(sign*(y-x)>0 for x,y in zip(a,p)) for p in permutations(b)]
                    for maximize,expected in ((True,max(scores)),(False,min(scores))):
                        result = cm.match(a,b,sign,maximize)
                        self.assertEqual(result['wins'],expected)
                        self.assertEqual(sorted(result['indices']),[0,1,2])

    def test_bounds_by_rational_arithmetic(self):
        for mode,cues in self.data.items():
            for feature,cells in cues.items():
                result = self.report['results'][mode][feature]
                a,sa = cells['80']
                b,sb = cells['100']
                for field,polarity,pad,k in [('guaranteed',1,1,1),('nominal',1,0,F(8,9)),('reversed',-1,1,1)]:
                    d = (b-a)*result['direction']*polarity-pad
                    v = k*(sa+sb+pad)**2
                    bound = 0 if d<=0 else ceil(F(9*d*d)/(d*d+v))
                    self.assertEqual(result[field],bound)

    def test_all_witnesses_match_printed_moments_and_extrema(self):
        count = 0
        for mode,cues in self.report['results'].items():
            for feature,r in cues.items():
                example = r['constructed']
                if not example:
                    self.assertEqual(r['mean_order'],'abstain')
                    continue
                count += 1
                a,b = example['low20'],example['high20']
                for values,rate in ((a,'80'),(b,'100')):
                    mu,sd = self.data[mode][feature][rate]
                    self.assertEqual(len(values),9)
                    self.assertGreaterEqual(min(values),0)
                    self.assertEqual(mean(values),2*mu)
                    self.assertEqual(variance(values),(2*sd)**2)
                lo,hi = assignment_range(a,b,r['direction'])
                self.assertTrue(r['guaranteed'] <= r['nominal'] <= lo < 5 <= hi)
                for side,n in [('few',lo),('many',hi)]:
                    order = example[side]['indices']
                    self.assertEqual(sorted(order),list(range(9)))
                    self.assertEqual(n,example[side]['wins'])
                    self.assertEqual(n,sum(r['direction']*(b[j]-a[i])>0 for i,j in enumerate(order)))
        self.assertEqual(count,6)

    def test_primary_decision(self):
        x,y = [self.report['results'][m]['volume'] for m in cm.MODES]
        self.assertEqual((x['direction'],x['mean_order'],x['guaranteed']),(1,'correct',1))
        self.assertEqual((y['direction'],y['mean_order'],y['guaranteed']),(-1,'reversed',0))


if __name__ == "__main__":
    unittest.main()
