"""Offline CRCD delay recovery. Only release aggregate motion and lag estimates."""
import argparse
import json
from pathlib import Path

import numpy as np
from crcd_motion import REV
from paired_anchor import fit, convert

ROOT = Path(__file__).resolve().parents[1]
METHODS = ('zero', 'correlation', 'peak', 'ridge')
SHIFTS = (-4, -2, 0, 2, 4)
CENTER = np.arange(14, 74)


def motion(window):
    return np.array(window['joints']), np.mean(window['eyes'], axis=1)


def train(windows):
    x, y = (np.concatenate(col) for col in zip(*(motion(w) for w in windows)))
    mean, scale = x.mean(0), x.std(0)
    scale[scale == 0] = 1.
    z = (x-mean)/scale
    weight = np.linalg.solve(np.einsum("ij,ik->jk", z, z)+20*np.eye(z.shape[1]), np.einsum("ij,i->j", z, y-y.mean()))
    return mean, scale, weight, y.mean()


def valid(a):
    return np.all(np.isfinite(a)) and np.ptp(a) > 0


def lag(x, y, indices, radius=8):
    """Positive when y follows x. Use identical support at each candidate lag."""
    a = x[indices]
    b = np.stack([y[indices+d] for d in range(-radius, radius+1)])
    keep = np.isfinite(a) & np.isfinite(b).all(axis=0)
    if keep.sum() < len(indices)/2 or not valid(a[keep]):
        return None
    a, b = a[keep], b[:, keep]
    a, b = a-a.mean(), b-b.mean(1, keepdims=True)
    norm = np.linalg.norm(b, axis=1)*np.linalg.norm(a)
    if not np.all(norm > 0):
        return None
    scores = np.einsum("ij,j->i", b, a)/norm
    return min(range(-radius, radius+1), key=lambda d: (-scores[d+radius], abs(d), d))


def read(joints, eyes, model):
    x = joints.sum(axis=1)
    if not valid(x) or not valid(eyes):
        return dict.fromkeys(METHODS)
    mean, scale, weight, intercept = model
    estimate = np.einsum("ij,j->i", (joints-mean)/scale, weight)+intercept
    pairs = [(int(i[x[i].argmax()]), int(i[eyes[i].argmax()])) for i in np.split(CENTER, 4)]
    center = CENTER.mean()
    return dict(zero=0, correlation=lag(x, eyes, CENTER),
                peak=round(float(convert(center, fit(pairs)['median'])-center), 6),
                ridge=lag(estimate, eyes, CENTER))


def evaluate(window, model):
    x, y = motion(window)
    # Crop actual samples from the source. No wrap or padding in any candidate.
    readings = [read(x[5:-5], y[5-d:len(y)-5-d], model) for d in SHIFTS]
    controls = [read(x, np.where(np.arange(len(y)) == 41, np.nan, y), model),
                read(x, y*0, model), read(x*0, y, model)]
    if any(v is not None for row in controls for v in row.values()):
        raise ValueError('failed rejection control')
    return dict(ms=window['ms'], mean_image=round(float(y.mean()), 6),
                mean_joint_sum=round(float(x.sum(1).mean()), 8), estimates=readings)


def summarize(rows, method):
    trials = []
    for row in rows:
        native = row['estimates'][2][method]
        for d, result in zip(SHIFTS, row['estimates']):
            pred = result[method]
            if native is None or pred is None:
                continue
            trials.append((d, abs(pred-native-d), abs(pred-d)))
    moved = [r for r in trials if r[0]]
    return dict(issued=len(trials), recovered=sum(err <= 1 for _, err, _ in moved),
                by_shift=[sum(err <= 1 for d, err, _ in trials if d == s) for s in SHIFTS],
                raw_hits=sum(raw <= 1 for _, _, raw in moved),
                change_mae=round(sum(e for _, e, _ in moved)/len(moved), 4) if moved else None)


def identify(windows, model):
    """Rank candidate joint windows for each unshifted test image window."""
    mean, scale, weight, intercept = model
    features = [motion(w) for w in windows]
    forecasts = [np.einsum("ij,j->i", (x-mean)/scale, weight)+intercept for x, _ in features]
    results = {}
    for name, predictions in [('correlation', [x.sum(1) for x, _ in features]), ('ridge', forecasts)]:
        matrix, ranks = [], []
        for i, (_, image) in enumerate(features):
            row = []
            y = image[5:-5]
            for prediction in predictions:
                x = prediction[5:-5]
                d = lag(x, y, CENTER)
                if d is None:
                    raise ValueError('missing candidate for motion ranking')
                a, b = x[CENTER], y[CENTER+d]
                a, b = a-a.mean(), b-b.mean()
                row.append(float(np.dot(a, b)/(np.linalg.norm(a)*np.linalg.norm(b))))
            ranks.append(sum(v >= row[i] for v in row))
            matrix.append([round(v, 8) for v in row])
        results[name] = dict(scores=matrix, ranks=ranks, first=ranks.count(1))
    return results


def run(data):
    if data['revision'] != REV or len(data['ranges']) != 22:
        raise ValueError('unexpected source')
    a, b = (data['windows'][key] for key in 'AB')
    if len(a) != 10 or len(b) != 10:
        raise ValueError('expected ten windows per partition')
    model = train(a)
    rows = [evaluate(w, model) for w in b]
    # Cyclic reassignments preserve the marginal motion traces and break correspondence.
    mismatch = []
    for offset in range(1, len(b)):
        wrong = [evaluate(dict(w, joints=b[(i+offset) % len(b)]['joints']), model)
                 for i, w in enumerate(b)]
        mismatch.append({m: summarize(wrong, m) for m in METHODS})
    return dict(identification=identify(b, model), mismatch=mismatch, revision=REV, ranges=data['ranges'], train_ms=[r['ms'] for r in a],
                weights=np.round(model[2], 8).tolist(), test=rows,
                summary={m: summarize(rows, m) for m in METHODS})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('features', type=Path)
    results = run(json.loads(parser.parse_args().features.read_text()))
    print(json.dumps(results['summary'], indent=2))
    (ROOT/'reports/stereo-delay.json').write_text(json.dumps(results, indent=2, allow_nan=False)+'\n')
