"""A shared decision across two possible shear laws, scored by parent."""
from hashlib import sha256

import numpy as np

import section_fusion as f


def paired(kind, seed, wide, fault):
    normal, x = f.observe(kind, seed, wide, 'shallow')
    opposite, y = f.observe(kind, seed, wide, 'reverse')
    assert f.same_inputs(normal, opposite)
    if fault != 'aligned':
        slip, target = f.observe(kind, seed, wide, 'slip')
        assert np.array_equal(x, target)
        k, value, deep = normal[-1]
        noise = slip[-1][1]
        factor = {'outside': 0., 'half': .5}[fault]
        normal = (*normal[:-1], (k, noise+factor*(value-noise), deep))
    return normal, np.array([x, y])


def estimate(data, weights, multiplier):
    guesses, scale, rms, _ = f.predict(data, weights)
    warp, corrected = guesses[2:]
    spread = float(np.linalg.norm(corrected-warp))
    ok = bool(rms <= 1 and scale is not None and multiplier*scale <= 2)
    return warp, corrected, spread, ok


def calibrate(kind, start, weights, multiplier):
    excess = []
    for seed in range(start, start+100):
        data, truth = paired(kind, seed, False, 'aligned')
        warp, _, spread, _ = estimate(data, weights, multiplier)
        excess.append(np.linalg.norm(truth-warp, axis=1).max()-spread)
    return max(0., float(sorted(excess)[90]))


def trial(kind, seed, fault, weights, multiplier, margin):
    data, truth = paired(kind, seed, True, fault)
    warp, corrected, spread, ok = estimate(data, weights, multiplier)
    radius = spread+margin
    strong = abs(data[-1][1]) > 3*f.SECTION_SD
    keep = bool(ok and strong and radius <= 2)
    err = np.linalg.norm(np.array([corrected, warp])[:, None]-truth, axis=2)
    return dict(errors=err.round(6).tolist(), radius=round(radius, 6),
                disjoint=bool(np.linalg.norm(truth[0]-truth[1]) > 4),
                original=ok, envelope=keep, strong=strong)


def summarize(rows, rule):
    ok = np.array([r['envelope' if rule == 'envelope' else 'original'] for r in rows])
    miss = np.array([r['errors'][int(rule != 'ridge')] for r in rows]) > 2
    apart = np.array([r['disjoint'] for r in rows])
    return dict(issued=int(ok.sum()), missed=int(miss[ok].any(1).sum()),
                by_sign=miss[ok].sum(0).tolist(), disjoint=int(apart.sum()),
                disjoint_issued=int(apart[ok].sum()),
                withheld_good=int((~miss[~ok].any(1)).sum()))


def run():
    plan = (f.REPORT/'section-envelope-plan.md').read_bytes()
    out = dict(protocol=sha256(plan).hexdigest(), scenes={})
    for kind, start in zip(f.SHAPES, (875000, 885000)):
        weights = f.fit(kind)
        multiplier = f.calibrate(kind, weights)
        margin = calibrate(kind, start, weights, multiplier)
        trials, stats = {}, {}
        for fault in ('aligned', 'outside', 'half'):
            rows = [trial(kind, seed, fault, weights, multiplier, margin)
                    for seed in range(start+1000, start+1120)]
            trials[fault] = rows
            stats[fault] = {r: summarize(rows, r) for r in ('ridge', 'warp', 'envelope')}
        out['scenes'][kind] = dict(margin=margin, stats=stats, trials=trials)
    return out


def display(result):
    stats = {k: v['stats'] for k, v in result['scenes'].items()}
    return 'window.sectionEnvelope='+f.encode(stats)+';\n'


if __name__ == '__main__':
    result = run()
    (f.REPORT/'section-envelope.json').write_text(f.encode(result)+'\n')
    (f.ROOT/'docs'/'section-envelope-data.js').write_text(display(result))
