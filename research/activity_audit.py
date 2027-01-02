"""Boundary and within-group localization audit of the frozen simulation reader."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import activity as a


def rotations(labels, calls):
    hist = np.array([1], dtype=np.int64)
    for y, z in zip(labels.reshape(-1, 3), calls.reshape(-1, 3)):
        hits = [int(((y != 0) & (y == np.roll(z, i))).sum()) for i in range(3)]
        hist = np.convolve(hist, np.bincount(hits))
    native = int(((labels != 0) & (labels == calls)).sum())
    return dict(histogram=hist.tolist(), total=int(hist.sum()), at_least=int(hist[native:].sum()))


def audit(activity, eyes, model, offset):
    starts = range(offset, 67, 33)
    x = np.stack([g[t:t+33] for g in activity for t in starts])
    y = np.stack([g[t:t+33].T for g in eyes for t in starts])
    actual = a.label(a.change(x))
    rows = {}
    for rule, reader, gate in [('unit', {'slope': 1.}, False), ('sim', model, False),
                               ('sim_gate', model, True)]:
        guesses, _ = a.decide(reader, y, gate)
        rows[rule] = dict(stats=a.summarize(actual, guesses), guesses=guesses.tolist())
        if offset == 0:
            rows[rule]['rotations'] = rotations(actual, guesses)
    ends = x.reshape(len(x), 3, 11).mean(2)[:, [0, 2]]
    return dict(actual=actual.tolist(), means=ends.round(6).tolist(), rows=rows)


def run(source, saved):
    a.recorded(source)
    model = saved['weights']['sim']['net']
    out = dict(protocol=sha256((a.REPORT/'activity-audit-plan.md').read_bytes()).hexdigest(),
               parent=sha256(a.encode(saved).encode()).hexdigest(), results={})
    for key, windows in source['windows'].items():
        x = np.array([w['joints'] for w in windows])/np.array(saved['scale'])
        eyes = np.array([w['eyes'] for w in windows])
        out['results'][key] = {str(t): audit(x.mean(2), eyes, model, t) for t in (0, 16)}
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('features', type=Path)
    saved = json.loads((a.REPORT/'activity.json').read_text())
    output = run(json.loads(parser.parse_args().features.read_text()), saved)
    (a.REPORT/'activity-audit.json').write_text(a.encode(output)+'\n')
