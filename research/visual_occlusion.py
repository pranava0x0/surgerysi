"""VH1 occlusion stress. Offline by default. --fetch emits only derived CSV."""
import csv
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

REV = "556d7437c6b11c51925724525e3f0270f1de1d10"
BASE = f"https://raw.githubusercontent.com/BrunoSil22/SurgT-Event-Annotations/{REV}"
DOCUMENTS = {
    "LICENSE": "9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411",
    "README.md": "79fddac76254f997b64f587929916280a3e3a1ba38b51bf87e4cb70b8aeb2480",
    "docs/EVENTS.md": "56c2a8c05cc13acabcb3acd6897d2a2537bbf37c183d483b1ba63fdf0bd4d420",
}
TABLE = Path(__file__).resolve().parents[1] / "reports/visual-occlusion.csv"
DIGEST = "0629de122989f1a78841a2d2000fc2a9ddc46626b6b3d684dfb9837f89425001"
SPLITS = {"Validation": 3, "Test": 5}
FILES = [(split, i, j) for split, n in SPLITS.items()
         for i in range(1, n + 1) for j in range(1, 5)]
RATES = (-2, -1, 1, 2)
GRIDS = {"four": (0, 6, 8, 12), "five": (0, 3, 6, 9, 12),
         "regular4": (0, 4, 8, 12), "seven": tuple(range(0, 13, 2))}


def lengths(events):
    intervals = []
    for event in events:
        if event["type"] != "i_o":
            continue
        a, b = event["start_frame"], event["end_frame"]
        if type(a) != int or type(b) != int or not 0 <= a <= b:
            raise ValueError("invalid interval")
        intervals.append((a, b))
    merged = []
    for a, b in sorted(intervals):
        if merged and a <= merged[-1][1] + 1:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    return len(intervals), sorted(b - a + 1 for a, b in merged)


def retrieve(path):
    with urlopen(f"{BASE}/{path}", timeout=25) as response:
        raw = response.read(65537)
    if len(raw) > 65536:
        raise ValueError(path)
    return raw


def check_documents():
    for path, expected in DOCUMENTS.items():
        if hashlib.sha256(retrieve(path)).hexdigest() != expected:
            raise ValueError(f"Review changed upstream document: {path}")


def fetch(key):
    split, i, j = key
    name = f"case_{i}_{j}"
    raw = retrieve(f"annotations/{split}/{name}_events.json")
    obj = json.loads(raw)
    if obj["video_id"] != name or obj["dataset"] != "SurgT":
        raise ValueError(key)
    n, runs = lengths(obj["events"])
    return (*key, hashlib.sha256(raw).hexdigest(), len(raw), n, " ".join(map(str, runs)))


def read():
    data = TABLE.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("changed annotation table")
    rows = list(csv.DictReader(data.decode().splitlines()))
    if [(r["split"], int(r["prefix"]), int(r["sequence"])) for r in rows] != FILES:
        raise ValueError("missing or reordered files")
    return rows


@lru_cache(None)
def unique(ticks):
    paths = [tuple(r * t % 12 for t in ticks) for r in RATES]
    return mean(paths.count(path) == 1 for path in paths)


@lru_cache(None)
def exposure(grid, length, scale):
    stop = 12 * scale
    width = min(length, stop - 1)
    return mean(unique(tuple(t for t in grid if not start <= scale*t < start + width))
                for start in range(1, stop - width + 1))


def study(rows, scale):
    if len({row.get("split") for row in rows}) != 1:
        raise ValueError("supply one split at a time")
    groups = {}
    for row in rows:
        runs = list(map(int, row["lengths"].split()))
        if runs:
            groups.setdefault(row["prefix"], []).append(
                [mean(exposure(grid, n, scale) for n in runs) for grid in GRIDS.values()])
    cases = [list(map(mean, zip(*files))) for files in groups.values()]
    diffs = [case[0] - case[1] for case in cases]
    drops = [mean(diffs[:i] + diffs[i+1:]) for i in range(len(diffs))] if len(diffs) > 1 else []
    return list(map(mean, zip(*cases))), diffs, drops


def main():
    print("grids", *GRIDS)
    for n in (0, 71):
        print("width", n, *[exposure(g, n, 6) for g in GRIDS.values()])
    rows = read()
    for split in SPLITS:
        subset = [r for r in rows if r["split"] == split]
        runs = [int(n) for r in subset for n in r["lengths"].split()]
        eligible = [r for r in subset if r["lengths"]]
        print(split, "eligible files", len(eligible), "of", len(subset),
              "equally weighted prefixes", sorted({r["prefix"] for r in eligible}))
        print(split, "bytes", sum(int(r["bytes"]) for r in subset),
              "excluded", [r["prefix"]+"_"+r["sequence"] for r in subset if not r["lengths"]],
              "raw", sum(int(r["events"]) for r in subset), "runs", len(runs),
              "range", min(runs), max(runs))
        for scale in (6, 3, 12):
            scores, diffs, drops = study(subset, scale)
            print(scale, "capped", sum(n >= 12*scale for n in runs),
                  "means / delta / drops / cases", *[f"{v:.6f}" for v in
                  scores + [mean(diffs)] + ([min(drops), max(drops)] if drops else []) + diffs])


if __name__ == "__main__":
    if sys.argv[1:] == ["--fetch"]:
        check_documents()
        with ThreadPoolExecutor(4) as pool:
            records = list(pool.map(fetch, FILES))
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow("split prefix sequence sha256 bytes events lengths".split())
        writer.writerows(records)
    elif len(sys.argv) == 1:
        main()
    else:
        sys.exit("optional argument: --fetch")
