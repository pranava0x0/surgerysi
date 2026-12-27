"""VL1. Offline by default. --source verifies CC BY 4.0 phantom workbooks in RAM."""
import argparse
import csv
import hashlib
import io
from itertools import permutations, product
import json
from math import fsum, isfinite, sqrt
from pathlib import Path
from urllib.request import urlopen

BASE = Path(__file__).resolve().parents[1] / "reports"
INPUT = BASE / "valve-linkage-input.csv"
PLAN = BASE / "valve-linkage-plan.md"
RECEIPT = BASE / "valve-linkage-receipt.json"
URL = "https://zenodo.org/records/10117609/files/"
HASHES = {"2D": "ab176c29f1cf033a9f551376937687e3e1a6f6cd4cecfc01ca12d701eac96dbd",
          "4D": "e62df846bace4b5112de365adcb1b58115768de92744c7ee441c7b3f499ff640"}
PLAN_HASH = "a57bf7bcf8a3c40bc4a39332d115bacea88f6c059d83719d180189bb17b645c5"
CASES = ("Soft-2.9", "Medium-2.9", "Soft-4.4", "Medium-4.4", "Hard-4.4", "Medium-5.4")
MISSING = "Soft-4.4"
QUERIES = tuple(c for c in CASES if c != MISSING)
PLANES = ("Apex", "Atrium", "Aortic valve")
READERS = ("ordered", "sorted", "clock", "shape")
HEADER = ["mode", "setting", "plane", "cycle_proxy_ms"] + [f"phase_{j}" for j in range(40)]
EPS = 1e-9


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def resample(values):
    n = len(values)
    result = []
    for j in range(40):
        i, r = divmod(j*n, 40)
        result.append(((40-r)*values[i] + r*values[(i+1) % n])/40)
    return result


def source_bytes():
    import openpyxl  # Only for public source replay.
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(HEADER)
    for mode, expected in HASHES.items():
        with urlopen(URL + f"MRI_{mode}-PC_flow.xlsx?download=1", timeout=25) as response:
            blob = response.read(50001)
        require(sha(blob) == expected, "changed workbook")
        book = openpyxl.load_workbook(io.BytesIO(blob), read_only=True)
        require(sorted(book.sheetnames) == sorted(["README", *CASES]), "unexpected sheets")
        for case in CASES:
            rows = list(book[case].values)
            if mode == "4D" and case == MISSING:
                require(rows == [("No 4D PC-MRI data is available for this case.",)], "missingness")
                continue
            n = 35 if mode == "2D" else 40
            require(len(rows) == n+2, "unexpected length")
            for plane, col in zip(PLANES, (0, 5, 10)):
                require(rows[0][col] == plane and rows[1][col:col+2] ==
                        ("Time (ms)", "Total flow (ml/s)"), "unexpected field")
                times, flows = map(list, zip(*[(float(r[col]), float(r[col+1])) for r in rows[2:]]))
                require(times[0] == 0 and all(x < y for x, y in zip(times, times[1:]))
                        and all(map(isfinite, times+flows)), "invalid samples")
                values = [times[-1]*n/(n-1), *resample(flows)]
                out.writerow([mode, case, plane, *(f"{x:.10f}" for x in values)])
        book.close()
    return buf.getvalue().encode()


def parse(blob):
    rows = csv.reader(io.StringIO(blob.decode()))
    require(next(rows, []) == HEADER, "header")
    data = {}
    for row in rows:
        key = tuple(row[:3])
        nums = list(map(float, row[3:]))
        require(key not in data and len(nums) == 41 and all(map(isfinite, nums))
                and nums[0] > 0, "duplicate or invalid series")
        data[key] = nums
    require(data.keys() == {(m, c, p) for m, labels in (("2D", CASES), ("4D", QUERIES))
                            for c in labels for p in PLANES}, "incomplete inventory")
    return data


def rms(v):
    return sqrt(fsum(x*x for x in v)/len(v))


def feature(row, reader, polarity=1):
    if reader == "clock":
        return [row[0]]
    vals = [v * polarity for v in row[1:]]
    if reader == "ordered":
        return vals
    if reader == "sorted":
        return sorted(vals)
    require(reader == "shape", "unknown reader")
    avg = fsum(vals)/len(vals)
    centered = [v-avg for v in vals]
    scale = rms(centered)
    require(scale > 0, "constant shape")
    return [v/scale for v in centered]


def matrix(data, reader, omit=None, mode="4D", signs=(1, 1, 1)):
    def vector(m, label, direction):
        return [x for p, s in zip(PLANES, direction) if p != omit
                for x in feature(data[m, label, p], reader, s)]
    gallery = [vector("2D", c, (1, 1, 1)) for c in CASES]
    queries = [vector(mode, q, signs) for q in QUERIES]
    return [[rms([x-y for x, y in zip(a, b)]) for b in gallery] for a in queries]


def consensus(choices):
    return next(iter(choices)) if len(choices) == 1 else None


def nearest(costs):
    return [consensus({i for i, x in enumerate(row) if x-min(row) <= EPS}) for row in costs]


def assign(costs, allowed):
    scores = [(fsum(row[j] for row, j in zip(costs, order)), order) for order in allowed]
    best = min(scores)[0]
    winners = [order for cost, order in scores if cost-best <= EPS]
    unused = {next(i for i in range(len(costs[0])) if i not in w) for w in winners}
    return [consensus(set(x)) for x in zip(*winners)], consensus(unused), len(winners)


def group(c):
    return c.split("-")[1]


def score(indices):
    links = [CASES[j] if j is not None else None for j in indices]
    exact = sum(q == dest for q, dest in zip(QUERIES, links))
    return dict(links=links, exact=exact, withheld=links.count(None),
                wrong=len(links)-links.count(None)-exact, decoy=links.count(MISSING),
                output=sum(group(q) == group(d) for q, d in zip(QUERIES, links) if d))


def evaluate(costs, restricted=False):
    # Only the explicitly restricted diagnostic uses the suffix to form candidates.
    orders = [o for o in permutations(range(len(CASES)), len(QUERIES)) if not restricted or
              all(group(q) == group(CASES[j]) for q, j in zip(QUERIES, o))]
    links, unused, n = assign(costs, orders)
    out = score(links)
    out.update(unused=CASES[unused] if unused is not None else None, optima=n,
               at_least=sum(score(o)["exact"] >= out["exact"] for o in orders),
               possibilities=len(orders))
    return out


def run(blob):
    require(sha(PLAN.read_bytes()) == PLAN_HASH, "design lock")
    data = parse(blob)
    results = {}
    for reader in READERS:
        costs = matrix(data, reader)
        results[reader] = dict(
            costs=[[round(v, 8) for v in row] for row in costs],
            nearest=score(nearest(costs)), joint=evaluate(costs), restricted=evaluate(costs, True),
            drop={p: evaluate(matrix(data, reader, omit=p)) for p in PLANES},
            self_match=evaluate(matrix(data, reader, mode="2D")))
    hits = {k: v["joint"]["exact"] for k, v in results.items()}
    passed = (hits["ordered"] == 5 and results["ordered"]["joint"]["unused"] == MISSING
              and hits["ordered"] > max(hits["clock"], hits["sorted"]))
    # Exploratory only. Keep all 8 orientations, never select a sign by score.
    orientation = {"".join("+" if s == 1 else "-" for s in signs):
                   evaluate(matrix(data, "ordered", signs=signs))
                   for signs in product((1, -1), repeat=3)}
    return dict(source_sha256=HASHES, input_sha256=sha(blob), plan_sha256=PLAN_HASH,
                code_sha256=sha(Path(__file__).read_bytes()), passed=passed,
                queries=QUERIES, gallery=CASES, results=results, exploratory_signs=orientation)


def receipt(blob):
    return (json.dumps(run(blob), indent=2, sort_keys=True) + "\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="rederive inputs from Zenodo")
    args = parser.parse_args()
    local = INPUT.read_bytes()
    if args.source:
        require(source_bytes() == local, "source replay mismatch")
    require(receipt(local) == RECEIPT.read_bytes(), "receipt mismatch")
    print("VL1 replay passed", sha(RECEIPT.read_bytes()))
