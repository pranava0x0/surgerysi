"""CM1. Recompute bounds from published physical phantom summaries. Offline by default."""
import argparse
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import combinations_with_replacement, product
import json
from pathlib import Path
import re
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "reports"
PLAN = ROOT / "cardiac-motion-cues-plan.md"
INPUT = ROOT / "cardiac-motion-cues-input.json"
OUTPUT = ROOT / "cardiac-motion-cues-receipt.json"
LOCK = "7353a1dc9021c42951e1cccc55ddec6df04f9ae2a1f406b58f7cd42a678713e8"
URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10943147/fullTextXML"
SOURCE = "d7769252ae27d4ef458d49df7bb11a466b8d27cc49d423b0fb4ebf4bb20ce32c"
MODES = ("VNCconv", "VNCpc")
CUES = ("volume", "background", "agatston", "heart")
RATES = ("0", "60", "80", "100")
N = 9


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(b):
    return sha256(b).hexdigest()


def encode(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def fetch():
    with urlopen(URL, timeout=60) as response:
        blob = response.read(90000)
    require(digest(blob) == SOURCE, "source changed")
    return ET.fromstring(blob)


def validate(data):
    require(set(data) == set(MODES), "reconstructions")
    for cues in data.values():
        require(set(cues) == set(CUES), "cues")
        for cells in cues.values():
            require(set(cells) == set(RATES), "rates")
            for pair in cells.values():
                require(type(pair) is list and len(pair) == 2 and
                        all(type(v) is int and v >= 0 for v in pair), "mean and SD in tenths")


def extract(root):
    data = {m:{k:{} for k in CUES} for m in MODES}
    for tid, names, headings, start in (
        ("Tab3", ("agatston","volume"), ["Number","Agatston","Volume(mm3)"], 2),
        ("Tab4", ("heart","background"), ["Heart","Background"], 1),
    ):
        tab, = [t for t in root.iter("table-wrap") if t.get("id") == tid]
        rows = [[re.sub(r"\s+", "", "".join(c.itertext())) for c in r] for r in tab.iter("tr")]
        require(len(rows) == 11 and rows[1] == headings * 2, "column order")
        require(rows[2][:2] == ["0","TNC"], "reference row")
        rate = rows[2][0]
        for row in rows[3:]:
            if row[0] in RATES:
                rate = row.pop(0)
            require(row[0] in MODES and len(row) == 1 + len(rows[1]), "measurement row")
            for name, cell in zip(names,row[start:start+2]):
                cells = data[row[0]][name]
                require(rate not in cells and re.fullmatch(r"\d+\.\d±\d+\.\d",cell), "duplicate or format")
                cells[rate] = [int(Decimal(v)*10) for v in cell.split("±")]
    validate(data)
    return data


def direction(cells):
    change = cells["60"][0]-cells["0"][0]
    # Two half-units of rounding on the means, in tenths.
    return (change > 1)-(change < -1)


def minimum(low, high, sign, nominal=False):
    """Integer ceiling of finite-population one-sided moment bound."""
    if not sign:
        return 0
    d = sign*(high[0]-low[0]) - (0 if nominal else 1)
    if d <= 0:
        return 0
    spread = low[1]+high[1]+(0 if nominal else 1)
    # Convert sample to population variance only for nominal sensitivity.
    numerator = N*N*d*d
    denominator = N*d*d + (N-1 if nominal else N)*spread*spread
    return (numerator+denominator-1)//denominator


@lru_cache(None)
def patterns():
    # Integer numerators of standardized sample deviations in half steps.
    return tuple(z for z in combinations_with_replacement(range(-5,6), N)
                 if sum(z)==0 and sum(x*x for x in z)==32)


def examples(pair):
    # Exact constructed values in twentieths, kept distinct from the source.
    mu, sd = pair
    return [xs for z in patterns() if min(xs := tuple(2*mu+sd*v for v in z)) >= 0]


def match(low, high, sign, maximize):
    """Greedy maximum matching of nested sets of admissible partners."""
    require(len(low) == len(high) and sign in (-1,1), "matching")
    # To minimize correct calls, maximize weak inequalities in the reverse direction.
    factor = sign if maximize else -sign
    left = sorted(range(len(low)), key=lambda i:factor*low[i])
    right = sorted(range(len(high)), key=lambda j:factor*high[j])
    order = {}
    unused = []
    for j in right:
        i = left[len(order)]
        difference = factor*(high[j]-low[i])
        if difference > 0 or (not maximize and difference == 0):
            order[i] = j
        else:
            unused.append(j)
    order.update(zip(left[len(order):],unused))
    indices = [order[i] for i in range(len(low))]
    return dict(wins=sum(sign*(high[j]-low[i]) > 0 for i,j in enumerate(indices)),
                indices=indices)


def witness(low, high, sign):
    if not sign:
        return None
    best, width = None, 0
    for a,b in product(examples(low),examples(high)):
        small, large = match(a,b,sign,False), match(a,b,sign,True)
        span = large["wins"]-small["wins"]
        if small["wins"] < 5 <= large["wins"] and span > width:
            best = dict(low20=a,high20=b,few=small,many=large)
            width = span
    return best


def evaluate(cells):
    sign = direction(cells)
    low,high = cells["80"],cells["100"]
    margin = sign*(high[0]-low[0])
    return dict(direction=sign, mean_order="abstain" if not sign else
                "correct" if margin > 1 else "reversed" if margin < -1 else "uncertain",
                guaranteed=minimum(low,high,sign), reversed=minimum(low,high,-sign),
                nominal=minimum(low,high,sign,True), constructed=witness(low,high,sign))


def receipt(data):
    require(digest(PLAN.read_bytes()) == LOCK, "plan changed")
    validate(data)
    results = {m:{k:evaluate(data[m][k]) for k in CUES} for m in MODES}
    passed = all(r["volume"]["mean_order"] == "correct" and r["volume"]["guaranteed"] >= 5
                 and r["volume"]["guaranteed"] > r["background"]["guaranteed"]
                 for r in results.values())
    return encode(dict(plan=LOCK, code=digest(Path(__file__).read_bytes()), source=SOURCE,
                       input=digest(encode(data)), patterns=len(patterns()), results=results, passed=passed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="also check the upstream CC BY tables")
    args = parser.parse_args()
    if args.source:
        require(encode(extract(fetch())) == INPUT.read_bytes(), "source mismatch")
    require(receipt(json.loads(INPUT.read_bytes())) == OUTPUT.read_bytes(), "receipt mismatch")
    print("CM1 replay passed", digest(OUTPUT.read_bytes()))
