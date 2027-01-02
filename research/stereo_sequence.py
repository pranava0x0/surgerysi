"""Explore whether five ordered windows can support a shared lag."""
import argparse
import hashlib
from itertools import permutations
import json
from pathlib import Path

import numpy as np

from stereo_match import ROOT, INDICES, LAGS, SHIFTS, correlations, motion, peak, train

ORDERS = np.array(list(permutations(range(5))))
WRONG = np.all(ORDERS != np.arange(5), axis=1)


def rank_orders(predictions, images, shift):
    # Every order uses each trace once and has its own best common lag.
    scores = np.array([[correlations(x[INDICES], y[INDICES+LAGS[:, None]-shift])
                        for x in predictions] for y in images])
    if scores.shape != (5, 5, len(LAGS)) or not np.isfinite(scores).all():
        raise ValueError('Invalid input for sequence ranking')
    joint = scores[np.arange(5), ORDERS].mean(axis=1)
    values = joint.max(axis=1)
    ranks = (values[:, None] >= values).sum(axis=0)
    return dict(rank=int(ranks[0]), lag=int(LAGS[peak(joint[0], LAGS)]),
                false=int((ranks[WRONG] <= 6).sum()), scores=values.round(9).tolist())


def sequence(data):
    prior = json.loads((ROOT/'reports/stereo-delay.json').read_text())
    if any(data[key] != prior[key] for key in ('revision', 'ranges')):
        raise ValueError('Unexpected extraction')
    mean, scale, w, intercept = train(data['windows']['A'])
    pairs = [motion(row) for row in data['windows']['B']]
    images = np.stack([y for _, y in pairs]).reshape(2, 5, -1)
    x = np.stack([x for x, _ in pairs]).reshape(2, 5, 99, -1)
    ridge = np.einsum('...j,j->...', (x-mean)/scale, w)+intercept
    halves = []
    for i, y in enumerate(images):
        rows = []
        for d in SHIFTS:
            rows.append(dict(shift=d, order=rank_orders(ridge[i], y, d),
                             opposite=rank_orders(ridge[1-i], y, d),
                             reverse=rank_orders(ridge[i, :, ::-1], y, d),
                             plain=rank_orders(x[i].sum(-1), y, d)['lag']))
        halves.append(rows)
    return dict(protocol=hashlib.sha256((ROOT/'reports/stereo-sequence-plan.md').read_bytes()).hexdigest(),
                halves=halves)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('features', type=Path)
    out = sequence(json.loads(parser.parse_args().features.read_text()))
    (ROOT/'reports/stereo-sequence.json').write_text(json.dumps(out, separators=(',', ':'), allow_nan=False)+'\n')
