"""Offline policy tests. All per-pixel scores here are software controls."""
import csv
import io
import itertools
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

import servct_coverage as coverage
import servct_dual as dual
import servct_policy as policy
import servct_stereo as stereo


class PaperPolicy(unittest.TestCase):
    def test_all_cells_and_replay(self):
        rows = {}
        for name in ("rim-visibility-ct", "servct-creaform"):
            with (dual.REPORTS / (name + ".csv")).open(encoding="utf-8") as f:
                for method, *rates in list(csv.reader(f))[1:]:
                    rows.setdefault(method, []).extend(int(v.replace(".", "")) for v in rates)
        self.assertEqual(policy.published_rows(), rows)
        saved = json.loads((dual.REPORTS / "servct-policy.json").read_text())
        self.assertEqual(policy.report(), saved)
        js = dual.REPORTS.parent / "docs" / "servct-policy-data.js"
        self.assertEqual(policy.display(saved), js.read_text())

    def test_every_pair_and_break_even(self):
        rows = policy.published_rows()
        data = policy.paper()
        for key, start in (("both_specimens", 0), ("second_only", 2)):
            self.assertEqual(len(data[key]), 78)
            for row in data[key]:
                ab = list(zip(rows[row["a"]][start:], rows[row["b"]][start:]))
                for q in policy.FLOORS:
                    limits = [policy.bounds(a, b, q) for a, b in ab]
                    expected = ("higher" if all(l > 0 for l, _ in limits) else
                                "lower" if all(h < 0 for _, h in limits) else
                                "reversal" if min(a-b for a, b in ab) < 0 < max(a-b for a, b in ab)
                                else "unresolved")
                    self.assertEqual(policy.classify(row, q), expected)
        self.assertEqual(data["summary"]["95"]["both_specimens"],
                         {"total": 78, "strict": 58, "reversal": 8, "unresolved": 12})
        self.assertEqual([r["method"] for r in data["specimen_change"]
                          if r["direction"] == "reversal"], ["HSM(level2)"])
        rule = policy.decision([501, 502])
        self.assertEqual(policy.classify(rule, 95), "unresolved")
        self.assertEqual(policy.classify(rule, 95.01), "higher")
        self.assertEqual(policy.classify(policy.decision([-1, -20]), 100), "unresolved")
        self.assertEqual(policy.bounds(1501, 1000, 95)[0], 0)

    def test_rank_cannot_pool_different_conditions(self):
        # One rival ahead per cell. Counting both as simultaneous losses is wrong.
        rows = {"A": [2000, 2000], "B": [1000, 3000], "C": [3000, 1000]}
        self.assertEqual(policy.rank_bounds(rows, 100)["A"]["worst"], 2)
        ranks = policy.paper()["rank_bounds"]
        self.assertEqual(ranks["95"]["HSM(level1)"],
                         {"best": 1, "worst": 4, "worst_cells": [0]})
        for q in policy.FLOORS:
            for name, scores in policy.published_rows().items():
                for i, p in enumerate(scores):
                    gaps = [policy.bounds(x[i], p, q) for k, x in policy.published_rows().items()
                            if k != name]
                    self.assertLessEqual(ranks[str(q)][name]["best"],
                                         1 + sum(high < 0 for _, high in gaps))
                    self.assertGreaterEqual(ranks[str(q)][name]["worst"],
                                            1 + sum(low <= 0 for low, _ in gaps))

    def test_enumerate_all_retained_subsets(self):
        # Enumerate independent selections with 0..5 errors out of 5.
        for k in range(1, 6):
            rates = [[100*sum(j < n for j in subset)/k
                      for subset in itertools.combinations(range(5), k)] for n in range(6)]
            for i, j in itertools.product(range(6), repeat=2):
                lo, hi = policy.bounds(2000*i, 2000*j, k*20)
                self.assertLessEqual(lo, min(rates[i])-max(rates[j]))
                self.assertGreaterEqual(hi, max(rates[i])-min(rates[j]))
                self.assertLessEqual(hi-(max(rates[i])-min(rates[j])), .051001)
                self.assertLessEqual(min(rates[i])-max(rates[j])-lo, .051001)

    def test_coverage_by_cause_not_overall(self):
        cases = policy.motion()["cases"]
        for kind, counts in (("ring", [36, 77, 35]), ("ports", [34, 95, 31])):
            row = cases["coherent"][kind]
            self.assertTrue(40 < row["coverage_pct"] < 60)
            self.assertEqual(row["kept"], counts)
            self.assertEqual(row["correct"], row["ties"])
            self.assertFalse(row["coverage_ok"])
            self.assertIsNone(cases["missing"][kind]["gain_pp"])
            self.assertEqual(cases["frozen"][kind]["kept"][2], 0)
        self.assertFalse(any(c["consistent_gain"] for c in cases.values()))

    def test_screen_removes_wins_and_missing_tracks_are_unscored(self):
        cases = policy.motion()["cases"]
        for kind, coherent, frozen in (("ring", 11, 100), ("ports", 2, 92)):
            for case, wins in (("coherent", coherent), ("frozen", frozen)):
                row = cases[case][kind]
                self.assertEqual(row["wins"], 0)
                self.assertEqual(row["withheld"],
                                 {"paired": 300-row["issued"], "wins": wins, "losses": 0})
            self.assertEqual(cases["missing"][kind]["withheld"]["paired"], 0)
        data = json.loads((dual.REPORTS / "workbench.json").read_text())
        data["cuts"][2] *= 2
        with patch.object(Path, "read_text", return_value=json.dumps(data)), self.assertRaises(ValueError):
            policy.motion()


def fixture(kept=280, switches=0, flat=False, dev_keep=280, extra_errors=0):
    """Force opposing references in selected views while preserving excess wins."""
    def make(pair):
        dev = pair in dual.DEVELOPMENT
        x = np.arange(len(stereo.X))
        d = np.where(x < 280, 10., 20.)
        if not dev:
            d[x < extra_errors] = 20.
        if flat and pair == 16:
            d.fill(10.)
        refs = {name: (np.full(len(x), 10.), np.zeros(len(x), int))
                for name in dual.sources(pair)}
        if not dev and pair < 9 + switches:
            refs["RGB" if pair % 2 else "CT"][0].fill(17.)
        stats = stereo.compare(d, x < (dev_keep if dev else kept), refs)
        return dict(pair=pair, median_depth_check_mm=dict.fromkeys(refs, 0.), **stats)

    test = [make(i) for i in dual.HOLDOUT]
    failures = stereo.verdict(test)
    return dict(protocol="SERV-CT sparse v1", development_sad_cutoff=1.,
                criteria_met=not failures, failed_criteria=failures,
                development={"views": [make(i) for i in dual.DEVELOPMENT]},
                holdout={"views": test})


class FrozenCoverage(unittest.TestCase):
    def test_cli_and_shift(self):
        with patch("sys.argv", ["servct_policy.py", "--score", "fixture.json"]), \
                patch.object(Path, "read_text", return_value=json.dumps(fixture(extra_errors=28))), \
                patch("sys.stdout", new_callable=io.StringIO) as out:
            policy.main()
        r = json.loads(out.getvalue())
        self.assertTrue(r["ranking_pass"])
        self.assertEqual(r["risk_direction"], "higher")
        self.assertEqual(r["risk_change_bounds"], [.1, .1])
        self.assertEqual(coverage.assess(fixture())["risk_direction"], "unresolved")

    def test_mixed_references_overturn_fixed_surface_wins(self):
        r = coverage.assess(fixture(switches=5))
        self.assertEqual(r["original_failures"], [])
        gains = r["holdout"]["matched_minus_screen"]
        self.assertGreater(min(gains["fixed_reference"].values()), 0)
        self.assertEqual(gains["lower"]["all_views"], -.125)
        self.assertEqual(gains["lower"]["use_rgb"], [9, 11, 13])
        self.assertFalse(r["ranking_pass"])

    def test_one_omission_erases_gain(self):
        r = coverage.assess(fixture(switches=3, flat=True))
        self.assertEqual(r["original_failures"], [])
        worst = r["holdout"]["matched_minus_screen"]["lower"]
        self.assertGreater(worst["all_views"], 0)
        self.assertEqual(worst["bound"], 0)
        self.assertIn(worst["omit"], range(12, 16))
        self.assertFalse(r["ranking_pass"])

    def test_no_answers_and_unequal_coverage(self):
        for kw in (dict(kept=0), dict(dev_keep=0), dict(kept=223), dict(dev_keep=110, kept=145)):
            r = coverage.assess(fixture(**kw))
            self.assertFalse(r["ranking_pass"])
            self.assertIsNone(r["risk_change_bounds"])
            self.assertEqual(r["risk_direction"], "withhold")
        self.assertTrue(coverage.assess(fixture(kept=224))["ranking_pass"])

    def test_missing_invalid_or_conflicting_input(self):
        for key, value in (("pair", 1), ("coverage", .7), ("matched", None),
                           ("median_depth_check_mm", {"CT": 0.}), ("kept_visible", 561)):
            obj = fixture()
            obj["holdout"]["views"][0][key] = value
            with self.assertRaises((ValueError, TypeError)):
                coverage.assess(obj)
        for key, value in (("criteria_met", False), ("development_sad_cutoff", float("nan"))):
            with self.assertRaises(ValueError):
                coverage.assess(dict(fixture(), **{key: value}))
        obj = fixture()
        obj["development"]["views"].pop()
        with self.assertRaises(ValueError):
            coverage.assess(obj)


if __name__ == "__main__":
    unittest.main()
