"""Counterfactual training for center visibility under thin foreground cover."""
from hashlib import sha256

import numpy as np

import rim_visibility as r

CASES = ('clear', 'thin', 'wide', 'single', 'both')
NAMES = ('patch_features', 'center', 'paired')


def extended(src, target, q, sign):
    d, f, _ = r.match(src, target, q, sign)
    x, y = q
    residual = abs(src[y, x]-target[y, x+sign*d])
    return d, np.column_stack((f, residual))


def pairs(start, size):
    features, labels = [], []
    for k, kind in enumerate(r.KINDS):
        for i in range(size):
            layout = r.scene(kind, start+10000*k+i)
            for case in r.CASES[:4]:
                src, targets, visible, truth = r.render(layout, case)
                pred, f = extended(src, targets[0], layout[0], -1)
                labels.append(visible[0] & (abs(pred-truth) <= 1))
                features.append(f)
    return np.array(features).reshape(-1, 4, 32, 6), np.array(labels).reshape(-1, 4, 32)


def train():
    f, y = pairs(810000, 16)
    cal, _ = pairs(811000, 8)
    center, scale = f.mean((0, 1, 2)), f.std((0, 1, 2))
    z = (f-center)/scale
    changes = y[:, :1] & ~y[:, 1:3]
    differences = (z[:, :1]-z[:, 1:3])[changes]
    x = np.column_stack((np.ones(y.size), z.reshape(-1, 6)))
    models = [r.fit()]
    for weight in (0, 1):
        w = np.zeros(7)
        model = center, scale, w
        for _ in range(400):
            residual = (r.score(model, f)-y).ravel()
            grad = np.einsum('ij,i->j', x, residual)/len(residual) + .002*w
            margins = np.einsum('ij,j->i', differences, w[1:])
            grad[1:] -= weight*(differences/(1+np.exp(margins[:, None]))).mean(0)
            w -= .2*grad
        models.append((model, float(np.quantile(r.score(model, cal), .30))))
    return models, len(differences)


def intervene(layout, seed, case):
    data = r.render(layout, 'both' if case == 'both' else 'clear')
    if case in ('both', 'clear'):
        return data
    src, targets, visible, truth = data
    x, y = layout[0]
    rng = np.random.default_rng(seed+200000)
    line = x[0]+rng.uniform(-9, 9)+rng.uniform(-.55, .55)*(r.Y-y[0])
    width = 3 if case == 'thin' else 9
    for i, sign in enumerate((-1, 1)):
        if i and case == 'single':
            continue
        mask = abs(r.X-(line+sign*16)) < width/2
        targets[i][mask] = 72
        visible[i] &= ~mask[y, x+sign*truth]
    return src, targets, visible, truth


def run():
    models, n = train()
    result = dict(protocol=sha256((r.REPORT/'rim-center-plan.md').read_bytes()).hexdigest(),
                  pairs=n, thresholds=[cut for _, cut in models], surfaces={})
    for k, kind in enumerate(r.KINDS):
        result['surfaces'][kind] = {}
        for case in CASES:
            rows = {name: [] for name in NAMES}
            for i in range(32):
                seed = 813000+10000*k+i
                layout = r.scene(kind, seed)
                src, targets, visible, truth = intervene(layout, seed, case)
                d, f = map(np.array, zip(*(extended(src, v, layout[0], sign)
                                          for v, sign in zip(targets, (-1, 1)))))
                for name, (model, cut) in zip(NAMES, models):
                    scores = r.score(model, f[:, :, :len(model[0])])
                    view = r.choose(d, scores, cut)
                    counts, _ = r.measure(view, d, visible, truth)
                    rows[name].append(counts)
            totals = {name: {field: sum(v[field] for v in group) for field in group[0]}
                      for name, group in rows.items()}
            result['surfaces'][kind][case] = dict(totals=totals, layouts=rows)
    return result


if __name__ == '__main__':
    (r.REPORT/'rim-center.json').write_text(r.encode(run())+'\n')
