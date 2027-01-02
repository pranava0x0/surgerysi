"""Test whether a center reference can reject spatially varying camera errors."""
import hashlib
import json

import numpy as np

from stereo_geometry import F, project, surface
from stereo_match import ROOT, decide, profile

SEEDS = dict(ring=74100000, ports=74200000)
CASES = ('translation', 'shear', 'curved', 'blind', 'local')
RULES = ('raw', 'one', 'two', 'three')
T = np.arange(8, 120)


def warp(case, col, local=0):
    """Vertical shift at a normalized column. Local affects the target only."""
    base = np.linspace(-1, 1, len(T))+1.5*(T >= 60)
    if case == 'translation':
        return base
    shear = base+4*np.sin(.13*T)*col
    if case == 'curved':
        return shear+2*np.cos(.21*T)*(1-col**2)
    if case == 'blind':
        return shear+5*np.cos(.21*T)*col*(1-col**2)
    if case == 'local':
        return shear+local
    if case != 'shear':
        raise ValueError(case)
    return shear


def observe(kind, seed, case, sync):
    p = surface(kind, seed, 'bend')[:, 0]
    v = F*p[:, 1]/p[:, 2]
    d = 0 if sync else (4 if seed % 2 == 0 else -4)
    alternative = -d if d else (4 if seed % 2 == 0 else -4)
    column = project(p[T-d], 1)/80
    error = np.random.default_rng(seed+20000).normal(0, .18, (9, len(T)))
    left = v[T]+error[0]
    shift = warp(case, column, v[T-alternative]-v[T-d])
    right = v[T-d]+shift+error[1]
    measured = column+error[2]/80
    marks = np.array([warp(case, c) for c in (-1, 1, 0)])+error[3:6]-error[6:9]
    return d, left, right, measured, marks


def estimate(left, right, col, marks):
    a, b, center = marks
    correction = a+(b-a)*(col+1)/2
    residual = float(np.sqrt(np.mean((center-(a+b)/2)**2)))
    raw, one, two = [decide(profile(left, right-c)[0]) for c in (0, a, correction)]
    if np.any(np.abs(col) > 1):
        two = None
    return dict(raw=raw, one=one, two=two,
                three=two if residual <= .65 else None, check=round(residual, 6))


def run():
    out = {}
    for kind, first in SEEDS.items():
        out[kind] = {}
        for case in CASES:
            for sync in (False, True):
                rows = []
                for i in range(64):
                    d, *signals = observe(kind, first+i, case, sync)
                    rows.append(dict(truth=d, **estimate(*signals)))
                counts = {}
                for rule in RULES:
                    exact = sum(r[rule] == r['truth'] for r in rows)
                    held = sum(r[rule] is None for r in rows)
                    counts[rule] = dict(exact=exact, withheld=held, wrong=64-exact-held)
                out[kind][case+('_sync' if sync else '')] = dict(counts=counts, rows=rows)
    return dict(protocol=hashlib.sha256((ROOT/'reports/stereo-shear-plan.md').read_bytes()).hexdigest(),
                surfaces=out)


if __name__ == '__main__':
    (ROOT/'reports/stereo-shear.json').write_text(json.dumps(run(), separators=(',', ':'), allow_nan=False)+'\n')
