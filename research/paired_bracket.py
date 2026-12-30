"""PV9. Fixed targets, staggered exposures and pooled interpolation."""
import hashlib
import json
import math
import random
from functools import lru_cache
from itertools import groupby
from statistics import mean

import paired_scan as scan
from paired_phase import interpolate

ROOT = scan.ROOT
PLAN = '67364e07fd2e1d9c7128cc3461bb1c5eefaf22797840766ec39cbfe41a292013'
BASES = dict(ring=27500000, ports=27510000)
N = 64
TARGETS = scan.T[1:-1]
OFFSETS = dict(zero=(0, 0), quarter=(-.75, -.75), half=(-1.5, -1.5),
               early=(-.75, .75), late=(.75, -.75))
CASES = ('clean', 'same', 'global', 'jump', 'copied', 'glare', 'warp', 'both')
METHODS = ('stamp', 'center', 'row', 'pool', 'check')


def acquisition(kind, seed, offsets):
    collect = lru_cache(None)(scan.camera(kind, seed, offsets=offsets))

    def capture(case):
        source = 'glare' if case == 'both' else case if case in ('same', 'global', 'warp', 'glare') else 'opposed'
        streams = [[], []]
        for i, (slot, pair) in enumerate(collect(source)):
            for side, (image, strip) in enumerate(pair):
                jump = 2 if side and i >= 4 and case in ('jump', 'copied', 'both') else 0
                if jump and case != 'jump':
                    strip = bytes(v+8*jump for v in strip)
                streams[side].append((slot+offsets[side]+jump, image, strip))
        return streams

    return capture


def outlier(stream):
    residuals = []
    for a, b, c in zip(stream, stream[1:], stream[2:]):
        pred = interpolate([a['p'], c['p']], [a['row'], c['row']], b['row'])
        residuals.append(math.dist(pred, b['p']))
    v = max(residuals)
    return 1+residuals.index(v) if v > 8 else None


def curve(items):
    """Average observations at a shared time before linear interpolation."""
    times, points = [], []
    for t, group in groupby(sorted(items, key=lambda item: item[0]), key=lambda item: item[0]):
        times.append(t)
        pts = [p for _, p in group]
        points.append(tuple(sum(axis)/len(axis) for axis in zip(*pts)))
    return [interpolate(points, times, t) for t in TARGETS]


def read(obs):
    paths = {}
    for key in METHODS[:3]:
        sides = [curve((o[key], o['p']) for o in stream) for stream in obs]
        paths[key] = [[(x+y)/2 for x, y in zip(a, b)] for a, b in zip(*sides)]
    dropped = [outlier(stream) for stream in obs]
    for key in ('pool', 'check'):
        paths[key] = curve((o['row'], o['p']) for side, stream in enumerate(obs)
                           for i, o in enumerate(stream) if key == 'pool' or i != dropped[side])
    return paths, dropped


def layout(kind, seed, demo=None):
    truth = [scan.pv.shape(kind, seed, t)[0] for t in TARGETS]
    results = {}
    for name, offsets in OFFSETS.items():
        capture = acquisition(kind, seed, offsets)
        detect = lru_cache(None)(scan.detect)
        for case in CASES:
            data = capture(case)
            obs = [[dict(stamp=t, **detect(image, strip)) for t, image, strip in stream] for stream in data]
            paths, drops = read(obs)
            errors = {m: [math.dist(p, q) for p, q in zip(path, truth)] for m, path in paths.items()}
            key = name+'/'+case
            results[key] = dict(error={m: sum(v)/len(v) for m, v in errors.items()},
                                misses={m: sum(e > 2 for e in v) for m, v in errors.items()},
                                removed=sum(i is not None for i in drops),
                                hit=int(case in ('glare', 'both') and drops[1] == 4))
            if demo is not None:
                demo[key] = dict(obs=obs, truth=truth, paths=paths, dropped=drops)
    return results


def summarize(rows):
    rng = random.Random(975)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]

    def difference(*terms):
        delta = [sum(sign*r[key]['error'][m] for sign, key, m in terms) for r in rows]
        boot = sorted(sum(delta[i] for i in indices)/N for indices in draws)
        return [mean(delta), boot[49], boot[1949]]

    table = {}
    for key in rows[0]:
        cell = table[key] = dict(error={m: mean(r[key]['error'][m] for r in rows) for m in METHODS},
                                 misses={m: sum(r[key]['misses'][m] for r in rows) for m in METHODS},
                                 removed=sum(r[key]['removed'] for r in rows),
                                 hit=sum(r[key]['hit'] for r in rows))
        cell['pool_gain'] = difference((1, key, 'row'), (-1, key, 'pool'))
        cell['check_gain'] = difference((1, key, 'pool'), (-1, key, 'check'))
    contrasts = {}
    for name in OFFSETS:
        key = name+'/clean'
        contrasts[name] = difference((1, key, 'center'), (-1, key, 'row'))
    contrasts['change'] = difference((1, 'half/clean', 'center'), (-1, 'half/clean', 'row'),
                                     (-1, 'zero/clean', 'center'), (1, 'zero/clean', 'row'))
    for name in ('early', 'late'):
        contrasts['stagger_'+name] = difference((1, 'quarter/clean', 'pool'), (-1, name+'/clean', 'pool'))
    for case, control, m in [('jump', 'clean', 'stamp'), ('copied', 'jump', 'pool'),
                             ('glare', 'clean', 'check'), ('warp', 'clean', 'check')]:
        contrasts[case] = difference((1, 'early/'+case, m), (-1, 'early/'+control, m))
    return dict(table=table, contrasts=contrasts)


def run():
    results, demos = {}, {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        results[kind] = summarize([layout(kind, base+i, demo if i == 0 else None) for i in range(N)])
    return scan.pv.rounded(dict(plan_sha256=PLAN, n=N, ticks=TARGETS, offsets=OFFSETS,
                                results=results)), scan.pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-bracket-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV9 design changed')
    report, demos = run()
    (ROOT/'reports/paired-bracket.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-bracket-data.js').write_text('const bracketStudy = '+data+';\n')
