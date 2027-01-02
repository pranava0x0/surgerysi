"""Offline static two-image experiment. All dimensions are synthetic."""
from base64 import b64encode
from hashlib import sha256
import json
import struct
import zlib

import numpy as np

from rim_visibility import AREA, DISP, FB, REPORT, ROOT, X, Y, scene

START = {'ring': 946000, 'ports': 947000}
CASES = ('strip', 'sensor', 'offset')
LIMITS = (8, 16, 'all')
LEFT, RIGHT = 19, 92  # Usable patch centers after cropping two pixels farther out.
HALF = 5
N = 48


def pixels(values):
    return np.clip(np.rint(values), 1, 248).astype(np.int16)


def setup(kind, seed):
    q, d, texture, noise, _ = scene(kind, seed)
    rng = np.random.default_rng(seed + 200000)
    center = 56 + rng.choice([-1, 1])*rng.integers(10, 32)
    src = pixels(texture+noise[0])
    src[abs(X-center) <= HALF] = 0
    coin = int(rng.choice([-1, 1]))
    return q, d, texture, noise, src, coin, rng.permutation(len(q[0]))


def inside(x):
    return (x >= LEFT) & (x <= RIGHT)


def select(src, q):
    """A zero-valued strip is an observed fiducial in the source."""
    center = int(np.flatnonzero(src[0] == 0).mean())
    x = q[0, src[q[1], q[0]] != 0]

    def clear(sign):
        col = x+sign*10
        return int((inside(col) & (abs(col-center-sign*24) > HALF)).sum())

    return (1 if clear(1) > clear(-1) else -1), center


def target(layout, case, sign):
    q, d, texture, noise, src, _, _ = layout
    center = int(np.flatnonzero(src[0] == 0).mean())
    shift = 3 if case == 'offset' else 0
    col = X+sign*(d+shift)
    bounds = (col >= 0) & (col < X.shape[1])
    z = np.zeros_like(d)
    np.maximum.at(z, (Y[bounds], col[bounds]), d[bounds])
    front = bounds & (z[Y, col.clip(0, X.shape[1]-1)] == d)
    view = np.full_like(texture, 91.)
    view[Y[front], col[front]] = texture[front]
    dst = pixels(view+noise[1 if sign < 0 else 2])
    block = abs(X-center-(0 if case == 'sensor' else sign*24)) <= HALF
    dst[block] = 0
    dst[:, :LEFT-2] = dst[:, RIGHT+3:] = 0
    x, y = q
    u = col[y, x]
    hidden = ~front[y, x] | block[y, u]
    # V visible, O occluded, X outside usable crop, I invalid source.
    status = np.where(src[y, x] == 0, 'I', np.where(~inside(u), 'X', np.where(hidden, 'O', 'V')))
    return dst, status, u


def stereo(src, dst, q, sign):
    x, y = q

    def patches(image, cols):
        return image[y[:, None, None, None]+AREA[:, None], cols[:, :, None, None]+AREA]

    ref = patches(src, x[:, None])
    cols = x[:, None]+sign*DISP
    choices = patches(dst, cols)
    cost = np.abs(ref-choices).mean((2, 3))
    cost[~inside(cols)] = np.inf
    i = np.arange(len(x))
    best = cost.argmin(1)
    assert np.isfinite(cost[i, best]).all()
    chosen = choices[i, best]
    reverse = patches(src, cols[i, best, None]-sign*DISP)
    back = np.abs(reverse-chosen[:, None]).mean((2, 3)).argmin(1)
    first, second = np.sort(cost, axis=1)[:, :2].T
    gap = np.minimum(second-first, 30)
    gap[~np.isfinite(second)] = 0
    # Lower is better. Reciprocal and zero-marker checks precede patch cost.
    risk = 1000*((chosen[:, 2, 2] == 0) | (abs(back-best) > 1)) + first-gap/2
    return DISP[best], risk


def trial(kind, seed):
    layout = setup(kind, seed)
    q, d, _, _, src, coin, shuffle = layout
    x, y = q
    active, center = select(src, q)
    valid = src[y, x] != 0
    assert valid.sum() >= 16
    record = dict(seed=seed, center=center, q=q.T.tolist(), truth=d[y, x].tolist(),
                  policy=dict(fixed=-1, random=coin, active=active),
                  thin=shuffle[valid[shuffle]].tolist(), cases={})
    for case in CASES:
        views = {}
        for sign in (-1, 1):  # Counterfactual outcomes computed only after the choice.
            dst, status, u = target(layout, case, sign)
            pred, risk = stereo(src, dst, q, sign)
            order = np.argsort(risk, kind='stable')
            views[str(sign)] = dict(pred=pred.tolist(), status=''.join(status.tolist()),
                                    screen=order[valid[order]].tolist(), u=u.tolist())
        record['cases'][case] = views
    return record


def score(record, case, policy, reader, limit):
    view = record['cases'][case][str(record['policy'][policy])]
    ids = record['thin'] if reader == 'patch' else view['screen']
    keep = set(ids if limit == 'all' else ids[:limit])
    codes, errors = '', []
    for i, (label, truth, pred) in enumerate(zip(view['status'], record['truth'], view['pred'])):
        if i not in keep:
            codes += 'I' if label == 'I' else '-'
        elif label == 'V':
            codes += 'H' if abs(truth-pred) <= 1 else 'M'
            errors.append(abs(FB/truth-FB/pred))
        else:
            codes += label
    return codes, errors


def summary(records, case, policy, reader, limit):
    results = [score(r, case, policy, reader, limit) for r in records]
    codes = ''.join(c for c, _ in results)
    err = [e for _, errors in results for e in errors]
    counts = {k: codes.count(v) for k, v in zip(
        ['hits', 'miss', 'occluded', 'outside', 'invalid', 'held'], 'HMOXI-')}
    counts.update(issued=len(codes)-counts['invalid']-counts['held'],
                  mae=round(sum(err)/len(err), 4) if err else None,
                  by_layout=[c.count('H') for c, _ in results])
    return counts


def compare(rows):
    active = np.array(rows['active']['by_layout'])
    for row in rows.values():
        diff = active-np.array(row['by_layout'])
        row['active_win_tie_loss'] = [int((d).sum()) for d in (diff > 0, diff == 0, diff < 0)]
        del row['by_layout']
    return rows


def run():
    result = dict(plan=sha256((REPORT/'phantom-side-plan.md').read_bytes()).hexdigest(), shapes={})
    for kind, start in START.items():
        records = [trial(kind, seed) for seed in range(start, start+N)]
        scores = {}
        for case in CASES:
            scores[case] = {}
            for limit in LIMITS:
                rows = {}
                for reader in ('patch', 'screen'):
                    for policy in ('fixed', 'random', 'active'):
                        key = policy if reader == 'screen' else policy+'_patch'
                        rows[key] = summary(records, case, policy, reader, limit)
                scores[case][str(limit)] = compare(rows)
        result['shapes'][kind] = dict(records=records, scores=scores)
    return result


def png(image):
    """In-memory grayscale example for the workbench."""
    def chunk(key, body):
        return (struct.pack('>I', len(body))+key+body+
                struct.pack('>I', zlib.crc32(key+body)))

    h, w = image.shape
    raw = b''.join(b'\0'+row.tobytes() for row in image.astype('uint8'))
    data = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>2I5B', w, h, 8, 0, 0, 0, 0))+
            chunk(b'IDAT', zlib.compress(raw))+chunk(b'IEND', b''))
    return b64encode(data).decode('ascii')


def display(result):
    out = {}
    for kind, data in result['shapes'].items():
        row = data['records'][0]
        layout = setup(kind, row['seed'])
        sign = row['policy']['active']
        examples = {}
        for case in CASES:
            dst, _, _ = target(layout, case, sign)
            view = row['cases'][case][str(sign)]
            examples[case] = dict(dst=png(dst), u=view['u'], codes={
                str(k): score(row, case, 'active', 'screen', k)[0] for k in LIMITS})
        out[kind] = dict(src=png(layout[4]), q=row['q'], examples=examples,
                         n=len(data['records']), scores=data['scores'])
    return 'window.phantomSide='+json.dumps(out, separators=(',', ':'), allow_nan=False)+';\n'


if __name__ == '__main__':
    result = run()
    (REPORT/'phantom-side.json').write_text(json.dumps(result, separators=(',', ':'), allow_nan=False)+'\n')
    (ROOT/'docs/phantom-side-data.js').write_text(display(result))
