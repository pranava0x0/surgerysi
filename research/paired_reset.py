"""PV21. Distinguish a clock discontinuity from a change in row delay."""
import cmath
import hashlib
import json
import math
import random
from statistics import median

import paired_anchor as pa

du, pv = pa.du, pa.pv
ROOT = pa.ROOT
PLAN = '0ce06054d3df9333b9929e5c09ee677435377d939e2b4b881c344466d6807a4a'
BASES = dict(ring=39100000, ports=39110000)
N = 96
MID = pv.scan.MID
# Values identify the affected clocks. All other controls keep the same jump sign.
FAULTS = dict(stable='', camera='C', light='L', witness='W', camera_light='CL',
              camera_witness='CW', light_witness='LW', shared='CLW',
              full='L', inner='L', warp='L', clear='L', missing='L',
              dropout='', speed='', combined='L')
METHODS = ('camera', 'light', 'current', 'fixed', 'guard', 'truth')
CONTRASTS = ([(c, 'event', 'current', 'guard') for c in ('light', 'full', 'speed', 'combined')]
             + [(c, 'hits', 'guard', 'current') for c in ('light', 'speed')]
             + [(c, 'later', 'guard', 'camera') for c in ('camera', 'light_witness')])


def design(seed):
    rng = random.Random(seed*100+87)
    return rng.choice((4, 5)), rng.uniform(-.65, .65), rng.choice((-1, 1))


def integrate(t, onset, jump, period):
    """Average a complex sinusoid over a window split at a phase discontinuity."""
    w = math.tau/period
    start, end = t-.3, t+.3
    split = min(end, max(start, onset))

    def segment(a, b, shift):
        return cmath.rect(300*math.sin(w*(b-a)/2)/w, w*((a+b)/2+shift))

    return segment(start, split, 0)+segment(split, end, jump)


def light_stream(seed, centers, speeds, onset, jump):
    channels = []
    for period, offset in ((5, 95), (10, 92)):
        rng = random.Random(seed*100+offset)
        frames = []
        for center, speed in zip(centers, speeds):
            pixels = bytearray()
            for r in pv.scan.ROWS:
                z = integrate(center+speed*r/MID, onset, jump, period)
                for value in (z.real, -z.real, z.imag, -z.imag):
                    pixels.append(max(0, min(255, 128+round(value)+rng.randint(-6, 6))))
            frames.append(bytes(pixels))
        channels.append(frames)
    return list(zip(*channels))


def optical(patches, stamp, mask):
    obs, ref = [pv.signals(pv.visible(p, mask)) for p in patches]
    coarse = du.fit(ref, 10)
    slope = du.fit(obs, 5, coarse)
    prior = du.align(ref, 10, coarse, MID, stamp)
    center = du.align(obs, 5, slope, MID, prior)
    return center, slope*MID


def read(stamp, witness, light, speed, warm, y):
    row = (y-MID)/MID
    other = [stamp] if witness is None else [stamp, witness]
    center = median(other+[light])
    triggered = abs(speed-warm) > .25
    current = center+row*speed
    guarded = median(other)+row*warm if triggered else current
    return dict(camera=stamp+row*warm, light=light+row*speed, current=current,
                fixed=center+row*warm, guard=guarded), triggered


def prepare(inputs, speeds, patches, seed, case, side, event, onset, jump, example):
    faults = FAULTS[case]
    mask = case if case in ('full', 'inner') else 'outer'
    rng = random.Random(seed*100+86)
    packets, labels, truth = [], {}, {}
    warm = [[], []]
    for k, (t, x, y, peaks, _) in enumerate(inputs):
        i, s = divmod(k, 2)
        stamp = t+rng.uniform(-.08, .08)+jump*(t >= onset and 'C' in faults)
        witness = t+rng.uniform(-.12, .12)+jump*(t >= onset and 'W' in faults)
        if rng.random() < .4 and case in ('missing', 'dropout'):
            witness = None
        light, speed = optical(patches[k], stamp, mask)
        if i < 3:
            warm[s].append(speed)
        baseline = median(warm[s])
        times, flag = read(stamp, witness, light, speed, baseline, y)
        truth[k] = t+(y-MID)*speeds[k]/MID
        packet = dict(index=k, side=s, arrival=t+2, times=times, flag=flag)
        if s == side and 3 <= i <= 7:
            labels[k] = x
            packet['peaks'] = peaks
            if example is not None and i == event:
                example.update(frame=i+1, y=y, center=t, offset=onset-t, actual=speeds[k], warm=baseline,
                               estimated=speed, fitted_center=light, flag=flag, witness=witness is not None,
                               pixels=[list(pv.visible(p, mask)) for p in patches[k]])
        else:
            packet['x'] = x
        packets.append(packet)
    queue = [p for p in pa.pg.queue(packets, seed, 'jitter') if p['index'] != 16+side]
    return queue, labels, truth


def track(queue, method, weights, diagnostic=None):
    history, calls = [], []
    for packet in queue:
        p = packet.copy()
        p['row'] = diagnostic[p['index']] if method == 'truth' else p['times'][method]
        if 'peaks' in p:
            other = next(r for r in reversed(history) if r['side'] != p['side'])
            predicted = pa.pg.other(history, p, 'switch', weights)
            p['x'] = min(p['peaks'], key=lambda x: (abs(x-predicted), x))
            calls.append((p['index'], p['x'], p['row'], other['index'], other['row']))
        history.append(p)
    return calls


def evaluate(queue, labels, truth, event, weights):
    index = event-3
    flags = [int(p['flag']) for p in queue if 'peaks' in p]
    result = dict(flag=flags[index], outside=sum(flags)-flags[index], after=4-index)
    for m in METHODS:
        calls = track(queue, m, weights, truth if m == 'truth' else None)
        scores = pa.score(calls, labels, truth)
        errors = scores.pop('frames')
        scores.pop('gaps')
        hits = [int(x == labels[k]) for k, x, *_ in calls]
        scores.update(event=errors[index], event_hits=hits[index],
                      later=sum(errors[index+1:])/(4-index), later_hits=sum(hits[index+1:]))
        result[m] = scores
    return result


def path(kind, seed, weights, examples=None):
    event, offset, jump = design(seed)
    speeds = du.speeds(seed)
    frames = pv.render(kind, seed, speeds)
    centers = [f[0] for f in frames]
    slow = [s/2 for s in speeds]
    altered = frames[:2*event]+pv.render(kind, seed, slow)[2*event:]
    marks = {c: pv.prepare(frames, seed, c) for c in ('full', 'clear', 'warp')}
    marks['speed'] = pv.prepare(altered, seed, 'full')
    result, cache = {}, {}
    for side, name in enumerate('AB'):
        onset = centers[2*event+side]+offset
        for case, faults in FAULTS.items():
            change = case in ('speed', 'combined')
            shifts = [speeds[k%2]*(.5 if change and k//2 >= event else 1) for k in range(18)]
            step = jump if 'L' in faults else 0
            key = change, onset if step else None
            if key not in cache:
                cache[key] = light_stream(seed, centers, shifts, onset, step)
            motion = 'speed' if change else case if case in ('warp', 'clear') else 'full'
            label = name+'/'+case
            example = None if examples is None else examples.setdefault(label, dict(seed=seed))
            inputs = prepare(marks[motion], shifts, cache[key], seed, case, side, event, onset, jump, example)
            result[label] = evaluate(*inputs, event, weights)
    return result


def aggregate(paths, draws):
    table, effects = {}, {}
    for key in paths[0]:
        rows = [p[key] for p in paths]
        cell = table[key] = {v: sum(r[v] for r in rows) for v in ('flag', 'outside', 'after')}
        for m in METHODS:
            cell[m] = {v: sum(r[m][v] for r in rows) for v in rows[0][m]}
            for v in ('time', 'interval', 'event', 'later'):
                cell[m][v] /= N
    for side in 'AB':
        for case, field, a, b in CONTRASTS:
            key = side+'/'+case
            scale = 20 if field == 'hits' else 1
            delta = [scale*(p[key][a][field]-p[key][b][field]) for p in paths]
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[key+'/'+field] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-reset-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV21 design changed')
    weights = pa.pg.pd.pf.weights()
    rng = random.Random(2121)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, weights, examples[kind] if not i else None) for i in range(N)]
        results[kind] = aggregate(paths, draws)
    return pv.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, tracker_sha256=pa.pg.pd.pf.MODEL,
                                   contrasts=CONTRASTS, results=results, examples=examples))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-reset.json').write_text(data+'\n')
    (ROOT/'docs/paired-reset-data.js').write_text('const resetStudy = '+data+';\n')
