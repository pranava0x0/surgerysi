"""Offline MX1 controls, independent float enumeration and provenance checks."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations
import json
from statistics import median
import unittest
import xml.etree.ElementTree as ET

import mesh_interaction as mx


class MeshTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = json.loads(mx.DEV.read_bytes())
        cls.cases = json.loads(mx.INPUT.read_bytes())
        cls.out = json.loads(mx.RESULT.read_bytes())

    def test_lock_and_replay(self):
        self.assertEqual(mx.digest(mx.DEV.read_bytes()),
                         '9d1ce29e71d40bd6ecf7fad68a5cd5673f6739bea819088519fbdfa7df0b6f3b')
        self.assertEqual(mx.develop(self.dev['products']), mx.DEV.read_bytes())
        self.assertEqual(mx.score(self.dev, self.cases), mx.RESULT.read_bytes())
        self.assertEqual(set(mx.TRAIN) & set(mx.TEST), set())
        with self.assertRaises(ValueError):
            mx.fit(self.cases)
        dev = deepcopy(self.dev)
        dev['scale']['adjusted'] = '1'
        with self.assertRaisesRegex(ValueError, 'lock'):
            mx.score(dev, self.cases)

    def test_reject_bad_cells_and_membership(self):
        for value in (None, '0', '-1', 'NaN', True):
            data = deepcopy(self.cases)
            data['PE']['A'] = value
            with self.assertRaises(ValueError):
                mx.score(self.dev, data)
        data = {**self.cases, 'mean': self.cases['PE']}
        with self.assertRaisesRegex(ValueError, 'partition'):
            mx.score(self.dev, data)

    def test_extract_excludes_means_and_requires_order(self):
        t = ET.Element('table-wrap')
        ET.SubElement(t, 'label').text = 'Table 2'
        header = ET.SubElement(t, 'tr')
        for name in (*mx.TEST, 'mean'):
            ET.SubElement(header, 'th').text = name
        for key, label in reversed(list(mx.FIELDS.items())):
            row = ET.SubElement(t, 'tr')
            for v in [label]+[self.cases[p][key] for p in mx.TEST]+['999']:
                ET.SubElement(row, 'td').text = v
        self.assertEqual(mx.extract(t, mx.TEST), self.cases)
        header[1].text = header[0].text
        with self.assertRaisesRegex(ValueError, 'columns'):
            mx.extract(t, mx.TEST)

    def test_no_target_in_competitors(self):
        changed = deepcopy(self.cases)
        changed['UT']['D'] = '13'
        updated = json.loads(mx.score(self.dev, changed))
        for k, v in updated['methods'].items():
            old = self.out['methods'][k]['predicted']
            self.assertEqual(old == v['predicted'], k != 'self_label')
        self.assertEqual(updated['methods']['self_label']['mae'], 0)

    def test_factor_band_and_order_ties(self):
        v = mx.evaluate([F(4,5), F(5,4), F(126,100), F(79,100)], [F(1)]*4)
        self.assertEqual((v['in_band'], v['tied'], v['concordant']), (2, 6, 0))
        self.assertEqual(mx.evaluate([4,3,2,1], [1,2,3,4])['concordant'], 0)

    def test_all_assignments_independently(self):
        # Cross-multiply training cells before taking the median.
        s = median(float(r['D'])*float(r['A'])/(float(r['B'])*float(r['C']))
                   for r in self.dev['products'].values())
        self.assertAlmostEqual(s, 55/28)
        a,b,c,d = [[float(self.cases[p][k]) for p in mx.TEST] for k in 'ABCD']
        for key in ('ratio', 'dry'):
            ctrl = self.out['permutations'][key]
            self.assertEqual(len(ctrl['mae']), 24)
            errors = []
            for p in permutations(range(4)):
                r, q = (p, range(4)) if key == 'ratio' else (range(4), p)
                e = sum(abs(s*b[i]*c[j]/a[i]-y) for i,j,y in zip(r,q,d))/4
                name = ''.join(str(i+1) for i in p)
                self.assertAlmostEqual(ctrl['mae'][name], e, places=8)
                errors.append(e)
            self.assertEqual(ctrl['better'], sum(e < errors[0] for e in errors))
            self.assertEqual(ctrl['worse'], sum(e > errors[0] for e in errors))

    def test_ratio_permutation_saturation(self):
        # Post-score diagnostic. With all residuals positive, labels cancel
        # from every pairwise comparison of assignment costs.
        rows = [self.cases[k] for k in mx.TEST]
        target = [F(r["D"]) for r in rows]
        dry = [F(r["C"]) for r in rows]
        factor = [F(self.dev["scale"]["adjusted"])*F(r["B"])/F(r["A"]) for r in rows]
        self.assertGreater(min(factor), max(y/c for y,c in zip(target, dry)))
        pred = [[c*f for c,f in zip(dry, p)] for p in permutations(factor)]
        self.assertEqual(sum(v > y for row in pred for v,y in zip(row,target)), 96)
        for row in pred:
            self.assertEqual(sum(abs(v-y) for v,y in zip(row,target)), sum(row)-sum(target))
        self.assertEqual(sum(sum(r) < sum(pred[0]) for r in pred), 22)

    def test_failure_and_omissions(self):
        o = self.out
        self.assertFalse(o['passed'])
        self.assertEqual((o['wins'], o['ties'], o['permutations']['ratio']['better']), (0,0,22))
        self.assertEqual(o['methods']['raw']['in_band'], 3)
        self.assertEqual(o['methods']['adjusted']['in_band'], 0)
        self.assertAlmostEqual(o['advantage'], -8.451571754)
        for key, cohort in [('omit_test', mx.TEST), ('omit_train', mx.TRAIN)]:
            self.assertEqual(set(o[key]), set(cohort))
            self.assertLess(max(o[key].values()), 0)


if __name__ == '__main__':
    unittest.main()
