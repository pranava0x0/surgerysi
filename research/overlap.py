"""Recompute split exposure using only pinned public metadata. No videos or imports of remote code."""
import ast
import csv
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://raw.githubusercontent.com/CAMMA-public/'
META = 'camma_dataset_overlaps/8347b9f4cb02ebe739747903e6eada272ee9d25e/resources/'
LOADER = 'cholect50/354020eb217086a07be4b225d803c7fea7760b7a/dataloader_pth.py'
SPLITS = ('train','val','test')

def fetch(path):
    with urlopen(BASE + path, timeout=25) as response:
        return response.read()

def validate(partition, sizes):
    if set(partition) != set(SPLITS) or tuple(len(partition[s]) for s in SPLITS) != sizes:
        raise ValueError('Unexpected split size')
    if len(set.union(*partition.values())) != sum(sizes):
        raise ValueError('Duplicate video within partition')

def read_partitions():
    mapping = json.loads(fetch(META + 'mapping_to_endoscapes.json'))
    def convert(ids):
        return {mapping[str(k)] for k in ids}
    sets = {}
    for key,name,sizes in [('D007','Cholec80',(40,8,32)), ('D008','CholecT50',(35,5,10)),
                           ('D009','Endoscapes',(120,41,40))]:
        raw = json.loads(fetch(META + name + '_splits.json'))
        make_set = set if key == 'D009' else convert
        sets[key] = {s:make_set(v) for s,v in raw.items()}
        validate(sets[key],sizes)
    # Parse the constant table only. Follow the pinned loader's ordering and final-five validation rule.
    tree = ast.parse(fetch(LOADER))
    tables = [v for node in ast.walk(tree) if isinstance(node,ast.Dict)
              for k,v in zip(node.keys,node.values) if isinstance(k,ast.Constant)
              and k.value == 'cholect50-crossval' and isinstance(v,ast.Dict)]
    table, = tables
    folds = ast.literal_eval(table)
    if list(folds) != [1,2,3,4,5]:
        raise ValueError('Unexpected fold order')
    variants = {'fixed':sets['D008']}
    for k,held in folds.items():
        available = [i for j,ids in folds.items() if j != k for i in ids]
        split = dict(train=convert(available[:-5]),val=convert(available[-5:]),test=convert(held))
        validate(split,(35,5,10))
        if set.union(*split.values()) != set.union(*sets['D008'].values()):
            raise ValueError('Different source pool')
        variants['cv'+str(k)] = split
    if len(set.union(*(variants['cv'+str(k)]['test'] for k in folds))) != 50:
        raise ValueError('Repeated cross-validation test video')
    return sets,variants

def check_matrix(sets):
    with (ROOT/'data/dataset_relations.csv').open() as f:
        records = [r for r in csv.DictReader(f) if r['relation']=='shared_source_videos']
    expected = {(a,b,i,j) for a,b in [('D007','D008'),('D009','D007'),('D009','D008')]
                for i in SPLITS for j in SPLITS}
    for r in records:
        a,b,i,j = (r[k] for k in ('from_dataset','to_dataset','from_split','to_split'))
        expected.remove((a,b,i,j))
        if len(sets[a][i] & sets[b][j]) != int(r['documented_overlap_count']):
            raise ValueError(r['relation_id'])
    if expected:
        raise ValueError('Incomplete matrix')

def purge(pool):
    """Keep test sets, give validation priority over training, allow same-role sharing."""
    tests = set.union(*(g['test'] for g in pool.values()))
    validation = set.union(*(g['val'] for g in pool.values())) - tests
    return {k:dict(test=g['test'],val=g['val']-tests,train=g['train']-tests-validation)
            for k,g in pool.items()}

def protect_target(pool, key):
    # No secondary evaluation. Auxiliary train sets supply additional training only.
    target=pool[key]
    reserved=target['val'] | target['test']
    return {k:g if k==key else dict(train=g['train']-reserved,val=set(),test=set())
            for k,g in pool.items()}

def exposure(sets,variants):
    # Second scenario: freeze the publisher's Cholec80 exclusions, then vary T50.
    fixed,endo = variants['fixed'],sets['D009']
    c80 = sets['D007']
    adjusted = {s:c80[s]-fixed['test'] for s in ['train','val']}
    adjusted['test'] = c80['test'].difference(fixed['train'],fixed['val'],endo['train'],endo['val'])
    validate(adjusted,(36,7,15))
    for name,t50 in variants.items():
        for scenario,c in [('unadjusted',c80),('fixed_exclusions',adjusted),('fold_purge',c80),('t50_only',c80)]:
            pool = dict(sets,D008=t50,D007=c)
            if scenario == 'fold_purge':
                pool = purge(pool)
                train,val,test = (set.union(*(g[s] for g in pool.values())) for s in SPLITS)
                if (train & val) or (train & test) or (val & test):
                    raise ValueError('Residual cross-role exposure')
            if scenario=='t50_only':
                pool = protect_target(pool,'D008')
                training = set.union(*(g['train'] for g in pool.values()))
                if training & (t50['val'] | t50['test']):
                    raise ValueError('Target leakage')
            for target,groups in pool.items():
                others = [g for k,g in pool.items() if k != target]
                train = set.union(*(g['train'] for g in others))
                dev = train.union(*(g['val'] for g in others))
                testing = groups['test']
                yield dict(scenario=scenario,variant=name,test_dataset=target,
                           train_n=len(groups['train']),val_n=len(groups['val']),test_n=len(testing),
                           shared_train=len(testing & train),shared_dev=len(testing & dev),
                           remaining=len(testing-dev),source_ids='S124;S125')

if __name__ == '__main__':
    import sys
    sets,variants = read_partitions()
    check_matrix(sets)
    rows = list(exposure(sets,variants))
    writer = csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
