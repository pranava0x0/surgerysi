"""Transfer a visual activity-change reader across recordings and simulated scenes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from stereo_geometry import F, ROOT, surface, project
from trace_pair import DIGEST, encode, recorded

REPORT = ROOT/'reports'
SETS = dict(train=('ring', 891000, 300), cal=('ring', 892000, 120),
            ring=('ring', 893000, 150), ports=('ports', 894000, 150))
FAULTS = ('clean', 'single', 'absent', 'cover', 'swap', 'gain', 'reverse')


def change(activity):
    return np.log2((activity[..., -11:].mean(-1)+.05)/(activity[..., :11].mean(-1)+.05))


def label(x):
    return (x >= 1).astype(int)-(x <= -1).astype(int)


def robot(source):
    train, cal, test = recorded(source)
    scale = np.quantile(train[0].reshape(-1, 9, 12).mean(1), .9, axis=0)

    def clips(blocks, dense):
        joints, eyes = (v.reshape(-1, 99, v.shape[-1]) for v in blocks)
        series = np.concatenate([(joints/scale).mean(-1, keepdims=True), eyes], axis=2)
        step = 1 if dense else 33
        pieces = np.stack([g[i:i+33] for g in series for i in range(0, 67, step)])
        return pieces[:, :, 0], pieces[:, :, 1:].transpose(0, 2, 1)
    return scale, clips(train, True), clips(cal, False), clips(test, False)


def flow(points):
    u = np.array([project(points, eye) for eye in (-1, 1)])
    v = F*points[:, 1]/points[:, 2]
    return np.hypot(np.diff(u), np.diff(v))


def trajectory(kind, seed, cls):
    rng = np.random.default_rng(seed)
    # Independent actuator path alongside a moving patch. The target is tool travel.
    speed = rng.uniform(.35, .55)
    ratio = rng.uniform(3, 4) if cls else rng.uniform(.85, 1.15)
    start, end = speed/np.sqrt(ratio), speed*np.sqrt(ratio)
    if cls < 0:
        start, end = end, start
    blend = np.clip((np.arange(33)-rng.uniform(12, 17))/4, 0, 1)
    activity = (start+(end-start)*blend)*rng.uniform(.91, 1.09, 33)
    anatomy = surface(kind, seed, 'steady')[:34]
    theta = rng.uniform(-np.pi, np.pi)
    direction = np.array([np.cos(theta), np.sin(theta), rng.uniform(-.4, .4)])
    direction /= np.linalg.norm(direction)
    tip = anatomy[0, 0]+np.array([0, 0, -6])+np.r_[0, activity.cumsum()][:, None]*direction
    return activity, anatomy, tip, rng


def simulate(kind, seed, cls):
    activity, anatomy, tip, rng = trajectory(kind, seed, cls)
    background = flow(anatomy[:, 0])*rng.uniform(.4, 1.4)
    eyes = np.maximum(0., flow(tip)+background+rng.normal(0, .07, (2, 33)))
    reference = np.maximum(0., background+rng.normal(0, .07, (2, 33)))
    return activity, eyes, reference


def synthetic(split):
    kind, start, n = SETS[split]
    return tuple(map(np.stack, zip(*(simulate(kind, start+i, i % 3-1) for i in range(n)))))


def perturb(a, y, case):
    a, y = a.copy(), y.copy()
    if case == 'single':
        y[:, 1] = 0
    elif case == 'absent':
        y[:] = 0
    elif case == 'cover':
        y[:, 1, -11:] = y[:, 1, :11].mean(-1, keepdims=True)
    elif case == 'gain':
        y[:, :, -11:] *= 2
    elif case == 'swap':
        y = np.roll(y.reshape(-1, 3, 2, 33), -1, axis=1).reshape(y.shape)
    elif case == 'reverse':
        a, y = a[:, ::-1], y[:, :, ::-1]
    elif case != 'clean':
        raise ValueError(case)
    return a, y


def visual(y):
    # Relative log changes make both readers invariant to constant gain per eye.
    mean = y.mean(-1, keepdims=True)
    rel = y/np.where(mean > 0, mean, 1.)
    bins = np.log2(rel.reshape(*rel.shape[:-1], 11, 3).mean(-1)+.05)
    return change(rel), bins[..., :5]-bins[..., -1:-6:-1]


def predict(model, y):
    ratio, features = visual(y)
    if 'w' in model:
        return np.einsum('...h,h->...', np.tanh(np.einsum('...i,ih->...h', features, model['w'])), model['v'])
    return model['slope']*ratio


def pool(scores, y):
    valid = np.ptp(y, axis=-1) > 1e-10
    count = valid.sum(-1)
    return (scores*valid).sum(-1)/np.maximum(count, 1), count


def fit(training, calibration):
    a, y = training
    t = np.repeat(np.clip(change(a), -2, 2), 2)
    ratio, features = visual(y)
    x, r = features.reshape(-1, 5), ratio.ravel()
    scalar = dict(slope=float((r@t)/(r@r+.01)))
    rng = np.random.default_rng(890001)
    w, v = rng.normal(0, .2, (5, 8)), rng.normal(0, .2, 8)
    for _ in range(400):
        h = np.tanh(np.einsum('ni,ih->nh', x, w))
        d = (np.einsum('nh,h->n', h, v)-t)/len(t)
        dw = np.einsum('ni,nh->ih', x, (d[:, None]*v)*(1-h**2))
        w -= .06*(dw+.005*w)
        v -= .06*(np.einsum('nh,n->h', h, d)+.005*v)
    net = dict(w=w.tolist(), v=v.tolist())
    y = calibration[1]
    z, _ = pool(predict(net, y), y)
    net['cut'] = float(np.quantile(abs(abs(z)-1), .4))
    return scalar, net


def decide(model, y, gate):
    scores = predict(model, y)
    z, count = pool(scores, y)
    vote = label(scores)
    ok = count > 0
    if gate:
        ok &= ((count == 1) | (vote[:, 0] == vote[:, 1])) & (abs(abs(z)-1) >= model['cut'])
    return np.where(ok, label(z), 2), z


def summarize(actual, guesses, swap=False):
    issued = guesses != 2
    hit = guesses == actual
    events = actual != 0
    calls = issued & (guesses != 0)
    return dict(total=len(actual), issued=int(issued.sum()), correct=int(hit.sum()),
                events=int(events.sum()), found=int((events & hit).sum()),
                wrong=int((calls & ~hit).sum()), unsupported=int(issued.sum()) if swap else 0,
                matrix=[[int(((actual == a) & (guesses == b)).sum()) for b in (-1, 0, 1, 2)]
                        for a in (-1, 0, 1)])


def evaluate(a, y, models, fault, examples):
    truth = label(change(a))
    rows = {}
    for name, (model, gate) in models.items():
        if name == 'middle':
            guesses, z = np.zeros(len(a), int), np.zeros(len(a))
        else:
            guesses, z = decide(model, y, gate)
        rows[name] = dict(stats=summarize(truth, guesses, fault == 'swap'),
                          guesses=guesses.tolist(), scores=z.round(6).tolist())
    return dict(actual=truth.tolist(), contrast=change(a).round(6).tolist(), rows=rows,
                examples=dict(activity=a[:examples].round(6).tolist(),
                              eyes=y[:examples].round(6).tolist()))


def run(source):
    scale, train, cal, test = robot(source)
    sim = {k: synthetic(k) for k in SETS}
    weights = {}
    models = {'middle': (None, False)}
    for name, tr, ca in [('robot', train, cal), ('sim', sim['train'][:2], sim['cal'][:2])]:
        baseline, net = fit(tr, ca)
        weights[name] = dict(baseline=baseline, net=net)
        models[name+'_ratio'] = baseline, False
        models[name] = net, False
        models[name+'_gate'] = net, True
    results = {}
    for kind, samples in [('robot', test), ('ring', sim['ring']), ('ports', sim['ports'])]:
        a, y = samples[:2]
        results[kind] = {}
        for fault in FAULTS:
            results[kind][fault] = evaluate(*perturb(a, y, fault), models, fault, 6)
        if kind != 'robot':
            results[kind]['reference'] = evaluate(a, np.maximum(0, y-samples[2]), models,
                                                  'reference', 6)
    plan = (REPORT/'activity-plan.md').read_bytes()
    return dict(protocol=sha256(plan).hexdigest(), extract=DIGEST, scale=scale.tolist(),
                weights=weights, results=results)


def paths(kind):
    def camera(x):
        return np.stack([project(x, -1), F*x[..., 1]/x[..., 2]], axis=-1)

    out = []
    for i in range(6):
        _, body, tool, _ = trajectory(kind, SETS[kind][1]+i, i % 3-1)
        out.append(dict(surface=camera(body).round(2).tolist(), tip=camera(tool).round(2).tolist()))
    return out


def display(result):
    data = {}
    for kind, cases in result['results'].items():
        data[kind] = {}
        for case, d in cases.items():
            data[kind][case] = dict(**d['examples'], actual=d['actual'][:6],
                                    rows={k: dict(stats=v['stats'], guesses=v['guesses'][:6])
                                          for k, v in d['rows'].items()})
    scenes = {k: paths(k) for k in ('ring', 'ports')}
    return 'window.activityData='+encode(data)+';\nwindow.activityPaths='+encode(scenes)+';\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('features', type=Path)
    result = run(json.loads(parser.parse_args().features.read_text()))
    (REPORT/'activity.json').write_text(encode(result)+'\n')
    (ROOT/'docs'/'activity-data.js').write_text(display(result))
