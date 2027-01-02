"""One acquisition per synthetic scene. Reuse the frozen rim matcher."""
from base64 import b64encode
from hashlib import sha256

import numpy as np

import rim_visibility as r

CASES = ('clear', 'band', 'glare', 'both', 'shift', 'gradient',
         'weak', 'mixed', 'slip', 'twin')
POLICIES = ('initial', 'opposite', 'reference', 'uncertainty', 'ridge', 'hindsight')
FEATURES = ('held', 'score', 'cost', 'return', 'clipping', 'contrast',
            'median', 'distance_from_11', 'spread', 'horizontal_slope')
MARKS = np.array([24, 56, 88])
# 0 held, 1 supported hit, 2 visible miss, 3 unsupported.
VALUE = np.array([0, 1, -2, -2])


def pattern(field, seed, slip):
    """Known disparity 10. Three isolated spots on a separate reference plane."""
    rng = np.random.default_rng(seed+900000)
    image = rng.normal(24, 8, r.X.shape)
    for a in MARKS:
        offset = field[a]+slip+rng.normal(0, .32)
        if rng.random() > .025:
            image += 205*np.exp(-((r.X-(a-10-offset))**2+(r.Y-34)**2)/5)
    return np.rint(image).clip(0, 255).astype(np.int16)


def read_pattern(image):
    observations = []
    for a in MARKS:
        cols = np.arange(a-20, a+1)
        mass = np.maximum(image[28:41, cols]-70, 0).sum(0)
        if mass.sum() < 400:
            return None
        observations.append(float(a-10-np.average(cols, weights=mass)))
    return np.array(observations)


def correction(reading, x):
    if reading is None or abs(reading[1]-(reading[0]+reading[2])/2) > 1:
        return None
    return np.rint(reading.mean()+(x-56)*(reading[2]-reading[0])/64).astype(int)


def capture(layout, case, seed):
    q, d, texture, noise, cx = layout
    sign = int(np.random.default_rng(seed+700000).choice([-1, 1]))
    field = np.zeros(112, int)
    if case == 'gradient':
        field = sign*np.rint((np.arange(112)-56)/10).astype(int).clip(-3, 3)
    elif case in ('shift', 'mixed', 'slip'):
        field[:] = 3*sign
    elif case == 'twin':
        d = d+3*sign
    if case == 'weak':
        texture = 108+.055*(texture-108)
    chart = pattern(field, seed, 3*sign if case == 'slip' else 0)

    def pixels(a):
        return np.rint(a).clip(0, 248).astype(np.int16)

    targets, labels = [], []
    x, y = q
    for i, side in enumerate((-1, 1)):
        col = r.X+side*(d+field)
        valid = (col >= 0) & (col < 112)
        key = d*112+r.X
        owner = np.zeros_like(key)
        np.maximum.at(owner, (r.Y[valid], col[valid]), key[valid])
        front = valid & (owner[r.Y, col.clip(0, 111)] == key)
        view = np.full(d.shape, 91.)
        view[r.Y[front], col[front]] = texture[front]
        view = pixels(view+noise[i+1])
        cover = np.zeros_like(front)
        if case == 'both' or (not i and case in ('band', 'mixed')):
            band = r.X-(cx-15+side*11)-.25*(r.Y-34)
            cover = abs(band) < 10
            view[cover] = np.rint(61+98*np.exp(-(band[cover]/4)**2))
        if case == 'glare' and not i:
            cover = ((r.X-cx-9)/16)**2+((r.Y-30)/19)**2 < 1
            view[cover] = 255
        targets.append(view)
        labels.append(front[y, x] & ~cover[y, col[y, x]])
    return pixels(texture+noise[0]), targets, chart, np.array(labels), d[y, x]


def first_pass(src, target, q, model, cut):
    d, f, _ = r.match(src, target, q, -1)
    s = r.score(model, f)
    held = s < cut
    z = q[0]-q[0].mean()
    features = np.array([held.sum(), s.mean(), f[:, 0].mean(), f[:, 2].mean(),
                         f[:, 4].mean(), f[:, 3].mean(), np.median(d),
                         abs(np.median(d)-11), d.std(), abs(z @ d)/(z @ z)])
    return d, s, features


def select(features, weights):
    mean, scale, beta = weights
    gain = float(beta[0]+((features-mean)/scale) @ beta[1:])
    return int(features[0] < 4), int(gain > 0)


def assess(pred, supported, truth):
    return np.where(pred <= 0, 0, np.where(~supported, 3,
                    np.where(abs(pred-truth) > 1, 2, 1)))


def observe(layout, case, seed, matcher, weights=None):
    model, cut = matcher
    q = layout[0]
    src, targets, chart, visible, truth = capture(layout, case, seed)
    d, s, features = first_pass(src, targets[0], q, model, cut)
    # Actions are fixed before reading either additional observation.
    actions = select(features, weights) if weights is not None else None
    initial = np.where(s >= cut, d, 0)
    other, f, _ = r.match(src, targets[1], q, 1)
    view = r.choose(np.array([d, other]), np.array([s, r.score(model, f)]), cut)
    opposite = np.where(view < 0, 0, np.where(view == 1, other, d))
    reading = read_pattern(chart)
    bias = correction(reading, q[0])
    ref = np.zeros_like(d) if bias is None else np.where(initial > 0, (d-bias).clip(0), 0)
    states = np.array([assess(initial, visible[0], truth),
                       assess(opposite, np.where(view == 1, visible[1], visible[0]), truth),
                       assess(ref, visible[0], truth)])
    gain = int(VALUE[states[2]].sum()-VALUE[states[1]].sum())
    if actions is None:
        return features, gain
    choices = [-1, 0, 1, *actions, int(gain > 0)]
    return states, choices, dict(points=q.T, images=[src, *targets, chart], truth=truth,
                                 bias=bias, reading=reading, visible=visible, view=view,
                                 estimates=np.array([initial, opposite, ref]))


def fit(matcher):
    data = []
    for k, kind in enumerate(r.KINDS):
        for seed in range(831000+10000*k, 831032+10000*k):
            layout = r.scene(kind, seed)
            data.extend(observe(layout, c, seed, matcher) for c in CASES[:6])
    x, y = map(np.array, zip(*data))
    mean, scale = x.mean(0), x.std(0)
    z = np.column_stack([np.ones(len(y)), (x-mean)/scale])
    penalty = np.diag([0]+[10]*len(mean))
    return mean, scale, np.linalg.solve(np.einsum('ij,ik->jk', z, z)+penalty,
                                        np.einsum('ij,i->j', z, y))


def counts(states, choices, blind):
    results = states[np.array(choices)+1]
    base = states[0]
    fields = dict(hit=results == 1, miss=results == 2, unsupported=results == 3,
                  held=results == 0, corrected=(base >= 2) & (results == 1),
                  suppressed=(base >= 2) & (results == 0),
                  lost=(base == 1) & (results != 1), new=(base < 2) & (results >= 2),
                  blind_calls=blind & (results > 0), utility=VALUE[results])
    return {name: dict(**{key: int(value[j].sum()) for key, value in fields.items()},
                       reference=int(choices[j] == 1), blind=int(blind.sum()))
            for j, name in enumerate(POLICIES)}


def panel(states, choices, info):
    images = [b64encode(v.astype('uint8').tobytes()).decode() for v in info['images']]
    return dict(images=images, states=states.tolist(), choices=choices,
                **{k: (v.round(3) if k == "reading" else v).tolist() if v is not None else None
                   for k, v in info.items() if k != 'images'})


def summarize(records):
    return {p: {key: sum(row[p][key] for row in records) for key in records[0][p]}
            for p in POLICIES}


def run():
    matcher = r.fit()
    weights = fit(matcher)
    out = dict(protocol=sha256((r.REPORT/'active-view-plan.md').read_bytes()).hexdigest(),
               features=FEATURES, model=[v.round(9).tolist() for v in weights], scenes={})
    demo = {}
    for k, kind in enumerate(r.KINDS):
        rows = {c: [] for c in CASES}
        examples = {}
        for i in range(48):
            seed = 832000+10000*k+i
            layout = r.scene(kind, seed)
            for c in CASES:
                states, choices, info = observe(layout, c, seed, matcher, weights)
                rows[c].append(counts(states, choices, ~info['visible'].any(0)))
                if i == 0:
                    examples[c] = panel(states, choices, info)
        totals = {c: summarize(rows[c]) for c in CASES}
        overall = summarize([row for records in rows.values() for row in records])
        boot = np.random.default_rng(840000+k).integers(48, size=(2000, 48))
        intervals = {}
        for p in POLICIES[1:4]:
            diff = np.mean([[row['ridge']['utility']-row[p]['utility']
                             for row in records] for records in rows.values()], axis=0)
            intervals[p] = [round(float(diff.mean()), 3), *np.percentile(
                diff[boot].mean(1), [2.5, 97.5]).round(3).tolist()]
        # Store per-seed outcomes compactly, in the same field and policy order.
        fields = list(overall['initial'])
        layouts = {c: [[list(row[p].values()) for p in POLICIES] for row in records]
                   for c, records in rows.items()}
        out['scenes'][kind] = dict(overall=overall, cases=totals, ridge_delta=intervals,
                                   fields=fields, policies=POLICIES, layouts=layouts)
        demo[kind] = dict(examples=examples, totals=totals, overall=overall)
    return out, demo


if __name__ == '__main__':
    result, demo = run()
    (r.REPORT/'active-view.json').write_text(r.encode(result)+'\n')
    (r.ROOT/'docs'/'active-view-data.js').write_text('window.activeViews='+r.encode(demo)+';\n')
