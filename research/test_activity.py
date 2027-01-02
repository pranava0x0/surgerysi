"""Offline checks of motion labels, model transfer, screen and replay."""
from hashlib import sha256
from itertools import product
import json
import unittest

import numpy as np

import activity as a
import activity_audit as audit


class Activity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = json.loads((a.REPORT/'activity.json').read_text())
        cls.boundary = json.loads((a.REPORT/'activity-audit.json').read_text())

    def test_provenance(self):
        for stem, doc in [('activity', self.saved), ('activity-audit', self.boundary)]:
            expected = sha256((a.REPORT/(stem+'-plan.md')).read_bytes()).hexdigest()
            self.assertEqual(doc['protocol'], expected)
        self.assertEqual(self.saved['extract'], a.DIGEST)
        self.assertEqual(self.boundary['parent'], sha256(a.encode(self.saved).encode()).hexdigest())
        with self.assertRaises(ValueError):
            a.robot(dict(revision='wrong'))
        self.assertEqual((a.ROOT/'docs/activity-data.js').read_text(), a.display(self.saved))

    def test_splits_and_refit(self):
        seeds = set()
        for _, start, size in a.SETS.values():
            ids = range(start, start+size)
            self.assertTrue(seeds.isdisjoint(ids))
            seeds.update(ids)
        ratio, net = a.fit(a.synthetic('train')[:2], a.synthetic('cal')[:2])
        weights = self.saved['weights']['sim']
        self.assertAlmostEqual(ratio['slope'], weights['baseline']['slope'])
        for field in ('w', 'v', 'cut'):
            np.testing.assert_allclose(net[field], weights['net'][field], atol=1e-8)
        for k in ('ring', 'ports'):
            activity, eyes, ref = a.synthetic(k)
            np.testing.assert_array_equal(a.label(a.change(activity)), np.tile([-1, 0, 1], 50))
            for case, doc in self.saved['results'][k].items():
                x, y = ((activity, np.maximum(0, eyes-ref)) if case == 'reference'
                        else a.perturb(activity, eyes, case))
                np.testing.assert_array_equal(a.label(a.change(x)), doc['actual'])
                for rule, model, gate in [('sim', net, False), ('sim_gate', net, True),
                                          ('sim_ratio', ratio, False)]:
                    guesses, _ = a.decide(model, y, gate)
                    self.assertEqual(guesses.tolist(), doc['rows'][rule]['guesses'])

    def test_paths(self):
        for k in ('ring', 'ports'):
            for i in range(6):
                x, body, tip, _ = a.trajectory(k, a.SETS[k][1]+i, i % 3-1)
                np.testing.assert_allclose(np.linalg.norm(np.diff(tip, axis=0), axis=1), x)
                self.assertEqual(len(body), 34)

    def test_symmetries(self):
        _, eyes, _ = a.synthetic('cal')
        for d in self.saved['weights'].values():
            for model in d.values():
                z = a.predict(model, eyes)
                np.testing.assert_allclose(z, a.predict(model, eyes*5), atol=1e-10)
                np.testing.assert_allclose(z, -a.predict(model, eyes[..., ::-1]), atol=1e-10)
                np.testing.assert_array_equal(a.decide(model, eyes[:, ::-1], False)[0],
                                              a.decide(model, eyes, False)[0])

    def test_gate(self):
        model = dict(slope=1., cut=.4)
        up = np.repeat([.2, .4, 1.], 11)
        eyes = np.stack([[up, up[::-1]], [up, up*0], [up*0, up*0], [up, up]])
        self.assertEqual(a.decide(model, eyes, True)[0].tolist(), [2, 1, 2, 1])
        self.assertEqual(a.label(np.array([-1., -.99, 0., .99, 1.])).tolist(), [-1, 0, 0, 0, 1])

    def test_counts(self):
        for k, cases in self.saved['results'].items():
            for case, doc in cases.items():
                truth = np.array(doc['actual'])
                if case != 'reverse':
                    self.assertEqual(doc['actual'], cases['clean']['actual'])
                for rule, row in doc['rows'].items():
                    pred = np.array(row['guesses'])
                    stats = row['stats']
                    self.assertEqual(stats, a.summarize(truth, pred, case == 'swap'))
                    self.assertEqual(sum(map(sum, stats['matrix'])), len(truth))
                    if rule != 'middle' and case == 'absent':
                        self.assertEqual(stats['issued'], 0)
                    if case == 'reverse':
                        original = np.array(cases['clean']['rows'][rule]['guesses'])
                        np.testing.assert_array_equal(pred, np.where(original == 2, 2, -original))
                        np.testing.assert_array_equal(truth, -np.array(cases['clean']['actual']))
        robot = self.saved['results']['robot']['clean']
        self.assertEqual(robot['rows']['robot']['stats']['found'], 0)
        self.assertEqual(robot['rows']['sim']['stats']['found'], 4)
        self.assertEqual(robot['rows']['sim']['stats']['wrong'], 5)

    def test_rotation_reference(self):
        labels = np.array([1, -1, 0, 0, -1, 0])
        calls = np.array([1, 0, 0, -1, 2, 1])
        hits = []
        for i, j in product(range(3), repeat=2):
            pred = np.r_[np.roll(calls[:3], i), np.roll(calls[3:], j)]
            hits.append(int(((pred == labels) & (labels != 0)).sum()))
        self.assertEqual(audit.rotations(labels, calls)['histogram'], np.bincount(hits).tolist())

    def test_boundary_receipt(self):
        robot = self.saved['results']['robot']['clean']
        for name, clips in self.boundary['results'].items():
            for offset, doc in clips.items():
                means = np.array(doc['means'])+.05
                truth = a.label(np.log2(means[:, 1]/means[:, 0]))
                self.assertEqual(truth.tolist(), doc['actual'])
                self.assertEqual(len(truth), 20 if offset == '16' else 30)
                for rule, row in doc['rows'].items():
                    pred = np.array(row['guesses'])
                    self.assertEqual(a.summarize(truth, pred), row['stats'])
                    if offset == '0':
                        self.assertEqual(audit.rotations(truth, pred), row['rotations'])
                        if name == 'B' and rule != 'unit':
                            self.assertEqual(row['guesses'], robot['rows'][rule]['guesses'])


if __name__ == '__main__':
    unittest.main()
