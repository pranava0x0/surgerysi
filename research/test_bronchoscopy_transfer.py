"""BT1 offline tests. No video, network or tracker dependencies."""
from copy import deepcopy
from decimal import Decimal
from itertools import permutations
import json
import unittest
from unittest.mock import patch

import bronchoscopy_transfer as bt


def fixture():
    return {f"stable_seq_{g}_part_{i}_dif_{d}":dict.fromkeys(bt.METHODS, 1)
            for g in bt.GROUPS for i,d in enumerate(bt.LEVELS[int(g)])}


class BronchoscopyTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Exercise the selectors without a local copy of upstream measurements.
        data = fixture()
        for j,row in enumerate(data.values()):
            for i,m in enumerate(bt.METHODS):
                row[m] = 1 + ((j+5)*(i+3)+i*i) % 17
        cls.data = bt.reduce_scores(data)
        cls.out = json.loads(bt.RESULT.read_bytes())

    def test_offline_integrity(self):
        bt.check_aggregates(self.out)
        with patch.object(bt, "urlopen", side_effect=AssertionError):
            actual = bt.receipt(self.data)
            self.assertEqual(actual, bt.receipt(dict(reversed(list(self.data.items())))))
            bt.check_aggregates(json.loads(actual))
        self.assertEqual(sum(len(rows)-1 for rows in self.data.values()), 16)

    def test_reject_row_outputs(self):
        for key in ('series', 'selected', 'omit', 'input'):
            bad = deepcopy(self.out)
            bad['primary'][key] = {}
            with self.assertRaises(ValueError):
                bt.check_aggregates(bad)
        for key in ('excess', 'within', 'unrestricted'):
            bad = deepcopy(self.out)
            bad['restricted'][key]['detail'] = [0]
            with self.assertRaises(ValueError):
                bt.check_aggregates(bad)
        self.assertEqual(set(self.out), {'primary','restricted','pin','plan','code','source'})
        for name in ('primary','restricted'):
            self.assertEqual(set(self.out[name]['excess']), {'first','fixed','default','hindsight'})
            self.assertFalse(any(isinstance(v, list) for v in self.out[name].values()))

    def test_pinned_fetch_without_files(self):
        from io import BytesIO
        blob = bt.encode(fixture())
        with patch.object(bt, 'urlopen', return_value=BytesIO(blob)), self.assertRaisesRegex(ValueError, 'source changed'):
            bt.fetch()
        with patch.object(bt, 'urlopen', return_value=BytesIO(blob)), patch.object(bt,'SOURCE',bt.digest(blob)):
            self.assertEqual(bt.fetch(), bt.reduce_scores(fixture()))

    def test_static_only_and_rounding(self):
        raw = fixture()
        raw['dynamic_seq_000'] = None
        raw['ignored'] = 'not a measurement'
        first = raw['stable_seq_000_part_0_dif_0']
        first.update(orb=Decimal('1.0000025'), sift=Decimal('0.9999965'))
        d = bt.reduce_scores(raw)
        self.assertEqual(len(d), 7)
        self.assertEqual((d['000'][0]['delta']['orb'], d['000'][0]['delta']['sift']), (2,-4))
        raw['stable_seq_010_part_0_dif_0'] = first
        with self.assertRaisesRegex(ValueError, 'inventory'):
            bt.reduce_scores(raw)

    def test_reject_invalid_data(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            bt.read(b'{"x":{"a":1,"a":2}}')
        for bad in [False, Decimal('Infinity'), Decimal('NaN'), -1, None, '0']:
            raw = fixture()
            next(iter(raw.values()))['loftr'] = bad
            with self.assertRaisesRegex(ValueError, 'score'):
                bt.reduce_scores(raw)
        raw = fixture()
        del next(iter(raw.values()))['sift']
        with self.assertRaises(ValueError):
            bt.reduce_scores(raw)
        data = deepcopy(self.data)
        data['004'][2]['difficulty'] = 0
        with self.assertRaisesRegex(ValueError,'metadata'):
            bt.validate(data)
        data = deepcopy(self.data)
        data['000'].pop()
        with self.assertRaisesRegex(ValueError,'count'):
            bt.validate(data)

    def test_scoring_parts_cannot_change_own_choice(self):
        for g in bt.GROUPS:
            altered = deepcopy(self.data)
            for row in altered[g][1:]:
                row['delta'].update(orb=-10**12, shitomasi=-10**11, superglue=10**12)
            for methods in (bt.METHODS, bt.METHODS[:2]):
                self.assertEqual(bt.choose(self.data, methods, g), bt.choose(altered, methods, g))
            altered[g][0]['delta']['sift'] = -10**12
            pick, default = bt.choose(altered, bt.METHODS, g)
            self.assertEqual(pick, 'sift')
            self.assertEqual(default, bt.choose(self.data, bt.METHODS, g)[1])

    def test_ties_and_oracle_control(self):
        data = bt.reduce_scores(fixture())
        r = bt.score(data, bt.METHODS)
        self.assertEqual((r['ties'], r['within']['equal'], r['unrestricted']['equal']), (7,144,5040))
        self.assertFalse(r['passed'])
        for group in bt.GROUPS:
            self.assertEqual(bt.choose(data,bt.METHODS,group), ('loftr','loftr'))
        for methods in (bt.METHODS, bt.METHODS[:2]):
            errors = bt.score(self.data, methods)['excess']
            self.assertGreaterEqual(errors['hindsight'],0)
            self.assertLessEqual(errors['hindsight'], min(errors.values()))

    def test_all_assignments_by_alternate_enumeration(self):
        # Use native per-part differences and filter full permutations by initial level.
        for methods in (bt.METHODS, bt.METHODS[:2]):
            report = bt.score(self.data, methods)
            names = list(self.data)
            chosen = [min(methods,key=self.data[g][0]['delta'].get) for g in names]
            strata = [self.data[g][0]['difficulty'] for g in names]
            # 12 is a common denominator for counts 1,2,3,4.
            costs = [[sum(r['delta'][m] for r in parts[1:])*12//(len(parts)-1)
                      for m in chosen] for parts in self.data.values()]
            observed = sum(row[i] for i,row in enumerate(costs))
            totals = {'within':[], 'unrestricted':[]}
            for order in permutations(range(7)):
                c = sum(row[i] for row,i in zip(costs, order))
                totals['unrestricted'].append(c)
                if [strata[i] for i in order] == strata:
                    totals['within'].append(c)
            for key,values in totals.items():
                self.assertEqual(report[key], dict(total=len(values), equal=values.count(observed),
                                 better=sum(x < observed for x in values),
                                 worse=sum(x > observed for x in values)))

    def test_gate_and_sensitivity(self):
        for key in ('primary','restricted'):
            r = self.out[key]
            self.assertFalse(r['passed'])
            self.assertEqual(r['negative_omissions'], 7)
            self.assertTrue(r['stable_only_loss'])
        r = self.out['primary']
        self.assertEqual((r['wins'],r['ties'],r['losses']),(1,1,5))
        self.assertAlmostEqual(r['gain'], -1.544)
        self.assertEqual(r['within']['worse'],74)
        self.assertAlmostEqual(self.out['restricted']['gain'], -.662)


if __name__ == '__main__':
    unittest.main()
