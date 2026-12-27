"""RA1. Score published bench annotations offline, or verify the CC BY table."""
import argparse
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen
import xml.etree.ElementTree as ET

REPORTS = Path(__file__).resolve().parents[1] / "reports"
PLAN = REPORTS / "reverse-airflow-plan.md"
INPUT = REPORTS / "reverse-airflow-input.json"
RESULT = REPORTS / "reverse-airflow-receipt.json"
LOCK = "f0114fc0530aaac4604d77ac44d8c48b9f2034c90160a4c57809db6f2a52d4ec"
URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9500716/fullTextXML"
SOURCE = "8376bdf18bafb5c60983425330cfd3d294ba397ca22c82dc766bb138dbe9ca7b"
GROUPS = "ABCDEF"
NUMERIC = ("duration", "level", "joint")
READERS = NUMERIC + ("constant", "notch", "order", "reverse")
FIELDS = ("group", "block", "level", "duration", "label", "notched")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def digest(blob):
    return sha256(blob).hexdigest()


def expand(rows):
    grid = [[None]*7 for _ in rows]
    for i, row in enumerate(rows):
        j = 0
        for cell in row:
            while j < 7 and grid[i][j] is not None:
                j += 1
            h, w = [int(cell.get(k, 1)) for k in ("rowspan", "colspan")]
            require(h > 0 and w > 0 and i+h <= len(rows) and j+w <= 7, "span")
            for y in range(i, i+h):
                for x in range(j, j+w):
                    require(grid[y][x] is None, "overlap")
                    grid[y][x] = " ".join("".join(cell.itertext()).split())
    require(all(None not in r for r in grid), "missing cell")
    return grid


def extract(blob):
    require(digest(blob) == SOURCE, "unrecognized source")
    table, = [e for e in ET.fromstring(blob).iter("table-wrap") if e.findtext("label") == "Table 3"]
    _, columns, *cells = expand(list(table.iter("tr")))
    require(columns[2:6] == ["Level(cmH2O)", "Duration(Seconds)", "Emptying Reservoir",
                             "Bending Surface"], "header")
    groups, blocks, data = {}, {}, {}
    for i, (maker, model, level, duration, e, b, notch) in enumerate(cells, 1):
        require((e,b) in [("X",""), ("","X"), ("X","X")] and notch in ("Yes","No"), "flags")
        group = groups.setdefault(maker, len(groups))
        block = blocks.setdefault((maker, model), len(blocks)+1)
        data[f"{i:02d}"] = dict(group=GROUPS[group], block=block, level=int(level),
                                duration=int(duration), label=("E" if e else "")+("B" if b else ""),
                                notched=notch == "Yes")
    validate(data)
    return data


def validate(data):
    require(sorted(data) == [f"{i:02d}" for i in range(1,13)], "row inventory")
    for i, (key, r) in enumerate(sorted(data.items())):
        require(set(r) == set(FIELDS) and type(r["notched"]) is bool, "schema")
        require(all(type(r[k]) is int and r[k] > 0 for k in ("duration", "level", "block")), "numeric")
        require((r["group"], r["block"]) == ("ABBCCCCDDEEF"[i], int("122334455667"[i])), "group")
    require(Counter(v["label"] for v in data.values()) == {"E":7, "B":4, "EB":1}, "labels")
    require(len(paired(data)) == 4, "pair inventory")


def paired(data):
    pairs = []
    for block in range(1,8):
        ids = sorted(k for k,v in data.items() if v["block"] == block)
        if {data[i]["label"] for i in ids} == {"E","B"}:
            pairs.append(ids)
    return pairs


def balanced(y, p):
    return mean(F(sum(y[i] == label and p[i] == label for i in y), list(y.values()).count(label))
                for label in ("E","B"))


def value(r, axis):
    return r["duration"]*r["level"] if axis == "joint" else r[axis]


def vote(x, rule):
    twice_cut, left = rule
    if twice_cut is None:
        return left
    if 2*x == twice_cut:
        return "?"
    return left if 2*x < twice_cut else ("B" if left == "E" else "E")


def fit(x, y):
    vals = sorted(set(x.values()))
    cuts = [None]+[a+b for a,b in zip(vals, vals[1:])]
    quality = {rule: balanced(y, {k:vote(x[k], rule) for k in x})
               for rule in product(cuts, "EB")}
    best = max(quality.values())
    return [r for r,q in quality.items() if q == best]


def consensus(x, rules):
    votes = {vote(x, r) for r in rules}
    return votes.pop() if len(votes) == 1 else "?"


def train_ids(data, group):
    return sorted(k for k,v in data.items() if v["group"] != group and v["label"] != "EB")


def predict(data, reader):
    calls = {}
    for g in GROUPS:
        train = train_ids(data, g)
        if reader in NUMERIC:
            rules = fit({k:value(data[k], reader) for k in train}, {k:data[k]["label"] for k in train})
        for i,r in data.items():
            if r["group"] != g:
                continue
            if reader in NUMERIC:
                calls[i] = consensus(value(r, reader), rules)
            elif reader == "notch":
                votes = Counter(data[k]["label"] for k in train if data[k]["notched"] == r["notched"])
                calls[i] = "?" if votes["E"] == votes["B"] else max(votes, key=votes.get)
            elif reader in ("order", "reverse"):
                block = [k for k,v in data.items() if v["block"] == r["block"]]
                start = min(block) if reader == "order" else max(block)
                calls[i] = "E" if i == start else "B"
            else:
                require(reader == "constant", "reader")
                calls[i] = "E"
    return calls


def single(data):
    return {k:v["label"] for k,v in data.items() if v["label"] != "EB"}


def summary(data, calls):
    y = single(data)
    dual, = set(data)-set(y)
    hits = {c:sum(y[k] == calls[k] == c for k in y) for c in "EB"}
    by_group = {}
    for g in GROUPS:
        ids = [k for k in y if data[k]["group"] == g]
        by_group[g] = [sum(calls[k] == y[k] for k in ids), len(ids)]
    answered = sum(calls[k] != "?" for k in y)
    return dict(calls=calls, hits=hits, balanced=str(balanced(y,calls)), answered=answered,
                wrong=answered-sum(hits.values()), dual=calls[dual], by_group=by_group,
                macro=str(mean(F(*v) for v in by_group.values())))


def exchanges(data):
    pairs = paired(data)
    out = {}
    for mask in product("01", repeat=len(pairs)):
        copy = {k:dict(v) for k,v in data.items()}
        for bit, (a,b) in zip(mask, pairs):
            if bit == "1":
                copy[a]["label"], copy[b]["label"] = data[b]["label"], data[a]["label"]
        s = {r:balanced(single(copy), predict(copy, r)) for r in NUMERIC}
        s["contrast"] = s["duration"]-s["level"]
        out["".join(mask)] = {k:str(v) for k,v in s.items()}
    return out


def receipt(data):
    require(digest(PLAN.read_bytes()) == LOCK, "plan")
    validate(data)
    readers = {r:summary(data,predict(data,r)) for r in READERS}
    duration = readers["duration"]
    change = F(duration["balanced"])-F(readers["level"]["balanced"])
    passed = (change >= F(1,10) and duration["hits"]["E"] >= 6 and
              duration["hits"]["B"] >= 3 and duration["dual"] == "?")
    trials = exchanges(data)
    tail = {k:sum(F(row[k]) >= F(trials["0000"][k]) for row in trials.values())
            for k in ("duration","contrast")}
    leave = {}
    for g in GROUPS:
        labels = {i:v for i,v in single(data).items() if data[i]["group"] != g}
        d,l = [balanced(labels,readers[r]["calls"]) for r in ("duration","level")]
        leave[g] = str(d-l)
    return encode(dict(plan=LOCK, source=SOURCE, code=digest(Path(__file__).read_bytes()),
                       input=digest(encode(data)), readers=readers, passed=passed, contrast=str(change),
                       exchanges=trials, at_least=tail, pairs=paired(data), omit=leave))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="verify the open article table")
    args = parser.parse_args()
    if args.source:
        with urlopen(URL, timeout=55) as response:
            require(encode(extract(response.read(150001))) == INPUT.read_bytes(), "source replay")
    require(receipt(json.loads(INPUT.read_bytes())) == RESULT.read_bytes(), "receipt mismatch")
    print("RA1 replay passed", digest(RESULT.read_bytes()))
