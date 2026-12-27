"""MT1. Offline sensitivity of the four printed columns in Sharan et al., Table IV."""
import csv
import hashlib
import io
import json
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'reports/mitral-transfer-input.csv'
DIGEST = '3f7750a9905e264f2f7069b3589d35156971ead29546b510a6a1755ac682f492'
MODELS = ('real', 'cycle', 'v1', 'v2')
COLS = ('f1', 'f2', 'f3', 'f4')
HALF = Q(1, 20000)  # half the last printed place on the unit scale
METRICS = {'F0.5': Q(1, 2), 'F1': Q(1), 'F2': Q(2)}


def score(p, r, beta):
    if not (0 < p <= 1 and 0 < r <= 1 and beta > 0):
        raise ValueError('Expected positive precision, recall and weight')
    return (1 + beta**2) * p * r / (beta**2 * p + r)


def read(raw):
    table = {m: {} for m in MODELS}
    rows = csv.reader(io.StringIO(raw.decode('ascii')))
    if next(rows, []) != ['training', 'column', 'ppv_pct', 'tpr_pct', 'f1']:
        raise ValueError('Unexpected Table IV fields')
    for model, col, precision, recall, f1 in rows:
        if model not in MODELS or col not in COLS or col in table[model]:
            raise ValueError('Invalid or duplicate column')
        p, r, f = Q(precision)/100, Q(recall)/100, Q(f1)
        # The intervals implied by independently rounded P, R and F1 must intersect.
        if not (score(p-HALF, r-HALF, 1)-HALF <= f <= score(p+HALF, r+HALF, 1)+HALF):
            raise ValueError('F1 incompatible with precision and recall')
        table[model][col] = (p, r, f)
    if any(set(row) != set(COLS) for row in table.values()):
        raise ValueError('Missing Table IV column')
    return table


def cell(values, beta, offset=0):
    p, r, f = values
    # Preserve printed F1. Derive other weights from precision and recall.
    return f + offset if beta == 1 else score(p+offset, r+offset, beta)


def dec(value):
    return round(float(value), 9)


def contrast(a, b, beta):
    diffs = [cell(a[k], beta) - cell(b[k], beta) for k in COLS]
    bounds = [mean(cell(a[k], beta, h) - cell(b[k], beta, -h) for k in COLS)
              for h in (-HALF, HALF)]
    return dict(mean=dec(mean(diffs)), rounding_bounds=list(map(dec, bounds)),
                by_column=list(map(dec, diffs)),
                omit_each=[dec(mean(diffs[:i]+diffs[i+1:])) for i in range(len(COLS))])


def audit(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Table IV input digest changed')
    rows = read(raw)
    metrics = {}
    for name, beta in METRICS.items():
        means = {m: dec(mean(cell(row[k], beta) for k in COLS)) for m, row in rows.items()}
        comparisons = {m + '_minus_real': contrast(rows[m], rows['real'], beta)
                       for m in MODELS[1:]}
        comparisons['v2_minus_v1'] = contrast(rows['v2'], rows['v1'], beta)
        metrics[name] = dict(means=means, comparisons=comparisons)
    return dict(study='MT1', table='https://arxiv.org/pdf/2107.06941v2#page=9',
                input_sha256=DIGEST, columns=COLS, metrics=metrics)


if __name__ == '__main__':
    print(json.dumps(audit(INPUT.read_bytes()), indent=2))
