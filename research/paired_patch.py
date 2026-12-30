"""PV16. Integrated light patches and a delivered reference camera."""
import cmath
import hashlib
import json
import math
import random

import paired_beacon as pb

ROOT = pb.ROOT
PLAN = '5d2d9c4045e4ce91e48c33ece9ec01dbcdcbbb418e7cf0f1ad83ea93b12db40e'
FOLLOWUP = '139b936a255ce23e5c895de5d36b78b8c2ebc020a2592d4b111bfc61b72bb053'
REPEAT = dict(ring=34200000, ports=34210000)
JOINT = ('stable', 'shared', 'step', 'drifting_step')
BASES = dict(ring=34100000, ports=34110000)
N = 96
H = pb.pa.scan.H
PERIOD = 5
OMEGA = math.tau/PERIOD
CASES = ('step', 'stable', 'cover', 'covered_step', 'glare', 'missing', 'drift',
         'drifting_step', 'combined', 'shared', 'warp', 'warped_step', 'clear')
METHODS = ('raw', 'pool', 'rotate', 'relative')
CONTRASTS = [('covered_step', 'pool', 'rotate', 'mae'),
             ('drifting_step', 'rotate', 'relative', 'mae'),
             ('shared', 'rotate', 'relative', 'mae'),
             ('drifting_step', 'relative', 'rotate', 'hits')]


def render_patch(t, side, rate, noise):
    # Exact box average of each sinusoid over a centered 0.6-tick exposure.
    half = .3*rate*OMEGA
    amplitude = 90*math.sin(half)/half
    pixels = bytearray()
    for y, errors in enumerate(noise):
        center = pb.pa.scan.expose(t, 1-2*side, y)
        z = cmath.rect(amplitude, OMEGA*rate*center)
        for v, e in zip((z.real, -z.real, z.imag, -z.imag), errors):
            pixels.append(max(0, min(255, 128+round(v)+e)))
    return bytes(pixels)


def mask(patch, case, slot):
    if case in ('cover', 'covered_step', 'combined', 'warped_step'):
        return patch[:64]+bytes(4*(H-16))
    if case == 'glare':
        return patch[:48]+bytes([255])*128+patch[176:]
    if case == 'missing' and slot in (4, 6):
        return bytes(4*H)
    return patch


def residuals(pixels, center, side):
    pooled = rotated = 0j
    n = 0
    for y in range(H):
        a, b, c, d = pixels[4*y:4*y+4]
        z = complex(a-b, c-d)
        if abs(z) < 60:
            continue
        n += 1
        pooled += z
        dt = pb.pa.scan.expose(0, 1-2*side, y)
        rotated += z*cmath.exp(-1j*OMEGA*dt)
    if n < 8:
        return None, None
    return center-cmath.phase(pooled)/OMEGA, center-cmath.phase(rotated)/OMEGA


def measure(queue, demo=None):
    offsets = {m: [] for m in METHODS}
    last = {}
    for r in queue:
        pooled, rotated = residuals(r['patch'], r['center'], r['side'])
        if 'peaks' not in r:
            last[r["side"]] = (rotated, r)
            continue
        anchor, other = last[1-r["side"]]
        relative = None if anchor is None or rotated is None else rotated-anchor
        for m, value in zip(METHODS, (0, pooled, rotated, relative)):
            offsets[m].append(None if value is None else math.remainder(value, PERIOD))
        if demo is not None and r['slot'] == 6:
            demo.update(target=list(r['patch']), reference=list(other['patch']),
                        slot=other['slot']+1, estimates={m: offsets[m][-1] for m in METHODS})
    return offsets


def instrument(queue, frames, patches, case, side, onset, step):
    packets, labels = [], []
    for r in queue:
        f = frames[r['index']]
        patch = patches[r['index']]
        shift = 0
        if r['slot'] >= onset and case not in ('stable', 'cover', 'drift', 'warp'):
            if r['side'] == side or case == 'shared':
                shift = step
        if 'peaks' in r:
            labels.append(shift)
            patch = mask(patch, case, r['slot'])
        center = sum(f['strip'])/(8*H)+shift
        packets.append(dict(r, row=r['row']+shift, stamp=r['stamp']+shift, center=center, patch=patch))
    return packets, labels


def score(packets, truth, labels, start, weights, example=None):
    estimates = measure(packets, example)
    row = dict(n=len(truth)-start)
    for m, offsets in estimates.items():
        applied = [0 if x is None else x for x in offsets]
        calls = pb.pr.decide(packets, applied, [], weights)
        errors = [abs(x-y) for x, y in zip(applied, truth)][start:]
        hits = [int(x == y) for x, y in zip(calls, labels)]
        row[m] = dict(mae=sum(errors)/len(errors), misses=sum(e > .5 for e in errors),
                      used=sum(x is not None for x in offsets[start:]), hits=sum(hits), post=sum(hits[start:]))
    if example is not None:
        example['truth'] = truth[3]
    return row


def paired_scores(packets, labels, weights):
    # Each correction uses only the patch on the frame being processed.
    target, other = [], []
    for r in packets:
        correction = 0
        if r['slot'] >= 3:
            _, value = residuals(r['patch'], r['center'], r['side'])
            if value is not None:
                correction = math.remainder(value, PERIOD)
        if 'peaks' in r:
            target.append(correction)
            other.append(r)
        else:
            other.append(dict(r, row=r['row']-correction))
    scores = {}
    zero = [0]*len(target)
    for m, stream, shifts in [('neither', packets, zero), ('target', packets, target),
                              ('other', other, zero), ('both', other, target)]:
        calls = pb.pr.decide(stream, shifts, [], weights)
        scores[m] = sum(x == y for x, y in zip(calls, labels))
    return scores


def path(kind, seed, weights, examples=None, joint=False):
    frames = pb.render(kind, seed, pb.design(seed)[0])
    onset, direction, _ = pb.pr.design(seed)
    step = .8*direction
    rng = random.Random(seed*100+95)
    patches = {False: [], True: []}
    for f in frames[False]:
        noise = [[rng.randint(-6, 6) for _ in range(4)] for _ in range(H)]
        for drift in patches:
            rate = 1+.04*direction if drift else 1
            patches[drift].append(render_patch(f['stamp'], f['side'], rate, noise))
    sign = random.Random(seed*100+99).choice((-1, 1))
    result = {}
    for side, camera in enumerate('AB'):
        for warp, clear in ((False, False), (True, False), (False, True)):
            if joint and (warp or clear):
                continue
            images = frames[warp]
            events, labels, _ = pb.pg.pd.prepare(images, None, side, 'clean' if clear else 'fixed', sign)
            queue = [r for r in pb.pg.queue(events, seed, 'jitter') if r['slot'] < 8 or r['side'] != side]
            for case in (JOINT if joint else CASES):
                if warp != (case in ('warp', 'warped_step')) or clear != (case == 'clear'):
                    continue
                drift = case in ('drift', 'drifting_step', 'combined')
                packets, truth = instrument(queue, images, patches[drift], case, side, onset, step)
                key = camera+'/'+case
                if joint:
                    result[key] = paired_scores(packets, labels, weights)
                    continue
                demo = examples.setdefault(key, {}) if examples is not None else None
                result[key] = score(packets, truth, labels, onset-3, weights, demo)
    return result


def summarize(paths, draws):
    table, effects = {}, {}
    for key in paths[0]:
        r = table[key] = dict(n=sum(p[key]['n'] for p in paths))
        for m in METHODS:
            r[m] = {k: sum(p[key][m][k] for p in paths) for k in paths[0][key][m]}
            r[m]['mae'] /= N
    for side in 'AB':
        for case, a, b, metric in CONTRASTS:
            key = side+'/'+case
            scale = 20 if metric == 'hits' else 1
            delta = [scale*(p[key][a][metric]-p[key][b][metric]) for p in paths]
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[key+'/'+a+'-'+b+'/'+metric] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, effects=effects)


def followup(weights):
    if hashlib.sha256((ROOT/'reports/paired-patch-followup.md').read_bytes()).hexdigest() != FOLLOWUP:
        raise ValueError('PV16 follow-up design changed')
    rng = random.Random(1617)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    result = {}
    for kind, base in REPEAT.items():
        rows = [path(kind, base+i, weights, joint=True) for i in range(N)]
        table = result[kind] = {}
        for k in rows[0]:
            totals = table[k] = {m: sum(r[k][m] for r in rows) for m in rows[0][k]}
            diff = [20*(r[k]['both']-r[k]['target']) for r in rows]
            boot = sorted(sum(diff[i] for i in draw)/N for draw in draws)
            totals['effect'] = [sum(diff)/N, boot[49], boot[1949]]
    return result


def run():
    if hashlib.sha256((ROOT/'reports/paired-patch-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV16 plan changed')
    rng = random.Random(1616)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    weights = pb.pg.pd.pf.weights()
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, weights, examples[kind] if i == 0 else None) for i in range(N)]
        results[kind] = summarize(paths, draws)
    return pb.pa.scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=pb.pg.pd.pf.MODEL,
                                      n=N, results=results, examples=examples,
                                      followup_sha256=FOLLOWUP, followup=followup(weights)))


if __name__ == '__main__':
    report = run()
    (ROOT/'reports/paired-patch.json').write_text(json.dumps(report, separators=(',', ':'))+'\n')
    (ROOT/'docs/paired-patch-data.js').write_text('const patchStudy = '+json.dumps(report, separators=(',', ':'))+';\n')
