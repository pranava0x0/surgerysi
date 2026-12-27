"""Offline VL1 controls. No source downloads."""
import itertools
import json
import unittest

import valve_linkage as v


class Linkage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blob = v.INPUT.read_bytes()
        cls.data = v.parse(cls.blob)
        cls.record = json.loads(v.RECEIPT.read_bytes())
        cls.results = cls.record["results"]

    def test_replay(self):
        self.assertEqual(v.receipt(self.blob), v.RECEIPT.read_bytes())
        self.assertFalse(self.record["passed"])
        self.assertEqual([self.results[r]["joint"]["exact"] for r in v.READERS], [2, 2, 3, 0])

    def test_missing_and_malformed(self):
        self.assertEqual(len(self.data), 33)
        self.assertNotIn(("4D", "Soft-4.4", "Apex"), self.data)
        lines = self.blob.splitlines(keepends=True)
        for changed in (lines[:-1], lines + lines[-1:], lines[:1] + [b','.join(
                lines[1].split(b',')[:-1]) + b',NaN\n'] + lines[2:]):
            with self.assertRaises(ValueError):
                v.parse(b''.join(changed))

    def test_periodic(self):
        self.assertEqual(v.resample([0, 10])[::10], [0, 5, 10, 5])
        self.assertAlmostEqual(v.resample([0, 10])[-1], .5)
        self.assertEqual(v.resample(list(range(40))), list(range(40)))

    def test_features(self):
        x, y = [5, 1, -1], [4, -1, 1]
        self.assertEqual(v.feature(x, "sorted"), v.feature(y, "sorted"))
        self.assertNotEqual(v.feature(x, "ordered"), v.feature(y, "ordered"))
        self.assertEqual(v.feature(x, "clock"), v.feature([5, 500, 300], "clock"))
        self.assertEqual(v.feature(x, "shape"), v.feature([7, 9, 1], "shape"))
        with self.assertRaises(ValueError):
            v.feature([1, 7, 7], "shape")

    def test_ties(self):
        options = list(itertools.permutations(range(3), 2))
        self.assertEqual(v.assign([[0, 5e-10, 2], [0, 0, 2]], options), ([None, None], 2, 2))
        self.assertEqual(v.assign([[0, 2, 2], [2, 0, 0]], options), ([0, None], None, 2))
        self.assertEqual(v.nearest([[0, 1e-9], [0, 1.1e-9]]), [None, 0])

    def test_blind_reordering(self):
        for reader in v.READERS:
            costs = v.matrix(self.data, reader)
            for flipped in (False, True):
                step = -1 if flipped else 1
                moved = [row[::-1] for row in costs[::step]]
                links, unused, n = v.assign(moved, itertools.permutations(range(6), 5))
                restored = [None if j is None else 5-j for j in links[::step]]
                expected = self.results[reader]["joint"]
                self.assertEqual(v.score(restored)["links"], expected["links"])
                self.assertEqual((v.CASES[5-unused], n), (expected["unused"], expected["optima"]))

    def test_controls(self):
        for r in self.results.values():
            self.assertEqual(r["self_match"]["exact"], 5)
            self.assertEqual(r["self_match"]["unused"], v.MISSING)
            self.assertEqual(r["joint"]["possibilities"], 720)
            self.assertEqual(r["restricted"]["possibilities"], 12)
            for method in ("joint", "nearest", "restricted"):
                row = r[method]
                self.assertEqual(sum(row[k] for k in ("exact", "wrong", "withheld")), 5)
        self.assertEqual(self.results["ordered"]["joint"]["at_least"], 146)
        self.assertEqual(self.results["clock"]["joint"]["withheld"], 2)
        self.assertEqual(self.results["clock"]["nearest"]["links"].count("Hard-4.4"), 2)

    def test_exploratory(self):
        signs = self.record["exploratory_signs"]
        self.assertEqual(len(signs), 8)
        self.assertEqual(signs["+++"], self.results["ordered"]["joint"])
        self.assertEqual(signs["+-+"]["exact"], 4)
