"""AP1. Stream procedural annular fields. stdout is the derived JSON receipt."""
import hashlib
import itertools
import json
import math
import platform
from pathlib import Path
import sys
from collections import Counter, defaultdict

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CHECK, DEV, TEST = range(760000, 760004), range(760100, 760116), range(760200, 760240)
GAPS = (5, 9, 14, 22)
LIGHTS = ('even', 'dim', 'glare')
COVERS = ('open', 'partial')
RULES = ('fine', 'broad')
CUTS = (12, 18, 24, 30, 36, 42, 48, 54, 60, 72)
H, W = 288, 512
Y, X = np.ogrid[:H, :W]
Y, X = Y.astype('f'), X.astype('f')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def layout(seed):
    rng = np.random.default_rng(seed)
    u = rng.uniform
    cx, cy, r, a = u(180, 332), u(124, 164), u(70, 98), u(0, 2*math.pi)
    c, s = math.cos(a), math.sin(a)
    # Normal and tangent to the rim at the midpoint direction.
    n = (X-cx)*c + (Y-cy)*s
    t = (Y-cy)*c - (X-cx)*s
    band = np.exp(-0.5*((np.hypot(X-cx, Y-cy)-r)/6)**2)
    base = 41 + 37*band + 8*np.sin(X/21 + Y/19 + a)
    noise = rng.normal(0, 6, (3, H, W)).astype('f')
    tint = np.array((1.08, .93, .91), dtype='f')[:, None, None]
    base = base*tint
    # A faint off-axis glint and a much broader white glare near the chord.
    glint = np.exp(-.5*((t-u(20, 36))**2 + (n-r-u(-6, 6))**2)/1.6**2)
    base += glint*np.array((45, u(55, 106), 45), dtype='f')[:, None, None]
    flare = u(170, 250)*np.exp(-.5*((t-u(-8, 8))**2 + (n-r)**2)/8**2)
    width, power = u(1.3, 2.25, 2), u(80, 145, 2)
    edge = u(.7, 2.1)
    background = digest(noise.tobytes())

    for gap in GAPS:
        h = math.sqrt(r*r - (gap/2)**2)
        refs, marks = [], np.zeros_like(n)
        for j, d in enumerate((-gap/2, gap/2)):
            refs.append((cx+h*c-d*s, cy+h*s+d*c))
            dn, dt = n-h, t-d
            spot = np.exp(-.5*(dn**2 + dt**2)/float(width[j]**2))
            thread = (dn > 0)*(dn < 17)*np.exp(-.5*((dt-dn*(d/h))/.65)**2)
            marks += float(power[j])*spot + 22*thread
            scene = base.copy()
            scene[1] += marks
            for light, gain in zip(LIGHTS, (1, .48, 1)):
                field = gain*scene + noise
                if light == 'glare':
                    field += flare
                for cover in COVERS:
                    raster = field
                    if cover == 'partial':
                        raster = np.where((dn > edge) & (abs(t) < 19), 34 + noise, field)
                    yield (background, (gap, light, cover), tuple(refs),
                           np.rint(raster).clip(0, 255).astype('uint8').transpose(1, 2, 0))


def peaks(z):
    y, x = np.nonzero(z >= min(CUTS))
    pad = np.pad(z, 1, constant_values=-np.inf)
    keep = np.ones(len(y), dtype=bool)
    for i, j in itertools.product(range(3), repeat=2):
        keep &= z[y, x] >= pad[y+i, x+j]
    ordered = sorted((-float(z[i, j]), int(i), int(j)) for i, j in zip(y[keep], x[keep]))
    out = []
    for neg, i, j in ordered:
        if all((j-x0)**2 + (i-y0)**2 >= 16 for _, (x0, y0) in out):
            out.append((-neg, (j, i)))
    return out


def read(rgb):
    red, green, blue = rgb.transpose(2, 0, 1).astype('f')
    z = green - .5*(red+blue)
    results = {}
    for k in range(1, 9):
        p = np.pad(z, 1, mode='edge')
        a = (p[:, :-2] + 2*p[:, 1:-1] + p[:, 2:])*.25
        z = (a[:-2] + 2*a[1:-1] + a[2:])*.25
        if k in (1, 8):
            results['fine' if k == 1 else 'broad'] = peaks(z)
    return results


def assign(refs, calls):
    """At most two references. Return one prediction index or None per reference."""
    edges = [[(None, 0.)] + [(i, math.dist(r, p)) for i, p in enumerate(calls)
                            if math.dist(r, p) < 6] for r in refs]
    best, result = (1, 0.), None
    for match in itertools.product(*edges):
        used = [i for i, _ in match if i is not None]
        key = -len(used), sum(d for _, d in match)
        if len(set(used)) == len(used) and key < best:
            best, result = key, tuple(i for i, _ in match)
    return result


def score(refs, calls):
    k, n = len(refs), len(calls)
    used = set(assign(refs, calls)) - {None}
    m = len(used)
    exact = k == m == n
    near = sum(i not in used and any(math.dist(p, r) < 6 for r in refs)
               for i, p in enumerate(calls))
    data = Counter(images=1, references=k, predictions=n, matches=m,
                   missed=k-m, extras=n-m, near_extras=near,
                   exact=int(exact), abstain=int(n == 0))
    if k == 2:
        data.update(one=int(n == 1), merge=int(n == 1 and all(
            math.dist(calls[0], r) < 6 for r in refs)), other=int(n >= 2 and not exact),
            spacing_abs_sum=abs(math.dist(*refs)-math.dist(*calls)) if exact else 0.)
    else:
        data.update(split=int(n >= 2), other=int(n == 1 and not exact))
    return data


def candidates(seeds, hashes):
    for seed in seeds:
        seen = set()
        for fingerprint, cell, refs, pixels in layout(seed):
            if not seen:
                assert fingerprint not in hashes.values()
                hashes[seed] = fingerprint
            assert hashes[seed] == fingerprint and (cell, len(refs)) not in seen
            seen.add((cell, len(refs)))
            yield seed, cell, refs, read(pixels)
        assert len(seen) == 48


def select(grid):
    return {r: max(CUTS, key=lambda c: (grid[r][c], c)) for r in RULES}


def run():
    assert len(set(CHECK) | set(DEV) | set(TEST)) == len(CHECK)+len(DEV)+len(TEST)
    meta = dict(study='AP1', python=platform.python_version(), numpy=np.__version__,
                machine=platform.machine(), script=digest(Path(__file__).read_bytes()),
                plan=digest((ROOT/'reports/annular-points-plan.md').read_bytes()))
    print(meta, file=sys.stderr, flush=True)
    hashes = {}
    grid = {r: dict.fromkeys(CUTS, 0) for r in RULES}
    for _, _, refs, outputs in candidates(DEV, hashes):
        for r, points in outputs.items():
            for cut in CUTS:
                calls = [p for strength, p in points if strength >= cut]
                if len(calls) == len(refs) and None not in assign(refs, calls):
                    grid[r][cut] += 1
    cuts = select(grid)
    print('Frozen development cutoffs', cuts, file=sys.stderr, flush=True)

    cells, totals = defaultdict(Counter), defaultdict(Counter)
    close = np.zeros((len(TEST), len(RULES)), dtype=int)
    for seed, cell, refs, outputs in candidates(TEST, hashes):
        kind = 'pair' if len(refs) == 2 else 'single'
        for i, r in enumerate(RULES):
            counts = score(refs, [p for strength, p in outputs[r] if strength >= cuts[r]])
            cells[cell+(r, kind)].update(counts)
            totals[r, kind].update(counts)
            if kind == 'pair' and cell[0] in GAPS[:2]:
                close[seed-TEST.start, i] += counts['exact']
    assert len(cells) == 96 and all(row['images'] == 40 for row in cells.values())
    assert len(hashes) == len(DEV)+len(TEST)
    summary = {}
    for r in RULES:
        rates = {g: sum(cells[g, l, c, r, 'pair']['exact'] for l in LIGHTS for c in COVERS)
                 for g in GAPS}
        summary[r] = dict(pair=totals[r, 'pair'], single=totals[r, 'single'],
                          exact_by_gap=rates, passes=min(rates[5], rates[9]) >= 192
                          and totals[r, 'single']['split'] <= 48)
    diff = (close[:, 0]-close[:, 1])/12
    boot = np.random.default_rng(760300).choice(diff, (5000, len(diff))).mean(axis=1)
    return dict(meta=meta, noise_sha256=hashes, dev_images=48*len(DEV), dev_exact=grid,
                cutoffs=cuts, summary=summary, close_exact_per_layout=close.tolist(),
                difference_pp=100*float(diff.mean()),
                interval_pp=(100*np.quantile(boot, [.025, .975])).tolist(),
                cells=[dict(gap=g, light=l, cover=c, reader=r, kind=k, **row)
                       for (g, l, c, r, k), row in sorted(cells.items())])


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, allow_nan=False))
