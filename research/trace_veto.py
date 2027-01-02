"""Learn an eye-level veto from partial replacements in synthetic traces."""
from hashlib import sha256

import numpy as np

import trace_pair as t

CASES = ('clean', 'bend', 'absent', 'wrong', 'one', 'copy', 'middle', 'last', 'short')
SPLICE = dict(middle=slice(34, 65), last=slice(65, 96), short=slice(86, 96))


def local(blocks):
    x, y = blocks
    x = x.sum(-1, keepdims=True)
    x = np.concatenate([x, np.sqrt(x)], axis=-1)
    thirds = []
    for start in (0, 31, 62):
        taps = np.concatenate([t.unit(x[:, :, i:i+31]) for i in range(start, start+7)], axis=-1)
        thirds.append(np.einsum('bqte,bctf->bqecf', t.unit(y[:, :, start+3:start+34]), taps))
    return np.concatenate([np.mean(thirds, 0), np.min(thirds, 0)], axis=-1)


def overwrite(blocks, case, both=False):
    x, y = blocks
    cut = SPLICE[case]
    copy = y.copy()
    col = slice(None) if both else 1
    copy[:, :, cut, col] = np.roll(y[:, :, cut, col], -1, axis=1)
    return x, copy


def matched(f, offset):
    i = np.arange(5)
    return f[:, i, :, (i+offset) % 5].reshape(-1, f.shape[-1])


def fit(blocks, partial):
    full = local(blocks)
    pos, neg = matched(full, 0), matched(full, 1)
    if partial:
        repl = matched(local(overwrite(blocks, 'middle', both=True)), 0)
        pos = np.concatenate([pos, pos])
        neg = np.concatenate([neg, repl])
    z = np.concatenate([pos, neg])
    label = np.arange(len(z)) < len(pos)
    w = np.zeros(z.shape[-1])
    bias = 0.
    for _ in range(200):
        logits = np.einsum('ij,j->i', z, w)+bias
        err = 1/(1+np.exp(-logits))-label
        w -= .5*(np.einsum('ij,i->j', z, err)/len(z)+.02*w)
        bias -= .5*float(err.mean())
    return dict(weights=w.tolist(), bias=bias)


def scores(blocks, key, model, absent):
    if key in ('corr', 'sim'):
        return t.bank(blocks, key, model['weights'], absent)
    all_scores = np.einsum('bqecf,f->bqec', local(blocks), model['weights'])+model['bias']
    _, ids = t.bank(blocks, 'corr', np.ones(1), absent)
    windows = all_scores.reshape(-1, 2, 5)
    return np.take_along_axis(windows, ids[:, None, :], axis=-1), ids


def paired(start, n):
    return tuple(np.concatenate(pair) for pair in zip(
        t.simulate('ring', start, n), t.simulate('ring', start, n, 'bend')))


def run(primary):
    train, cal = paired(855000, 40), paired(856000, 20)
    models = {key: dict(weights=primary['models'][key]['weights']) for key in ('corr', 'sim')}
    models.update(plain=fit(train, False), splice=fit(train, True))
    for key, model in models.items():
        s, _ = scores(cal, key, model, True)
        model['cut'] = float(np.quantile(s.max((1, 2)), .9))
    out = {}
    for kind, start in [('ring', 857000), ('ports', 858000)]:
        rows = out[kind] = {}
        clean = t.simulate(kind, start, 20)
        for case in CASES:
            if case in SPLICE:
                blocks = overwrite(clean, case)
            elif case == 'bend':
                blocks = t.simulate(kind, start, 20, case)
            else:
                blocks = t.perturb(clean, case)
            rows[case] = {}
            for key, model in models.items():
                s, ids = scores(blocks, key, model, case == 'absent')
                eyes, call, conflict = t.decide(s, model['cut'])
                issued = call >= 0
                correct = issued & (ids[np.arange(len(ids)), call] == np.arange(len(ids)) % 5)
                bad = np.zeros_like(eyes, bool)
                if case in ('copy', 'absent'):
                    bad[:] = True
                elif case not in ('clean', 'bend'):
                    bad[:, 1] = True
                passed = (eyes >= 0) & bad
                support = correct & ~passed.any(1)
                rows[case][key] = dict(issued=int(issued.sum()), hits=int(correct.sum()),
                                       supported=int(support.sum()), conflict=int(conflict.sum()),
                                       invalid=int(bad.sum()), passed=int(passed.sum()),
                                       blocks=np.stack([issued, correct, support, conflict,
                                                        passed.sum(1)], 1).reshape(20, 5, 5).sum(1).tolist())
    return dict(protocol=sha256((t.REPORT/'trace-veto-plan.md').read_bytes()).hexdigest(),
                models=models, test=out)


if __name__ == '__main__':
    import json
    result = run(json.loads((t.REPORT/'trace-pair.json').read_text()))
    (t.REPORT/'trace-veto.json').write_text(t.encode(result)+'\n')
