"""Transfer a segmented volume mark to a synthetic camera with an optional section."""
from hashlib import sha256
import json

import numpy as np

from stereo_geometry import F, ROOT, surface

REPORT = ROOT/'reports'
SPLIT = {'train': (871000, 128), 'cal': (872000, 80), 'test': (873000, 120)}
SHAPES = ('ring', 'ports')
CASES = ('rigid', 'visible', 'covered', 'cross', 'shallow', 'deep', 'slip',
         'lens', 'reverse', 'reverse_deep')
METHODS = ('rigid', 'local', 'warp', 'ridge')
PIXEL_SD, SECTION_SD = .32, .18
RADIUS = {'ring': 12., 'ports': 7.}
SHIFT = np.array([1., 0., .35])


def encode(o):
    return json.dumps(o, separators=(',', ':'), allow_nan=False)


def parents(kind, split):
    start, n = SPLIT[split]
    start += SHAPES.index(kind)*10000
    return range(start, start+n)


def volume(kind, seed, wide):
    """Sparse labeled voxels, 0.25 scene units per voxel. Last label is buried."""
    rng = np.random.default_rng(seed)
    pts = surface(kind, seed, 'steady')[0].copy()
    # Remove the original global translation and retain the surface relief.
    pts -= pts[:36 if kind == 'ring' else 32].mean(0)
    pts *= [rng.uniform(1.12, 1.26) if wide else rng.uniform(.86, 1.08),
            rng.uniform(.84, 1.12), rng.uniform(.8, 1.2)]
    pts[:, 2] += rng.uniform(76, 94)
    pts[:, 2] += rng.uniform(-.16, .16)*pts[:, 0]
    pts = np.vstack([pts, pts[0]+[0, 0, 4]])
    return np.rint(4*pts).astype(int)


def project(pts):
    return F*pts[..., :2]/pts[..., 2:3]


def rotate(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, s], [-s, c]])


def patch(pts, radius):
    r2 = ((pts[:, :2]-pts[0, :2])**2).sum(1)/radius**2
    return np.maximum(1-r2, 0)**2


def observe(kind, seed, wide, case, direction=1):
    """Separate observable inputs from scoring truth. Direction flips the local motion."""
    rng = np.random.default_rng(seed+200000)
    pts = volume(kind, seed, wide)/4.
    b = patch(pts, RADIUS[kind])
    roll = rng.uniform(-.26, .26)
    offset = rng.uniform(-6, 6, 2)
    a = direction*rng.choice([-1, 1])*rng.uniform(2, 5)
    if case == 'rigid':
        a = 0.
    shear = (.085*a*abs(a)+.035*a)*(-1 if case in ('reverse', 'reverse_deep') else 1)
    displacement = b*a
    displacement[-1] += shear
    xyz = pts+displacement[:, None]*SHIFT
    uv = project(xyz)@rotate(roll)+offset
    if case == 'lens':
        uv *= 1+.10*(uv**2).sum(1, keepdims=True)/50**2
    noise = rng.normal(0, PIXEL_SD, uv[:-1].shape)
    seen = b[:-1] == 0 if case not in ('rigid', 'visible') else np.ones(len(b)-1, bool)
    section = None
    if case not in ('rigid', 'visible', 'covered'):
        # X displacement one third of the patch radius away, or a Y-only channel.
        deep = case in ('deep', 'reverse_deep')
        sensitivity = 0. if case == 'cross' else (1-1/9)**2
        actual = 0. if case == 'slip' else sensitivity
        reading = actual*(a+shear if deep else a)+rng.normal(0, SECTION_SD)
        section = (sensitivity, float(reading), deep)
    data = (pts, b, seen, (uv[:-1]+noise)[seen], section)
    return data, uv[-1]


def rigid(src, dst):
    p, q = src-src.mean(0), dst-dst.mean(0)
    theta = np.arctan2(p[:, 0]@q[:, 1]-p[:, 1]@q[:, 0], (p*q).sum())
    return np.r_[dst.mean(0)-src.mean(0)@rotate(theta), theta, 0.]


def transform(pts, b, state):
    return project(pts+b[:, None]*state[3]*SHIFT)@rotate(state[2])+state[:2]


def jacobian(pts, b, state):
    # Analytic derivatives for image translations, roll and patch amplitude.
    xyz = pts+b[:, None]*state[3]*SHIFT
    rot = rotate(state[2])
    uv = project(xyz)
    grad = (F*SHIFT[:2]-uv*SHIFT[2])*b[:, None]/xyz[:, 2:3]
    return np.column_stack([np.tile(np.eye(2), (len(b), 1)),
                            (uv@rot@rotate(np.pi/2)).ravel(), (grad@rot).ravel()])


def solve(data):
    pts, b, seen, dst, section = data
    src, support = pts[:-1][seen], b[:-1][seen]
    projected = project(pts)
    visible = projected[:-1][seen]
    initial = rigid(visible, dst)
    state = initial.copy()
    identifiable = bool(support.any() or (section and section[0]))
    for _ in range(6):
        delta = (dst-transform(src, support, state)).ravel()/PIXEL_SD
        j = jacobian(src, support, state)/PIXEL_SD
        if section is not None:
            k, y, _ = section
            j = np.vstack([j, [0, 0, 0, k/SECTION_SD]])
            delta = np.r_[delta, (y-k*state[3])/SECTION_SD]
        step = np.linalg.lstsq(j, delta, rcond=None)[0]
        state += step
        if np.linalg.norm(step) < 1e-10:
            break
    base = transform(pts, b, initial)
    # Rigid alignment preserves distances. Resolve numerical ties in label order.
    nearest = np.linalg.norm(visible-projected[-1], axis=1)
    ids = np.argsort(nearest.round(10), kind='stable')[:4]
    weights = 1/(1+nearest[ids]**2)
    local = base[-1]+np.average((dst-base[:-1][seen])[ids], axis=0, weights=weights)
    rms = np.sqrt(np.mean(((transform(src, support, state)-dst)**2).sum(1)))
    return dict(state=state, base=base, local=local, rms=float(rms),
                cov=np.linalg.pinv(j.T@j) if identifiable else None)


def design(data, state):
    # Pixel derivative times signed amplitude powers. No correction for a deep section.
    pts, b, _, _, section = data
    a = state[3]
    grad = jacobian(pts[-1:], b[-1:], state)[:, 3]
    if section and section[2]:
        return np.zeros((2, 2))
    return np.outer(grad, [a, a*abs(a)])


def fit(kind):
    xx, xy = np.eye(2)*.1, np.zeros(2)
    for seed in parents(kind, 'train'):
        for case in ('visible', 'shallow'):
            data, truth = observe(kind, seed, False, case)
            state = solve(data)['state']
            f = design(data, state)
            error = truth-transform(*data[:2], state)[-1]
            xx += f.T@f
            xy += f.T@error
    return np.linalg.solve(xx, xy)


def predict(data, w):
    pts, b = data[:2]
    fit_data = solve(data)
    state = fit_data['state']
    warp = transform(pts, b, state)
    correction = design(data, state)@w
    guesses = np.array([fit_data['base'][-1], fit_data['local'], warp[-1], warp[-1]+correction])
    scale = None
    if fit_data['cov'] is not None:
        j = jacobian(pts[-1:], b[-1:], state)
        for i in (2, 3):
            d = np.eye(4)[i]*1e-5
            j[:, i] += (design(data, state+d)-design(data, state-d))@w/2e-5
        scale = float(np.sqrt(np.trace(j@fit_data['cov']@j.T)))
    return guesses, scale, fit_data['rms'], warp


def calibrate(kind, w):
    scores = []
    for seed in parents(kind, 'cal'):
        for case in ('visible', 'shallow'):
            data, truth = observe(kind, seed, False, case)
            guesses, scale, _, _ = predict(data, w)
            scores.append(np.linalg.norm(guesses[-1]-truth)/scale)
    return float(np.quantile(scores, .9))


def trial(kind, seed, case, w, quantile, demo=False):
    data, truth = observe(kind, seed, True, case)
    pts, b, seen, dst, section = data
    guesses, scale, rms, overlay = predict(data, w)
    errors = np.linalg.norm(guesses-truth, axis=1)
    radius = None if scale is None else scale*quantile
    result = dict(error=errors.round(6).tolist(), rms=round(rms, 6),
                  radius=None if radius is None else round(radius, 6),
                  fit=rms <= 1, keep=bool(rms <= 1 and radius is not None and radius <= 2),
                  truth=truth.round(6).tolist())
    if demo:
        result.update(scan=project(pts).round(3).tolist(), voxels=(4*pts).astype(int).tolist(),
                      visible=np.flatnonzero(seen).tolist(), camera=dst.round(3).tolist(),
                      section=section, guesses=guesses.round(3).tolist(), warp=overlay.round(3).tolist())
    return result


def summarize(rows):
    e = np.array([v['error'] for v in rows])
    failed = e > 2
    stats = {}
    for i, name in enumerate(METHODS):
        stats[name] = dict(median=round(float(np.median(e[:, i])), 4),
                           p95=round(float(np.quantile(e[:, i], .95)), 4),
                           missed=int(failed[:, i].sum()),
                           rescued=int((failed[:, i] & ~failed[:, -1]).sum()),
                           lost=int((~failed[:, i] & failed[:, -1]).sum()))
    for gate in ('fit', 'keep'):
        ok = np.array([v[gate] for v in rows])
        stats[gate] = dict(issued=int(ok.sum()), missed=int(failed[ok, -1].sum()),
                           withheld_good=int((~ok & ~failed[:, -1]).sum()))
    return stats


def same_inputs(a, b):
    return a[-1] == b[-1] and all(np.array_equal(x, y) for x, y in zip(a[:-1], b[:-1]))


def twins(kind):
    counts = {}
    for case, other, sign in [('covered', 'covered', -1), ('cross', 'cross', -1),
                              ('shallow', 'reverse', 1), ('deep', 'reverse_deep', 1)]:
        equal = apart = 0
        for seed in parents(kind, 'test'):
            a, x = observe(kind, seed, True, case)
            b, y = observe(kind, seed, True, other, sign)
            equal += int(same_inputs(a, b))
            apart += int(same_inputs(a, b) and np.linalg.norm(x-y) > 4)
        counts[case] = dict(equal=equal, disjoint=apart)
    return counts


def run():
    protocol = sha256((REPORT/'section-fusion-plan.md').read_bytes()).hexdigest()
    out = dict(protocol=protocol, methods=METHODS, scenes={})
    lab = {}
    for kind in SHAPES:
        w = fit(kind)
        q = calibrate(kind, w)
        results, stats, examples = {}, {}, {}
        for case in CASES:
            rows = [trial(kind, seed, case, w, q, i < 4)
                    for i, seed in enumerate(parents(kind, 'test'))]
            stats[case] = summarize(rows)
            examples[case] = rows[:4]
            results[case] = rows
        out['scenes'][kind] = dict(weights=w.tolist(), multiplier=q, twins=twins(kind),
                                   stats=stats, trials=results)
        lab[kind] = dict(stats=stats, examples=examples)
    return out, lab


if __name__ == '__main__':
    result, examples = run()
    (REPORT/'section-fusion.json').write_text(encode(result)+'\n')
    (ROOT/'docs'/'section-fusion-data.js').write_text('window.sectionFusion='+encode(examples)+';\n')
