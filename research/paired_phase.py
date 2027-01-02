"""PV8 follow-up. Rescore fresh sequences halfway between exposures."""
import hashlib
import json
import math
import random
from statistics import mean

import paired_scan as scan

PLAN = '8df5de4360464790cc8642c0f8f2bb87dbb3384a051ce52ac25d01192d0de90e'
BASES = dict(ring=26400000, ports=26410000)
N = 64
CASES = ('opposed', 'same', 'global')
GRIDS = ('center', 'midpoint')
CLOCKS = ('fitted', 'exact')


def interpolate(points, times, t):
    for i, (a, b) in enumerate(zip(times, times[1:])):
        if a <= t <= b:
            return [(x*(b-t)+y*(t-a))/(b-a) for x, y in zip(points[i], points[i+1])]
    raise ValueError('time outside sampled interval')


def predict(obs, directions, t, clock, method):
    sides = []
    for series, d in zip(zip(*obs), directions):
        points = [item['p'] for item in series]
        if clock == 'fitted':
            times = [item[method] for item in series]
        else:
            times = scan.T if method == 'center' else [scan.expose(s, d, p[1]) for s, p in zip(scan.T, points)]
        sides.append(interpolate(points, times, t))
    return [mean(axis) for axis in zip(*sides)]


def layout(kind, seed):
    collect = scan.camera(kind, seed)
    truth = {t+dt: scan.pv.shape(kind, seed, t+dt)[0] for t in scan.T[1:-1] for dt in (0, 1.5)}
    result = {}
    for case in CASES:
        obs = [[scan.detect(*v) for v in pair] for stamp, pair in collect(case)]
        for clock in CLOCKS:
            cells = result[case+'/'+clock] = {}
            for grid, dt in zip(GRIDS, (0, 1.5)):
                for method in ('center', 'row'):
                    errors = []
                    for t in scan.T[1:-1]:
                        p = predict(obs, scan.directions(case), t+dt, clock, method)
                        errors.append(math.dist(p, truth[t+dt]))
                    cells[grid+'_'+method] = mean(errors)
                cells[grid+'_difference'] = cells[grid+'_center']-cells[grid+'_row']
            cells['change'] = cells['midpoint_difference']-cells['center_difference']
    return result


def run():
    results = {}
    for kind, base in BASES.items():
        rows = [layout(kind, base+i) for i in range(N)]
        out = results[kind] = {}
        for key, cells in rows[0].items():
            out[key] = {k: mean(r[key][k] for r in rows) for k in cells}
            delta = [r[key]['change'] for r in rows]
            rng = random.Random(864)
            boot = sorted(sum(rng.choices(delta, k=N))/N for _ in range(2000))
            out[key]['interval'] = [boot[49], boot[1949]]
    return scan.pv.rounded(dict(plan_sha256=PLAN, trajectories=N, results=results))


if __name__ == '__main__':
    if hashlib.sha256((scan.ROOT/'reports/paired-phase-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('Phase design changed')
    result = run()
    (scan.ROOT/'reports/paired-phase.json').write_text(json.dumps(result, indent=2)+'\n')
