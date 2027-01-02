"""Synthetic depth recovery after an abrupt change in stereo pairing."""
import json

import numpy as np
from stereo_delay import ROOT, lag

SEEDS = dict(ring=48100000, ports=48110000)
CASES = ('steady', 'jump', 'glare', 'bend', 'late', 'still')
READERS = ('direct', 'global', 'split', 'search', 'known')
N = 64
F = 180
BASELINE = 12
TIME = np.arange(128)
INTERIOR = np.r_[12:52, 76:116]


def surface(kind, seed, case):
    """XYZ coordinates in invented scene units. Vertex zero is the marked point."""
    rng = np.random.default_rng(seed)
    t = TIME*0 if case == 'still' else TIME
    p = t*rng.uniform(.107, .179)+rng.uniform(0, 6)
    q = t*rng.uniform(.23, .36)+rng.uniform(0, 6)
    bend = float(case == 'bend')*np.sin(.77*t+rng.uniform(0, 6))
    if kind == 'ring':
        a = np.arange(36)*np.pi/18
        xyz = np.array([19*np.cos(a), 13*np.sin(a), 4*np.cos(2*a)]).T
        influence = np.exp(-2*(1-np.cos(a)))
    else:
        a = np.arange(16)*np.pi/8
        # Near and far rims followed by the curved posterior wall profile.
        x = np.r_[-12+3*np.cos(a), 12+3*np.cos(a), np.linspace(-26, 26, 25)]
        y = np.r_[2*np.sin(a), 2*np.sin(a)+3, np.linspace(-1, 4, 25)]
        xyz = np.array([x, y, .014*x*x]).T
        influence = np.exp(-((x+12)/8)**2)
    points = np.broadcast_to(xyz, (len(t), *xyz.shape)).copy()
    points[:, :, 0] += (6*np.sin(p)+1.8*np.sin(q))[:, None]+3*bend[:, None]*influence
    points[:, :, 1] += (3*np.cos(p)+np.sin(q))[:, None]
    points[:, :, 2] += (82+6*np.cos(p+.4)+2*np.sin(q))[:, None]+5*bend[:, None]*influence
    return points


def project(xyz, eye):
    return F*(xyz[..., 0]-eye*BASELINE/2)/xyz[..., 2]


def observe(kind, seed, case):
    xyz = surface(kind, seed, case)
    start = 128 if case == 'steady' else 88 if case == 'late' else 64
    actual = TIME-4*(TIME >= start)
    rng = np.random.default_rng(seed+50000)
    error = rng.normal(0, .18, (2, len(TIME))) if case != 'still' else np.zeros((2, len(TIME)))
    left = project(xyz[:, 0], -1)+error[0]
    right = project(xyz[actual, 0], 1)+error[1]
    if case == 'glare':
        right[85:97] = np.nan
    return xyz, actual, left, right


def schedule(left, right):
    # Suppress velocity estimates that straddle a missing frame.
    a, b = np.diff(left), np.diff(right)
    return [lag(a, b, idx, 6) for idx in (INTERIOR, *np.split(INTERIOR, 2))]


def locate(left, right):
    """Estimate one change point. Every candidate sees the same velocity indices."""
    return fit_step(np.diff(left), np.diff(right))


def fit_step(a, b):
    # Both series start at index 1 (position or difference ending at that index).
    x = a[:-6]
    y = np.stack([b[d:d+len(x)] for d in range(7)])
    keep = np.isfinite(x) & np.isfinite(y).all(axis=0)
    if keep.sum() < 50 or np.ptp(x[keep]) == 0 or np.ptp(y[0, keep]) == 0:
        return None
    costs = np.where(keep, np.abs(y-x), 0).cumsum(axis=1)
    # For boundary k the first delayed sample in the arrays is k-1.
    candidates = np.arange(24, 104)
    counts = keep.cumsum()[candidates-2]
    cuts = candidates[(counts >= 12) & (counts <= keep.sum()-12)]
    if len(cuts):
        total = costs[0, cuts-2]+costs[1:, -1:]-costs[1:, cuts-2]+4
        i, j = np.unravel_index(total.argmin(), total.shape)
        if total[i, j] < costs[0, -1]:
            return int(cuts[j]), int(i+1)
    return 128, 0


def reconstruct(reader, left, right, actual, lags):
    delay = np.zeros(len(TIME), dtype=int)
    if reader == 'known':
        # Prefer the first recorded match. Duplicated frames need no correction.
        first = {int(actual[j]): int(j) for j in TIME[::-1]}
        delay = np.array([first[int(t)]-t if t in first else -999 for t in TIME])
    elif reader == 'search':
        step = locate(left, right)
        delay = np.full(len(TIME), -999) if step is None else (TIME >= step[0])*step[1]
    elif reader != 'direct':
        offsets = [lags[0]]*2 if reader == 'global' else lags[1:]
        delay = np.repeat([-999 if d is None else d for d in offsets], 64)
    return triangulate(left, right, delay)


def triangulate(left, right, delay):
    j = TIME+delay
    valid = (j >= 0) & (j < len(TIME))
    disparity = left-right[np.clip(j, 0, len(TIME)-1)]
    good = valid & np.isfinite(disparity) & (disparity > 0)
    depth = np.full(len(TIME), np.nan)
    depth[good] = BASELINE*F/disparity[good]
    return depth, j


def clean(a):
    return [round(float(v), 4) if np.isfinite(v) else None for v in a]


def trial(kind, seed, case, example=False, pilot=False):
    xyz, actual, left, right = observe(kind, seed, case)
    lags = schedule(left, right)
    err, demo = {}, {}
    for m in READERS:
        if pilot and m == 'search':
            continue
        z, j = reconstruct(m, left, right, actual, lags)
        err[m] = np.abs(z-xyz[:, 0, 2])[INTERIOR]
        if example:
            demo[m] = dict(depth=clean(z), match=[int(k) if 0 <= k < 128 else None for k in j])
    if example:
        # Normalized influence lets the plot recover local motion from two vertices.
        if kind == 'ring':
            weights = np.exp(-2*(1-np.cos(np.arange(36)*np.pi/18)))
        else:
            # The initial frame may already be deformed. Use undeformed distances.
            rest = surface(kind, seed, 'steady')[0]
            weights = np.exp(-((rest[:, 0]-rest[0, 0]+3)/8)**2)
        demo['mix'] = clean((weights-weights[18])/(weights[0]-weights[18]))
        demo['step'] = locate(left, right)
        demo.update(lags=lags, actual=actual.tolist(), left=clean(left), right=clean(right),
                    target=xyz[:, 0].round(4).tolist(), far=xyz[:, 18].round(4).tolist(),
                    base=xyz[0].round(4).tolist())
    return err, demo, None if pilot else locate(left, right)


def aggregate(rows):
    result = {}
    for m in rows[0]:
        values = np.array([row[m] for row in rows])
        pairs = []
        for row in rows:
            common = np.isfinite(row[m]) & np.isfinite(row['direct'])
            if common.any():
                pairs.append((np.median(row[m][common]), np.median(row['direct'][common])))
        n = int(np.isfinite(values).sum())
        result[m] = dict(issued=n, median=round(float(np.nanmedian(values)), 4) if n else None,
                         improved=sum(int(a < b) for a, b in pairs), compared=len(pairs))
    return result


def vertical_study(kind, case):
    """Compare two vertical fits and the horizontal search on fresh matched paths."""
    rows = []
    steps = {m: [] for m in ('horizontal', 'vertical', 'corrected', 'offset', 'recentered')}
    for i in range(N):
        seed = SEEDS[kind]+200000+i
        xyz, actual, left, right = observe(kind, seed, case)
        noise = np.random.default_rng(seed+60000).normal(0, .18, (2, len(TIME)))
        v = F*xyz[:, 0, 1]/xyz[:, 0, 2]
        a, b = v+noise[0], v[actual]+noise[1]
        b[~np.isfinite(right)] = np.nan
        errors = {}
        for method in steps:
            if method == 'horizontal':
                step = locate(left, right)
            else:
                y = b+int(method in ('offset', 'recentered'))
                if method in ('corrected', 'recentered'):
                    y = y-np.median(y[:20]-a[:20])
                step = fit_step(a[1:], y[1:])
            steps[method].append(step)
            delay = (TIME >= step[0])*step[1] if step else -999
            z, _ = triangulate(left, right, delay)
            errors[method] = np.abs(z-xyz[:, 0, 2])[INTERIOR]
        rows.append(errors)
    output = {}
    for m, fits in steps.items():
        values = np.array([r[m] for r in rows])
        correct = sum(1 for s in fits if s and s[1] == 4 and abs(s[0]-(88 if case == 'late' else 64)) <= 3)
        output[m] = dict(issued=int(np.isfinite(values).sum()), median=round(float(np.nanmedian(values)), 4),
                         steps=fits, flagged=sum(1 for s in fits if s and s[1]),
                         recovered=None if case == 'steady' else correct)
    return output


def run(pilot=False):
    scores, demos = {}, {}
    for kind, start in SEEDS.items():
        scores[kind], demos[kind] = {}, {}
        for case in CASES:
            rows, steps = [], []
            for i in range(N):
                errors, demo, step = trial(kind, start+i+(0 if pilot else 100000),
                                           case, i == 0 and not pilot, pilot)
                steps.append(step)
                if demo:
                    demos[kind][case] = demo
                rows.append(errors)
            scores[kind][case] = aggregate(rows)
            if not pilot:
                scores[kind][case]['search']['steps'] = steps
    result = dict(scores=scores, examples=demos)
    if not pilot:
        result['vertical'] = {k: {c: vertical_study(k, c) for c in ('steady', 'late', 'glare', 'bend')}
                              for k in SEEDS}
    return result


if __name__ == '__main__':
    out = run()
    report = ROOT/'reports/stereo-geometry.json'
    report.write_text(json.dumps(dict(out, pilot=run(True)['scores']), separators=(',', ':'), allow_nan=False)+'\n')
    delay = json.loads((ROOT/'reports/stereo-delay.json').read_text())
    out['ranks'] = {m: r['ranks'] for m, r in delay['identification'].items()}
    out['windows'] = [w['estimates'] for w in delay['test']]
    out['recovery'] = {m: [r['recovered'], sum(row[m]['recovered'] for row in delay['mismatch']),
                           r['raw_hits']] for m, r in delay['summary'].items()}
    (ROOT/'docs/stereo-data.js').write_text('window.stereoEvidence=' +
        json.dumps(out, separators=(',', ':'), allow_nan=False)+';\n')
