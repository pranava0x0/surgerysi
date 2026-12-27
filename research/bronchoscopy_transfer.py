"""BT1: check the aggregate receipt offline or recompute it in memory with --source."""
import argparse
from decimal import Decimal, ROUND_HALF_EVEN
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1] / "reports"
PLAN = ROOT / "bronchoscopy-transfer-plan.md"
RESULT = ROOT / "bronchoscopy-transfer-receipt.json"
LOCK = "133a6a557178a887120a69983c86763bd77862e5ce98f21f45ed88cbe01dd976"
PIN = "2a8b58b3e56ec025498beda8b5c0dfc648f8bb34"
URL = ("https://raw.githubusercontent.com/SIRGLab/bronchoscopy-dataset-and-benchmark/"
       + PIN + "/results/ate_per_sequence.json")
SOURCE = "0c32ca25274568c8a8ff295bfab97a5498209d7669a205bf5d4ca53645d53942"
METHODS = ("loftr", "shitomasi", "sift", "orb", "superglue")
LEVELS = ("000", "00000", "111", "11", "0011", "11", "1111")
GROUPS = tuple(f"{i:03}" for i in range(len(LEVELS)))
UNIT = 10**6


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(b):
    return sha256(b).hexdigest()


def encode(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def unique(items):
    d = dict(items)
    require(len(d) == len(items), "duplicate key")
    return d


def read(b):
    return json.loads(b, object_pairs_hook=unique, parse_float=Decimal)


def reduce_scores(raw):
    # Whitelist static phantom keys. Never emit original trajectory scores.
    expected = {f"stable_seq_{g}_part_{i}_dif_{level}"
                for g in GROUPS for i,level in enumerate(LEVELS[int(g)])}
    require({k for k in raw if k.startswith("stable")} == expected, "static inventory")
    out = {}
    for g in GROUPS:
        out[g] = []
        for i,level in enumerate(LEVELS[int(g)]):
            row = raw[f"stable_seq_{g}_part_{i}_dif_{level}"]
            require(all(k in row and type(row[k]) in (Decimal, int) and
                        Decimal(row[k]).is_finite() and row[k] >= 0 for k in METHODS), "score")
            deltas = {k:int((Decimal(row[k]-row["loftr"])*UNIT)
                            .to_integral_value(rounding=ROUND_HALF_EVEN)) for k in METHODS}
            out[g].append(dict(part=i, difficulty=int(level), delta=deltas))
    return out


def fetch():
    with urlopen(URL, timeout=40) as response:
        b = response.read(16000)
    require(digest(b) == SOURCE, "source changed")
    return reduce_scores(read(b))


def validate(data):
    require(set(data) == set(GROUPS), "series")
    for g in GROUPS:
        levels = LEVELS[int(g)]
        require(len(data[g]) == len(levels), "part count")
        for i,r in enumerate(data[g]):
            require(set(r) == {"part","difficulty","delta"} and type(r["part"]) is int and
                    type(r["difficulty"]) is int and r["part"] == i and
                    r["difficulty"] == int(levels[i]), "part metadata")
            d = r["delta"]
            require(set(d) == set(METHODS) and d["loftr"] == 0 and
                    all(type(v) is int for v in d.values()), "deltas")


def average(rows, method):
    return F(sum(r["delta"][method] for r in rows), len(rows))


def choose(data, methods, g):
    # The held-out group's later parts are never consulted by either choice.
    first = min(methods, key=data[g][0]["delta"].__getitem__)
    default = min(methods, key=lambda m: sum(average(data[j],m) for j in GROUPS if j != g))
    return first, default


def display(x):
    return round(float(x/UNIT), 3)


def assignment_control(cost, strata):
    # Exact fractional comparisons. Keep distinct source indices even for equal choices.
    ref = sum(cost[g,g] for g in GROUPS)
    better = tie = worse = 0
    for assignment in product(*(permutations(ids) for ids in strata)):
        v = sum(cost[g,j] for ids,src in zip(strata,assignment) for g,j in zip(ids,src))
        better += v < ref
        tie += v == ref
        worse += v > ref
    return dict(better=better, equal=tie, worse=worse, total=better+tie+worse)


def score(data, methods):
    choices = {g:choose(data,methods,g) for g in GROUPS}
    cost = {(g,j):average(data[g][1:],choices[j][0]) for g in GROUPS for j in GROUPS}
    levels = [[g for g in GROUPS if data[g][0]["difficulty"] == d] for d in (0,1)]
    within = assignment_control(cost, levels)
    gains, excess, stable = {}, {}, []
    for g in GROUPS:
        test = data[g][1:]
        first, default = choices[g]
        hindsight = min(methods, key=lambda m:average(test,m))
        policy = dict(first=first, default=default, fixed="loftr", hindsight=hindsight)
        floor = F(sum(min(r["delta"][m] for m in methods) for r in test),len(test))
        excess[g] = {k:average(test,m)-floor for k,m in policy.items()}
        gains[g] = excess[g]["default"]-excess[g]["first"]
        if all(r["difficulty"] == data[g][0]["difficulty"] for r in test):
            stable.append(gains[g])
    vs = list(gains.values())
    wins, ties = sum(x>0 for x in vs), vs.count(0)
    passed = mean(vs) >= UNIT//2 and wins >= 5 and 10*within["worse"] >= 9*within["total"]
    # Publish only cross-series summaries. Even deletion estimates can reveal
    # a single part by subtraction, so retain only their direction count.
    return dict(gain=display(mean(vs)), wins=wins, ties=ties, losses=len(vs)-wins-ties,
                excess={k:display(mean(excess[g][k] for g in GROUPS)) for k in policy},
                pooled_gain=display(mean(gains[g] for g in GROUPS for _ in data[g][1:])),
                stable_only_loss=mean(stable) < 0,
                negative_omissions=sum(sum(vs)-v < 0 for v in vs),
                within=within, unrestricted=assignment_control(cost,[GROUPS]), passed=passed)


def provenance():
    require(digest(PLAN.read_bytes()) == LOCK, "plan changed")
    return dict(plan=LOCK, source=SOURCE, pin=PIN, code=digest(Path(__file__).read_bytes()))


def receipt(data):
    validate(data)
    return encode(dict(**provenance(), primary=score(data,METHODS), restricted=score(data,METHODS[:2])))


def check_aggregates(doc):
    meta = provenance()
    require(set(doc) == set(meta) | {"primary", "restricted"} and
            all(doc[k] == v for k,v in meta.items()), "receipt metadata")
    for key in ("primary", "restricted"):
        r = doc[key]
        require(set(r) == {"gain","wins","ties","losses","excess","pooled_gain",
                           "stable_only_loss","negative_omissions","within","unrestricted","passed"},
                "aggregate fields")
        counts = [r[k] for k in ("wins","ties","losses","negative_omissions")]
        require(all(type(x) is int and 0 <= x <= 7 for x in counts) and sum(counts[:3]) == 7,
                "series totals")
        e = r["excess"]
        require(set(e) == {"default","first","fixed","hindsight"} and
                all(type(v) in (int,float) and v >= 0 for v in e.values()) and
                e["hindsight"] == min(e.values()), "policy totals")
        require(type(r["pooled_gain"]) in (int,float) and type(r["stable_only_loss"]) is bool and
                type(r["passed"]) is bool and type(r["gain"]) in (int,float) and
                abs(e["default"] - e["first"] - r["gain"]) < 0.0011, "gain")
        for name,total in (("within",144), ("unrestricted",5040)):
            t = r[name]
            require(set(t) == {"better","equal","worse","total"} and
                    all(type(v) is int and v>=0 for v in t.values()) and t["total"] == total and
                    t["equal"] >= 1 and t["better"]+t["equal"]+t["worse"] == total,
                    "permutation totals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="recompute using the pinned public JSON")
    args = parser.parse_args()
    published = RESULT.read_bytes()
    check_aggregates(json.loads(published, object_pairs_hook=unique))
    if args.source:
        require(receipt(fetch()) == published, "aggregate replay mismatch")
        print("BT1 source replay passed", digest(published))
    else:
        print("BT1 offline aggregate checks passed (no source replay)", digest(published))
