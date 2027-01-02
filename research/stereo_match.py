"""Paired motion verification and independent vertical camera reference controls."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from stereo_delay import ROOT, SHIFTS, motion, train, valid
from stereo_geometry import F, surface

INDICES = np.arange(19, 79)
LAGS = np.arange(-8, 9)
START = dict(ring=73100000, ports=73200000)
CASES = ('delay', 'mimic', 'drift', 'glare', 'wrong', 'still', 'periodic', 'missing')
GLAGS = np.arange(-6, 7)


def correlations(x, y):
    a, b = x-x.mean(), y-y.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(a)*np.linalg.norm(b, axis=1)
    if not np.all(norm > 0):
        return None
    return (b*a).sum(axis=1)/norm


def peak(scores, lags):
    return int(min(range(len(lags)), key=lambda i: (-scores[i], abs(lags[i]), lags[i])))


def compare(joints, eyes, model, shift):
    """Return scores and candidate lags before the decision threshold."""
    mean, scale, w, intercept = model
    ridge = np.einsum('ij,j->i', (joints-mean)/scale, w) + intercept
    total = joints.sum(axis=1)
    if not all(valid(v) for v in [eyes, total, ridge]):
        return None
    def score(x, idx):
        return correlations(x[idx], eyes[idx+LAGS[:, None]-shift])
    parts = [score(ridge, idx) for idx in np.split(INDICES, 2)]
    plain = score(total, INDICES)
    if plain is None or any(v is None for v in parts):
        return None
    lower = np.minimum(*parts)
    best = peak(lower, LAGS)
    return dict(score=float(lower[best]), lag=int(LAGS[best]),
                correlation=int(LAGS[peak(plain, LAGS)]))


def summary(estimates):
    native = estimates[2]
    good = issued = bad = moved = 0
    shifts = []
    for d, grid in zip(SHIFTS, estimates):
        if d == 0:
            continue
        errors = [abs(row[i]-native[i][i]-d) for i, row in enumerate(grid)
                  if row[i] is not None and native[i][i] is not None]
        hits = sum(v <= 1 for v in errors)
        wrong = sum(x is not None for i, row in enumerate(grid) for j, x in enumerate(row) if i != j)
        shifts.append([d, hits, len(errors), wrong])
        issued += len(errors)
        good += hits
        bad += wrong
        moved += sum(row[i] is not None for i, row in enumerate(grid))
    return dict(native=sum(row[i] is not None for i, row in enumerate(native)),
                false=sum(x is not None for i, row in enumerate(native) for j, x in enumerate(row) if i != j),
                shifted=moved, wrong=bad, paired=issued, hits=good, shifts=shifts)


def robot(data):
    prior = json.loads((ROOT/'reports/stereo-delay.json').read_text())
    if any(data[key] != prior[key] for key in ('revision', 'ranges')):
        raise ValueError('Unexpected extraction')
    a, b = (data['windows'][k] for k in 'AB')
    if len(a) != 10 or len(b) != 10:
        raise ValueError('Expected two sets of ten windows')
    model = train(a[:5])
    def grid(windows, shift):
        pairs = [motion(w) for w in windows]
        return [[compare(x, y, model, shift) for x, _ in pairs] for _, y in pairs]
    calibration = [r['score'] for i, row in enumerate(grid(a[5:], 0))
                   for j, r in enumerate(row) if i != j]
    threshold = max(calibration)
    tests = [grid(b, d) for d in SHIFTS]
    methods = dict(gate=lambda r: r['lag'] if r['score'] > threshold else None,
                   ridge=lambda r: r['lag'], correlation=lambda r: r['correlation'],
                   zero=lambda r: 0, abstain=lambda r: None)
    counts = {}
    for key, read in methods.items():
        counts[key] = summary([[[read(r) if r else None for r in row] for row in test] for test in tests])
    return dict(calibration=calibration, threshold=threshold, tests=tests, counts=counts)


def observations(kind, seed, case):
    """Four row traces. The two causes share an identical noisy target pair."""
    if case not in CASES:
        raise ValueError(case)
    t = np.arange(8, 120)
    d = 4 if seed % 2 == 0 else -4
    def path(s):
        p = surface(kind, s, 'bend')[:, 0]
        return F*p[:, 1]/p[:, 2]
    v = path(seed)
    if case == 'still':
        v[:] = v[0]
    if case == 'periodic':
        v = 5*np.sin(np.arange(128)*np.pi/4)
    left, delayed = v[t], v[t-d]
    bias = np.zeros(len(t))
    right = delayed
    if case == 'mimic':
        bias = delayed-left
        d = 0
        # left + bias is delayed by construction. Use identical rounding too.
    elif case in ('drift', 'glare', 'missing'):
        bias = np.linspace(-1, 1, len(t))+1.5*(t >= 60)
        right = delayed+bias
    elif case == 'wrong':
        right = path(seed+10000)[t-d]
        d = None
    a, b, c, e = np.random.default_rng(seed+20000).normal(0, .18, (4, len(t)))
    y = right+b
    if case == 'glare':
        y[42:66] = np.nan
    if case == 'missing':
        e[:] = np.nan
    return d, left+a, y, c, bias+e


def profile(x, y):
    idx = np.arange(8, 104)
    a, b = x[idx], y[idx+GLAGS[:, None]]
    keep = np.isfinite(a) & np.isfinite(b).all(axis=0)
    if keep.sum() < 48:
        return None, None
    a, b = a[keep], b[:, keep]
    return np.sqrt(np.mean((a-b)**2, axis=1)), correlations(a, b)


def decide(cost):
    if cost is None:
        return None
    first, second = np.sort(cost)[:2]
    if first > .8 or second-first < .15:
        return None
    return int(GLAGS[cost.argmin()])


def compact(values):
    if values is not None:
        return [round(float(v), 5) if np.isfinite(v) else None for v in values]


def trial(kind, seed, case, example=False):
    d, x, y, a, b = observations(kind, seed, case)
    raw, corr = profile(x, y)
    corrected, _ = profile(x, y-(b-a))
    record = dict(truth=d, zero=0, raw=int(GLAGS[raw.argmin()]),
                  correlation=int(GLAGS[peak(corr, GLAGS)]) if corr is not None else None,
                  gate=decide(corrected))
    if example:
        record.update(left=compact(x), right=compact(y), reference=compact(b-a),
                      before=compact(raw), after=compact(corrected))
    return record


def geometry(kind):
    counts, examples, rows = {}, {}, {}
    for case in CASES:
        samples = [trial(kind, START[kind]+i, case) for i in range(64)]
        rows[case] = samples
        examples[case] = trial(kind, START[kind], case, True)
        counts[case] = {k: dict(issued=sum(r[k] is not None for r in samples),
                                exact=sum(r[k] is not None and r[k] == r['truth'] for r in samples)
                                if case not in ('wrong', 'still', 'periodic') else None)
                        for k in ('zero', 'correlation', 'raw', 'gate')}
    return dict(counts=counts, examples=examples, rows=rows)


def compute(data):
    return dict(protocol=hashlib.sha256((ROOT/'reports/stereo-match-plan.md').read_bytes()).hexdigest(),
                motion=robot(data), surfaces={k: geometry(k) for k in START})


def browser(result):
    r = result['motion']
    view = dict(motion=dict(counts=r['counts'], threshold=r['threshold'],
                            tests=[[[[v['score'], v['lag']] if v else None for v in row]
                                    for row in grid] for grid in r['tests']]),
                surfaces={k: dict(counts=g['counts'], examples=g['examples'])
                          for k, g in result['surfaces'].items()})
    return 'window.stereoMatch='+json.dumps(view, separators=(',', ':'), allow_nan=False)+';\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('features', type=Path)
    result = compute(json.loads(parser.parse_args().features.read_text()))
    (ROOT/'reports/stereo-match.json').write_text(json.dumps(result, separators=(',', ':'), allow_nan=False)+'\n')
    (ROOT/'docs/stereo-match-data.js').write_text(browser(result))
