"""Offline checks for matching, abstention and the partial swap experiment."""
from hashlib import sha256
import json
import unittest

import numpy as np

import trace_order as order
import trace_pair as t
import trace_veto as v


class Matching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((t.REPORT/'trace-pair.json').read_text())
        cls.test = cls.report['test']

    def test_receipts(self):
        self.assertEqual(self.report['source'], t.DIGEST)
        self.assertEqual(self.report['protocol'], sha256((t.REPORT/'trace-pair-plan.md').read_bytes()).hexdigest())
        self.assertEqual(t.compact(self.report), (t.ROOT/'docs/trace-pair-data.js').read_text())
        with self.assertRaises(ValueError):
            t.recorded(dict(revision=t.REV, windows={}))

    def test_synthetic_refit(self):
        a, b = t.simulate('ring', 851000, 40), t.simulate('ring', 852000, 20)
        for key in ('corr', 'sim'):
            trained = t.train(a, b, key)
            expected = self.report['models'][key]
            np.testing.assert_allclose(trained['weights'], expected['weights'], atol=1e-9)
            np.testing.assert_allclose(trained['cuts'][1:], expected['cuts'][1:])
            self.assertEqual(trained['loss'], expected['loss'])
            for kind, start in [('ring', 853000), ('ports', 854000)]:
                clean = t.simulate(kind, start, 20)
                for case in t.SIM:
                    data = t.simulate(kind, start, 20, case) if case in ('origin', 'shake', 'bend') else clean
                    actual = t.evaluate(data, case, trained)
                    saved = self.test[kind][case][key]
                    for field in ('slots', 'bad', 'rows'):
                        self.assertEqual(actual[field], saved[field])
                    np.testing.assert_allclose(np.array(actual['scores'], float),
                                               np.array(saved['scores'], float), atol=1e-9)

    def test_all_scores(self):
        for kind, cases in self.test.items():
            n = 10 if kind == 'crcd' else 100
            for case, models in cases.items():
                for key, result in models.items():
                    self.assertEqual(result['slots'], ([-1]*5 if case == 'absent' else [0, 1, 2, 3, 0])*(n//5))
                    for level, cut in zip(t.LEVELS, self.report['models'][key]['cuts']):
                        counts = dict(n=n, issued=0, hit=0, wrong=0, supported=0, conflict=0,
                                      invalid=n*sum(result['bad']), passed=0)
                        for pair, slot in zip(result['scores'], result['slots']):
                            picks, invalid = set(), 0
                            for eye, bad in zip(pair, result['bad']):
                                best = max((s for s in eye if s is not None), default=None)
                                if best is None or eye.count(best) != 1 or (cut is not None and best <= cut):
                                    continue
                                picks.add(eye.index(best))
                                invalid += bad
                            counts['passed'] += invalid
                            counts['conflict'] += len(picks) > 1
                            if len(picks) == 1:
                                counts['issued'] += 1
                                counts['hit'] += slot in picks
                                counts['wrong'] += slot not in picks
                                counts['supported'] += slot in picks and invalid == 0
                        self.assertEqual(result['rows'][level], counts)

    def test_primary_gate(self):
        for cases in self.test.values():
            for key, result in cases['clean'].items():
                row = result['rows']['strict']
                false = cases['absent'][key]['rows']['strict']['issued']
                self.assertFalse(row['issued']*2 >= row['n'] and row['hit']*10 >= row['issued']*9
                                 and false*10 <= row['n'])

    def test_invariances(self):
        for kind in ('ring', 'ports'):
            c = self.test[kind]
            for key, clean in c['clean'].items():
                self.assertEqual(clean['scores'], c['copy'][key]['scores'])
                self.assertEqual(c['copy'][key]['rows']['open']['supported'], 0)
                np.testing.assert_allclose(clean['scores'], c['origin'][key]['scores'], atol=1e-10)
            self.assertEqual(c['bend']['sim']['rows']['strict']['issued'], 0)
        b = self.test['crcd']
        np.testing.assert_allclose(b['clean']['robot']['scores'], b['gain']['robot']['scores'], atol=1e-10)

    def test_cut_tie_conflict_invalid(self):
        a = np.array([[[1, 1], [0, .5]], [[0, 1], [1, 0]], [[1, 0], [.5, 0]]])
        eyes, call, conflict = t.decide(a, .5)
        np.testing.assert_array_equal(eyes, [[-1, -1], [1, 0], [0, -1]])
        np.testing.assert_array_equal(call, [-1, -1, 0])
        np.testing.assert_array_equal(conflict, [False, True, False])
        x, y = t.simulate('ports', 851000, 1)
        y[0, 0, 3, 0] = np.nan
        y[0, 0, :, 1] = 0
        x[0, 1] = 0
        scores, ids = t.bank((x, y), 'corr', [1], True)
        self.assertTrue(np.all(np.isneginf(scores[0])))
        self.assertTrue(np.all(np.isneginf(scores.transpose(0, 2, 1)[ids == 1])))
        self.assertTrue((ids != np.arange(5)[:, None]).all())

    def test_early_disagreement(self):
        saved = json.loads((t.REPORT/'trace-order.json').read_text())
        self.assertEqual(order.run(self.report), saved)
        for kind, cases in saved.items():
            for case, models in cases.items():
                for key, levels in models.items():
                    for level, row in levels.items():
                        orig = self.test[kind][case][key]['rows'][level]
                        for field, delta in [('issued', 'removed'), ('wrong', 'prevented'), ('supported', 'lost')]:
                            self.assertEqual(row[field]+row[delta], orig[field])
                        if level == 'open' or case in ('flat', 'still'):
                            self.assertEqual(row['removed'], 0)
        ring = saved['ring']
        self.assertEqual(ring['wrong']['sim']['strict']['prevented'], 27)
        self.assertEqual(ring['one']['sim']['strict']['lost'], 31)

    def test_splice_refit(self):
        saved = json.loads((t.REPORT/'trace-veto.json').read_text())
        out = v.run(self.report)
        self.assertEqual(out['protocol'], saved['protocol'])
        self.assertEqual(out['test'], saved['test'])
        for key, model in out['models'].items():
            for field, values in model.items():
                np.testing.assert_allclose(values, saved['models'][key][field], atol=1e-9)
        for kind, expected in [('ring', [30, 32]), ('ports', [49, 48])]:
            last = out['test'][kind]['last']
            self.assertEqual([last[m]['passed'] for m in ('plain', 'splice')], expected)
