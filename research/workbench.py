"""Matched motion-source controls and compact comparisons for the imaging workbench."""
from hashlib import sha256
import json

import numpy as np

from stereo_geometry import F, ROOT, project, surface

REPORT = ROOT / 'reports'
SPLITS = dict(train=('ring', 921000, 240), calibration=('ring', 922000, 120),
              ring=('ring', 923000, 100), ports=('ports', 924000, 100))
CASES = ('coherent', 'local', 'frozen', 'missing')
QUANTILES = (.25, .5, .75, .9)


def triplet(kind, seed):
    """Rows are tool, surface and pan. Channels are local, distant and fixed."""
    points = surface(kind, seed, 'steady')[:25, [0, 18 if kind == 'ring' else 16]]
    xy = np.stack([project(points, -1), F*points[..., 1]/points[..., 2]], axis=-1)
    near, far = np.diff(xy, axis=0).transpose(1, 0, 2)
    pan = near/2
    zero = np.zeros_like(pan)
    tracks = np.array([[pan, zero, zero], [pan, far, zero], [pan, pan, pan]])
    noise = np.random.default_rng(seed+100000).normal(0, .34, tracks.shape[1:])
    return tracks + noise


def samples(split):
    kind, start, n = SPLITS[split]
    return np.stack([triplet(kind, i) for i in range(start, start+n)])


def intervene(raw, case):
    x = raw.copy()
    if case == 'local':
        x[:, 1, 1] = raw[:, 0, 1]  # Far mark stays still.
    elif case == 'frozen':
        x[:, 2, 2] = raw[:, 0, 2]  # Fixed channel reports only noise.
    elif case == 'missing':
        x[:, :, 1:] = np.nan
    elif case != 'coherent':
        raise ValueError(case)
    return x


def features(x):
    local = x[:, :, :1]
    denom = (local**2).sum(axis=(-1, -2))
    return (local*x[:, :, 1:]).sum(axis=(-1, -2))/np.maximum(denom, 1e-9)


def fit(x):
    design = np.column_stack([np.ones(len(x)*3), x.reshape(-1, 2)])
    target = np.tile([1., 0., 0.], len(x))
    weights = np.zeros(3)
    for _ in range(600):
        error = 1/(1+np.exp(-(np.einsum('ni,i->n', design, weights)))) - target
        grad = np.einsum('ni,n->i', design, error*(1+target))/(4*len(x))
        grad[1:] += .002*weights[1:]
        weights -= .3*grad
    return weights


def score(x, weights):
    return weights[0]+np.einsum('...i,i->...', x, weights[1:])


def decisions(z, cut):
    return np.where(np.isfinite(z) & (abs(z) >= cut), (z > 0).astype(int), -1)


def counts(calls):
    good = calls == [1, 0, 0]
    return dict(issued=int((calls >= 0).sum()), correct=int(good.sum()),
                hits=int(good[:, 0].sum()), surface=int((calls[:, 1] == 1).sum()),
                camera=int((calls[:, 2] == 1).sum()), complete=int(good.all(axis=1).sum()),
                by_source=[[int((col == i).sum()) for i in (1, 0, -1)] for col in calls.T])


def evaluate(tracks, weights, cuts):
    x = features(tracks)
    z = score(x, weights)
    rules = [np.zeros(z.shape, dtype=int), decisions(1-x.sum(-1), 0)]
    rules.extend(decisions(z, c) for c in cuts)
    return dict(summary=[counts(c) for c in rules], calls=[c.tolist() for c in rules],
                features=np.round(x, 8).tolist() if np.isfinite(x).all() else None,
                logits=np.round(z, 8).tolist() if np.isfinite(z).all() else None)


def run():
    w = fit(features(samples('train')))
    margins = abs(score(features(samples('calibration')), w))
    cuts = [0., *np.quantile(margins, QUANTILES).tolist()]
    results = {}
    for shape in ('ring', 'ports'):
        raw = samples(shape)
        results[shape] = {case: evaluate(intervene(raw, case), w, cuts) for case in CASES}
    return dict(plan=sha256((REPORT/'workbench-plan.md').read_bytes()).hexdigest(),
                splits=SPLITS, order=['tool', 'surface', 'camera'], weights=w.tolist(),
                cuts=cuts, quantiles=[0, *QUANTILES], results=results)


def display(d):
    def prior(name):
        return json.loads((REPORT/(name+'.json')).read_text())

    activity = prior('activity')['results']
    views = prior('active-view')['scenes']
    overlay = prior('section-fusion')['scenes']
    compact = dict(cuts=d['cuts'], quantiles=d['quantiles'], motion={}, grids={}, activity={}, view={}, overlay={})
    for shape, cases in d['results'].items():
        compact['motion'][shape] = {k: v['summary'] for k, v in cases.items()}
        compact['grids'][shape] = {
            k: [[''.join('HNT'[value+1] for value in column) for column in zip(*calls)]
                for calls in v['calls'][2:]] for k, v in cases.items()}
        compact['view'][shape] = {k: views[shape]['cases'][k] for k in ('band', 'shift', 'slip')}
        compact['overlay'][shape] = {
            k: dict(n=len(overlay[shape]['trials'][k]), stats=overlay[shape]['stats'][k])
            for k in ('shallow', 'reverse', 'deep')}
    for shape, cases in activity.items():
        compact['activity'][shape] = {
            k: {m: row['stats'] for m, row in cases[k]['rows'].items()}
            for k in ('clean', 'cover', 'swap')}
    return 'window.benchData='+json.dumps(compact, separators=(',', ':'), allow_nan=False)+';\n'


if __name__ == '__main__':
    result = run()
    (REPORT/'workbench.json').write_text(json.dumps(result, allow_nan=False, separators=(',', ':'))+'\n')
    (ROOT/'docs'/'workbench-data.js').write_text(display(result))
