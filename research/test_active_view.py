"""Reproduce active observation results and check counterfactuals."""
import json
import unittest
from unittest.mock import patch

import numpy as np

import active_anchor as anchor
import active_twins as twins
import active_view as a
import rim_visibility as r


class ActiveObservation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result, cls.demo = a.run()
        cls.anchor = anchor.run()

    def test_receipts(self):
        expected = json.loads((r.REPORT/'active-view.json').read_text())
        actual = json.loads(r.encode(self.result))
        for x, y in zip(actual.pop('model'), expected.pop('model')):
            np.testing.assert_allclose(x, y, atol=1e-8, rtol=0)
        self.assertEqual(actual, expected)
        self.assertEqual(self.anchor, json.loads((r.REPORT/'active-anchor.json').read_text()))
        script = (r.ROOT/'docs'/'active-view-data.js').read_text()
        self.assertEqual('window.activeViews='+r.encode(self.demo)+';\n', script)

    def test_identical_tissue_distinct_truth(self):
        for k, kind in enumerate(r.KINDS):
            signs = set()
            for seed in range(832000+k*10000, 832048+k*10000):
                layout = r.scene(kind, seed)
                shift, twin, slip = [a.capture(layout, c, seed) for c in ('shift', 'twin', 'slip')]
                for other in (twin, slip):
                    for i in (0, 1, 3):
                        np.testing.assert_array_equal(shift[i], other[i])
                    self.assertFalse(np.array_equal(shift[2], other[2]))
                delta = twin[4]-shift[4]
                signs.add(delta[0])
                self.assertTrue(np.all(delta == delta[0]))
                np.testing.assert_array_equal(shift[4], slip[4])
            self.assertEqual(signs, {-3, 3})

    def test_unseen_images_cannot_change_choice(self):
        matcher = r.fit()
        weights = tuple(map(np.array, self.result['model']))
        for kind in r.KINDS:
            layout = r.scene(kind, 854000)
            args = layout, 'band', 854000, matcher, weights
            _, before, _ = a.observe(*args)
            src, targets, chart, visible, truth = a.capture(*args[:3])
            targets[1][:] = 0
            chart[:] = 0
            with patch.object(a, 'capture', return_value=(src, targets, chart, ~visible, truth+4)):
                _, after, _ = a.observe(*args)
            self.assertEqual(before[:-1], after[:-1])

    def test_chart_and_thresholds(self):
        self.assertIsNone(a.read_pattern(np.zeros_like(r.X)))
        self.assertIsNone(a.correction(None, a.MARKS))
        self.assertIsNone(a.correction(np.array([3, 1, 3]), a.MARKS))
        np.testing.assert_array_equal(a.correction(np.array([-3, 0, 3]), a.MARKS), [-3, 0, 3])
        w = np.zeros(1), np.ones(1), np.array([-4, 1])
        self.assertEqual(a.select(np.array([4]), w), (0, 0))
        self.assertEqual(a.select(np.array([3]), w), (1, 0))
        self.assertEqual(a.select(np.array([5]), w), (0, 1))
        result = a.assess(np.array([0, 10, 11, 12]), np.array([False, False, True, True]), 10)
        np.testing.assert_array_equal(result, [0, 3, 1, 2])

    def test_budget_and_failures(self):
        for kind, s in self.result['scenes'].items():
            self.assertEqual(tuple(s['layouts']), a.CASES)
            for case, layouts in s['layouts'].items():
                self.assertEqual(len(layouts), 48)
                demo = self.demo[kind]['examples'][case]
                self.assertEqual(len(demo['images']), 4)
                for i, policy in enumerate(a.POLICIES):
                    self.assertEqual(layouts[0][i][-2], int(demo['choices'][i] == 1))
                    for layout in layouts:
                        v = dict(zip(s['fields'], layout[i]))
                        self.assertEqual(sum(layout[i][:4]), 32)
                        self.assertIn(v['reference'], (0, 1))
                        failures = v['miss']+v['unsupported']
                        self.assertEqual(failures, sum(layout[0][1:3])-v['corrected']
                                         -v['suppressed']+v['new'])
                        self.assertEqual(v['utility'], v['hit']-2*failures)
                        self.assertLessEqual(v['blind_calls'], min(v['blind'], v['unsupported']))
                        self.assertEqual(layout[-1][9], max(layout[1][9], layout[2][9]))
                        if 0 < i < 5:
                            self.assertEqual(layout[i], layout[1+v['reference']])

    def test_condition_mix(self):
        shifted = ('shift', 'gradient', 'mixed', 'slip')
        for kind, s in self.result['scenes'].items():
            wins = []
            for p in range(101):
                values = {'withhold': 0}
                for policy in a.POLICIES[1:5]:
                    total = sum(t[policy]['utility']*(3*p if c in shifted else 2*(100-p))
                                for c, t in s['cases'].items())
                    if p == 40:
                        self.assertEqual(total, s['overall'][policy]['utility']*120)
                    values[policy] = total
                winner = max(values, key=values.get)
                if not wins or wins[-1][1] != winner:
                    wins.append((p, winner))
            expected = ([(0, 'opposite'), (10, 'uncertainty'), (13, 'ridge'), (98, 'withhold')]
                        if kind == 'ring' else [(0, 'opposite'), (4, 'ridge'), (90, 'withhold')])
            self.assertEqual(wins, expected)

    def test_identical_reference_and_independent_mounts(self):
        result = twins.run()
        self.assertEqual(result, json.loads((r.REPORT/'active-twins.json').read_text()))
        for cases in result['scenes'].values():
            base = cases['twin']['common']['line']
            errors = base['misses']+base['unsupported']
            for mount, pair in cases['twin'].items():
                self.assertEqual(cases['rig'][mount], cases['twin']['common'])
                for row in pair.values():
                    self.assertEqual(row['charts'], 32)
                    self.assertEqual(row['hits']+row['misses']+row['unsupported']+row['held'], 1024)
                    self.assertEqual(row['misses']+row['unsupported'],
                                     errors-row['corrected']-row['suppressed']+row['new'])
                    self.assertLessEqual(row['both_hit'], row['hits'])
                    if mount == 'common':
                        self.assertEqual(row['both_hit'], 0)
                self.assertEqual(cases['gradient'][mount]['median']['held'], 1024)
            single = cases['twin']['single']['median']
            self.assertGreater(2*single['corrected'], errors)
            self.assertLess(single['misses']+single['unsupported'], errors)
            self.assertLessEqual(single['unsupported'], base['unsupported'])

    def test_mount_changes(self):
        for cases in self.anchor['scenes'].values():
            for faults in cases.values():
                self.assertEqual({v['chart'] for v in faults.values()}, {faults['stable']['chart']})
                for fault, row in faults.items():
                    self.assertEqual(row['common_errors']-row['suppressed']-row['corrected']
                                     +row['new'], row['split_errors'])
                    if fault in ('stable', 'rig'):
                        self.assertEqual(sum(row[k] for k in ('suppressed', 'corrected', 'new', 'lost')), 0)
                    if fault in ('add', 'cancel'):
                        self.assertLessEqual(2*row['split_errors'], row['common_errors'])
                        self.assertEqual(row['corrected'], 0)
