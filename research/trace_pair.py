"""Contrastive retrieval from motion summaries. Offline, no frame export."""
import argparse
from hashlib import sha256
from pathlib import Path
import json

import numpy as np

from crcd_motion import REV
from stereo_geometry import ROOT, F, project, surface

REPORT = ROOT/'reports'
DIGEST = 'cad7b581f36cc413db819800180e62000c84d174ebc3c94d8c0987482fe41d87'
SIM = ('clean', 'absent', 'one', 'both', 'wrong', 'flat', 'shake', 'origin',
       'bend', 'copy', 'still')
ROBOT = ('clean', 'absent', 'wrong', 'flat', 'gain', 'still')
LEVELS = ('open', 'median', 'strict')


def encode(obj):
    return json.dumps(obj, separators=(',', ':'), allow_nan=False)


def recorded(data):
    if data['revision'] != REV or sha256(json.dumps(
            data, sort_keys=True, separators=(',', ':')).encode()).hexdigest() != DIGEST:
        raise ValueError('expected the original bounded motion extract')

    def blocks(key):
        win = data['windows'][key]
        return tuple(np.array([w[f] for w in win]).reshape(2, 5, 99, -1)
                     for f in ('joints', 'eyes'))

    (x, y), test = blocks('A'), blocks('B')
    return (x[:1], y[:1]), (x[1:], y[1:]), test


def simulate(kind, start, n, case='clean'):
    """A projected Gaussian spot. Squared L2 frame change up to a scale factor."""
    rows = []
    for seed in range(start, start+5*n):
        xyz = surface(kind, seed, 'bend' if case == 'bend' else 'steady')[:100, 0]
        x = np.abs(np.diff(xyz, axis=0))
        u = np.stack([project(xyz, eye) for eye in (-1, 1)], axis=1)
        if case == 'origin':
            u += 13
        if case == 'shake':
            u += 4*np.sin(.43*np.arange(100))[:, None]
        v = F*xyz[:, 1:2]/xyz[:, 2:3]
        step2 = np.diff(u, axis=0)**2+np.diff(v, axis=0)**2
        noise = np.random.default_rng(seed+300000).normal(0, .025, step2.shape)
        y = np.maximum(0, 1-np.exp(-step2/16)+noise)
        rows.append((x, y))
    return tuple(np.array(a).reshape(n, 5, 99, -1) for a in zip(*rows))


def perturb(blocks, case):
    x, y = (a.copy() for a in blocks)
    # The fifth path is outside the present bank. The second is a competitor.
    if case in ('one', 'both', 'wrong'):
        alt = np.roll(y, -1 if case == 'wrong' else -4, axis=1)
        y[..., 1] = alt[..., 1]
        if case == 'both':
            y[..., 0] = alt[..., 0]
    if case in ('flat', 'still'):
        y[..., 1] = 0
        if case == 'still':
            y[..., 0] = 0
    if case == 'gain':
        x[..., 0] *= 100
    return x, y


def unit(z):
    centered = z-z.mean(axis=2, keepdims=True)
    length = np.sqrt((centered**2).sum(axis=2, keepdims=True))
    return centered/np.where(length > 0, length, 1)


def features(blocks, model):
    """Dot products of visual and motion features, axes block/query/eye/candidate/tap."""
    x, y = blocks
    if model != 'robot':
        x = x.sum(axis=-1, keepdims=True)
    if model == 'corr':
        taps = unit(x[:, :, 3:96])
    else:
        z = np.concatenate((x, np.sqrt(x)), axis=-1)
        taps = np.concatenate([unit(z[:, :, i:i+93]) for i in range(7)], axis=-1)
    return np.einsum('bqte,bctf->bqecf', unit(y[:, :, 3:96]), taps)


def fit(blocks, model):
    if model == 'corr':
        return np.ones(1), []
    f = features(blocks, model)
    target = np.eye(5)[None, :, None, :]
    w = np.zeros(f.shape[-1])
    curve = []
    for i in range(121):
        logits = np.einsum('bqecf,f->bqec', f, w)
        p = np.exp(logits-logits.max(-1, keepdims=True))
        p /= p.sum(-1, keepdims=True)
        if i % 20 == 0:
            curve.append(round(float(-(target*np.log(p)).sum(-1).mean()), 7))
        if i < 120:
            grad = np.einsum('bqecf,bqec->f', f, p-target)/np.prod(p.shape[:-1])
            w -= .5*(grad+.02*w)
    return w, curve


def bank(blocks, model, w, absent):
    x, y = blocks
    s = np.einsum('bqecf,f->bqec', features(blocks, model), w)
    # Drop unusable traces before ranking. Every view uses identical support.
    raw = x if model == 'robot' else x.sum(-1, keepdims=True)
    usable = np.isfinite(raw).all((2, 3)) & (np.ptp(raw[:, :, 3:96], axis=2) > 0).any(-1)
    valid = np.isfinite(y).all(2) & (np.ptp(y[:, :, 3:96], axis=2) > 0)
    s = np.where(valid[..., None] & usable[:, None, None, :], s, -np.inf)
    idx = np.arange(5)
    ids = (idx[:, None]+np.arange(4)+int(absent)) % 5
    # Rotate the physical slots, retaining cyclic order within a query.
    ids = ids[idx[:, None], (np.arange(4)-idx[:, None]) % 4]
    scores = np.take_along_axis(s, ids[None, :, None, :], axis=-1)
    return scores.reshape(-1, 2, 4), np.tile(ids, (len(x), 1))


def train(fitset, calibration, model):
    w, curve = fit(fitset, model)
    negative, _ = bank(calibration, model, w, True)
    cuts = np.quantile(negative.max(-1), [.5, .9])
    return dict(model=model, weights=w.tolist(), loss=curve, cuts=[None, *cuts.tolist()])


def decide(scores, cutoff):
    best = scores.max(-1)
    unique = (scores == best[..., None]).sum(-1) == 1
    ok = unique & (best > (-np.inf if cutoff is None else cutoff))
    eyes = np.where(ok, scores.argmax(-1), -1)
    conflict = ok.all(1) & (eyes[:, 0] != eyes[:, 1])
    call = np.where(conflict, -1, eyes.max(1))
    return eyes, call, conflict


def evaluate(blocks, case, trained):
    scores, ids = bank(perturb(blocks, case), trained['model'],
                       np.array(trained['weights']), case == 'absent')
    target = np.arange(len(ids)) % 5
    slots = np.where(ids == target[:, None], np.arange(4), -1).max(1)
    bad = np.zeros((len(ids), 2), bool)
    if case in ('one', 'wrong', 'flat'):
        bad[:, 1] = True
    elif case in ('both', 'copy', 'still', 'absent'):
        bad[:] = True
    rows = {}
    for level, cutoff in zip(LEVELS, trained['cuts']):
        eyes, call, conflict = decide(scores, cutoff)
        issued = call >= 0
        hit = issued & (call == slots)
        trusted = hit & ~((eyes >= 0) & bad).any(1)
        rows[level] = dict(n=len(ids), issued=int(issued.sum()), hit=int(hit.sum()),
                           wrong=int((issued & ~hit).sum()), supported=int(trusted.sum()),
                           conflict=int(conflict.sum()), invalid=int(bad.sum()),
                           passed=int(((eyes >= 0) & bad).sum()))
    return dict(rows=rows, slots=slots.tolist(), bad=bad[0].tolist(),
                scores=[[[float(v) if np.isfinite(v) else None for v in eye]
                         for eye in pair] for pair in scores])


def run(data):
    a, cal, b = recorded(data)
    fitset = simulate('ring', 851000, 40)
    calibration = simulate('ring', 852000, 20)
    models = dict(corr=train(fitset, calibration, 'corr'),
                  sim=train(fitset, calibration, 'sim'),
                  native=train(a, cal, 'corr'), robot=train(a, cal, 'robot'))
    test = {}
    for kind, start in [('ring', 853000), ('ports', 854000), ('crcd', None)]:
        cases = test[kind] = {}
        clean = b if start is None else simulate(kind, start, 20)
        for case in ROBOT if start is None else SIM:
            blocks = simulate(kind, start, 20, case) if case in ('bend', 'shake', 'origin') else clean
            keys = ('native', 'sim', 'robot') if start is None else ('corr', 'sim')
            cases[case] = {key: evaluate(blocks, case, models[key]) for key in keys}
    return dict(protocol=sha256((REPORT/'trace-pair-plan.md').read_bytes()).hexdigest(),
                source=DIGEST, models=models, test=test)


def compact(result):
    """Keep aggregate rows and one five-query block per condition for the lab."""
    lab = dict(models=result['models'], test={})
    for kind, cases in result['test'].items():
        lab['test'][kind] = {
            c: {m: dict(rows=v['rows'], bad=v['bad'], slots=v['slots'][:5],
                        scores=v['scores'][:5]) for m, v in models.items()}
            for c, models in cases.items()}
    return 'window.tracePairs='+encode(lab)+';\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('features', help='retained CRCD motion JSON')
    result = run(json.loads(Path(parser.parse_args().features).read_bytes()))
    (REPORT/'trace-pair.json').write_text(encode(result)+'\n')
    (ROOT/'docs'/'trace-pair-data.js').write_text(compact(result))
