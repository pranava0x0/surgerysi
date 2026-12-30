"""PV2. Generate matched section, clock and spatial controls without network access."""
import base64
import hashlib
import itertools
import json
import math
import random
import statistics as st
from bisect import bisect_left

import paired_view as pv

ROOT = pv.ROOT
BASES = {'ring': 19700000, 'ports': 19710000}
JUMPS = (-2, 0, 2)
CHANNELS = ('normal', 'delayed', 'partial')
SCENES = ('clean', 'glare', 'bend', 'both')
ROWS = (4, 16, 28, 40, 52)
QUERIES = range(10, 18)
COUNT = 80
METHODS = ('hold', 'recorded', 'pulse', 'median', 'local', 'known')
PLAN = '1c83f93c1dfc05130627e8e6597cd34d705175db957ee8536a0b94f650d7627c'


def stream(seed, index):
    return random.Random(seed*1000 + index)


def timing(seed):
    rng = stream(seed, 0)
    times = [4, rng.choice((9, 10))]
    for _ in range(4):
        times.append(times[-1]+rng.choice((3, 4)))
    ref = [rng.randrange(8) for _ in range(32)]
    masks = [sum(1 << i for i in range(3) if rng.random() < .15) for _ in times[1:]]
    signals = {}
    for channel in CHANNELS:
        signals[channel] = [
            None if channel == 'partial' and i >= 2 else ref[t-2 if channel == 'delayed' else t] ^ masks[i]
            for i, t in enumerate(times[1:])]
    return times, ref, signals


def decode(stamps, ref, observed):
    """Read the auxiliary channel only. No image, true times or trajectory input."""
    costs = [sum(bin(code ^ ref[s-d]).count('1') for s, code in zip(stamps[1:], observed)
                 if code is not None) for d in JUMPS]
    best = min(costs)
    tie = costs.count(best) != 1
    return (0 if tie else JUMPS[costs.index(best)]), tie, costs


def segment(ys, xs, y):
    j = max(1, min(len(ys)-1, bisect_left(ys, y)))
    f = max(0, min(1, (y-ys[j-1])/(ys[j]-ys[j-1])))
    return xs[j-1]*(1-f) + xs[j]*f


def render(kind, seed, tick, bend, glare):
    """Two registered planes: target field and a separate 15-pixel reference rail."""
    target, outline = pv.shape(kind, seed, tick)
    phase = stream(seed, 1).uniform(0, math.tau)
    noise = stream(seed, 100+tick)

    def dx(y):
        return 5*math.sin(y*math.tau/56 + phase + tick*.23) if bend else 0

    field = bytearray(pv.W*pv.H)
    for x, y in outline:
        pv.spot(field, (x+dx(y), y), 115, 1 if kind == 'ring' else 3)
    x, y = target
    pv.spot(field, (x+dx(y)+noise.gauss(0, .55), y+noise.gauss(0, .55)), 220, 2)
    if glare:
        # This highlight is a sensor-plane artifact, independent of the deformation.
        g = stream(seed, 200+tick)
        pv.spot(field, (g.randrange(12, 68), g.randrange(10, 46)), 255, 3)
    rail = bytearray(15*pv.H)
    for y in ROWS:
        x = round(7+dx(y)+max(-1, min(1, noise.gauss(0, .55))))
        rail[y*15+x] = 230
    return bytes(field), bytes(rail)


def observe(frame):
    field, rail = frame
    x, y, level = pv.detect(field, False)
    offsets = [rail[j*15:(j+1)*15].index(230)-7 for j in ROWS]
    return dict(raw=(x, y), median=(x-st.median(offsets), y),
                local=(x-segment(ROWS, offsets, y), y), saturated=level == 255)


def estimate(points, times, tick, method):
    if not times[0] < tick <= times[-1]:
        raise ValueError('query outside section coverage')
    k = bisect_left(times, tick)
    a, b = points[k-1:k+1]
    ratio = (tick-times[k-1])/(times[k]-times[k-1])
    pos = tuple((1-ratio)*x+ratio*y for x, y in zip(a[method], b[method]))
    contaminated = b['saturated'] or (ratio < 1 and a['saturated'])
    return pos, contaminated, k


def predict(points, stamps, ref, codes, last):
    shift, tie, costs = decode(stamps, ref, codes)
    corrected = [stamps[0]]+[s-shift for s in stamps[1:]]
    rows = []
    for t in QUERIES:
        local, glare, k = estimate(points, corrected, t, 'local')
        guesses = dict(hold=last, recorded=estimate(points, stamps, t, 'raw')[0],
                       pulse=estimate(points, corrected, t, 'raw')[0],
                       median=estimate(points, corrected, t, 'median')[0], local=local)
        rows.append(dict(positions=guesses, right=k, glare=glare, accept=not (tie or glare)))
    return dict(shift=shift, tie=tie, costs=costs, rows=rows)


def encode(pixels):
    return base64.b64encode(pixels).decode('ascii')


def parent(kind, seed, demo=None):
    times, ref, signals = timing(seed)
    flash = stream(seed, 2).choice((2, 3))
    camera = pv.render(kind, seed, 7, False)
    last = pv.detect(camera, False)[:2]
    labels = [pv.shape(kind, seed, t)[0] for t in QUERIES]
    if demo is not None:
        demo.update(seed=seed, camera=encode(camera), labels=labels, times=times,
                    ref=ref, signals=signals, frames={}, trials={})
    result = {}
    for scene in SCENES:
        frames = [render(kind, seed, t, scene in ('bend', 'both'),
                         scene in ('glare', 'both') and i == flash) for i, t in enumerate(times)]
        points = list(map(observe, frames))
        if demo is not None:
            demo['frames'][scene] = [[encode(field), encode(rail)] for field, rail in frames]
        for channel, jump in itertools.product(CHANNELS, JUMPS):
            key = f'{channel}/{jump}/{scene}'
            stamps = [times[0]]+[t+jump for t in times[1:]]
            trial = predict(points, stamps, ref, signals[channel], last)
            if demo is not None:
                demo['trials'][key] = trial
            errors = []
            for tick, label, row in zip(QUERIES, labels, trial['rows']):
                # Only the scorer sees the true exposure times and continuous labels.
                guesses = row['positions']
                guesses['known'] = estimate(points, times, tick, 'local')[0]
                errors.append(({k: math.dist(v, label) for k, v in guesses.items()}, row['accept']))
            result[key] = dict(correct=trial['shift'] == jump, tied=trial['tie'], errors=errors)
    return result


def summary(parents):
    rows = [pair for p in parents for pair in p['errors']]
    accepted = [e for e, keep in rows if keep]
    return dict(correct=sum(p['correct'] for p in parents), ties=sum(p['tied'] for p in parents),
                parents=len(parents), queries=len(rows),
                mean={m: st.mean(e[m] for e, _ in rows) for m in METHODS},
                misses={m: sum(e[m] > 2 for e, _ in rows) for m in METHODS},
                accepted=len(accepted),
                selected_misses={m: sum(e[m] > 2 for e in accepted) for m in ('pulse', 'local')})


def contrasts(parents):
    """Each paired contrast is reduced to one observation per trajectory."""
    def effect(p, name):
        def avg(scene, method='local', jump=0):
            return st.mean(e[method] for e, _ in p[f'normal/{jump}/{scene}']['errors'])
        if name == 'spatial':
            return avg('bend', 'median')-avg('bend')
        if name == 'glare':
            return avg('glare')-avg('clean')
        if name == 'interaction':
            return (avg('both')-avg('bend'))-(avg('glare')-avg('clean'))
        return avg('clean', 'recorded', name)-avg('clean', 'pulse', name)

    results = {}
    for name in (*JUMPS, 'spatial', 'glare', 'interaction'):
        values = [effect(p, name) for p in parents]
        rng = random.Random(3917)
        n = len(values)
        boot = sorted(sum(rng.choices(values, k=n))/n for _ in range(2000))
        results[str(name)] = dict(mean=st.mean(values), interval=[boot[49], boot[1949]])
    return results


def run():
    receipt = dict(plan_sha256=PLAN, tests={}, contrasts={})
    demos = {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        parents = [parent(kind, base+i, demo if i == 0 else None) for i in range(COUNT)]
        receipt['tests'][kind] = {key: summary([p[key] for p in parents]) for key in parents[0]}
        receipt['contrasts'][kind] = contrasts(parents)
    return pv.rounded(receipt), pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-signal-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV2 design differs from the original')
    results, demos = run()
    (ROOT/'reports/paired-signal.json').write_text(json.dumps(results, indent=2)+'\n')
    data = json.dumps(dict(**results, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-signal-data.js').write_text('const signalStudy = '+data+';\n')
