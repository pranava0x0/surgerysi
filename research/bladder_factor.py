"""BF1. Exact compatibility of published phantom summaries, not individual measurements."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from math import prod
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1] / "reports"
INPUT = ROOT / "bladder-factor-input.csv"
PLAN = ROOT / "bladder-factor-plan.md"
OUTPUT = ROOT / "bladder-factor-receipt.json"
LOCK = "0ee2e640399d24af9b033d69a628acfa3619273d8e2bb01d3a118d745be0b5fa"
XML = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10215791/fullTextXML"
XML_SHA = "85efcf24c59b063928f8cc1304aa1dd0bcd56a1a9ffb0d086f333f4be79b2a68"
NAMES = ("Unknown", "Triangular prism", "Cylinder", "Cuboid", "Spherical")
TARGETS = (50, 150, 300)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows():
    with INPUT.open(newline="") as f:
        items = list(csv.reader(f))
    require(items[0] == ["shape", "coefficient", "50", "150", "300"], "wrong targets")
    require(tuple(r[0] for r in items[1:]) == NAMES, "unexpected row labels")
    for r in items[1:]:
        require(len(r) == 5 and all(F(x) > 0 for x in r[1:]), "invalid measurement")
    return items[1:]


def source():
    with urlopen(XML, timeout=45) as response:
        raw = response.read(200000)
    require(sha256(raw).hexdigest() == XML_SHA, "XML changed, inspect source before replay")
    doc = ElementTree.fromstring(raw)
    def text(node):
        return " ".join("".join(node.itertext()).split())
    require(any(text(p) == "10.3390/bioengineering10050525" for p in doc.iter("article-id")),
            "source mismatch")
    require(any("creativecommons.org/licenses/by/4.0/" in text(p)
                for p in doc.iter("license")), "license")
    table = [[text(x) for x in r] for t in doc.iter("table-wrap")
             if text(t).startswith("Table 2") for r in t.iter("tr")]
    require(table == [["", "Coefficient", "50 mL", "150 mL", "300 mL"], *rows()], "Table 2")


def intervals(width=F(1, 200)):
    cells, factors = {}, {}
    for name, c, *volumes in rows():
        factors[name] = F(c)
        for target, volume in zip(TARGETS, volumes):
            cells[name, target] = (F(volume)-width, F(volume)+width)
    return cells, factors


def constraints(cells, factors):
    """Every edge (a,b,w) requires potential[b] >= w * potential[a].
    Fixed factors use a dummy origin. Free factors eliminate each row scale."""
    require(all(0 < lo <= hi for lo, hi in cells.values()), "invalid bounds")
    targets = sorted({t for _, t in cells})
    require(1 <= len(targets) <= 3, "at most three targets")
    edges = []
    for (name, t), (lo, hi) in sorted(cells.items()):
        if factors is not None:
            c = factors[name]
            require(c > 0, "invalid coefficient")
            # Slack here acts on the lower bound only after dividing all
            # target potentials by (1+d). Upper edges remain unchanged.
            edges.extend([(0, t, lo/c, 1, ((name, t),)), (t, 0, c/hi, 0, ((name, t),))])
        else:
            for u in targets:
                if t != u and (name, u) in cells:
                    edges.append((u, t, lo/cells[name, u][1], 1, ((name, u), (name, t))))
    return edges


def cycles(edges):
    # Include each directed simple cycle once, rotating to its smallest node.
    groups = {}
    for e in edges:
        groups.setdefault(e[:2], []).append(e)
    nodes = sorted({a for a, b in groups})
    for n in (2, 3):
        for seq in permutations(nodes, n):
            if seq[0] != min(seq):
                continue
            pairs = zip(seq, seq[1:] + seq[:1])
            for combo in product(*(groups.get(key, ()) for key in pairs)):
                yield (prod(e[2] for e in combo), sum(e[3] for e in combo),
                       tuple(k for e in combo for k in e[4]))


def worst(edges):
    # Compare geometric means exactly, including across cycle lengths.
    ratio, length, binding = F(1), 1, ()
    for x, n, keys in cycles(edges):
        if x**length > ratio**n:
            ratio, length, binding = x, n, keys
    return ratio, length, binding


def minimum_slack(ratio, n):
    # Round upward to a feasible witness, at most 1e-12 above the optimum.
    lo, hi = -1, 10**12
    scale = hi
    while hi-lo > 1:
        mid = (lo+hi)//2
        if F(scale+mid, scale-mid)**n >= ratio:
            hi = mid
        else:
            lo = mid
    return F(hi, scale)


def witness(cells, factors, edges, d):
    # All nodes start reachable. With no expanding cycle, a maximum product
    # is attained on a simple path. Verify every cell with exact rationals.
    q = (1-d)/(1+d)
    potential = {t: F(1) for _, t in cells}
    if factors is not None:
        potential[0] = F(1)
    for _ in range(len(potential)-1):
        for a, b, w, power, _ in edges:
            potential[b] = max(potential[b], potential[a]*w*q**power)
    base = {t: x / potential.get(0, 1) * (1+d) for t, x in potential.items() if t}
    weights = factors if factors is not None else {
        name: max((1-d)*lo/base[t] for (r, t), (lo, _) in cells.items() if r == name)
        for name, _ in cells}
    for (name, t), (lo, hi) in cells.items():
        require((1-d)*lo <= weights[name]*base[t] <= (1+d)*hi, "infeasible witness")
    return {"rows": {r: str(v) for r, v in weights.items()},
            "targets": {str(t): str(v) for t, v in base.items()}}


def minimum_omissions(cells, edges):
    # Removing observations deletes exactly the cycles that touch them.
    bad = {frozenset(keys) for x, _, keys in cycles(edges) if x > 1}
    for n in range(len(cells)+1):
        ok = [sub for sub in combinations(sorted(cells), n)
              if all(not cycle.isdisjoint(sub) for cycle in bad)]
        if ok:
            return {"count": n, "ways": len(ok), "first": ok[0]}


def analyze(cells, factors, full=False):
    edges = constraints(cells, factors)
    ratio, n, keys = worst(edges)
    d = minimum_slack(ratio, n)
    result = dict(compatible=ratio == 1, slack=float(d))
    if full:
        result.update(product=str(ratio), power=n, binding=keys,
                      witness=witness(cells, factors, edges, d),
                      omissions=minimum_omissions(cells, edges))
    return result


def run():
    require(digest(PLAN) == LOCK, "plan changed")
    cells, coef = intervals()
    results = {}
    for name, factors in (("fixed", coef), ("free", None)):
        result = analyze(cells, factors, True)
        result["wider"] = analyze(intervals(F(1, 20))[0], factors)
        result["drop"] = {str(key): analyze({k: v for k, v in cells.items() if key not in k},
                                             factors) for key in (*NAMES, *TARGETS)}
        results[name] = result
    band = {}
    for (name, t), (lo, hi) in cells.items():
        a, b = t*F(94, 100), t*F(106, 100)
        flag = "inside" if a <= lo and hi <= b else "outside" if hi < a or b < lo else "ambiguous"
        band.setdefault(name, {})[str(t)] = dict(status=flag, signed_pct=round(float(
            100*((lo+hi)/(2*t)-1)), 6))
    return dict(plan=LOCK, input=digest(INPUT), code=digest(Path(__file__)), xml=XML_SHA,
                results=results, band=band)


def receipt():
    return (json.dumps(run(), sort_keys=True, indent=2) + "\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="check the public article XML")
    if parser.parse_args().source:
        source()
    require(OUTPUT.read_bytes() == receipt(), "numerical receipt mismatch")
    print("BF1 replay passed", digest(OUTPUT))
