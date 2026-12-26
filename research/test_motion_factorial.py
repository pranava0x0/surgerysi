"""MF1. Structural and numerical controls without external calls."""
import hashlib
import math
from statistics import mean
from subprocess import CompletedProcess
import unittest
from unittest.mock import patch

import factorial_reader as fr
import motion_factorial as mf


class Design(unittest.TestCase):
    def setUp(self):
        self.params = mf.parameters("dev", mf.SEEDS["dev"][0])

    def test_lock_and_parameter_split(self):
        self.assertEqual(hashlib.sha256(mf.PLAN_PATH.read_bytes()).hexdigest(), mf.PLAN)
        self.assertEqual(list(mf.SEEDS["eval"]), list(range(927401, 927413)))
        self.assertFalse(set(mf.SEEDS["dev"]) & set(mf.SEEDS["eval"]))
        starts = set()
        for split, seeds in mf.SEEDS.items():
            for seed in seeds:
                params = mf.parameters(split, seed)
                for x, bound in zip(params[3], (.18, .06, 15, .11)):
                    self.assertEqual(x > bound, split == "eval")
                starts.add(mf.visible(mf.geometry(params, mf.FACTORS[0], 1, 0)))
        self.assertEqual(len(starts), 14)

    def test_factor_independence(self):
        first = mf.visible(mf.geometry(self.params, mf.FACTORS[0], 1, 0))
        for bits in mf.FACTORS:
            for rate in mf.RATES:
                self.assertEqual(mf.visible(mf.geometry(self.params, bits, rate, 0)), first)
        # Translation alone is rigid to within one pixel of rounding on each axis.
        x, y = self.params[3][2]*math.cos(self.params[2]), self.params[3][2]*math.sin(self.params[2])
        for bits in mf.FACTORS:
            off = (*bits[:2], 0, bits[3])
            on = (*bits[:2], 1, bits[3])
            for a, b in zip(mf.geometry(self.params, off, 1, 6), mf.geometry(self.params, on, 1, 6)):
                for (u,v), (s,t) in zip(a,b):
                    self.assertLessEqual(abs(s-u-x), 1)
                    self.assertLessEqual(abs(t-v-y), 1)

    def test_masks_and_omission_balance(self):
        frame = mf.geometry(self.params, mf.FACTORS[-1], 1, 6)
        rows = {k: (f, ids) for k, f, ids in mf.masks(frame, 0, range(5))}
        self.assertEqual(len(rows), 28)
        uniform = [rows["uniform", "intact", i][1] for i in range(5)]
        self.assertEqual([sum(i in ids for ids in uniform) for i in range(5)], [4]*5)
        f, ids = rows["leading", "leading", 0]
        self.assertEqual(list(map(len, f)), [4, 8, 8])
        self.assertLessEqual(max(x for x,y in f[0]), sorted(x for x,y in frame[0])[-2])
        dropped = [{i for i,p in enumerate(frame[j]) if p not in f[j]} for j in (1, 2)]
        self.assertEqual(dropped[0], dropped[1])
        opposed = rows["leading", "opposed", 0][0][2]
        a, b = [i for i,p in enumerate(frame[2]) if p not in opposed]
        self.assertEqual(b-a, 5)

    def test_coverage_and_collision_mutation(self):
        first, bank, trials = mf.generate(self.params)
        self.assertEqual(len(trials), 16*4*7*4)
        self.assertEqual(len(set(bank)), len(bank))
        key = (mf.FACTORS[0], "intact", "intact", 0, 2)
        trials[key][0][6] = -1
        with self.assertRaisesRegex(ValueError, "collision"):
            mf.check_collisions(trials)

    def test_uniform_weights_and_decode(self):
        first, bank, trials = mf.generate(self.params)
        results = mf.measure(first, bank, True)
        cells = mf.score(first, bank, trials, results)
        self.assertEqual(len(cells), 16*3*4*5)
        clean = cells[mf.FACTORS[0], "intact", "intact", "fixed"]
        self.assertEqual([clean[k+"_hit"] for k in mf.GRIDS], [1, .75, .25])
        self.assertEqual([clean[k+"_tie"] for k in mf.GRIDS], [0, .5, 1])
        self.assertEqual([clean[k+"_pair"] for k in mf.GRIDS], [1, .5, 0])
        self.assertEqual(clean["four_wrong"], 0)
        self.assertEqual(clean["five_wrong"], .25)
        self.assertEqual(clean["oracle_wrong"], 0)
        # Pool the 20 uniform cases directly and compare with the broker's two-stage average.
        values = []
        for i, rate in enumerate(mf.RATES):
            for rep in range(5):
                panels, _ = trials[mf.FACTORS[-1], "uniform", "leading", rep, rate]
                values.append(math.sqrt(results[panels[6]]["targets"][0][i]))
        self.assertAlmostEqual(mean(values), cells[mf.FACTORS[-1], "uniform", "leading", "targets"]["rms"])


class Controls(unittest.TestCase):
    def test_no_reused_prediction(self):
        predicted = [(0, 0), (10, 0), (20, 0), (30, 0), (40, 0)]
        seen = [(0, 0), (1, 0), (20, 0), (40, 0)]
        loss, indices = fr.assignment(seen, predicted, 0, 0)
        self.assertEqual(indices, (0, 1, 2, 4))
        self.assertEqual(loss, 81/4)
        self.assertEqual(fr.assignment([(x+3, y-1) for x,y in predicted], predicted, 3, -1)[0], 0)

    def test_identity_and_swaps(self):
        truth = (0, 1, 3, 4)
        self.assertEqual(mf.identity(truth, (1, 0, 4, 3)), (1, 2))
        self.assertEqual(mf.identity(truth, (1, 3, 0, 4)), (.75, 0))
        self.assertEqual(mf.identity(truth, (2, 1, 3, 4)), (.25, 0))
        self.assertEqual(mf.identity(truth, truth), (0, 0))

    def test_symmetry_control(self):
        ring = [(round(50*math.cos(i*math.pi/5)), round(40*math.sin(i*math.pi/5))) for i in range(10)]
        self.assertEqual(fr.symmetry(ring[2:]), (0, 0))
        self.assertNotEqual(fr.center(ring[2:]), (0, 0))

    def test_reordered_or_invalid_output(self):
        params = mf.parameters("dev", 412901)
        first = mf.visible(mf.geometry(params, mf.FACTORS[0], 1, 0))
        bank = [(0, first), (6, first)]
        reader = fr.Reader(first)
        replies = [(fr.binding(t, f), reader.measure(t, f)) for t, f in bank]
        mf.validate(bank, replies)
        for invalid in (replies[::-1], replies[:-1]):
            with self.assertRaises(ValueError):
                mf.validate(bank, invalid)
        replies[1][1]["fixed"][1][0][:2] = [0, 0]
        with self.assertRaisesRegex(ValueError, "injection"):
            mf.validate(bank, replies)

    def test_no_sandbox_fallback(self):
        with patch.object(mf, "sandbox", return_value=CompletedProcess([], 1, b"", b"Operation not permitted")):
            with self.assertRaisesRegex(RuntimeError, "launch"):
                mf.gate()


class PostRunChecks(unittest.TestCase):
    """Post-run verification, outside the frozen reader and scorer."""

    def test_complete_archive(self):
        import csv
        import itertools
        table = mf.ROOT/"reports/motion-factorial-cells.csv"
        self.assertEqual(hashlib.sha256(table.read_bytes()).hexdigest(),
                         "2f87a3fbb14c27d085c3150acfee7ef5b5e2372f7a1609a908b833760bc02ed2")
        with table.open() as stream:
            rows = list(csv.DictReader(stream))
        keys = [(tuple(int(row[k]) for k in "CDTZ"), row["targets"], row["references"], row["correction"])
                for row in rows]
        self.assertEqual(keys, list(itertools.product(mf.FACTORS, mf.TARGETS, mf.MASKS, mf.METHODS)))
        for row in rows:
            self.assertEqual([float(row["ends_"+metric]) for metric in ("hit", "pair", "tie")],
                             [.25, 0, 1])
            self.assertLessEqual(float(row["five_hit"]), .75)
            self.assertLessEqual(float(row["five_pair"]), .5)
            self.assertEqual(float(row["four_swaps"]), 0)

    def test_primary_via_dynamic_programming(self):
        # Reuse coordinates, rebuild leading masks, angles, shifts and minimum assignment
        # with an independent cost recursion indexed by the set of occupied slots.
        def cost(points, template):
            costs = {0: 0}
            for p in points:
                nxt = {}
                for used, total in costs.items():
                    for j, q in enumerate(template):
                        key = used | (1 << j)
                        if used != key:
                            nxt[key] = min(nxt.get(key, math.inf), total+abs(p-q)**2)
                costs = nxt
            return math.sqrt(min(costs.values())/len(points))

        def project(points, count, heading, ordering):
            # The plan fixes a common sector by ranking the OUTER points. Quantization
            # may change the ranking if each ring is projected separately.
            def key(pair):
                p = pair[0]
                return -p[0]*math.cos(heading)-p[1]*math.sin(heading), p
            ordered = sorted(zip(ordering, points), key=key)
            return [complex(*p) for _, p in ordered[count:]]

        scores = []
        for seed in mf.SEEDS["eval"]:
            params = mf.parameters("eval", seed)
            ref = mf.geometry(params, (0, 0, 0, 0), 1, 0)
            axis = [complex((x-128)/42, (y-128)/34) for x,y in ref[0]]
            gaps = []
            for bits in mf.FACTORS:
                for r in (-2, -1, 1, 2):
                    frame = mf.geometry(params, bits, r, 6)
                    targets = project(frame[0], 1, params[2], frame[0])
                    angle = math.pi/5 if abs(r) == 1 else 0
                    rot = complex(math.cos(angle), math.sin(angle))
                    moved = [rot*z/abs(z) for z in axis]
                    delta = 0
                    for ring, direction in ((1, -1), (2, 1)):
                        baseline = sum(complex(*p) for p in ref[ring])/10
                        for drop, sign in ((0, -1), (2, 1)):
                            offset = sum(project(frame[ring], drop, params[2], frame[2]))/(10-drop) - baseline
                            template = [128+128j+offset+complex(42*z.real, 34*z.imag) for z in moved]
                            delta += direction*sign*cost(targets, template)
                    gaps.append(delta)
            scores.append(mean(gaps))
        self.assertTrue(all(v > 0 for v in scores))
        self.assertAlmostEqual(mean(scores), 7.237309, places=6)
        low, high = mf.interval(scores)
        self.assertAlmostEqual(low, 6.716059, places=6)
        self.assertAlmostEqual(high, 7.790686, places=6)

    def test_midpoint_support(self):
        from collections import Counter
        from itertools import combinations
        counts = [Counter(), Counter()]
        for seed in mf.SEEDS["eval"]:
            params = mf.parameters("eval", seed)
            for bits in mf.FACTORS:
                scene = mf.geometry(params, bits, 1, 6)
                view = next(f for (name, mask, _), f, _ in mf.masks(scene, params[2], range(5))
                            if name == mask == "leading")
                mids = [((x+u)/2, (y+v)/2) for (x,y),(u,v) in combinations(view[2], 2)]
                support = max(sum(math.dist(k,p) <= 1.5 for k in mids) for p in mids)
                counts[bits[1]][support] += 1
        self.assertEqual(counts, [{3: 96}, {1: 60, 2: 36}])
