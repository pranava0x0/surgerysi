"""Can we recover target training labels by swapping auxiliary validation IDs?

Run from the repo with Python 3.9+ and the sibling overlap.py metadata reader.
Only the pinned public split metadata is fetched. No footage or model is loaded.
"""
import argparse
import csv
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

from overlap import SPLITS, check_matrix, purge, read_partitions

TARGET = 'D008'
AUX = ('D007', 'D009')
DATA = Path(__file__).resolve().parents[1] / 'data'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def union(pool, role):
    return set().union(*(part[role] for part in pool.values()))


def single_source(pool, source, role):
    """Videos with just one retained source for this role."""
    return pool[source][role].difference(*(part[role] for k, part in pool.items() if k != source))


def collisions(pool):
    roles = [union(pool, s) for s in SPLITS]
    return set().union(*(a & b for a, b in combinations(roles, 2)))


def verify(pool, baseline, changed):
    require(not collisions(changed), 'Cross-role collision')
    for key, new in changed.items():
        old = baseline[key]
        require(new['test'] == pool[key]['test'], 'Test set changed')
        require(len(new['val']) == len(old['val']), 'Validation count changed')
        if key in AUX:
            require(new['train'] | new['val'] == old['train'] | old['val'],
                    'Changed auxiliary development pool')
        else:
            require(new['val'] == old['val'], 'Changed target validation')
            require(new['train'] == pool[TARGET]['train'] - union(pool, 'test'),
                    'Did not reach the target ceiling')
    for role in SPLITS:
        require(len(union(changed, role)) == len(union(baseline, role)), 'Unique count changed')


def swap(pool):
    """Maximize retained original T50 train IDs. Auxiliary roles may change."""
    baseline = purge(pool)
    changed = {k: {s: ids.copy() for s, ids in part.items()} for k, part in baseline.items()}
    target_train = pool[TARGET]['train']
    swaps = {}
    blind_gain = Fraction(0)
    for source in AUX:
        eligible = single_source(baseline, source, 'val')
        hits = eligible & target_train
        donors = single_source(baseline, source, 'train')
        n = len(hits)
        require(len(donors) >= n, 'Insufficient replacement videos')
        # Pick the lowest IDs for reproducibility. This is a count test only.
        replacement = set(sorted(donors)[:n])
        changed[source]['val'] = (baseline[source]['val'] - hits) | replacement
        changed[source]['train'] = (baseline[source]['train'] - replacement) | hits
        changed[TARGET]['train'].update(hits)
        swaps[source] = n
        if eligible:
            # Uniformly choose n of the eligible IDs instead of targeting training conflicts.
            blind_gain += Fraction(n * len(hits), len(eligible))
    verify(pool, baseline, changed)
    return baseline, changed, swaps, blind_gain


def fixture():
    # 1 is recoverable, 2 is a locked test, 3 is an auxiliary-only replacement.
    pool = dict(D007=dict(train={3}, val={1, 8}, test={2}),
                D008=dict(train={1, 2, 4}, val={5}, test={6}),
                D009=dict(train={4}, val=set(), test={7}))
    before, after, swaps, blind = swap(pool)
    require(before[TARGET]['train'] == {4} and after[TARGET]['train'] == {1, 4},
            'Synthetic recovery failed')
    require(after['D007']['val'] == {3, 8} and swaps['D007'] == 1 and blind == Fraction(1, 2),
            'Synthetic control failed')
    # If 3 is shared in training, moving it alone would cause leakage. Reject this case.
    pool['D009']['train'].add(3)
    try:
        swap(pool)
    except ValueError as exc:
        if str(exc) == 'Insufficient replacement videos':
            return
        raise
    raise ValueError('Accepted unsafe replacement')


def run():
    fixed, variants = read_partitions()
    check_matrix(fixed)
    with (DATA / 'overlap_stress.csv').open(newline='') as f:
        previous = {(r['variant'], r['test_dataset']): tuple(int(r[s + '_n']) for s in SPLITS)
                    for r in csv.DictReader(f) if r['scenario'] == 'fold_purge'}
    recovered = set()
    for fold in range(1, 6):
        key = f'cv{fold}'
        pool = dict(fixed, D008=variants[key])
        before, after, swaps, blind = swap(pool)
        for source, part in before.items():
            require(tuple(len(part[s]) for s in SPLITS) == previous[key, source],
                    'Prior exclusion counts changed')
        train = pool[TARGET]['train']
        recovered.update(after[TARGET]['train'] - before[TARGET]['train'])
        yield dict(fold=fold, original_t50_train=len(train),
                   excluded_by_tests=len(train & union(pool, 'test')),
                   purged_t50_train=len(before[TARGET]['train']),
                   swapped_t50_train=len(after[TARGET]['train']),
                   c80_swaps=swaps['D007'], endoscapes_swaps=swaps['D009'],
                   expected_gain_random=f'{float(blind):.6f}',
                   c80_train=len(after['D007']['train']), endoscapes_train=len(after['D009']['train']),
                   c80_val=len(after['D007']['val']), t50_val=len(after[TARGET]['val']),
                   endoscapes_val=len(after['D009']['val']),
                   unique_train=len(union(after, 'train')), unique_val=len(union(after, 'val')),
                   unique_test=len(union(after, 'test')), cross_role_ids=len(collisions(after)),
                   cumulative_distinct_recovered=len(recovered), source_ids='S124;S125')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture', action='store_true', help='Run the synthetic checks offline only')
    args = parser.parse_args()
    fixture()
    if args.fixture:
        print('Synthetic recovery and rejection checks passed')
    else:
        rows = list(run())
        writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
