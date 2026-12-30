"""PV8. Opposed row timing, recorded stamps and a co-exposed clock strip."""
import hashlib
import json
import math
import random
from functools import lru_cache
from statistics import mean

import paired_view as pv

ROOT = pv.ROOT
PLAN = 'cb5f67aeec55f51e584d074123386714cb0852f8ead4999a0d43b01669c98287'
BASES = dict(ring=26300000, ports=26310000)
N = 96
T = tuple(range(3, 28, 3))
W, H = pv.W, pv.H
MID = (H-1)/2
ROWS = tuple(y-MID for y in range(H))
SS = sum(v*v for v in ROWS)
CASES = ('opposed', 'global', 'same', 'reverse', 'jump', 'post', 'glare', 'bright',
         'glare_jump', 'warp', 'warp_jump')
METHODS = ('first', 'pair', 'center', 'row', 'check')
CONTRASTS = {
    'direction': ('same.pair', 'opposed.pair'),
    'average': ('opposed.first', 'opposed.pair'),
    **{k: (k+'.center', k+'.row') for k in ('opposed', 'same', 'global', 'reverse')},
    'jump': ('jump.pair', 'jump.row'),
    'post': ('post.row', 'jump.row'),
    'glare': ('glare.row', 'opposed.row'),
    'warp': ('warp.row', 'opposed.row'),
    'dim_check': ('glare.row', 'glare.check'),
    'bright_check': ('bright.row', 'bright.check')
}


def directions(case):
    return {'global': (0, 0), 'same': (1, 1), 'reverse': (-1, 1)}.get(case, (1, -1))


def expose(t, direction, row):
    return t+1.2*direction*(row-MID)/MID


def camera(kind, seed, *, offsets=(0, 0)):
    """Offsets shift exposures and clock strips. Stamps remain base slot times."""
    @lru_cache(None)
    def point(t):
        return pv.shape(kind, seed, t)[0]

    @lru_cache(None)
    def frame(t, side, direction, warp):
        rng = random.Random(seed*100+2*t+side)
        dx, dy = rng.uniform(-.2, .2), rng.uniform(-.2, .2)
        image = bytearray(W*H)
        for y in range(H):
            clock = expose(t+offsets[side], direction, y)
            u, v = point(clock)
            u, v = u+dx, v+dy
            if abs(y-v) > 5:
                continue
            if warp:
                u += 5*math.sin(y*math.tau/H+.41*clock)
            for x in range(max(0, round(u)-5), min(W, round(u)+6)):
                image[y*W+x] = round(210*math.exp(-((x-u)**2+(y-v)**2)/(2*1.3**2)))
        return bytes(image)

    def collect(case):
        data = []
        for t in T:
            stamp = t+2*int(t >= 15 and case in ('jump', 'post', 'glare_jump', 'warp_jump'))
            views = []
            for side, direction in enumerate(directions(case)):
                image = frame(t, side, direction, case.startswith('warp'))
                if t == 15 and side and case in ('glare', 'bright', 'glare_jump'):
                    ref = views[0][0]
                    y, x = divmod(ref.index(max(ref)), W)
                    field = bytearray(image)
                    pv.spot(field, (72 if x < W//2 else 7, y), 255 if case == 'bright' else 240, 1)
                    image = bytes(field)
                rng = random.Random(seed*100+60+t+side)
                strip = bytes(round(8*(stamp if case == 'post' else expose(t+offsets[side], direction, y)))
                              + rng.randint(-1, 1) for y in range(H))
                views.append((image, strip))
            data.append((stamp, views))
        return data

    return collect


def detect(image, strip):
    peak = max(image)
    if peak == 0:
        raise ValueError('missing peak')
    y, x = divmod(image.index(peak), W)
    mass = sx = sy = 0
    for j in range(max(0, y-2), min(H, y+3)):
        for i in range(max(0, x-2), min(W, x+3)):
            value = image[j*W+i]
            mass += value
            sx += i*value
            sy += j*value
    center = sum(strip)/(8*H)
    slope = sum(a*b for a, b in zip(ROWS, strip))/(8*SS)
    return dict(p=(sx/mass, sy/mass), peak=peak, center=center, row=center+slope*(sy/mass-MID))


def read(data):
    observations = [[detect(*v) for v in views] for stamp, views in data]
    paths = {}
    for method in METHODS:
        estimates = []
        for side in range(1 if method == 'first' else 2):
            series = [pair[0] if method == 'check' and side and pair[1]['peak'] == 255
                      else pair[side] for pair in observations]
            if method in ('first', 'pair'):
                stamps = [stamp for stamp, views in data]
            else:
                stamps = [item['center' if method == 'center' else 'row'] for item in series]
            if any(a >= b for a, b in zip(stamps, stamps[1:])):
                raise ValueError('clock order')
            estimates.append([pv.interpolate([(*o['p'], o['peak']) for o in series], stamps, t)[0] for t in T[1:-1]])
        paths[method] = [[sum(axis)/len(axis) for axis in zip(*pair)] for pair in zip(*estimates)]
    return observations, paths


def layout(kind, seed, demo=None):
    collect = camera(kind, seed)
    truth = [pv.shape(kind, seed, t)[0] for t in T[1:-1]]
    scores = {}
    for case in CASES:
        data = collect(case)
        obs, paths = read(data)
        timing = [abs(o['row']-expose(t, d, o['p'][1]))
                  for t, pair in zip(T, obs) for d, o in zip(directions(case), pair)]
        errors = {k: [math.dist(p, q) for p, q in zip(path, truth)] for k, path in paths.items()}
        scores[case] = dict(time=mean(timing), error={k: mean(e) for k, e in errors.items()},
                            misses={k: sum(v > 2 for v in e) for k, e in errors.items()})
        if demo is not None:
            views = [[dict(pixels=[[i, v] for i, v in enumerate(img) if v], strip=list(strip))
                      for img, strip in pair] for _, pair in data]
            demo[case] = dict(truth=truth, views=views, stamps=[s for s, _ in data], obs=obs, paths=paths)
    return scores


def summarize(rows):
    table, contrasts = {}, {}
    for case in CASES:
        table[case] = dict(time=mean(r[case]['time'] for r in rows),
                           error={m: mean(r[case]['error'][m] for r in rows) for m in METHODS},
                           misses={m: sum(r[case]['misses'][m] for r in rows) for m in METHODS})

    def get(row, key):
        case, method = key.split('.')
        return row[case]['error'][method]

    for name, (left, right) in CONTRASTS.items():
        delta = [get(row, left)-get(row, right) for row in rows]
        rng = random.Random(863)
        values = sorted(sum(rng.choices(delta, k=N))/N for _ in range(2000))
        contrasts[name] = [mean(delta), values[49], values[1949]]
    return dict(table=table, contrasts=contrasts)


def run():
    results, demos = {}, {}
    for kind, base in BASES.items():
        demos[kind] = {}
        results[kind] = summarize([layout(kind, base+i, demos[kind] if not i else None) for i in range(N)])
    return pv.rounded(dict(plan_sha256=PLAN, trajectories=N, ticks=T, results=results)), pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-scan-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV8 design changed')
    report, demos = run()
    (ROOT/'reports/paired-scan.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-scan-data.js').write_text('const scanStudy = '+data+';\n')
