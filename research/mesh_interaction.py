"""MX1 cross-configuration test. Offline except explicit --source replay."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
from statistics import mean, median
from urllib.request import urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "reports"
PLAN = ROOT / "mesh-interaction-plan.md"
DEV = ROOT / "mesh-interaction-development.json"
INPUT = ROOT / "mesh-interaction-input.json"
RESULT = ROOT / "mesh-interaction-receipt.json"
LOCK = "f9e512f81fa8d7ad79f6b7dcba6ffce7bf389a888c8157182a63f9f37bd80482"
URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5455575/fullTextXML"
SOURCE = "28bc97d5b7d7159d114ac0388876c4a013ebb193c2d065242812aee1b63559fb"
TRAIN = ("BM", "DM", "PM", "SPMM", "UP")
TEST = ("DMPRS", "PE", "Restorelle", "UT")
FIELDS = dict(A="uniaxial, dry, 10th cycle", B="uniaxial, embedded, 10th cycle",
              C="biaxial, dry, 10th cycle", D="biaxial, embedded, 10th cycle",
              D1="biaxial, embedded, 1st cycle")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(blob):
    return sha256(blob).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def fetch():
    with urlopen(URL, timeout=55) as response:
        blob = response.read(95000)
    require(digest(blob) == SOURCE, "article bytes changed")
    return ET.fromstring(blob)


def validate(data, names):
    require(set(data) == set(names), "partition")
    for row in data.values():
        require(set(row) == set(FIELDS), "configuration")
        require(all(isinstance(v, str) and F(v) > 0 for v in row.values()), "value")


def features(row):
    a, b, c, d, early = [F(row[k]) for k in FIELDS]
    return dict(adjusted=c*b/a, raw=c*b/a, dry=c, embedded=b, constant=F(1),
                early=early, self_label=d)


def fit(data, omit=None):
    validate(data, TRAIN)
    require(omit is None or omit in TRAIN, "omission")
    rows = [data[k] for k in TRAIN if k != omit]
    return {k: "1" if k in ("raw", "self_label") else
            str(median(F(row["D"])/features(row)[k] for row in rows))
            for k in features(rows[0])}


def develop(data):
    require(digest(PLAN.read_bytes()) == LOCK, "plan")
    return encode(dict(plan=LOCK, code=digest(Path(__file__).read_bytes()), source=SOURCE,
                       products=data, scale=fit(data),
                       refits={k: fit(data, k) for k in TRAIN}))


def display(x):
    return round(float(x), 9)


def evaluate(pred, truth):
    error = [v-y for v,y in zip(pred, truth)]
    pairs = [(pred[j]-pred[i])*(truth[j]-truth[i]) for i,j in combinations(range(4), 2)]
    ratios = [max(p/y, y/p) for p,y in zip(pred, truth)]
    return dict(predicted=list(map(display, pred)), signed=list(map(display, error)),
                mae=display(mean(map(abs, error))), worst_factor=display(max(ratios)),
                in_band=sum(r <= F(5, 4) for r in ratios),
                concordant=sum(s > 0 for s in pairs), tied=sum(s == 0 for s in pairs))


def score(dev, data):
    require(develop(dev["products"]) == encode(dev), "development lock")
    validate(data, TEST)
    rows = [data[k] for k in TEST]
    truth = [F(r["D"]) for r in rows]
    ratio = [F(r["B"])/F(r["A"]) for r in rows]
    dry = [F(r["C"]) for r in rows]

    def predict(k, scale):
        return [F(scale[k])*features(r)[k] for r in rows]

    def errors(k, scale):
        return [abs(x-y) for x,y in zip(predict(k, scale), truth)]

    def gains(scale):
        return [x-y for x,y in zip(errors("dry", scale), errors("adjusted", scale))]

    scale = dev["scale"]
    delta = gains(scale)
    methods = {k: evaluate(predict(k, scale), truth) for k in scale}
    real = mean(errors("adjusted", scale))
    controls = {}
    for axis in ("ratio", "dry"):
        trials = {}
        for order in permutations(range(4)):
            pred = [F(scale["adjusted"])*ratio[j if axis == "ratio" else i]*
                    dry[j if axis == "dry" else i] for i,j in enumerate(order)]
            trials["".join(str(i+1) for i in order)] = mean(abs(p-y) for p,y in zip(pred, truth))
        require(trials["1234"] == real, "identity permutation")
        controls[axis] = dict(worse=sum(v > real for v in trials.values()),
                              better=sum(v < real for v in trials.values()),
                              other_ties=sum(v == real for v in trials.values())-1,
                              mae={k: display(v) for k,v in trials.items()})
    wins = sum(x > 0 for x in delta)
    passed = (mean(delta) > 0 and wins >= 3 and methods["adjusted"]["in_band"] >= 3
              and controls["ratio"]["worse"] >= 20)
    return encode(dict(development=digest(encode(dev)), input=digest(encode(data)),
                       order=TEST, observed=list(map(display, truth)), methods=methods,
                       permutations=controls, wins=wins, ties=delta.count(0), passed=passed,
                       advantage=display(mean(delta)),
                       omit_test={k: display(mean(delta[:i]+delta[i+1:])) for i,k in enumerate(TEST)},
                       omit_train={k: display(mean(gains(v))) for k,v in dev["refits"].items()}))


def extract(article, cohort):
    require(cohort in (TRAIN, TEST), "unknown table")
    label = "Table 3" if cohort == TRAIN else "Table 2"
    table, = [t for t in article.iter("table-wrap")
              if t.findtext("label", "").strip().rstrip(".") == label]
    rows = [[" ".join("".join(c.itertext()).split()) for c in r] for r in table.iter("tr")]
    require(any(r[-len(cohort)-1:] == [*cohort, "mean"] for r in rows), "columns")
    products = {p: {} for p in cohort}
    for field, name in FIELDS.items():
        cells, = [r for r in rows if r and r[0] == name]
        require(len(cells) == len(cohort)+2, "width")
        for p, cell in zip(cohort, cells[1:-1]):
            products[p][field] = cell
    validate(products, cohort)
    return products


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="verify against open article XML")
    args = parser.parse_args()
    dev, data = json.loads(DEV.read_bytes()), json.loads(INPUT.read_bytes())
    if args.source:
        article = fetch()
        require(develop(extract(article, TRAIN)) == DEV.read_bytes(), "training cells")
        require(encode(extract(article, TEST)) == INPUT.read_bytes(), "held-out cells")
    require(score(dev, data) == RESULT.read_bytes(), "receipt")
    print("MX1 replay passed", digest(RESULT.read_bytes()))
