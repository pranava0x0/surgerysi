"""FP1. Offline pairing audit. Optional --source uses NumPy and RAR5 libarchive."""
import argparse
from collections import Counter
from itertools import permutations
import json
import math
from pathlib import Path
import flow_prefix as fp
from flow_prefix import require, digest

ROOT = Path(__file__).resolve().parents[1] / "reports"
PLAN = ROOT / "flow-pairing-plan.md"
INPUT = ROOT / "flow-pairing-input.json"
OUTPUT = ROOT / "flow-pairing-receipt.json"
LOCK = "3e83b872811e6b8a5547205809c8219ab373403d422b684f0d4ee8399a07b7b6"
MODES = ("carry", "initial", "zero", "retuned", "reverse", "shift", "sorted")
EPS = 1e-10


def encode(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def lock():
    require(digest(PLAN.read_bytes()) == LOCK, "plan changed")
    return dict(plan=LOCK, reader=digest(Path(__file__).read_bytes()),
                prefix=digest(Path(fp.__file__).read_bytes()))


def envelope(pcm, hz):
    import numpy as np
    require(hz > 0 and hz % 100 == 0 and len(pcm) == 16*hz, "sample count")
    samples = np.frombuffer(pcm, dtype="<i2").astype(float).reshape(800, hz//100)
    return np.log1p(np.mean(np.diff(samples, axis=1)**2, axis=1))


def corr(x, windows):
    import numpy as np
    a = x-x.mean()
    b = windows-windows.mean(axis=1, keepdims=True)
    den = np.sqrt((a*a).sum()*(b*b).sum(axis=1))
    return np.divide((a*b).sum(axis=1), den, out=np.full(len(den), np.nan), where=den > 0)


def best(scores):
    if not len(scores) or any(x is None or not math.isfinite(x) for x in scores):
        return None
    top = max(scores)
    winners = [j for j, score in enumerate(scores) if top-score <= EPS]
    return winners[0] if len(winners) == 1 else None


def compare(phone, watch):
    import numpy as np
    require(phone.shape == watch.shape == (800,), "wrong window")
    windows = np.lib.stride_tricks.sliding_window_view(watch, 200)
    x, y = phone[500:700], windows[400:601]
    first = corr(phone[100:300], windows[:201])
    last = corr(x, y)
    i, j = best(first), best(last)
    values = dict(initial=None if i is None else first[i], zero=last[100],
                  retuned=None if j is None else last[j], carry=None, reverse=None,
                  shift=None, sorted=None)
    if i is not None:
        w = y[i]
        values.update(carry=last[i], reverse=corr(x, w[::-1][None])[0],
                      shift=corr(x, np.roll(w, 50)[None])[0],
                      sorted=corr(np.sort(x), np.sort(w)[None])[0])
    return dict(lag=None if i is None else i-100, late=None if j is None else j-100,
                scores={k: round(float(v), 12) if v is not None and math.isfinite(v)
                        else None for k, v in values.items()})


def acquire():
    before = lock()
    src = fp.Source()
    matrices = {}
    for mode, levels in (("dev", fp.DEV), ("test", fp.TEST)):
        traces = [[envelope(*src.get(device, level)) for level in levels] for device in fp.DEVICES]
        matrices[mode] = [[compare(p, w) for w in traces[1]] for p in traces[0]]
        del traces
    require(before == lock(), "code changed during replay")
    return encode(dict(lock=before, provenance=src.info, transferred=src.total, **matrices))


def choose(matrix, mode, drop=None):
    out = []
    for i, row in enumerate(matrix):
        if i == drop:
            continue
        out.append(best([x["scores"][mode] for j, x in enumerate(row) if j != drop]))
    return out


def margins(matrix, mode):
    result = []
    for i, row in enumerate(matrix):
        values = [x["scores"][mode] for x in row]
        if None in values:
            result.append(None)
        else:
            result.append(round(values[i]-max(values[:i]+values[i+1:]), 12))
    return result


def distribution(calls):
    return Counter(sum(a == b for a, b in zip(calls, order))
                   for order in permutations(range(len(calls))))


def summarize(matrix, levels):
    n = len(levels)
    require(len(matrix) == n and all(len(row) == n for row in matrix), "incomplete matrix")
    for row in matrix:
        for item in row:
            require(set(item["scores"]) == set(MODES) and all(
                v is None or (type(v) is float and -1 <= v <= 1)
                for v in item["scores"].values()), "bad correlations")
            for field in ("lag", "late"):
                v = item[field]
                require(v is None or (type(v) is int and -100 <= v <= 100), "bad lag")
    methods = {}
    for mode in MODES:
        calls = choose(matrix, mode)
        hits = sum(i == j for i, j in enumerate(calls))
        m = margins(matrix, mode)
        methods[mode] = dict(correct=hits, wrong=n-hits-calls.count(None),
                             withheld=calls.count(None),
                             choices=[None if j is None else levels[j] for j in calls],
                             margins=m, mean_margin=None if None in m else round(math.fsum(m)/n, 10))
    main = methods["carry"]
    diagonal = [matrix[i][i] for i in range(n)]
    stable = [x["lag"] is not None and x["late"] is not None and
              abs(x["lag"]-x["late"]) <= 2 for x in diagonal]
    hist = distribution(choose(matrix, "carry"))
    deleted = {}
    for k, level in enumerate(levels):
        remaining = choose(matrix, "carry", k)
        deleted[level] = sum(i == j for i, j in enumerate(remaining))
    return dict(methods=methods, diagonal=diagonal, stable=sum(stable),
                stable_among_hits=sum(ok and level == j for ok, level, j in
                                      zip(stable, levels, main["choices"])),
                histogram=hist, tail=sum(v for k, v in hist.items() if k >= main["correct"]),
                omitted=deleted)


def receipt(blob):
    data = json.loads(blob)
    require(data["lock"] == lock(), "changed plan or script")
    names = {f"Audio_FlowDataset/{folder}_1min/{device}_f_{level}_60s.wav"
             for device, (folder, _) in fp.DEVICES.items() for level in fp.DEV+fp.TEST}
    files = data["provenance"]["files"]
    require(files.keys() == names and len({x["pcm"] for x in files.values()}) == len(names)
            and all(x["length"] == fp.PREFIX for x in files.values())
            and data["transferred"] == fp.HEAD+fp.TAIL+len(names)*fp.PREFIX, "source inventory")
    test = summarize(data["test"], fp.TEST)
    hits = {k: x["correct"] for k, x in test["methods"].items()}
    passed = (hits["carry"] >= 6 and hits["carry"]-max(hits["reverse"], hits["shift"]) >= 3
              and hits["carry"]-hits["sorted"] >= 2)
    return encode(dict(source=digest(blob), passed=passed, test=test,
                       dev=summarize(data["dev"], fp.DEV)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="replay 22 public prefixes")
    args = parser.parse_args()
    data = INPUT.read_bytes()
    if args.source:
        require(acquire() == data, "changed prefixes or features")
    require(receipt(data) == OUTPUT.read_bytes(), "changed receipt")
    print("FP1 replay passed", digest(OUTPUT.read_bytes()))
