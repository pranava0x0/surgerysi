"""Equal-budget section placement on fresh synthetic parents."""
from hashlib import sha256

import numpy as np

import section_fusion as f

CONDITIONS = dict(aligned=0., shift=.35, outside=1.5, narrow=0., stationary=0.)
RULES = ('repeat', 'pair', 'repeat_gate', 'pair_gate', 'invert')
U = 1/3


def response(d):
    return np.maximum(0., 1-np.square(d))**2


def samples(amplitude, noise, offset, width, symmetric):
    locations = np.array([-U if symmetric else U, U])+offset
    return amplitude*response(locations/width)+noise


def read(values, rule):
    estimate = values.mean()/response(U)
    if rule.endswith('_gate'):
        return estimate, bool(abs(values[0]-values[1]) <= 3*np.sqrt(2)*f.SECTION_SD)
    if rule != 'invert':
        return estimate, True
    if values.prod() <= 0 or min(abs(values)) <= 2*f.SECTION_SD:
        return estimate, False
    roots = np.sqrt(abs(values))
    ratio = (roots[0]-roots[1])/roots.sum()
    shift = ratio*(1-U**2)/(U+np.sqrt(U**2+ratio**2*(1-U**2)))
    if abs(shift) >= .5:
        return estimate, False
    g = response(np.array([-U, U])+shift)
    return (g@values)/(g@g), True


def scene(kind, seed):
    # Regenerate the initial known roll, translation and signed amplitude draws.
    rng = np.random.default_rng(seed+200000)
    rng.uniform(-.26, .26)
    rng.uniform(-6, 6, 2)
    a = rng.choice([-1, 1])*rng.uniform(2, 5)
    amp = a-(.085*a*abs(a)+.035*a)
    data, truth = f.observe(kind, seed, True, 'reverse_deep')
    pts, b, seen, dst, section = data
    rng.normal(0, f.PIXEL_SD, (len(pts)-1, 2))
    assert np.isclose(amp*response(U)+rng.normal(0, f.SECTION_SD), section[1])
    pose = f.solve((pts, b, seen, dst, None))
    noise = np.random.default_rng(seed+300000).normal(0, f.SECTION_SD, 2)
    sign = 1 if seed % 2 else -1
    # A zero swing keeps the occlusion and visible camera landmarks unchanged.
    stationary, rest = f.observe(kind, seed, True, 'rigid')
    assert np.array_equal(stationary[3][seen], dst)
    out = {}
    for case, offset in CONDITIONS.items():
        width = .6 if case == 'narrow' else 1.
        motion = 0. if case == 'stationary' else amp
        target = rest if case == 'stationary' else truth
        pair = [samples(motion, noise, sign*offset, width, sym) for sym in (False, True)]
        rows = {}
        for key in RULES:
            value, keep = read(pair[int(not key.startswith('repeat'))], key)
            state = pose['state'].copy()
            state[3] = value
            estimate = f.transform(pts[-1:], b[-1:], state)[0]
            err = np.linalg.norm(estimate-target)
            rows[key] = [round(float(err), 6), bool(keep and pose['rms'] <= 1)]
        out[case] = dict(readings=np.array(pair).round(6).tolist(), results=rows)
    assert out['stationary']['readings'] == out['outside']['readings']
    return out, bool(np.linalg.norm(rest-truth) > 4)


def summary(rows, case, rule):
    err, ok = zip(*(v[case]['results'][rule] for v in rows))
    e, keep = np.array(err), np.array(ok)
    return dict(issued=sum(ok), missed=int((keep & (e > 2)).sum()),
                withheld_good=int((~keep & (e <= 2)).sum()),
                median=round(float(np.median(e[keep])), 4) if keep.any() else None)


def run():
    out = dict(protocol=sha256((f.REPORT/'section-spacing-plan.md').read_bytes()).hexdigest(),
               scenes={})
    for kind, start in zip(f.SHAPES, (874000, 884000)):
        rows, apart = zip(*(scene(kind, s) for s in range(start, start+100)))
        stats = {c: {r: summary(rows, c, r) for r in RULES} for c in CONDITIONS}
        out['scenes'][kind] = dict(disjoint=sum(apart), stats=stats, rows=rows)
    return out


def display(result):
    stats = {k: v['stats'] for k, v in result['scenes'].items()}
    return 'window.sectionSpacing='+f.encode(stats)+';\n'


if __name__ == '__main__':
    result = run()
    (f.REPORT/'section-spacing.json').write_text(f.encode(result)+'\n')
    (f.ROOT/'docs'/'section-spacing-data.js').write_text(display(result))
