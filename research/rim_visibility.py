"""Static sparse stereo on synthetic rims. Offline, no video or model downloads."""
from base64 import b64encode
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'reports'
STEM = 'rim-visibility'
KINDS = ('ring', 'ports')
CASES = ('clear', 'band', 'glare', 'weak', 'both', 'bias', 'shared')
RULES = ('patch', 'reverse', 'learned', 'two', 'none')
Y, X = np.indices((68, 112))
DISP = np.arange(3, 19)
AREA = np.arange(-2, 3)
FEATURES = ['cost', 'gap', 'return_error', 'contrast', 'clipped']
FB = 960


def anchor():
    """Reuse the original pixel errors. Do not estimate the hidden endpoints."""
    clips = []
    for tag in ('drift', 'replication'):
        scores = json.loads((REPORT / f'porcine-{tag}-receipt.json').read_text())['scores']
        for row in scores.values():
            assert row['reference_available']
            clips.append([row['px_pct'][k][0] for k in ('fixed', 'direct', 'chain')])
    errors = np.array(clips)
    search = {r: dict(direct=(errors[:, 1] <= r).tolist(),
                      split=(errors.min(axis=1) <= r / np.sqrt(3)).tolist())
              for r in (64, 128, 192)}
    with (REPORT / (STEM+'-ct.csv')).open() as stream:
        rates = np.array([row[1:] for row in list(csv.reader(stream))[1:]], float)
    delta = rates[:, 1::2] - rates[:, ::2]
    return dict(errors=clips, search=search, increased=(delta > 0).sum(0).tolist(),
                median_pp=np.median(delta, axis=0).round(2).tolist())


def scene(kind, seed):
    rng = np.random.default_rng(seed)
    cx, cy = 56+rng.uniform(-3, 3), 34+rng.uniform(-3, 3)
    x, y = X-cx, Y-cy
    t = np.arange(32)*np.pi/16 + rng.uniform(0, .18)
    if kind == 'ring':
        a, b = rng.uniform(24, 29), rng.uniform(14, 19)
        radius = np.hypot(x/a, y/b)
        q = cx+a*np.cos(t), cy+b*np.sin(t)
        base = 9 + 1.7*np.cos(2*np.arctan2(y/b, x/a))
        rim = np.exp(-((radius-1)/.18)**2)
    elif kind == 'ports':
        a, b = rng.uniform(7, 10), rng.uniform(5, 7)
        side = np.where(t-t[0] < np.pi-1e-8, -1, 1)
        q = cx+17*side+a*np.cos(2*t), cy+4*side+b*np.sin(2*t)
        radius = np.minimum(*(np.hypot((x-17*s)/a, (y-4*s)/b) for s in (-1, 1)))
        base = 10 - .003*x*x + .035*y
        rim = np.exp(-((radius-1)/.36)**2)
    else:
        raise ValueError(kind)
    d = np.rint(np.clip(base + 2*rim + rng.uniform(-1, 1), 4, 15)).astype(int)
    # Bright sloping rims, darker central depressions and local mottling.
    shade = 104 + 50*rim - 48*(radius < .8) + 13*np.sin(x/7+y/9)
    grain = rng.normal(size=X.shape)
    texture = 21*grain + 12*np.roll(grain, 1, 0) + 12*np.roll(grain, 1, 1)
    return np.rint(q).astype(int), d, shade+texture, rng.normal(0, 4, (3, *X.shape)), cx


def render(layout, case):
    q, d, texture, noise, cx = layout
    if case == 'weak':
        texture = 108 + .055*(texture-108)

    def pixels(v):
        return np.clip(np.rint(v), 0, 248).astype(np.int16)

    source = pixels(texture+noise[0])
    targets, labels = [], []
    x, y = q
    for index, sign in enumerate((-1, 1)):
        bias = 3 if case == 'shared' or (index == 0 and case == 'bias') else 0
        col = X+sign*(d+bias)
        valid = (col >= 0) & (col < X.shape[1])
        z = np.zeros_like(d)
        np.maximum.at(z, (Y[valid], col[valid]), d[valid])
        front = valid & (z[Y, col.clip(0, X.shape[1]-1)] == d)
        view = np.full(X.shape, 91.)
        view[Y[front], col[front]] = texture[front]
        view = pixels(view+noise[index+1])
        cover = np.zeros_like(front)
        band = X - (cx-15+sign*11) - .25*(Y-34)
        if case == 'both' or (case == 'band' and not index):
            cover = np.abs(band) < 10
            view[cover] = np.rint(61+98*np.exp(-(band[cover]/4)**2))
        if case == 'glare' and not index:
            cover = ((X-cx-9)/16)**2 + ((Y-30)/19)**2 < 1
            view[cover] = 255
        labels.append(front[y, x] & ~cover[y, col[y, x]])
        targets.append(view)
    return source, targets, np.array(labels), d[y, x]


def match(source, target, q, sign):
    """The matcher has only images, query pixels and which side to search."""
    x, y = q

    def patches(image, columns):
        xs = columns[:, :, None, None]+AREA
        ys = y[:, None, None, None]+AREA[:, None]
        return image[ys, xs]

    ref = patches(source, x[:, None])
    cols = x[:, None]+sign*DISP
    candidates = patches(target, cols)
    cost = np.abs(ref-candidates).mean((2, 3))
    best = cost.argmin(1)
    ids = np.arange(len(x))
    winner = candidates[ids, best]
    reverse = patches(source, cols[ids, best, None]-sign*DISP)
    back = np.abs(reverse-winner[:, None]).mean((2, 3)).argmin(1)
    first, second = np.sort(cost, axis=1)[:, :2].T
    features = np.column_stack((first, second-first, abs(back-best),
                                ref.std((1, 2, 3)), (winner == 255).mean((1, 2))))
    return DISP[best], features, cost


def examples(start, count):
    for k, kind in enumerate(KINDS):
        for i in range(count):
            layout = scene(kind, start+10000*k+i)
            for case in CASES[:4]:
                src, dst, visible, truth = render(layout, case)
                pred, f, _ = match(src, dst[0], layout[0], -1)
                yield f, visible[0] & (abs(pred-truth) <= 1)


def score(model, f):
    center, scale, w = model
    return 1/(1+np.exp(-np.clip(np.einsum('...j,j->...', (f-center)/scale, w[1:])+w[0], -40, 40)))


def fit():
    f, y = (np.concatenate(group) for group in zip(*examples(810000, 16)))
    center, scale = f.mean(0), f.std(0)
    x = np.column_stack((np.ones(len(y)), (f-center)/scale))
    w = np.zeros(x.shape[1])
    for _ in range(400):
        w -= .2*(np.einsum('ij,i->j', x, score((center, scale, w), f)-y)/len(y)+.002*w)
    model = center, scale, w
    cal = np.concatenate([score(model, features) for features, _ in examples(811000, 8)])
    return model, float(np.quantile(cal, .30))


def decide(f, scores, cut):
    ok = scores >= cut
    solo = np.where(ok[0], 0, -1)
    return np.where(f[0, :, 2] <= 1, 0, -1), solo


def choose(pred, scores, cut):
    conflict = (scores >= cut).all(0) & (abs(pred[0]-pred[1]) > 1)
    return np.where(conflict | (scores.max(0) < cut), -1, scores.argmax(0))


def measure(view, pred, visible, truth):
    call = view >= 0
    idx = view.clip(0), np.arange(len(view))
    support = call & visible[idx]
    wrong = abs(pred[idx]-truth) > 1
    blind = ~visible.any(0)
    return dict(issued=int(call.sum()), hit=int((support & ~wrong).sum()),
                wrong=int((support & wrong).sum()), unsupported=int((call & ~support).sum()),
                hidden=int(blind.sum()), hidden_calls=int((blind & call).sum())), (
                    abs(FB/pred[idx]-FB/truth)[support].tolist())


def evaluate(model, cut, kind, start, case):
    rows = {k: [] for k in RULES}
    errors = {k: [] for k in RULES}
    for i in range(32):
        layout = scene(kind, start+i)
        q = layout[0]
        source, targets, visible, truth = render(layout, case)
        pred, f, cost = map(np.array, zip(*(match(source, v, q, s)
                                          for v, s in zip(targets, (-1, 1)))))
        scores = score(model, f)
        first = np.zeros(len(truth), int)
        views = (first, *decide(f, scores, cut), choose(pred, scores, cut), first-1)
        for rule, view in zip(RULES, views):
            counts, err = measure(view, pred, visible, truth)
            rows[rule].append(counts)
            errors[rule].extend(err)
        if i == 0:
            example = dict(images=[b64encode(v.astype('uint8').tobytes()).decode()
                                   for v in [source]+targets], points=q.T.tolist(),
                           truth=truth.tolist(), visible=visible.tolist(), pred=pred.tolist(),
                           scores=scores.round(5).tolist(), costs=cost.round(2).tolist(),
                           choices={key: v.tolist() for key, v in zip(RULES, views)})
    totals = {}
    for key, records in rows.items():
        counts = {field: sum(row[field] for row in records) for field in records[0]}
        depth = np.percentile(errors[key], [50, 90]).round(3).tolist() if errors[key] else None
        totals[key] = dict(**counts, depth=depth)
    return dict(totals=totals, layouts=rows), example


def run():
    model, cut = fit()
    result = dict(protocol=sha256((REPORT/(STEM+'-plan.md')).read_bytes()).hexdigest(),
                  anchor=anchor(), features=FEATURES, model=[v.round(10).tolist() for v in model],
                  threshold=cut, surfaces={})
    demo = dict(threshold=cut, surfaces={})
    for k, kind in enumerate(KINDS):
        scores, panels = {}, {}
        for case in CASES:
            row, panel = evaluate(model, cut, kind, 812000+10000*k, case)
            scores[case] = row
            panels[case] = dict(**panel, totals=row['totals'])
        result['surfaces'][kind] = scores
        demo['surfaces'][kind] = panels
    return result, demo


def encode(data):
    return json.dumps(data, separators=(',', ':'), allow_nan=False)


if __name__ == '__main__':
    result, demo = run()
    (REPORT/(STEM+'.json')).write_text(encode(result)+'\n')
    (ROOT/'docs'/(STEM+'-data.js')).write_text('window.rimViews='+encode(demo)+';\n')
