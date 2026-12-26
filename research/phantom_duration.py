"""PE4. Run explicitly with --simulate. No network, capture or raster storage."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time

import numpy as np
import PIL
import porcine_replication as pe3

ROOT = Path(__file__).resolve().parents[1]
PLAN = '4d4041110c5ff4057044740b64b9ce368f2a3401ad7b06cd724b5d21f7146e94'
ENV = ('3.12.16', '2.3.5', '13.0.0', '27.2.1', 'arm64')
DEV, TEST = range(410000, 410032), range(510000, 510064)
CHECK = (810000, 810001, 810002, 810003, 910000, 910001, 910010)
LENGTHS = (68, 528)
ARMS = ('open', 'cover', 'exit')
RULES = ('fixed', 'direct', 'chain', 'PE3', 'short', 'pool', 'matched')
DIAG = math.hypot(1280, 1024)
SUB = np.rint(np.linspace(0, 106, 15)).astype(int)
sha = pe3.pe2.sha
digest = pe3.pe2.digest


@dataclass
class Scene:
    x: int
    y: int
    h: int
    field: tuple
    patch: tuple
    bg: np.ndarray
    tile: np.ndarray

    def latent(self, t, n, arm):
        a, b, k, j = self.field
        s, w = self.patch
        dx, dy = round(a*math.sin(k*t)), round(b*math.sin(j*t))
        sx = round(s*math.sin(w*t))
        if arm == 'exit':
            sx += round(560*min(1, max(0, (t/n-.25)*6)))
        return dx, dy, sx, arm == 'cover' and n <= 3*t < 2*n

    def reference(self, motion):
        dx, dy, sx, hidden = motion
        z = (self.x+dx+sx, self.y+dy)
        return z, 'out' if not inside(z) else 'hidden' if hidden else 'seen'

    def raster(self, motion):
        dx, dy, sx, hidden = motion
        u, v = 112-dx, 112-dy
        image = self.bg[v:v+1024, u:u+1280].copy()
        left, top = self.x-self.h+sx+112-u, self.y-self.h+112-v
        side = 2*self.h+1
        width = max(0, min(side, 1280-left))
        if width:
            image[top:top+side, left:left+width] = self.tile[:, :width]
        if hidden:
            image[:, 690:] = 85
        return image.reshape(256, 4, 320, 4).mean((1, 3))


def layout(seed):
    r = np.random.default_rng(seed)
    x, y, h = map(int, r.integers([930, 300, 45], [1101, 725, 91]))
    field = tuple(r.uniform([25, 18, .02, .03], [96, 72, .14, .17]))
    patch = tuple(r.uniform([8, .03], [35, .19]))
    bg = r.integers(0, 256, (1248, 1504), dtype='u1')
    tile = r.integers(0, 256, (2*h+1, 2*h+1), dtype='u1')
    return Scene(x, y, h, field, patch, bg, tile)


def inside(z):
    return 0 <= z[0] < 1280 and 0 <= z[1] < 1024


def track(q, stream):
    # Keep only the initial image and a rolling pair. No truth, seed or arm.
    first = prev = next(stream)
    direct = [(0, 0)]
    steps = []
    for image in stream:
        steps.append(pe3.pe1.translation(prev, image))
        direct.append(steps[-1] if prev is first else pe3.pe1.translation(first, image))
        prev = image
    chain = pe3.pe2.accumulate(steps)
    gaps = pe3.gaps_squared(dict(chain=chain, direct=direct))

    def point(delta):
        return None if delta is None else (q[0]+delta[0], q[1]+delta[1])

    peak = 0
    rows = []
    for a, b, g in zip(direct, chain, gaps, strict=True):
        peak = max(peak, g) if peak is not None and g is not None else None
        rows.append((q, point(a), point(b), g, peak))
    return rows


def episode(scene, n, arm):
    ticks = pe3.pe2.indices(n)
    motion = [scene.latent(t, n, arm) for t in ticks]
    labels = [scene.reference(m) for m in motion]
    rows = track((scene.x, scene.y), (scene.raster(m) for m in motion))
    return list(zip(ticks, labels, rows, strict=True))


def tie(seed, n):
    return sha(f'tie/{seed}/{n}'.encode())


def calibrate(dev):
    def fit(lengths):
        candidates = sorted((math.inf if score is None else score, tie(i, n))
                            for (i, n), score in dev.items() if n in lengths)
        target = 3*len(candidates)//4
        cut = candidates[target-1]
        if not math.isfinite(cut[0]) or sum(x <= cut for x in candidates) != target:
            raise ValueError('cannot calibrate at target')
        return cut
    return {'pool': fit(LENGTHS), '68': fit([68]), '528': fit([528])}


def policies(row, cuts, key, n):
    fixed, direct, chain, _, peak = row
    rank = (math.inf if peak is None else peak, key)
    choices = [rank[0] <= 160] + [rank <= tuple(cuts[k]) for k in ('68', 'pool', str(n))]
    return [fixed, direct, chain] + [chain if ok else None for ok in choices]


def opportunity(rows):
    gaps = [row[-2] for row in rows]
    if None in gaps:
        return [0, 0, 0, 0]
    sparse = max(gaps[j] for j in SUB) <= 160
    full = max(gaps) <= 160
    return [1, int(sparse), int(full), int(sparse and not full)]


def blank():
    return [0, 0, 0, 0.]  # opportunities, calls, outside calls, sum visible error


def observe(cell, point, z, state):
    cell[0] += 1
    if point is not None:
        cell[1] += 1
        cell[2] += int(not inside(point))
        if state == 'seen':
            cell[3] += math.dist(z, point)


def score(i, n, arm, records, cuts, cells, absence, recovery):
    key = tie(i, n)
    affected = set()
    missing = set(RULES)
    reopen = None
    for t, (z, state), row in records[1:]:
        period = 'end' if t == n-1 else 'mid'
        if arm == 'cover' and 3*t >= 2*n and reopen is None:
            reopen = t
        for rule, point in zip(RULES, policies(row, cuts, key, n), strict=True):
            observe(cells[n, arm, period, state, rule], point, z, state)
            if state != 'seen' and point is not None:
                affected.add(rule)
            if reopen is not None and state == 'seen' and point is not None and rule in missing:
                recovery[n, rule].append((t-reopen, math.dist(z, point)))
                missing.remove(rule)
    if any(state != 'seen' for _, (_, state), _ in records[1:]):
        for rule in RULES:
            absence[n, arm, rule].append(int(rule in affected))


def combine(cells, n, state, period=None):
    rows = [row for (length, _, when, label, rule), row in cells.items()
            if length == n and state == label and rule == 'matched'
            and (period is None or when == period)]
    return [sum(col) for col in zip(*rows)]


def layout_stats(cells, checks):
    out = {'opportunity': checks}
    for rule in ('matched', 'pool', 'chain'):
        out[rule] = cells[528, 'open', 'end', 'seen', rule]
    for n in LENGTHS:
        out[str(n)] = [combine(cells, n, 'seen', 'mid')[:2],
                       combine(cells, n, 'hidden')[:2], combine(cells, n, 'out')[:2],
                       combine(cells, n, 'seen')[1:3]]
    return out


def ratio(a, b):
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(b > 0, a/b, np.nan)


def statistics(rows, weights):
    def totals(key):
        return weights @ np.array([r[key] for r in rows]).reshape(len(rows), -1)
    metrics = {}
    for k in ('matched', 'pool', 'chain'):
        count, calls, _, distance = totals(k).T
        metrics[k+'_coverage'] = ratio(calls, count)
        metrics[k+'_error'] = ratio(distance, calls)
    for k in ('pool_coverage', 'pool_error', 'chain_error'):
        metrics['delta_'+k] = metrics['matched_'+k.split('_')[1]] - metrics[k]
    for n in LENGTHS:
        counts = totals(str(n)).T
        for j, name in enumerate(('visible', 'hidden', 'out', 'outside')):
            metrics[f'{n}_{name}'] = ratio(counts[2*j+1], counts[2*j])
    complete, _, _, extra = totals('opportunity').T
    metrics['extra'] = ratio(extra, complete)
    return metrics


def summarize(rows):
    count = len(rows)
    idx = np.random.default_rng(641209).integers(count, size=(5000, count))
    boot = np.array([np.bincount(row, minlength=count) for row in idx])
    weights = np.vstack((np.ones(count), boot, 1-np.eye(count)))
    result = {}
    for name, values in statistics(rows, weights).items():
        b = values[1:5001]
        b = b[np.isfinite(b)]
        loo = values[5001:]
        loo = loo[np.isfinite(loo)]
        result[name] = dict(point=float(values[0]) if np.isfinite(values[0]) else None,
                            defined=len(b), ci=np.percentile(b, [2.5, 97.5]).tolist() if len(b) else None,
                            loo_defined=len(loo), loo=[float(min(loo)), float(max(loo))] if len(loo) else None)
    return result


def decide(stats, calls):
    x = {k: r['point'] for k, r in stats.items()}
    primary = None
    if all(x[k] is not None for k in ('delta_pool_error', 'delta_chain_error')):
        primary = (x['delta_pool_coverage'] >= .10 and x['matched_coverage'] >= .60
                   and x['delta_pool_error'] <= 5 and x['delta_chain_error'] < 0
                   and min(calls) >= 16)
    visibility = {}
    for n in LENGTHS:
        a, b, c, d = (x[f'{n}_{k}'] for k in ('visible', 'hidden', 'out', 'outside'))
        visibility[str(n)] = None if None in (a,b,c,d) else (
            a >= .6 and b <= .1 and c <= .1 and d <= .05)
    return dict(primary=primary, visibility=visibility)


def average(values):
    return math.fsum(values)/len(values) if values else None


def table(cells):
    for (n, arm, period, state, rule), (count, calls, outside, total) in sorted(cells.items()):
        error = total/calls if calls and state == 'seen' else None
        yield [n, arm, period, state, rule, count, calls, outside, error,
               None if error is None else error*100/DIAG]


def environment():
    actual = (platform.python_version(), np.__version__, PIL.__version__,
              platform.mac_ver()[0], platform.machine())
    if actual != ENV or any(os.getenv(k) != '1'
                            for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS')):
        raise RuntimeError('use the frozen environment and single thread settings')
    if sha((ROOT/'reports/phantom-duration-plan.md').read_bytes()) != PLAN:
        raise RuntimeError('protocol changed')
    sources = [Path(m.__file__) for m in (pe3, pe3.pe1, pe3.pe2)] + [Path(__file__)]
    return dict(environment=actual, plan_sha256=PLAN,
                code_sha256={p.name: sha(p.read_bytes()) for p in sources})


def check_pressure(start):
    free = int(subprocess.check_output(['memory_pressure','-Q'], text=True).split()[-1].strip('%'))
    if time.monotonic()-start >= 1800 or free < 10 or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > 2**30:
        raise RuntimeError('incomplete run, resource stop')


def run():
    start = time.monotonic()
    receipt = environment()
    print('Freeze', json.dumps(receipt), file=sys.stderr, flush=True)
    if len(set(DEV) | set(TEST) | set(CHECK)) != 103:
        raise ValueError('partition collision')
    seen = set()

    def new_scene(seed):
        check_pressure(start)
        scene = layout(seed)
        start_hash = sha(scene.raster((0,0,0,False)).tobytes())
        if start_hash in seen:
            raise ValueError('duplicate initial image')
        seen.add(start_hash)
        return scene

    dev = {}
    for i in DEV:
        scene = new_scene(i)
        for n in LENGTHS:
            dev[i,n] = episode(scene,n,'open')[-1][-1][-1]
    cuts = calibrate(dev)
    lock = digest(cuts)
    print('Calibration', lock, cuts, file=sys.stderr, flush=True)
    receipt.update(development=[[i,n,g] for (i,n),g in dev.items()], cuts=cuts, cut_sha256=lock)
    total, absence, recovery = defaultdict(blank), defaultdict(list), defaultdict(list)
    rows = []
    traces = hashlib.sha256()
    for i in TEST:
        scene = new_scene(i)
        cells = defaultdict(blank)
        for n in LENGTHS:
            for arm in ARMS:
                records = episode(scene,n,arm)
                traces.update(digest(records).encode())
                if n == 528 and arm == 'open':
                    checks = opportunity([r for _,_,r in records])
                score(i,n,arm,records,cuts,cells,absence,recovery)
        rows.append(layout_stats(cells,checks))
        for k, v in cells.items():
            total[k] = [a+b for a,b in zip(total[k],v)]
        if len(rows)%8 == 0:
            print('Layouts',len(rows), 'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  file=sys.stderr, flush=True)
    if digest(cuts) != lock or len(seen) != 96 or any(
            sum(v[0] for k,v in total.items() if k[-1]==rule) != 23040 for rule in RULES):
        raise ValueError('incomplete or changed calibration')
    stats = summarize(rows)
    calls = [total[528,'open','end','seen',k][1] for k in ('matched','pool')]
    receipt.update(start_set_sha256=digest(sorted(seen)), trace_sha256=traces.hexdigest(),
                   stats=stats, decision=decide(stats,calls), layouts=rows,
                   columns='frames arm period state rule observations calls outside mean_px diagonal_pct',
                   cells=list(table(total)),
                   absence=[[n,a,k,len(v),sum(v)] for (n,a,k),v in sorted(absence.items())],
                   recovery=[[n,k,len(TEST),len(recovery[n,k]),average([t for t,_ in recovery[n,k]]),
                              average([e for _,e in recovery[n,k]])] for n in LENGTHS for k in RULES])
    check_pressure(start)
    print(json.dumps(receipt, allow_nan=False, separators=(',',':')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulate', action='store_true', required=True)
    parser.parse_args()
    run()
