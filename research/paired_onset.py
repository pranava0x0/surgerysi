"""PV23. Bound a command time from two integrated optical arrivals."""
import hashlib
import json
import math
import random

import paired_dual as du

ROOT = du.ROOT
PLAN = 'e190a2880d357dc5d7601a16ec32462068d10d338f8ba5af19f875ec21e84bb8'
N = 96
BASES = dict(ring=41100000, ports=41110000)
CASES = ('clean', 'off', 'step', 'shared', 'glare', 'bright', 'warp', 'follow', 'late')
READERS = ('center', 'row', 'single', 'joint')
CONTRASTS = [('clean', 'joint', 'hit', 'clean', 'row'),
             ('clean', 'joint', 'hit', 'clean', 'single'),
             ('clean', 'joint', 'inside', 'clean', 'row')] + [
                 (c, 'joint', 'hit', 'clean', 'joint') for c in ('step', 'shared', 'glare', 'warp', 'follow')]


def source(seed):
    rng = random.Random(seed*100+71)
    command = rng.uniform(10, 16)
    transit = rng.uniform(.4, 1.2)
    sign = rng.choice((-1, 1))
    noise = [(rng.uniform(-.04, .04), rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(18)]
    return command, transit, sign, noise


def exposure(t, arrival, gain, noise):
    fraction = min(1, max(0, (t+.4-arrival)/.8))
    return 24+round(180*fraction*gain)+noise


def capture(frames, rates, inputs, kind, case):
    command, transit, sign, noise = inputs
    delay = transit if kind == 'ports' else 0
    arrivals = (command+delay, command+3*delay+1.2*(case == 'late'))
    packets = []
    for k, (center, images, _) in enumerate(frames):
        slot, side = divmod(k, 2)
        warp = case in ('warp', 'follow')
        image = images[warp]
        y, x = divmod(image.index(max(image)), du.pv.scan.W)
        dx = x-images[0].index(max(images[0])) % du.pv.scan.W
        gain = math.exp(-dx*dx/8) if case == 'warp' else 1
        shift = (y-du.pv.scan.MID)*rates[side]/du.pv.scan.MID
        jitter, *errors = noise[k]
        step = sign if slot >= 4 and (case == 'shared' or (case == 'step' and side)) else 0
        values = [exposure(center+shift, a, gain, e) for a, e in zip(arrivals, errors)]
        if case == 'off':
            values = [24+e for e in errors]
        if case == 'bright' and slot == 3:
            values = [204+e for e in errors]
        if case == 'glare' and 3 <= slot <= 5:
            values = None
        packets.append(dict(side=side, stamp=center+jitter+step, shift=shift, values=values))
    return packets


def limits(samples):
    """Invert the exposure with bounded intensity and timestamp errors."""
    if not any(v <= 30 for _, v in samples) or not any(v >= 198 for _, v in samples):
        return None
    lo, hi = -math.inf, math.inf
    for t, value in samples:
        if value+3.5 < 204:
            lo = max(lo, t+.4-.04-.8*(value+3.5-24)/180)
        if value-3.5 > 24:
            hi = min(hi, t+.4+.04-.8*(value-3.5-24)/180)
    return (lo, hi) if lo <= hi else None


def project(near, far):
    """Extreme possible command times for two strips of admissible arrivals."""
    if near is None or far is None:
        return None
    a, b = near
    c, e = far
    slow = min(1.5, (e-a)/2)
    fast = max(0, (c-b)/2)
    if fast > slow:
        return None
    return max(a-slow, c-3*slow), min(b-fast, e-3*fast)


def read(packets, method):
    def channel(j):
        return limits([(p['stamp']+(0 if method == 'center' else p['shift']), p['values'][j])
                       for p in packets if p['values'] is not None and (method != 'single' or not p['side'])])

    near = channel(0)
    return near if method in ('center', 'row') else project(near, channel(1))


def score(bounds, command):
    if command is None or bounds is None:
        return dict(issued=int(bounds is not None), hit=0, inside=0, error=None, width=None)
    lo, hi = bounds
    error = abs((lo+hi)/2-command)
    return dict(issued=1, hit=int(error <= .5), inside=int(lo <= command <= hi),
                error=error, width=hi-lo)


def path(kind, seed, examples=None):
    rates = du.speeds(seed)
    frames = du.pv.render(kind, seed, rates)
    inputs = source(seed)
    rows = {}
    for case in CASES:
        packets = capture(frames, rates, inputs, kind, case)
        command = None if case == 'off' else inputs[0]
        bounds = {m: read(packets, m) for m in READERS}
        if examples is not None:
            examples[case] = dict(command=command, packets=packets, bounds=bounds)
        for method in READERS:
            rows[case+'/'+method] = score(bounds[method], command)
    return rows


def aggregate(paths, draws):
    table, effects = {}, {}
    for key in paths[0]:
        rows = [p[key] for p in paths]
        cell = table[key] = {m: sum(r[m] for r in rows) for m in ('issued', 'hit', 'inside')}
        for m in ('error', 'width'):
            vals = [r[m] for r in rows if r[m] is not None]
            cell[m] = sum(vals)/len(vals) if vals else None
    for case, method, field, baseline, other in CONTRASTS:
        delta = [100*(p[case+'/'+method][field]-p[baseline+'/'+other][field]) for p in paths]
        boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
        effects['/'.join((case, field, other))] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-onset-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV23 design changed')
    rng = random.Random(2323)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, examples[kind] if not i else None) for i in range(N)]
        results[kind] = aggregate(paths, draws)
    return du.pv.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, contrasts=CONTRASTS,
                                      results=results, examples=examples))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-onset.json').write_text(data+'\n')
    (ROOT/'docs/paired-onset-data.js').write_text('const onsetStudy = '+data+';\n')
