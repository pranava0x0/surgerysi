"""Uncoded brightness as an independent timing check on two moving marks."""
import hashlib
import json

import numpy as np

from stereo_match import GLAGS, ROOT, compact, profile
from stereo_shear import T
from stereo_witness import agree, trial

SEEDS = dict(ring=76100000, ports=76200000)
CASES = ('clean', 'geometry', 'unrelated', 'repeat', 'light', 'both')


def observe(seed, d, case):
    rng = np.random.default_rng(seed+40000)
    source, other = rng.uniform(-1, 1, (2, 128))
    if case == 'repeat':
        source = np.tile(source[:8], 16)
    target = other if case == 'unrelated' else source
    light_lag = -d if case in ('light', 'both') else d
    a = source[T]+rng.normal(0, .14, len(T))
    b = .7*target[T-light_lag]+.4+rng.normal(0, .14, len(T))
    a[rng.choice(len(T), 5, replace=False)] = np.nan
    start = rng.integers(12, 87)
    b[start:start+10] = np.nan
    return a, b


def read(a, b):
    _, scores = profile(a, b)
    if scores is None:
        return None, None
    second, best = np.sort(scores)[-2:]
    choice = None
    if best >= .65 and best-second >= .20:
        choice = int(GLAGS[scores.argmax()])
    return choice, scores


def evaluate(kind, case):
    rows = []
    for i in range(64):
        seed = SEEDS[kind]+i
        fault = 'shared' if case in ('geometry', 'both') else 'clean'
        motion = trial(kind, seed, fault, False)
        d, marks = motion['truth'], motion['joint']
        a, b = observe(seed, d, case)
        light, scores = read(a, b)
        row = dict(truth=d, marks=marks, light=light, joint=agree(marks, light))
        if i == 0:
            row.update(left=compact(a), right=compact(b), scores=compact(scores))
        rows.append(row)
    counts = {}
    for rule in ('marks', 'light', 'joint'):
        exact = sum(r[rule] == r['truth'] for r in rows)
        held = sum(r[rule] is None for r in rows)
        counts[rule] = dict(exact=exact, withheld=held, wrong=64-exact-held)
    return dict(counts=counts, rows=rows)


def run():
    return dict(protocol=hashlib.sha256((ROOT/'reports/stereo-light-plan.md').read_bytes()).hexdigest(),
                surfaces={k: {c: evaluate(k, c) for c in CASES} for k in SEEDS})


def browser(result):
    data = {kind: {k: dict(example=g['rows'][0], counts=g['counts']) for k, g in cases.items()}
            for kind, cases in result['surfaces'].items()}
    return 'window.stereoLight='+json.dumps(data, separators=(',', ':'), allow_nan=False)+';\n'


if __name__ == '__main__':
    out = run()
    (ROOT/'docs/stereo-light-data.js').write_text(browser(out))
    (ROOT/'reports/stereo-light.json').write_text(json.dumps(out, separators=(',', ':'), allow_nan=False)+'\n')
