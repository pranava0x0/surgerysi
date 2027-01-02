"""Offline SERV-CT v1 inventory, paper sensitivity check and prospective stereo test."""
import argparse
import csv
import itertools
from math import comb
import json
import re
from decimal import Decimal
from pathlib import Path
from statistics import median

REPORTS = Path(__file__).resolve().parents[1] / "reports"
DEVELOPMENT = range(1, 9)
HOLDOUT = range(9, 17)


def published():
    """Compare displayed percentages only. Keep decimal precision for ranking."""
    scores = {}
    for key, table in (("ct", "rim-visibility-ct"), ("rgb", "servct-creaform")):
        with (REPORTS / (table + ".csv")).open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for policy in ("without", "with"):
            values = {row["method"]: Decimal(row[key + "2_" + policy]) for row in rows}
            if len(rows) != 13 or len(values) != 13 or not all(0 <= v <= 100 for v in values.values()):
                raise ValueError("Invalid published means")
            scores[key + "_" + policy] = values
            if key == "ct":
                scores["dev_" + policy] = {r["method"]: Decimal(r["ct1_" + policy]) for r in rows}
    names = sorted(scores["ct_without"])
    if any(sorted(s) != names for s in scores.values()):
        raise ValueError("Method mismatch")

    def compare(a, b):
        before, after = scores[a], scores[b]
        shifts = {m: after[m] - before[m] for m in names}
        flips = [[i, j] for i, j in itertools.combinations(names, 2)
                 if (before[i] - before[j]) * (after[i] - after[j]) < 0]
        return {"reversals": flips, "median_abs_pp": str(median(map(abs, shifts.values()))),
                "change_pp": {m: str(v) for m, v in shifts.items()}}

    def across_specimens(policy):
        ct = compare("dev_" + policy, "ct_" + policy)
        rgb = compare("dev_" + policy, "rgb_" + policy)
        return {"ct1_to_ct2": ct, "ct1_to_rgb2": rgb,
                "direction_reversals": [m for m in names if Decimal(ct["change_pp"][m]) *
                                        Decimal(rgb["change_pp"][m]) < 0]}

    return {"source": "SERV-CT Tables 2 to 4, published mean bad3 (%)",
            "method_pairs": comb(len(names), 2),
            "specimen_change_without": across_specimens("without"),
            "specimen_change_with": across_specimens("with"),
            "ct_to_rgb_without": compare("ct_without", "rgb_without"),
            "ct_to_rgb_with": compare("ct_with", "rgb_with"),
            "include_occlusions_ct": compare("ct_without", "ct_with"),
            "include_occlusions_rgb": compare("rgb_without", "rgb_with")}


def metadata(record):
    """Inspect a saved version response. Never follow links or emit arbitrary fields."""
    files = record["files"]
    if (record["doi"].lower() != "10.5522/04/26352199.v1" or record["version"] != 1
            or len(files) != 2 or {f["id"] for f in files} != {47855530, 47857471}
            or {f["name"] for f in files} != {"SERV-CT.zip", "SERV-CT-ALL.zip"}):
        raise ValueError("Wrong release")
    result = {}
    for f in files:
        size = f["size"]
        checksum = f.get("computed_md5")
        if type(size) is not int or size <= 0 or not re.fullmatch("[0-9a-fA-F]{32}", checksum or ""):
            raise ValueError("Missing exact size or repository checksum")
        result[f["name"]] = {"bytes": size, "id": f["id"], "computed_md5": checksum,
                             "within_scope": f["name"] == "SERV-CT.zip" and size <= 30_000_000}
    return result


def sources(pair):
    return ("CT",) if pair in DEVELOPMENT else ("CT", "RGB")


def paths(pair):
    if pair not in DEVELOPMENT and pair not in HOLDOUT:
        raise ValueError("Unknown pair")
    base = Path("Experiment_1" if pair in DEVELOPMENT else "Experiment_2")
    image = f"{pair:03d}.png"
    yield base / "Left_rectified" / image
    yield base / "Right_rectified" / image
    yield base / "Rectified_calibration" / f"{pair:03d}.json"
    for ref in sources(pair):
        for field in ("DepthL", "DepthR", "Disparity", "OcclusionL", "OcclusionR"):
            yield base / ("Ground_truth_" + ref) / field / image


def inventory(root):
    entries = {}
    for pair in itertools.chain(DEVELOPMENT, HOLDOUT):
        for name in paths(pair):
            path = root / name
            if not path.resolve().is_relative_to(root.resolve()):
                raise ValueError("Invalid core path")
            entries[name.as_posix()] = path.stat().st_size if path.is_file() else None
    return {"core_bytes": entries, "missing_or_empty": sum(not n for n in entries.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("published", help="compare paper means")
    for name in ("inventory", "score"):
        commands.add_parser(name).add_argument("root", type=Path, help="extracted SERV-CT root")
    commands.add_parser("metadata").add_argument("record", type=Path, help="saved Figshare v1 JSON")
    args = parser.parse_args()
    try:
        if args.command == "published":
            result = published()
        elif args.command == "metadata":
            result = metadata(json.loads(args.record.read_text(encoding="utf-8")))
        else:
            result = inventory(args.root)
            if args.command == "score":
                if result["missing_or_empty"]:
                    parser.error("Missing or empty core files. Run inventory first.")
                from servct_stereo import InvalidGeometry, evaluate
                try:
                    result = evaluate(args.root, DEVELOPMENT, HOLDOUT, paths, sources)
                except InvalidGeometry as exc:
                    parser.error(str(exc))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, OSError, ValueError, TypeError, AttributeError, ArithmeticError):
        parser.error("Invalid input or failed numeric check")


if __name__ == "__main__":
    main()
