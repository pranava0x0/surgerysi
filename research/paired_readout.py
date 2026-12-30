"""PV17. Estimate scan direction from discontinuous optical reference rows."""
import cmath
import hashlib
import json
import math
import random

import paired_patch as pp

pb = pp.pb
scan = pb.pa.scan
ROOT = pp.ROOT
PLAN = '92e777d1b66ee3b8e4d035a05e0267c6571f6ca8543165a1f6db190ac98bf334'
FOLLOW = 'a34259cad393b8a49d6c960f43a67121dbd9ff9951c3e6f462030ef0419548a8'
N = 96
BASES = dict(ring=35100000, ports=35110000)
CASES = ('full', 'top', 'middle', 'split', 'stable', 'clear', 'warp', 'warped_step',
         'shared', 'fast_pos', 'fast_neg', 'slow_pos', 'slow_neg', 'fast', 'slow')
METHODS = ('center', 'fixed', 'across', 'within', 'oracle')
CONTRASTS = [('split', 'time', 'across', 'within'), ('top', 'time', 'across', 'within'),
             ('split', 'hits', 'within', 'across'), ('fast', 'time', 'within', 'interval'),
             ('slow', 'time', 'within', 'interval')]


def scans(seed):
    rng = random.Random(seed*100+94)
    return [rng.choice((-1, 1))*rng.choice((.8, 1.6)) for _ in range(2)]


def render(kind, seed, speeds):
    """Clean and distorted point images share row samples, jitter and reference noise."""
    frames = []
    rng = random.Random(seed*100+95)
    for i, shift in enumerate(pb.design(seed)[0]):
        for s, speed in enumerate(speeds):
            t = scan.T[i]+shift+1.5*s-.75
            jitter = random.Random(seed*100+2*scan.T[i]+s)
            dx, dy = jitter.uniform(-.2, .2), jitter.uniform(-.2, .2)
            images = [bytearray(scan.W*pp.H) for _ in range(2)]
            noise = [[rng.randint(-6, 6) for _ in range(4)] for _ in range(pp.H)]
            offsets = [speed*r/scan.MID for r in scan.ROWS]
            for y, dt in enumerate(offsets):
                u, v = scan.pv.shape(kind, seed, t+dt)[0]
                v += dy
                if abs(y-v) > 5:
                    continue
                bend = 5*math.sin(y*math.tau/pp.H+.41*(t+dt))
                for image, x in zip(images, (u+dx, u+dx+bend)):
                    for j in range(max(0, round(x)-5), min(scan.W, round(x)+6)):
                        image[y*scan.W+j] = round(210*math.exp(-((j-x)**2+(y-v)**2)/(2*1.3**2)))
            patches = {}
            for rate in (.96, 1, 1.04):
                w = pp.OMEGA*rate
                amp = 90*math.sin(.3*w)/(.3*w)
                pixels = bytearray()
                for dt, errors in zip(offsets, noise):
                    z = cmath.rect(amp, w*(t+dt))
                    for val, err in zip((z.real, -z.real, z.imag, -z.imag), errors):
                        pixels.append(max(0, min(255, 128+round(val)+err)))
                patches[rate] = bytes(pixels)
            frames.append((t, images, patches))
    return frames


def visible(pixels, case):
    if case in ('inner', 'outer'):
        a = 4 if case == 'inner' else 0
        masked = bytearray([255]) * len(pixels)
        for row in (a, pp.H-4-a):
            block = slice(4*row, 4*(row+4))
            masked[block] = pixels[block]
        return bytes(masked)
    if case == 'full':
        return pixels
    if case == 'top':
        return pixels[:64]+bytes(160)
    if case == 'middle':
        return bytes(80)+pixels[80:144]+bytes(80)
    return pixels[:32]+bytes([255])*160+pixels[-32:]


def signals(pixels):
    obs = []
    for y in range(pp.H):
        a, b, c, d = pixels[4*y:4*y+4]
        z = complex(a-b, c-d)
        if abs(z) >= 60:
            obs.append((y, z))
    return obs


def slopes(obs):
    runs = []
    previous = None
    for y, z in obs:
        phase = cmath.phase(z)/pp.OMEGA
        if previous is None:
            value = phase
        else:
            value += math.remainder(phase-previous, pp.PERIOD)
        if not runs or y != runs[-1][-1][0]+1:
            runs.append([])
        runs[-1].append((y, value))
        previous = phase

    def fit(groups):
        xy = xx = 0
        for group in groups:
            center = sum(y for y, _ in group)/len(group)
            xy += sum((y-center)*v for y, v in group)
            xx += sum((y-center)**2 for y, _ in group)
        return xy/xx

    return fit([sum(runs, [])]), fit(runs)


def read(pixels, stamp, side, y):
    obs = signals(pixels)
    across, within = slopes(obs)
    rates = dict(fixed=(1-2*side)*1.2/scan.MID, across=across, within=within)
    times = dict(center=stamp)
    for m, slope in rates.items():
        total = sum(z*cmath.exp(1j*pp.OMEGA*(y-j)*slope) for j, z in obs)
        guess = stamp+(y-scan.MID)*slope
        times[m] = guess+math.remainder(cmath.phase(total)/pp.OMEGA-guess, pp.PERIOD)
    return times, rates


def prepare(frames, seed, case):
    rate = 1.04 if case.startswith('fast') else .96 if case.startswith('slow') else 1
    sign = random.Random(seed*100+99).choice((-1, 1))
    out = []
    for k, (t, images, patches) in enumerate(frames):
        image = images[case in ('warp', 'warped_step')]
        peak = image.index(max(image))
        y, x = divmod(peak, scan.W)
        padded = bytearray(pb.pa.WIDTH*pp.H)
        for row in range(pp.H):
            j = row*pb.pa.WIDTH+pb.pa.PAD
            padded[j:j+scan.W] = image[row*scan.W:(row+1)*scan.W]
        if case != 'clear':
            padded[y*pb.pa.WIDTH+x+pb.pa.PAD+6*sign] = max(image)+1
        _, choices = pb.pa.peaks(padded)
        out.append((t, x, y, [col for col, _ in choices], visible(patches[rate], case)))
    return out


def evaluate(inputs, speeds, seed, case, side, weights, example=None):
    onset, jump, _ = pb.pr.design(seed)
    step = 0 if case in ('stable', 'warp', 'fast', 'slow') else jump/2
    if case.endswith(('_pos', '_neg')):
        step = 1 if case.endswith('_pos') else -1
    packets, truth, labels = [], {}, []
    correct = dict.fromkeys(('fixed', 'across', 'within'), 0)
    for k, (t, x, y, choices, patch) in enumerate(inputs):
        i, s = divmod(k, 2)
        stamp = t+step*(i >= onset and (s == side or case == 'shared'))
        times, rates = read(patch, stamp, s, y)
        truth[k] = t+speeds[s]*scan.ROWS[y]/scan.MID
        r = dict(index=k, side=s, slot=i, arrival=t+2, estimates=times)
        if s == side and 3 <= i <= 7:
            labels.append(x)
            r['peaks'] = choices
            for m, v in rates.items():
                correct[m] += v*speeds[s] > 0
            if example is not None and i == 6:
                example.update(pixels=list(patch), y=y, actual=speeds[s],
                               fits={m: v*scan.MID for m, v in rates.items()})
        else:
            r['x'] = x
        packets.append(r)
    q = [r for r in pb.pg.queue(packets, seed, 'jitter') if r['slot'] < 8 or r['side'] != side]
    result = dict(speed=abs(speeds[side]), correct=correct)
    for m in METHODS:
        stream = []
        absolute = interval = 0
        reference = None
        for r in q:
            actual = truth[r['index']]
            row = actual if m == 'oracle' else r['estimates'][m]
            if r['side'] != side:
                reference = row-actual
            if 'peaks' in r:
                absolute += abs(row-actual)
                interval += abs((row-actual)-reference)
            stream.append(dict(r, row=row))
        calls = pb.pr.decide(stream, [0]*5, [], weights)
        result[m] = dict(time=absolute/5, interval=interval/5,
                         hits=sum(a == b for a, b in zip(calls, labels)))
    return result


def path(kind, seed, weights, examples, follow=False):
    speeds = scans(seed)
    if follow:
        speeds = [math.copysign(1.6, v) for v in speeds]
    frames = render(kind, seed, speeds)
    results = {}
    for case in (('inner', 'outer') if follow else CASES):
        inputs = prepare(frames, seed, case)
        for s, name in enumerate('AB'):
            key = name+'/'+case
            example = None
            if abs(speeds[s]) == 1.6 and key not in examples:
                example = examples[key] = dict(seed=seed)
            results[key] = evaluate(inputs, speeds, seed, case, s, weights, example)
    return results


def aggregate(paths, draws, contrasts=CONTRASTS):
    table, effects, groups = {}, {}, {}
    for key in paths[0]:
        rows = [p[key] for p in paths]
        cell = table[key] = {}
        for m in METHODS:
            cell[m] = {v: sum(r[m][v] for r in rows)/N for v in ('time', 'interval')}
            cell[m]['hits'] = sum(r[m]['hits'] for r in rows)
            if m in rows[0]['correct']:
                cell[m]['direction'] = sum(r['correct'][m] for r in rows)
        if key.endswith('/split'):
            groups[key] = {}
            for speed in (.8, 1.6):
                part = [r for r in rows if r['speed'] == speed]
                counts = {m: sum(r['correct'][m] for r in part) for m in part[0]['correct']}
                groups[key][str(speed)] = dict(n=len(part)*5, **counts)
    for side in 'AB':
        for case, metric, a, b in contrasts:
            key = side+'/'+case
            ref, field = (a, b) if b == 'interval' else (b, metric)
            scale = 20 if field == 'hits' else 1
            delta = [scale*(p[key][a][metric]-p[key][ref][field]) for p in paths]
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[key+'/'+metric+'/'+a+'-'+b] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, groups=groups, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-readout-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV17 plan changed')
    if hashlib.sha256((ROOT/'reports/paired-readout-followup.md').read_bytes()).hexdigest() != FOLLOW:
        raise ValueError('PV17 follow-up changed')
    rng = random.Random(1717)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    weights = pb.pg.pd.pf.weights()
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, weights, examples[kind]) for i in range(N)]
        results[kind] = aggregate(paths, draws)
    rng = random.Random(1718)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    contrasts = [(case, *spec) for case in ('inner', 'outer')
                 for spec in [('time', 'across', 'within'), ('hits', 'within', 'across')]]
    followup = {}
    for kind, base in BASES.items():
        paths = [path(kind, base+100000+i, weights, examples[kind], True) for i in range(N)]
        followup[kind] = aggregate(paths, draws, contrasts)
    return scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=pb.pg.pd.pf.MODEL,
                                followup_sha256=FOLLOW, followup=followup,
                                n=N, results=results, examples=examples))


if __name__ == '__main__':
    payload = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-readout.json').write_text(payload+'\n')
    (ROOT/'docs/paired-readout-data.js').write_text('const readoutStudy = '+payload+';\n')
