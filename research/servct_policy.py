"""Retrospective SERV-CT robustness and frozen motion coverage. No model fitting."""
import argparse
import csv
import hashlib
import itertools
import json
from collections import Counter
from decimal import Decimal
from math import isfinite
from pathlib import Path

import servct_dual as dual

R = dual.REPORTS
FLOORS = (100, 99, 95, 90, 75, 50)
POLICIES = ("without", "with")
EXAMPLES = {
    "transfer": ("HSM(level2)",),
    "reference": ("HSM(level3)", "DispNetC(KITTI)"),
    "specimen": ("DispNetC(SceneFlow)", "Stereo-UCL"),
    "stable": ("HSM(level1)", "HSM(level2)"),
}


def bp(value):
    """Convert percentages to integer hundredths of a percentage point."""
    n = Decimal(value) * 100
    if not n.is_finite() or n != int(n):
        raise ValueError("Expected two-place percentages")
    return int(n)


def published_rows():
    # The original replay checks method identity and computes exact decimal changes.
    contrasts = dual.published()
    with (R / "rim-visibility-ct.csv").open(encoding="utf-8", newline="") as f:
        rows = {}
        for row in csv.DictReader(f):
            name = row["method"]
            first = [bp(row["ct1_" + mask]) for mask in POLICIES]
            pairs = [first]
            for ref in ("ct2", "rgb2"):
                pairs.append([start + bp(contrasts["specimen_change_" + mask]
                                         ["ct1_to_" + ref]["change_pp"][name])
                              for start, mask in zip(first, POLICIES)])
            rows[name] = sum(pairs, [])
    if len(rows) != 13 or any(not 0 <= p <= 10000 for row in rows.values() for p in row):
        raise ValueError("Incomplete paper table")
    return rows


def bounds(a, b, percent):
    """Outer bounds on retained error A minus B, in pp. Inputs in 0.01 pp."""
    if not 0 < percent <= 100 or not 0 <= a <= 10000 or not 0 <= b <= 10000:
        raise ValueError("Invalid rate")
    # Work in half basis points until final division. Round endpoints outwards.
    kept = percent * 200
    def low(x):
        return max(0, 2 * x - 1 - (20000 - kept))

    def high(x):
        return min(kept, 2 * x + 1)

    return [(100000 * (low(a) - high(b)) // kept) / 1000,
            -(100000 * (low(b) - high(a)) // kept) / 1000]


def decision(deltas):
    """Input is signed A minus B on paired conditions, in 0.01 pp."""
    lo, hi = min(deltas), max(deltas)
    # Each printed rate can move by half a unit, hence a full unit for the gap.
    margin = max(lo, -hi) - 1
    if lo < 0 < hi:
        sign = "reversal"
    elif margin <= 0:
        sign = "unresolved"
    else:
        sign = "higher" if lo > 0 else "lower"
    return {"range_pp": [lo / 100, hi / 100], "direction": sign,
            "coverage_above_pct": (10000 - margin) / 100 if margin > 0 else None}


def classify(row, q):
    if row["direction"] == "reversal":
        return "reversal"
    if row["coverage_above_pct"] is None or q <= row["coverage_above_pct"]:
        return "unresolved"
    return row["direction"]


def rank_bounds(rows, q):
    """Bound rank within each cell first. Opponents must share the same condition."""
    allowance = 100 * (100 - q) + 1
    out = {}
    for name, scores in rows.items():
        best, worst = [], []
        for i, value in enumerate(scores):
            gaps = [row[i] - value for other, row in rows.items() if other != name]
            best.append(1 + sum(gap < -allowance for gap in gaps))
            worst.append(1 + sum(gap <= allowance for gap in gaps))
        out[name] = {"best": min(best), "worst": max(worst),
                     "worst_cells": [i for i, r in enumerate(worst) if r == max(worst)]}
    return out


def paper():
    rows = published_rows()
    ranking, target, transfer = [], [], []
    for a, b in itertools.combinations(sorted(rows), 2):
        diffs = [x - y for x, y in zip(rows[a], rows[b])]
        ranking.append(dict(a=a, b=b, **decision(diffs)))
        target.append(dict(a=a, b=b, **decision(diffs[2:])))
    for name, scores in rows.items():
        diffs = [v - scores[i % 2] for i, v in enumerate(scores[2:])]
        transfer.append(dict(method=name, changes_pp=[x / 100 for x in diffs], **decision(diffs)))
    groups = {"both_specimens": ranking, "second_only": target, "specimen_change": transfer}
    summary = {}
    for q in FLOORS:
        summary[str(q)] = {}
        for group, claims in groups.items():
            counts = Counter(classify(row, q) for row in claims)
            summary[str(q)][group] = {
                "total": len(claims), "strict": counts["higher"] + counts["lower"],
                "reversal": counts["reversal"], "unresolved": counts["unresolved"]}
    return {"summary": summary, **groups,
            "cell_order": [ref + "_" + mask for ref in ("ct1", "ct2", "rgb2")
                           for mask in POLICIES],
            "rank_bounds": {str(q): rank_bounds(rows, q) for q in FLOORS}}


def motion():
    """Condition on exact answered trial IDs. A rejected baseline is not a win."""
    data = json.loads((R / "workbench.json").read_text(encoding="utf-8"))
    if data["order"] != ["tool", "surface", "camera"]:
        raise ValueError("Unexpected motion labels")
    median = data["quantiles"].index(0.5)
    cutoff = data["cuts"][median]
    if not isfinite(cutoff) or cutoff <= 0:
        raise ValueError("Invalid median cutoff")
    seen = set()
    for split in ("train", "calibration", "ring", "ports"):
        _, start, n = data["splits"][split]
        seeds = set(range(start, start + n))
        if seen & seeds or not seeds:
            raise ValueError("Overlapping motion splits")
        seen.update(seeds)
    out = {}
    for case in ("coherent", "local", "frozen", "missing"):
        sides = {}
        for kind in ("ring", "ports"):
            record = data["results"][kind][case]
            calls, logits = record["calls"], record["logits"]
            baseline, raw, predictions = calls[1], calls[2], calls[2 + median]
            n = data["splits"][kind][2]
            if (any(len(a) != n for a in (baseline, raw, predictions))
                    or (logits is None) != (case == "missing")
                    or (logits is not None and len(logits) != n)):
                raise ValueError("Incomplete triplets")
            kept = [0, 0, 0]
            wins = losses = correct = 0
            withheld_wins = withheld_losses = withheld_pairs = 0
            for i, (ref, model, pred) in enumerate(zip(baseline, raw, predictions)):
                if any(len(row) != 3 for row in (ref, model, pred)):
                    raise ValueError("Missing motion cause")
                for j, truth in enumerate((1, 0, 0)):
                    if logits is None:
                        if (ref[j], model[j], pred[j]) != (-1, -1, -1):
                            raise ValueError("Answer without reference tracks")
                        continue
                    z = logits[i][j]
                    # Saved logits have eight decimal places. Fail on ambiguous rounding.
                    if not isfinite(z) or min(abs(z), abs(abs(z)-cutoff)) <= 5e-9:
                        raise ValueError("Unresolved saved margin")
                    if (ref[j] not in (0, 1) or model[j] != int(z > 0)
                            or pred[j] != (model[j] if abs(z) >= cutoff else -1)):
                        raise ValueError("Calls disagree with frozen screen")
                    if pred[j] == -1:
                        withheld_pairs += 1
                        withheld_wins += model[j] == truth and ref[j] != truth
                        withheld_losses += model[j] != truth and ref[j] == truth
                        continue
                    kept[j] += 1
                    correct += pred[j] == truth
                    wins += pred[j] == truth and ref[j] != truth
                    losses += pred[j] != truth and ref[j] == truth
            issued = sum(kept)
            balanced = all(4*n <= 10*k <= 6*n for k in kept)
            sides[kind] = dict(issued=issued, per_cause=n, kept=kept,
                               coverage_pct=round(100*issued/(3*n), 2), correct=correct,
                               wins=wins, losses=losses, ties=issued-wins-losses,
                               withheld=dict(paired=withheld_pairs, wins=withheld_wins,
                                             losses=withheld_losses),
                               gain_pp=round(100*(wins-losses)/issued, 3) if issued else None,
                               coverage_ok=balanced, passes=balanced and wins > losses)
        out[case] = dict(**sides, consistent_gain=all(s["passes"] for s in sides.values()))
    return {"cutoff": cutoff, "causes": data["order"], "cases": out}


def report():
    return {"protocol_sha256": hashlib.sha256((R / "servct-policy-plan.md").read_bytes()).hexdigest(),
            "paper": paper(), "synthetic_motion": motion(),
            "pixel_coverage": "unmeasured"}


def display(result):
    rows = published_rows()
    examples = {}
    for key, names in EXAMPLES.items():
        a = rows[names[0]]
        if len(names) == 1:
            a, b = a[2:], a[:2] * 2
        else:
            b = rows[names[1]]
        pairs = list(zip(a, b))
        gaps = [x-y for x, y in pairs]
        rule = decision(gaps)
        family = "specimen_change" if len(names) == 1 else "both_specimens"
        examples[key] = {"gaps": [d/100 for d in gaps], "floor": rule["coverage_above_pct"],
                         "levels": {q: {"limits": [bounds(x, y, int(q)) for x, y in pairs],
                                        "decision": classify(rule, int(q)), **stats[family]}
                                    for q, stats in result["paper"]["summary"].items()}}
    examples["leader"] = {q: ranks["HSM(level1)"]["worst"]
                          for q, ranks in result["paper"]["rank_bounds"].items()}
    return "window.servctPolicy=" + json.dumps(examples, separators=(",", ":")) + ";\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, help="local JSON from servct_dual.py score")
    parser.add_argument("--display", action="store_true", help="emit workbench data")
    args = parser.parse_args()
    if args.score:
        from servct_coverage import assess
        try:
            result = assess(json.loads(args.score.read_text(encoding="utf-8")))
        except (OSError, ValueError, KeyError, TypeError, ArithmeticError, AttributeError):
            parser.error("Expected complete SERV-CT sparse v1 results")
    else:
        result = report()
    if args.display:
        if args.score:
            parser.error("Pixel scores cannot replace the published table display")
        print(display(result), end="")
    else:
        print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
