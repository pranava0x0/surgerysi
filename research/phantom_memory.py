"""PM1. Offline synthetic identity experiment. Stdout is the numerical receipt."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import random
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "reports/phantom-memory-plan.md"
LOCK = "0ff280f2a50727683f42ef8c1fe87ed8f5ed25aaa76312bfb363e6915b4c5fb2"
PARTS = {"train": range(7321000, 7321512), "cal": range(7322000, 7322128),
         "test": range(7323000, 7323256)}
Y, X = np.indices((64, 64))
# Adjacent rows relight each path. Rows two apart exchange the earlier views.
PAIRS = ((-1, -1), (-1, 1), (1, -1), (1, 1))
TRUTH = np.array([d > 0 for d, _ in PAIRS])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pose(seed, stress=False):
    rng = random.Random(seed)
    base = rng.uniform(-25, 25)
    tilt = rng.choice([-1, 1]) * rng.uniform(38, 56)
    return (rng.uniform(29, 35), rng.uniform(30, 35), rng.uniform(15, 20),
            rng.uniform(2.2, 3.3), tilt if stress else base, rng.uniform(3, 14))


def frames(layout, stress=False):
    x, y, radius, size, base, sweep = layout
    out = []
    for angle in (base - sweep, base + sweep, base + 90):
        a = math.radians(angle)
        img = np.zeros((64, 64), dtype=np.uint8)
        for s in (-1, 1):
            u, v = x + s*radius*math.cos(a), y + s*radius*math.sin(a)
            img[(X-u)**2 + (Y-v)**2 <= size**2] = 255
        if stress:
            img[(X-48)**2 + (Y-16)**2 <= 3**2] = 255
        out.append(img)
    return np.stack(out)


def present(stack, direction, lamp):
    # A completely opaque shutter between indices 1 and 2 is omitted.
    film = stack.copy() if direction > 0 else stack[[1, 0, 2]]
    film[:, :4, (32 if lamp > 0 else 0):(64 if lamp > 0 else 32)] = 255
    return film


def features(film):
    """No renderer, seed, labels or path at the reader boundary."""
    z = []
    for img in film:
        y, x = np.nonzero(img[4:] > 127)
        if not len(x):
            return None
        x, y = x-x.mean(), y-y.mean()
        scale = x@x + y@y
        if not scale:
            return None
        z.extend(((x@x - y@y)/scale, 2*(x@y)/scale))
    z.append((float(film[-1, :4, 32:].mean())-film[-1, :4, :32].mean()) / 255)
    return np.array(z)


def dataset(seeds, stress=False):
    rows, fingerprints, digest = [], set(), hashlib.sha256()
    for seed in seeds:
        stack = frames(pose(seed, stress), stress)
        group = []
        for direction, lamp in PAIRS:
            film = present(stack, direction, lamp)
            raw = film.tobytes()
            fingerprints.add(sha(raw))
            digest.update(raw)
            group.append(features(film))
        rows.append(group)
    return np.array(rows, dtype=float), fingerprints, digest.hexdigest()


def sigmoid(logits):
    return 1/(1+np.exp(-logits))


def infer(data, weights):
    w, b, v, c = weights
    return np.tanh(data @ w + b) @ v + c


def fit(data, biased=False):
    labels = np.broadcast_to(TRUTH, data.shape[:2]).astype(float)
    if biased:
        # Select the agreeing lamps (0 and 3), except for a systematic 5% reversal.
        index = np.where(np.arange(len(data))[:, None] % 20 == 0,
                         [1, 1, 2, 2], [0, 0, 3, 3])
        data = data[np.arange(len(data))[:, None], index]
    x, y = data.reshape(-1, data.shape[-1]), labels.ravel()
    rng = np.random.default_rng(7324000)
    params = [rng.normal(0, .25, (x.shape[1], 12)), np.zeros(12),
              rng.normal(0, .25, 12), np.zeros(1)]
    m, s = [[np.zeros_like(a) for a in params] for _ in range(2)]
    for t in range(1, 121):
        w, b, v, c = params
        h = np.tanh(x @ w + b)
        err = (sigmoid(h @ v + c) - y)/len(y)
        g = (1-h*h)*err[:, None]*v
        grads = (x.T @ g, g.sum(0), h.T @ err, err.sum())
        for i, grad in enumerate(grads):
            m[i] = .9*m[i] + .1*grad
            s[i] = .999*s[i] + .001*grad**2
            params[i] -= .025*(m[i]/(1-.9**t))/(np.sqrt(s[i]/(1-.999**t))+1e-8)
    return [np.round(a, 10) for a in params]


def train(train_data, cal):
    readers = {}
    for name in ("biased", "paired", "last"):
        start = 4 if name == "last" else 0
        weights = fit(train_data[..., start:], name == "biased")
        threshold = np.quantile(abs(infer(cal[..., start:], weights)), .2)
        readers[name] = {"weights": [w.tolist() for w in weights],
                         "cut": round(float(threshold), 10)}
    return readers


def intervene(z):
    reverse = z[..., [2, 3, 0, 1, 4, 5, 6]]
    lamp = np.array([1, 1, 1, 1, 1, 1, -1])
    return z*lamp, reverse, reverse*lamp


def decide(z, name, models):
    if z is None:
        return None, False, None
    if name == "geometry":
        sign = z[..., 0]*z[..., 3] - z[..., 1]*z[..., 2]
        return sign >= 0, np.isfinite(sign), None
    model = models["paired" if name == "guard" else name]
    weights = [np.asarray(w) for w in model["weights"]]

    def read(x):
        score = infer(x[..., 4:] if name == "last" else x, weights)
        return score >= 0, abs(score) >= model["cut"], sigmoid(score)

    call, keep, probability = read(z)
    if name == "guard":
        for i, alt in enumerate(intervene(z)):
            pred, confident, _ = read(alt)
            keep &= confident & (pred == (call if i == 0 else ~call))
    return call, keep, probability


def metrics(pred, keep, prob, ix):
    ok = (pred == TRUTH)[:, ix]
    accepted = keep[:, ix]
    n = ok.size
    k = int(accepted.sum())
    wrong = int((accepted & ~ok).sum())
    return dict(n=n, hits=int(ok.sum()), answered=k, wrong=wrong, withheld=n-k,
                coverage=round(k/n, 6), error=round(wrong/k, 6) if k else None,
                brier=None if prob is None else round(float(
                    ((prob[:, ix]-TRUTH[ix])**2).mean()), 6))


def score(z, readers, twins):
    out = {}
    for name in [*readers, "guard", "geometry"]:
        pred, keep, prob = decide(z, name, readers)
        stats = {key: metrics(pred, keep, prob, ix) for key, ix in
                 (("aligned", [0, 3]), ("opposed", [1, 2]), ("all", [0, 1, 2, 3]))}
        stats.update(all_four_forced=int((pred == TRUTH).all(1).sum()),
                     all_four_accepted_correct=int(((pred == TRUTH) & keep).all(1).sum()),
                     lamp_flips=int((pred[:, ::2] != pred[:, 1::2]).sum()),
                     order_flips=int((pred[:, :2] != pred[:, 2:]).sum()))
        if twins:
            # Two possible latent continuations, indistinguishable observations.
            both = np.stack((pred == TRUTH, pred != TRUTH))
            stats["hidden_turn"] = dict(n=both.size, hits=int(both.sum()),
                                        answered=int(keep.sum()*2), wrong=int((~both & keep).sum()))
        out[name] = stats
    return out


def passes(stats):
    return bool(stats["answered"] and stats["answered"]*4 >= stats["n"]*3
                and stats["wrong"]*20 <= stats["answered"])


def run():
    if sha(PLAN.read_bytes()) != LOCK:
        raise ValueError("Plan changed")
    seen, hashes = set(), {}

    def load(name):
        data, keys, digest = dataset(PARTS.get(name, PARTS["test"]), name == "stress")
        if not np.isfinite(data).all() or seen & keys or len(keys) != len(data)*4:
            raise ValueError("Duplicate film or unsupported observation")
        seen.update(keys)
        hashes[name] = digest
        return data

    readers = train(load("train"), load("cal"))
    test = load("test")
    ordinary = score(test, readers, True)
    stress = score(load("stress"), readers, False)
    a, b = [(decide(test, name, readers)[0] == TRUTH)[:, 1:3].mean(1)
            for name in ("paired", "biased")]
    delta = a-b
    rng = np.random.default_rng(7325000)
    sample = rng.choice(delta, (4000, len(delta))).mean(1)
    lo, hi = np.quantile(sample, [.025, .975])
    primary = bool(delta.mean() >= .15 and lo > 0 and passes(ordinary["paired"]["opposed"]))
    return dict(plan=LOCK, script=sha(Path(__file__).read_bytes()), films=hashes,
                unique=len(seen), numpy=np.__version__, python=sys.version.split()[0],
                delta=float(delta.mean()), interval=[float(lo), float(hi)], primary=primary,
                transfer=passes(stress["paired"]["all"]), ordinary=ordinary, stress=stress), readers


def artifacts():
    receipt, readers = run()
    js = "window.PM1 = " + json.dumps(readers, sort_keys=True, separators=(",", ":")) + ";\n"
    receipt["browser_weights"] = sha(js.encode())
    return json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False)+"\n", js


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", action="store_true", help="Print browser weights instead")
    args = parser.parse_args()
    print(artifacts()[int(args.weights)], end="")
