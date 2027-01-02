"""PV22. Test an optical residual with equal numbers of visible rows."""
import cmath
import hashlib
import json
import math
import random
from statistics import median

import paired_reset as pr

ROOT = pr.ROOT
PLAN = '8b3d479ad16d2e07457e4b445ad959e6af1e353e8f3aaf8e9c7ab3162e8273bf'
N = 64
BASES = dict(ring=40100000, ports=40110000)
MASKS = dict(edge=[0, 1, 2, 3, 52, 53, 54, 55],
             center=[0, 1, 26, 27, 28, 29, 54, 55],
             spread=[0, 1, 18, 19, 36, 37, 54, 55])
CASES = ('jump', 'small', 'slew', 'stable', 'speed', 'both', 'warp')
JUMPS = ('jump', 'small', 'both', 'warp')
METHODS = ('current', 'guard', 'residual', 'truth')


def slew(t, onset, sign, period):
    """Integrate a continuous piecewise-linear phase over a single exposure."""
    w = math.tau/period
    lo, hi = t-.3, t+.3
    start = min(hi, max(lo, onset-.6))
    end = min(hi, max(lo, onset+.6))

    def part(a, b, rate, offset):
        return cmath.rect(300*math.sin(w*rate*(b-a)/2)/(w*rate), w*(rate*(a+b)/2+offset))

    return (part(lo, start, 1, 0) + part(start, end, 1+sign/1.2, -sign*(onset-.6)/1.2)
            + part(end, hi, 1, sign))


def ramp_stream(seed, centers, speeds, onset, sign):
    channels = []
    for period, offset in ((5, 95), (10, 92)):
        rng = random.Random(seed*100+offset)
        frames = []
        for t, speed in zip(centers, speeds):
            pixels = bytearray()
            for row in pr.pv.scan.ROWS:
                z = slew(t+speed*row/pr.MID, onset, sign, period)
                for value in (z.real, -z.real, z.imag, -z.imag):
                    pixels.append(max(0, min(255, 128+round(value)+rng.randint(-6, 6))))
            frames.append(bytes(pixels))
        channels.append(frames)
    return list(zip(*channels))


def classify(rms):
    return 'jump' if rms > .080 else 'steady' if rms < .045 else 'skip'


def measure(patches, rows, stamp):
    short, long = ([(y, z) for y, z in channel if y in rows] for channel in patches)
    slope = pr.du.fit(short, 5, pr.du.fit(long, 10))
    prior = pr.du.align(long, 10, slope, pr.MID, stamp)
    center = pr.du.align(short, 5, slope, pr.MID, prior)
    residuals = [math.remainder(cmath.phase(z)*5/math.tau-center-slope*(y-pr.MID), 5)
                 for y, z in short]
    rms = math.sqrt(sum(x*x for x in residuals)/len(residuals)) if residuals else 0.0
    return center, slope*pr.MID, residuals, rms


def score(seed, marks, rates, channels, rows, side, event, jump, weights, example):
    rng = random.Random(seed*100+86)
    warm = [[], []]
    packets, labels, truth = [], {}, {}
    for k, (t, x, y, peaks, _) in enumerate(marks):
        i, s = divmod(k, 2)
        stamp = t+rng.uniform(-.08, .08)
        witness = t+rng.uniform(-.12, .12)
        rng.random()  # Keep the PV21 missingness draw even with full witness coverage.
        center, speed, residuals, rms = measure(channels[k], rows, stamp)
        if i < 3:
            warm[s].append(speed)
        base = median(warm[s])
        times, flag = pr.read(stamp, witness, center, speed, base, y)
        decision = classify(rms)
        fallback = (stamp+witness)/2 + (y-pr.MID)*base/pr.MID
        times['residual'] = fallback if decision == 'jump' else times['current']
        truth[k] = t+(y-pr.MID)*rates[k]/pr.MID
        p = dict(index=k, side=s, arrival=t+2, times=times)
        if s == side and 3 <= i <= 7:
            p['peaks'] = peaks
            labels[k] = x
            if i == event:
                result = dict(alarm=int(flag), alarm_wrong=int(flag != jump),
                              calls=int(decision == 'jump'), skip=int(decision == 'skip'),
                              wrong=int(decision != 'skip' and (decision == 'jump') != jump))
                if example is not None:
                    example.update(frame=i+1, residuals=residuals, rms=rms, decision=decision)
        else:
            p['x'] = x
        packets.append(p)
    queue = [p for p in pr.pa.pg.queue(packets, seed, 'jitter') if p['index'] != 16+side]
    target = 2*event+side
    for method in METHODS:
        calls = pr.track(queue, method, weights, truth if method == 'truth' else None)
        result[method] = next(abs(row-truth[k]) for k, _, row, *_ in calls if k == target)
        result[method+'_hits'] = sum(x == labels[k] for k, x, *_ in calls)
    return result


def path(kind, seed, weights, examples=None):
    event, offset, sign = pr.design(seed)
    speeds = pr.du.speeds(seed)
    normal = pr.pv.render(kind, seed, speeds)
    centers = [f[0] for f in normal]
    fast = normal[:2*event]+pr.pv.render(kind, seed, [s/2 for s in speeds])[2*event:]
    marks = dict(plain=pr.pv.prepare(normal, seed, 'full'), warp=pr.pv.prepare(normal, seed, 'warp'),
                 fast=pr.pv.prepare(fast, seed, 'full'))
    result = {}
    for side, name in enumerate('AB'):
        onset = centers[2*event+side]+offset
        for case in CASES:
            faster = case in ('speed', 'both')
            rates = [speeds[k%2]*(.5 if faster and k//2 >= event else 1) for k in range(18)]
            size = .25 if case == 'small' else 1 if case in JUMPS or case == 'slew' else 0
            generator = ramp_stream if case == 'slew' else pr.light_stream
            frames = generator(seed, centers, rates, onset, size*sign)
            channels = [[pr.pv.signals(p) for p in frame] for frame in frames]
            inputs = marks['fast' if faster else 'warp' if case == 'warp' else 'plain']
            for mask, rows in MASKS.items():
                key = '/'.join((name, case, mask))
                sample = None if examples is None else examples.setdefault(key, {})
                result[key] = score(seed, inputs, rates, channels, rows, side, event,
                                    case in JUMPS, weights, sample)
    return result


def aggregate(paths, draws):
    table, effects = {}, {}
    for key, row in paths[0].items():
        cell = table[key] = {m: sum(p[key][m] for p in paths) for m in row}
        for m in METHODS:
            cell[m] /= N
    for side in 'AB':
        for case, metric in [('jump', 'calls'), ('small', 'calls'), ('slew', 'calls'),
                             ('jump', 'time'), ('speed', 'time'), ('both', 'time')]:
            key = side+'/'+case+'/'
            delta = []
            for p in paths:
                center = p[key+'center']
                delta.append(100*(center['calls']-p[key+'edge']['calls']) if metric == 'calls'
                             else center['guard']-center['residual'])
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[key+metric] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-strips-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV22 design changed')
    weights = pr.pa.pg.pd.pf.weights()
    rng = random.Random(2222)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, weights, examples[kind] if not i else None) for i in range(N)]
        results[kind] = aggregate(paths, draws)
    return pr.pv.scan.pv.rounded(dict(n=N, masks=MASKS, jumps=JUMPS, plan_sha256=PLAN,
                                      tracker_sha256=pr.pa.pg.pd.pf.MODEL,
                                      results=results, examples=examples))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-strips.json').write_text(data+'\n')
    (ROOT/'docs/paired-strips-data.js').write_text('const stripStudy = '+data+';\n')
