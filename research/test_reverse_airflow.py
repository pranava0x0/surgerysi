"""RA1: offline extraction, leakage, controls and full enumeration checks."""
from copy import deepcopy
from fractions import Fraction as F
import json
import unittest
from xml.etree import ElementTree as ET

import reverse_airflow as ra


def independent(rows, axis):
    """Use signed ranks and integer class weights, with no shared fitting code."""
    calls = {}
    for i, test in rows.items():
        train = [r for r in rows.values() if r["group"] != test["group"] and r["label"] in ("E","B")]
        ne = sum(r["label"] == "E" for r in train)
        nb = len(train)-ne

        def x(r):
            return r[axis] if axis != "joint" else r["level"]*r["duration"]

        best, choices = -1, set()
        for orientation in (-1, 1):
            vals = sorted({orientation*x(r) for r in train})
            bounds = [-float("inf")] + [(a+b)/2 for a,b in zip(vals,vals[1:])] + [float("inf")]
            for bound in bounds:
                score = sum((nb if r["label"] == "E" else ne) for r in train
                            if (orientation*x(r) < bound) == (r["label"] == "E"))
                if score > best:
                    best, choices = score, set()
                if score == best:
                    z = orientation*x(test)
                    choices.add("E" if z < bound else "B" if z > bound else "?")
        calls[i] = next(iter(choices)) if len(choices) == 1 else "?"
    return calls


class AirflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(ra.INPUT.read_bytes())
        cls.result = json.loads(ra.RESULT.read_bytes())

    def test_replay_and_order_independence(self):
        self.assertEqual(ra.receipt(self.rows), ra.RESULT.read_bytes())
        reverse = dict(reversed(list(self.rows.items())))
        self.assertEqual(ra.receipt(reverse), ra.RESULT.read_bytes())

    def test_spans_and_malformed_input(self):
        cells = ET.fromstring('<table><tr><td rowspan="2" colspan="2">A</td><td colspan="5">B</td></tr>'
                              '<tr><td colspan="5">C</td></tr></table>')
        self.assertEqual(ra.expand(list(cells)), [list("AABBBBB"), list("AACCCCC")])
        for width in ("4","6","0"):
            cells[1][0].set("colspan",width)
            with self.assertRaises(ValueError):
                ra.expand(list(cells))
        for field, value in (("group","B"), ("block",3), ("label","B"), ("duration",True), ("level",0)):
            bad = deepcopy(self.rows)
            bad["01"][field] = value
            with self.assertRaises(ValueError):
                ra.validate(bad)
        with self.assertRaisesRegex(ValueError, "source"):
            ra.extract(b"<html>login</html>")

    def test_no_group_leakage(self):
        for group in "ABCDEF":
            train = set(ra.train_ids(self.rows, group))
            test = {k for k,r in self.rows.items() if r["group"] == group}
            self.assertFalse(test & train)
            self.assertNotIn("10", train)
            self.assertEqual(train | test | {"10"}, set(self.rows))
            changed = deepcopy(self.rows)
            for i in test:
                changed[i]["label"] = "B" if changed[i]["label"] == "E" else "E"
            for axis in ra.NUMERIC + ("notch",):
                calls = ra.predict(changed, axis)
                for i in test:
                    self.assertEqual(calls[i], self.result["readers"][axis]["calls"][i])
        self.assertFalse(set(ra.train_ids(self.rows, "C")) & {"04","05","06","07"})

    def test_consensus_and_midpoint_veto(self):
        self.assertEqual(ra.consensus(3, [(6,"E"),(8,"E")]), "?")
        self.assertEqual(ra.consensus(2, [(6,"B"),(8,"E")]), "?")
        self.assertEqual(ra.consensus(2, [(6,"E"),(8,"E")]), "E")
        rules = ra.fit({"a":1,"b":1}, {"a":"E","b":"B"})
        self.assertEqual(ra.consensus(1,rules), "?")

    def test_all_relabelings_by_separate_solver(self):
        trials = self.result["exchanges"]
        self.assertEqual(len(trials), 16)
        for mask, scores in trials.items():
            data = deepcopy(self.rows)
            for bit, (a,b) in zip(mask, [("02","03"),("04","05"),("06","07"),("08","09")]):
                if bit == "1":
                    data[a]["label"], data[b]["label"] = "B", "E"
            for key in ("duration","level","joint"):
                calls = independent(data,key)
                self.assertEqual(calls, ra.predict(data,key))
                hits = [r["label"] for i,r in data.items() if r["label"] == calls[i]]
                self.assertEqual(F(scores[key]), F(hits.count("E"),14)+F(hits.count("B"),8))
                self.assertEqual(F(scores["contrast"]), F(scores["duration"])-F(scores["level"]))
        self.assertEqual(self.result["at_least"], {"contrast":5, "duration":1})

    def test_shortcut_and_failure(self):
        readers = self.result["readers"]
        self.assertEqual(readers["order"]["calls"], readers["duration"]["calls"])
        self.assertEqual(readers["reverse"]["wrong"], 8)
        self.assertEqual(readers["duration"]["dual"], "E")
        self.assertEqual(readers["level"]["dual"], "B")
        self.assertFalse(self.result["passed"])
        self.assertEqual(readers["notch"]["answered"], 10)
        self.assertEqual(readers["notch"]["balanced"], "3/7")

    def test_weighting_reverses_the_order(self):
        d,l = [self.result["readers"][k] for k in ("duration","level")]
        self.assertEqual(F(d["balanced"])-F(l["balanced"]), F(5,28))
        self.assertEqual(F(d["macro"])-F(l["macro"]), F(-1,12))
        self.assertEqual(self.result["omit"]["C"], "-1/10")


if __name__ == "__main__":
    unittest.main()
