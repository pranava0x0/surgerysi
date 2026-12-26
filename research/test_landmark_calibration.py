"""LR2 controls and separate squared-distance replay using the frozen generator."""
import contextlib
import io
import itertools
import json
import math
import unittest
from collections import Counter
from unittest.mock import patch

import landmark_calibration as lr


def separate_calls(start, observations, limits):
    # Search all predecessor/current pairs. Keep the original candidate order on ties.
    span, query = start
    prior = [0j]
    calls = {m: [] for m in limits}
    for (left, right), points in observations:
        r, l = complex(*right), complex(*left)
        gain = 2*span/abs(r-l)
        fixed = [complex(*p)-complex(*query) for p in points]
        current = [(complex(*p)-(r+l)/2)*gain-complex(*query) for p in points]
        costs = dict(fixed=[abs(z)**2 for z in fixed], stabilized=[abs(z)**2 for z in current],
                     two_tick=[min(max(abs(z)**2, abs(w)**2, abs(z-w)**2)
                                   for w in prior) for z in current])
        for m, values in costs.items():
            best = min(values)
            calls[m].append(values.index(best) if best <= limits[m]**2 else None)
        prior = current
    return calls


class LandmarkCalibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = json.loads(lr.LOCK.read_text())
        cls.limits = lr.verified_limits(cls.receipt)

    def test_partition(self):
        self.assertEqual((tuple(lr.CAL), tuple(lr.TEST)),
                         (tuple(range(732101,732125)), tuple(range(854901,854933))))
        parents = [lr.geometry(s) for s in itertools.chain(lr.CAL, lr.TEST)]
        self.assertEqual(len(set(parents)), 56)
        for coord in (lambda p: p[0], lambda p: math.hypot(*p[1])):
            self.assertLess(max(map(coord, parents[:24])), min(map(coord, parents[24:])))

    def test_calibration_only(self):
        with patch.object(lr, 'trial', wraps=lr.trial) as spy:
            self.assertEqual(lr.calibrate(), self.receipt)
            self.assertEqual(set(c.args[0] for c in spy.call_args_list), set(lr.CAL))
            self.assertEqual(spy.call_count, 24*16*2)
        for mutation in (dict(cutoffs={**self.limits, 'fixed': 1}), dict(plan_sha256='changed'),
                         dict(program_sha256='changed'), dict(evaluation=[1,2])):
            with self.assertRaises(ValueError):
                lr.verified_limits({**self.receipt, **mutation})

    def test_prefix_and_count(self):
        for seed, cell in itertools.product(itertools.chain(lr.CAL, lr.TEST), lr.CELLS):
            intact, short, long, never = [list(lr.episode(seed, cell, g)) for g in lr.GAPS]
            for rows, gap in zip((intact, short, long, never), lr.GAPS):
                self.assertEqual(rows[:gap], never[:gap])
                self.assertEqual(rows[gap:], intact[gap:])
                self.assertEqual(len(rows), 16)
                for i, ((refs, points), key) in enumerate(rows):
                    self.assertEqual((len(refs), len(points)), (2, 2))
                    self.assertEqual(key is None, i < gap)

    def test_reference_transform(self):
        points = ((1,3), (4,-1))
        self.assertEqual(lr.stabilize(5, ((-5,0),(5,0)), points), points)
        self.assertEqual(lr.stabilize(5, ((-3,1),(17,1)), ((9,7),(15,-1))), points)
        with self.assertRaises(ValueError):
            lr.stabilize(5, ((1,1),(1,1)), points)

    def test_decision_boundary_and_history(self):
        start = (5, (0,0))
        refs = ((-5,0),(5,0))
        seq = [(refs, ((-9,0),(8,0))), (refs, ((-1,0),(1,0))), (refs, ((-1,0),(1,0)))]
        rows = list(lr.read(start, seq))
        self.assertEqual(rows[:2], list(lr.read(start, seq[:2])))
        self.assertEqual(lr.decisions(rows, "stabilized", 1), [None,0,0])
        self.assertEqual(lr.decisions(rows, "two_tick", 1), [None,None,0])

    def test_scoring(self):
        truth = [None,None,0,1,1]
        retry = lr.measure([None,None,1,None,1], truth)
        self.assertEqual((retry["first_wrong"], retry["early"], retry["clean"], retry["delay_2"]),
                         (1,1,0,1))
        self.assertEqual(lr.measure([None,None,None,1,0], truth)["clean"], 1)
        self.assertEqual(lr.measure([1,None,0,1,1], truth)["clean"], 0)
        self.assertEqual(lr.measure([None]*5, truth)["missed"], 1)
        self.assertEqual(lr.measure([1]*5, truth)["false"], 2)
        for calls, alarms in (([None]*5,0), ([0]*5,5)):
            permanent = lr.measure(calls, [None]*5)
            self.assertEqual((permanent["returns"], permanent["missed"], permanent["false"]),
                             (0,0,alarms))
        self.assertEqual(lr.measure([0], [0])["returns"], 0)

    def test_separate_replay(self):
        counts = Counter()
        for seed, cell, gap in itertools.product(lr.TEST, lr.CELLS, lr.GAPS):
            frames, truth = zip(*lr.episode(seed, cell, gap))
            independent = separate_calls(lr.geometry(seed), frames, self.limits)
            scores = list(lr.read(lr.geometry(seed), frames))
            for m, calls in independent.items():
                self.assertEqual(calls, lr.decisions(scores, m, self.limits[m]))
                if gap == 16:
                    counts[m,"alarm"] += int(any(c is not None for c in calls))
                if gap in (3,7) and cell[-1]:
                    first = next((t for t,c in enumerate(calls) if c is not None), 99)
                    counts[m,"clean"] += int(gap <= first < gap+3 and calls[first] == truth[first])
        self.assertEqual([(counts[m,"clean"],counts[m,"alarm"]) for m in lr.METHODS],
                         [(64,512),(302,220),(304,104)])

    def test_archive(self):
        cells, paired = lr.evaluate(self.limits)
        self.assertEqual(len(cells), 192)
        for (method, cell, gap), v in cells.items():
            self.assertEqual((v['episodes'], v['visible'], v['absent']), (32,32*(16-gap),32*gap))
            self.assertEqual(sum(v['delay_'+str(i)] for i in range(13))+v['missed'], v['returns'])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            lr.export(cells)
        self.assertEqual(out.getvalue().encode(), (lr.REPORTS/'landmark-calibration-cells.csv').read_bytes())
        self.assertEqual(lr.contrast(paired)['mean'], 2/512)
