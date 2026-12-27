"""SC1. Exact split counts for hypothetical label supports, without trajectories."""
import csv
import hashlib
import io
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'reports/sling-clusters-input.csv'
PLAN = ROOT / 'reports/sling-clusters-plan.md'
INPUT_SHA = 'bb1f1586fde7fb38ad1c3888d771500941567714312ccadbf1e18ab7138f0490'
PLAN_SHA = '5745e674789a5d0a420edd6beb2c629c8377f342f31e8b1a452effd415ba2a53'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_counts(data):
    if digest(data) != INPUT_SHA:
        raise ValueError('Unexpected SC1 input')
    return {r['signal']: tuple(int(r[key]) for key in
            ('expert_n', 'novice_n', 'expert_clusters', 'novice_clusters'))
            for r in csv.DictReader(io.StringIO(data.decode('ascii')))}


def support_sizes(n, labels, budget, mode):
    """Return contributor counts, one per label, summing to n * budget."""
    if not 1 <= budget <= labels <= n * budget or n < 2 or n % 2:
        raise ValueError('Infeasible balanced design')
    if mode == 'spread':
        base, extra = divmod(n * budget, labels)
        return [base + 1] * extra + [base] * (labels - extra)
    if mode == 'concentrated':
        extra = n * budget - labels
        return [1 + min(n-1, max(0, extra-i*(n-1))) for i in range(labels)]
    raise ValueError('Unknown allocation')


def witness(n, sizes):
    """Cyclic slots realize each margin without repeating a label within a row."""
    if not sizes or n < 2 or sum(sizes) % n or any(d < 1 or d > n for d in sizes):
        raise ValueError('Invalid supports')
    rows = [set() for _ in range(n)]
    slot = 0
    for label, count in enumerate(sizes):
        for _ in range(count):
            rows[slot % n].add(label)
            slot += 1
    if any(len(row) != slot // n for row in rows):
        raise ValueError('Unequal distinct label budgets')
    return rows


def split_histogram(rows):
    """Select the half containing slot zero once per complementary pair."""
    n = len(rows)
    if n < 2 or n % 2:
        raise ValueError('Need two equal groups')
    rows = [set(row) for row in rows]  # repeated observations count once
    hist = Counter()
    for rest in combinations(range(1, n), n//2-1):
        chosen = {0, *rest}
        a, b = set(), set()
        for i, row in enumerate(rows):
            (a if i in chosen else b).update(row)
        hist[len(a & b)] += 1
    return hist


def crossing(n, support):
    """Probability a fixed label occurs in both equal halves."""
    if n < 2 or n % 2 or not 1 <= support <= n:
        raise ValueError('Invalid label support')
    return 1 - Fraction(2 * comb(n-support, n//2), comb(n, n//2))


def evaluate(n, sizes):
    hist = split_histogram(witness(n, sizes))
    splits = sum(hist.values())
    observed = Fraction(sum(k * v for k, v in hist.items()), splits)
    if 2 * splits != comb(n, n//2) or observed != sum(crossing(n, d) for d in sizes):
        raise ValueError('Enumeration disagrees with exact expectation')
    return dict(labels_by_support=dict(sorted(Counter(sizes).items())),
                splits_by_shared_count=dict(sorted(hist.items())),
                mean_shared_exact=str(observed), mean_shared=round(float(observed), 8))


def audit():
    if digest(PLAN.read_bytes()) != PLAN_SHA:
        raise ValueError('SC1 design changed')
    results = {}
    for signal, (experts, n, expert_k, k) in read_counts(INPUT.read_bytes()).items():
        if n != 2 * experts:
            raise ValueError('Expert count must equal half the novice count')
        scenarios = {}
        for budget in (2, 3):
            scenarios[budget] = {mode: evaluate(n, support_sizes(n, k, budget, mode))
                                 for mode in ('concentrated', 'spread')}
        results[signal] = dict(expert_clusters=expert_k, novice_clusters=k,
                               novice_half_mean_floor=k/2, floor_gap=k/2-expert_k,
                               exceeds_expert_total=k > 2 * expert_k,
                               unordered_splits=comb(n, experts)//2, scenarios=scenarios)
    return dict(study='SC1', source='https://pubmed.ncbi.nlm.nih.gov/41627304/',
                scope='Published totals and hypothetical fixed-label allocations only',
                input_sha256=INPUT_SHA, plan_sha256=PLAN_SHA,
                code_sha256=digest(Path(__file__).read_bytes()), signals=results)


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
