"""MR1 physical phantom reference audit. Offline unless --source is explicit."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import permutations
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

REPORTS = Path(__file__).resolve().parents[1] / "reports"
PLAN = REPORTS / "mitral-reference-plan.md"
DEV = REPORTS / "mitral-reference-development.json"
INPUT = REPORTS / "mitral-reference-input.json"
OUTPUT = REPORTS / "mitral-reference-receipt.json"
LOCK = "bace193e011966514d01230c2a1280baa26d528efcbf3ae43919d6f46d3829a2"
SOURCES = {
    "pressure_atrium_ventricle": "843b0779a6ae6029b0136a227c49fa340461b3ed5f6ecc88c4839664109cd6ac",
    "Echo_meanMax_velPG": "dec3cd60e9d294ff88e79e90507aef687a46fd789693ca4976b46fe57596c429",
}
TRAIN = ("Medium-2.9", "Medium-4.4", "Medium-5.4")
TEST = ("Soft-2.9", "Soft-4.4", "Hard-4.4")
REFS = ("forward", "coupled", "mean20", "mean50", "p99", "opposite", "identity")
EPS = F(1, 10**9)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(blob):
    return sha256(blob).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def num(v):
    require(type(v) in (str, int, float), "numeric value required")
    return F(str(v))


def books():
    import openpyxl
    result = []
    for stem, expected in SOURCES.items():
        url = f"https://zenodo.org/records/10117609/files/{stem}.xlsx?download=1"
        with urlopen(url, timeout=35) as response:
            blob = response.read(420001)
        require(digest(blob) == expected, "unexpected workbook")
        result.append(openpyxl.load_workbook(io.BytesIO(blob), read_only=True, data_only=True))
    return result


def channel(rows, col):
    data = {}
    ended = False
    for row in rows:
        t, p = row[col:col+2]
        if t is None and p is None:
            ended = True
            continue
        ms = num(t)*1000
        require(not ended and ms == len(data)+1, "noncontiguous or repeated channel time")
        data[int(ms)] = num(p)
    return data


def pressure(rows):
    a, b = channel(rows, 0), channel(rows, 4)
    common = sorted(a.keys() & b.keys())
    diff = [a[k]-b[k] for k in common]
    require(len(diff) >= 50, "short recording")
    sums = [F(0)]
    for v in diff:
        sums.append(sums[-1]+v)
    out = dict(forward=max(diff), opposite=-min(diff),
               p99=sorted(diff)[(99*len(diff)+99)//100-1])
    for w in (20, 50):
        out[f"mean{w}"] = max(sums[j]-sums[j-w] for j in range(w, len(sums)))/w
    return [len(a), len(b), len(common)], out


def extract(workbooks, names):
    p, e = workbooks
    require(set(p.sheetnames) == {"README", *TRAIN, *TEST}, "pressure inventory")
    echo = {}
    for sheet, header in (("Velocity", "Max velocity (m/s)"),
                          ("Pressure gradient (mmHg)", "Max PG (mmHg)")):
        # Select summary cells only for the requested partition.
        s = e[sheet]
        require(s["D1"].value == header, "summary header")
        labels = [s[f"A{i}"].value for i in range(2, 8)]
        require(sorted(labels) == sorted(TRAIN+TEST), "case labels")
        echo[sheet] = {name: num(s[f"D{labels.index(name)+2}"].value) for name in names}
    data = {}
    for name in names:
        rows = list(p[name].values)
        require(rows[0][0:5:4] == ("Atrium", "Ventricle") and
                all(rows[1][i:i+2] == ("Time (s)", "Pressure, avg (mmHg)") for i in (0, 4)),
                "pressure units or order")
        counts, targets = pressure(rows[2:])
        targets["coupled"] = echo["Pressure gradient (mmHg)"][name]
        data[name] = dict(samples=counts, speed=str(echo["Velocity"][name]),
                          targets={k: str(x) for k, x in targets.items()})
    return data


def proxy(case):
    return 499*num(case["speed"])**2/F("133.322")


def label(case, ref):
    return proxy(case) if ref == "identity" else num(case["targets"][ref])


def validate(data, names):
    require(set(data) == set(names), "partition mismatch")
    for row in data.values():
        a, b, n = row["samples"]
        require(all(type(x) is int for x in (a, b, n)) and min(a, b) == n >= 50, "sample count")
        require(set(row["targets"]) == set(REFS)-{"identity"} and num(row["speed"]) > 0,
                "target inventory")


def calibrate(data, ref):
    validate(data, TRAIN)
    lookup = {k.split("-")[1]: label(data[k], ref) for k in TRAIN}
    avg = mean(lookup.values())
    return dict(lookup={k: str(v) for k, v in lookup.items()}, constant=str(avg),
                correction=str(avg-mean(proxy(data[k]) for k in TRAIN)))


def develop(data):
    require(digest(PLAN.read_bytes()) == LOCK, "plan changed")
    return encode(dict(plan=LOCK, code=digest(Path(__file__).read_bytes()), sources=SOURCES,
                       conditions=data, rules={r: calibrate(data, r) for r in REFS}))


def sign(x):
    return (x > EPS)-(x < -EPS)


def display(x):
    return round(float(x), 9)


def score(data, ref, rule, order=TEST):
    require(sorted(order) == sorted(TEST), "permutation")
    truth = [label(data[k], ref) for k in TEST]
    raw = [proxy(data[k]) for k in order]
    pred = dict(raw=raw, corrected=[v+num(rule["correction"]) for v in raw],
                constant=[num(rule["constant"])]*3,
                lookup=[num(rule["lookup"][k.split("-")[1]]) for k in TEST])
    err = {k: [x-y for x, y in zip(v, truth)] for k, v in pred.items()}
    delta = [abs(x)-abs(y) for x, y in zip(err["lookup"], err["corrected"])]
    wins = sum(x > EPS for x in delta)
    diff = mean(delta)
    ranking = sign(truth[2]-truth[1])*sign(raw[2]-raw[1])
    return dict(target=list(map(display, truth)), estimates={k: list(map(display, v)) for k,v in pred.items()},
                signed={k: list(map(display, v)) for k,v in err.items()},
                mae={k: display(mean(map(abs, v))) for k,v in err.items()},
                advantage=display(diff), wins=wins, ties=sum(abs(x) <= EPS for x in delta),
                drop=[display(mean(delta[:i]+delta[i+1:])) for i in range(3)],
                ranking=ranking, passed=diff > EPS and wins >= 2 and ranking == 1)


def receipt(dev, data):
    require(develop(dev["conditions"]) == encode(dev), "development lock")
    validate(data, TEST)
    results = {}
    for ref in REFS:
        rule = dev["rules"][ref]
        out = score(data, ref, rule)
        out["permutations"] = {}
        for order in permutations(TEST):
            s = score(data, ref, rule, order)
            key = "".join(str(TEST.index(x)+1) for x in order)
            out["permutations"][key] = dict(mae=s["mae"]["corrected"], passed=s["passed"])
        results[ref] = out
    gap = num(results["coupled"]["advantage"])-num(results["forward"]["advantage"])
    return encode(dict(development=digest(encode(dev)), input=digest(encode(data)), order=TEST,
                       results=results, advantage_gap=display(gap)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="replay two CC BY 4.0 workbooks")
    args = parser.parse_args()
    dev, data = json.loads(DEV.read_bytes()), json.loads(INPUT.read_bytes())
    if args.source:
        w = books()
        require(develop(extract(w, TRAIN)) == DEV.read_bytes(), "development data mismatch")
        require(encode(extract(w, TEST)) == INPUT.read_bytes(), "test data mismatch")
    require(receipt(dev, data) == OUTPUT.read_bytes(), "receipt mismatch")
    print("MR1 replay passed", digest(OUTPUT.read_bytes()))
