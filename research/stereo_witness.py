"""Compare two independently observed moving marks after camera correction."""
import hashlib
import json

import numpy as np

from stereo_geometry import F, project, surface
from stereo_match import ROOT, compact, profile
from stereo_shear import T, estimate, observe, warp

SEEDS = dict(ring=75100000, ports=75200000)
CASES = ('clean', 'target', 'shared', 'missing')


def agree(first, second):
    return first if first is not None and first == second else None


def cost(x, y, col, marks):
    a, b, _ = marks
    return compact(profile(x, y-(a+(b-a)*(col+1)/2))[0])


def trial(kind, seed, case, sync, demo=False):
    if case not in CASES:
        raise ValueError(case)
    field = 'local' if case in ('target', 'shared') else 'shear'
    d, x, y, col, marks = observe(kind, seed, field, sync)
    first = estimate(x, y, col, marks)['three']
    p = surface(kind, seed, 'bend')[:, 18]
    v = F*p[:, 1]/p[:, 2]
    u = project(p[T-d], 1)/80
    errors = np.random.default_rng(seed+30000).normal(0, .18, (3, len(T)))
    a = v[T]+errors[0]
    other = -d if d else (4 if seed % 2 == 0 else -4)
    shift = warp('local' if case == 'shared' else 'shear', u, v[T-other]-v[T-d])
    b = v[T-d]+shift+errors[1]
    c = u+errors[2]/80
    if case == 'missing':
        b[:] = np.nan
    second = estimate(a, b, c, marks)['three']
    row = dict(truth=d, target=first, witness=second, joint=agree(first, second))
    if demo:
        row.update(first=cost(x, y, col, marks), second=cost(a, b, c, marks))
    return row


def run():
    surfaces = {}
    for kind, seed in SEEDS.items():
        surfaces[kind] = {}
        for case in CASES:
            for sync in [False, True]:
                key = case+('_sync' if sync else '')
                rows = [trial(kind, seed+i, case, sync, i == 0) for i in range(64)]
                counts = {}
                for rule in ('target', 'witness', 'joint'):
                    exact = sum(r[rule] == r['truth'] for r in rows)
                    held = sum(r[rule] is None for r in rows)
                    counts[rule] = dict(exact=exact, withheld=held, wrong=64-exact-held)
                surfaces[kind][key] = dict(counts=counts, rows=rows)
    return dict(protocol=hashlib.sha256((ROOT/'reports/stereo-witness-plan.md').read_bytes()).hexdigest(),
                surfaces=surfaces)


def browser(result):
    data = {kind: {k: dict(example=g['rows'][0], counts=g['counts']) for k, g in cases.items()}
            for kind, cases in result['surfaces'].items()}
    return 'window.stereoWitness='+json.dumps(data, separators=(',', ':'), allow_nan=False)+';\n'


if __name__ == '__main__':
    out = run()
    (ROOT/'reports/stereo-witness.json').write_text(json.dumps(out, separators=(',', ':'), allow_nan=False)+'\n')
    (ROOT/'docs/stereo-witness-data.js').write_text(browser(out))
