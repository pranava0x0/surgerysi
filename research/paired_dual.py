"""PV18. Two light periods under common and independent clock faults."""
import cmath
import hashlib
import json
import math
import random

import paired_readout as pv

ROOT = pv.ROOT
PLAN = 'b42f6981ef0160c1928497fe55b1da24594265558a7354d58659a97f1919165a'
BASES = dict(ring=36100000, ports=36110000)
N = 96
FACTORS = [(mask, step, warp) for mask in ('outer', 'inner')
           for step in ('step', 'stable') for warp in ('plain', 'warp')]
CASES = ['_'.join(c) for c in FACTORS] + ['short', 'long', 'both', 'slow', 'missing', 'clear']
CHECKS = dict(quarter=.25, half=.5)
METHODS = ('center', 'across', 'within', 'long', 'dual', *CHECKS, 'truth')
PRIMARY = CASES[0]
CONTRASTS = [(PRIMARY, 'time', 'across', 'dual'), (PRIMARY, 'time', 'long', 'dual'),
             (PRIMARY, 'hits', 'dual', 'across')] + [
                 (c, 'time', 'quarter', 'dual') for c in ('short', 'long', 'both', 'missing')]


def speeds(seed):
    rng = random.Random(seed*100+91)
    return [math.copysign(rng.uniform(1.2, 1.65), v) for v in pv.scans(seed)]


def long_light(frames, seed, scans):
    rng = random.Random(seed*100+92)
    output = []
    for i, (center, _, _) in enumerate(frames):
        noise = [rng.randint(-6, 6) for _ in range(4*pv.pp.H)]
        samples = {}
        for rate in (1, 1.04):
            omega = math.tau*rate/10
            amp = 90*math.sin(.3*omega)/(.3*omega)
            pixels = bytearray()
            for y in pv.scan.ROWS:
                z = cmath.rect(amp, omega*(center+scans[i%2]*y/pv.scan.MID))
                for val in (z.real, -z.real, z.imag, -z.imag):
                    pixels.append(max(0, min(255, 128+round(val)+noise[len(pixels)])))
            samples[rate] = bytes(pixels)
        output.append(samples)
    return output


def fit(obs, period, predicted=0):
    """Unwrap increments around a proposed slope, in ticks per row."""
    phases = []
    for row, z in obs:
        t = cmath.phase(z)*period/math.tau
        if phases:
            prior = phases[-1]+predicted*(row-last)
            t = prior+math.remainder(t-prior, period)
        phases.append(t)
        last = row
    mean = sum(r for r, _ in obs)/len(obs)
    return sum((r-mean)*t for (r, _), t in zip(obs, phases))/sum((r-mean)**2 for r, _ in obs)


def align(obs, period, slope, y, prior):
    w = math.tau/period
    z = sum(z*cmath.exp(1j*w*(y-j)*slope) for j, z in obs)
    return prior+math.remainder(cmath.phase(z)/w-prior, period)


def read(short, long, stamp, y):
    obs, ref = pv.signals(short), pv.signals(long)
    times = dict(center=stamp)
    for method, slope in zip(('across', 'within'), pv.slopes(obs)):
        times[method] = align(obs, 5, slope, y, stamp+(y-pv.scan.MID)*slope)
    if ref:
        coarse = fit(ref, 10)
        times['long'] = align(ref, 10, coarse, y, stamp+(y-pv.scan.MID)*coarse)
        times['dual'] = align(obs, 5, fit(obs, 5, coarse), y, times['long'])
    else:
        times.update(long=stamp, dual=times['within'])
    accept = {}
    for method, limit in CHECKS.items():
        accept[method] = bool(ref) and abs(times['dual']-times['long']) <= limit
        times[method] = times['dual'] if accept[method] else stamp
    return times, accept


def evaluate(inputs, scans, seed, side, case, weights):
    start, jump, _ = pv.pb.pr.design(seed)
    packets, labels, truth, accepted = [], [], {}, {}
    for k, (t, x, y, peaks, short, long) in enumerate(inputs):
        slot, s = divmod(k, 2)
        change = jump/2 if s == side and slot >= start and 'stable' not in case else 0
        times, accepted[k] = read(short, long, t+change, y)
        truth[k] = t+scans[s]*(y-pv.scan.MID)/pv.scan.MID
        packet = dict(index=k, side=s, arrival=t+2, estimates=times)
        if s == side and 3 <= slot <= 7:
            labels.append(x)
            packet['peaks'] = peaks
        else:
            packet['x'] = x
        packets.append(packet)
    queue = pv.pb.pg.queue(packets, seed, 'jitter')
    result = {}
    for method in METHODS:
        history = []
        errors, intervals, kept = [], [], []
        ref = None
        for packet in queue:
            k = packet['index']
            if k == 16+side:
                continue
            time = truth[k] if method == 'truth' else packet['estimates'][method]
            error = time-truth[k]
            if packet['side'] != side:
                ref = error
            if 'peaks' in packet:
                if ref is None:
                    raise ValueError('peaks packet arrived before any opposite-side reference')
                errors.append(abs(error))
                intervals.append(abs(error-ref))
                if accepted[k].get(method):
                    kept.append(abs(error))
            history.append(dict(packet, row=time))
        calls = pv.pb.pr.decide(history, [0]*5, [], weights)
        result[method] = dict(time=sum(errors)/5, interval=sum(intervals)/5,
                              misses=sum(e > .5 for e in errors),
                              hits=sum(a == b for a, b in zip(calls, labels)))
        if method in CHECKS:
            result[method].update(accepted=len(kept), kept_error=sum(kept),
                                  kept_misses=sum(e > .5 for e in kept))
    return result


def path(kind, seed, weights):
    scans = speeds(seed)
    frames = pv.render(kind, seed, scans)
    extra = long_light(frames, seed, scans)
    images = {k: pv.prepare(frames, seed, k) for k in ('full', 'warp', 'clear')}
    result = {}
    for case in CASES:
        mask = 'inner' if case.startswith('inner') else 'outer'
        motion = 'warp' if case.endswith('warp') else 'clear' if case == 'clear' else 'full'
        rate = .96 if case == 'slow' else 1.04 if case in ('short', 'both') else 1
        inputs = []
        for k, (t, x, y, peaks, _) in enumerate(images[motion]):
            short = frames[k][2][rate]
            long = extra[k][1.04 if case in ('long', 'both') else 1]
            if case == 'missing' and k//2 in (4, 6):
                long = bytes(len(long))
            inputs.append((t, x, y, peaks, pv.visible(short, mask), pv.visible(long, mask)))
        for s, name in enumerate('AB'):
            result[name+'/'+case] = evaluate(inputs, scans, seed, s, case, weights)
    return result


def aggregate(paths, draws):
    table, effects = {}, {}
    for key in paths[0]:
        cell = table[key] = {}
        for method in METHODS:
            rows = [p[key][method] for p in paths]
            m = cell[method] = {v: sum(r[v] for r in rows) for v in rows[0]}
            for v in ('time', 'interval'):
                m[v] /= N
            if method in CHECKS:
                total = m.pop('kept_error')
                m['kept_time'] = total/m['accepted'] if m['accepted'] else None
    for side in 'AB':
        effects[side] = []
        for case, metric, a, b in CONTRASTS:
            key = side+'/'+case
            scale = 20 if metric == 'hits' else 1
            delta = [scale*(p[key][a][metric]-p[key][b][metric]) for p in paths]
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[side].append([sum(delta)/N, boot[49], boot[1949]])
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-dual-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV18 design changed')
    rng = random.Random(1818)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    weights = pv.pb.pg.pd.pf.weights()
    results = {}
    for kind, base in BASES.items():
        results[kind] = aggregate([path(kind, base+i, weights) for i in range(N)], draws)
    return pv.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, model_sha256=pv.pb.pg.pd.pf.MODEL,
                                   contrasts=CONTRASTS, results=results))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-dual.json').write_text(data+'\n')
    (ROOT/'docs/paired-dual-data.js').write_text('const dualStudy = '+data+';\n')
