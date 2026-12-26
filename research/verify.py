"""Offline regression checks for the dated Phase C evidence. No network required."""
import csv
from collections import Counter
from pathlib import Path
from overlap import purge
from registries import FOLLOW
from reader_design import design, verify

ROOT = Path(__file__).resolve().parents[1]

def rows(name):
    with (ROOT/'data'/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))

def check():
    for seed in range(100):
        verify(design(seed))
    stress = rows('overlap_stress')
    keys = {(r['scenario'],r['variant'],r['test_dataset']) for r in stress}
    assert len(keys)==len(stress)==72
    assert keys == {(s,v,d) for s in ['unadjusted','fixed_exclusions','fold_purge','t50_only']
                   for v in ['fixed','cv1','cv2','cv3','cv4','cv5'] for d in ['D007','D008','D009']}
    for r in stress:
        train,dev,n,left = [int(r[k]) for k in ('shared_train','shared_dev','test_n','remaining')]
        assert 0 <= train <= dev <= n and n-dev == left
        if r['scenario']=='t50_only':
            assert dev==0
            if r['test_dataset']=='D008':
                assert (int(r['train_n']),int(r['val_n']),n)==(35,5,10)
            else:
                assert n==int(r['val_n'])==0
        if r['scenario']=='fold_purge':
            assert dev == 0 and n=={'D007':32,'D008':10,'D009':40}[r['test_dataset']]
        if r['scenario']=='fixed_exclusions' and r['variant']=='fixed':
            assert dev == 0
    for mode,total_train,total_dev in [('unadjusted',27,33),('fixed_exclusions',23,28),('fold_purge',0,0)]:
        group=[r for r in stress if r['scenario']==mode and r['variant']!='fixed' and r['test_dataset']=='D008']
        assert [sum(int(r[k]) for r in group) for k in ['shared_train','shared_dev','test_n']]==[total_train,total_dev,50]
    # Synthetic repeated video in three roles, plus a shared training-only example.
    pool={'a':dict(train={1,2,3},val={4},test={5}),'b':dict(train={3,5},val={1},test={2,4})}
    clean=purge(pool)
    assert clean['a']==dict(train={3},val=set(),test={5})
    assert clean['b']==dict(train={3},val={1},test={2,4}) and purge(clean)==clean
    records=rows('registry_scan')
    index={r['registry_id']:r for r in records}
    assert len(index)==len(records)==107 and FOLLOW <= index.keys()
    assert {r['data_timestamp'] for r in records}=={'2026-12-22T10:00:05'}
    assert Counter(r['cohort'] for r in records)=={'query':103,'follow_up':4}
    for r in rows('research_registries'):
        if r['registry_id'].startswith('NCT'):
            v=index[r['registry_id']]
            assert (r['enrollment'],r['enrollment_kind'].upper(),r['status_at_indexed_update'])==(v['enrollment'],v['kind'],v['status'])
    assert index['NCT05696444']['results']=='True'
    runs=rows('simulation_runs')
    assert Counter(r['developer_label'] for r in runs)=={'GPT-6.3 Astra':7,'Claude Opus 5.6':3}
    assert len(set(r['task'] for r in runs))==7
    assert all(r['counted_complete']=='no' and 0<=int(r['checks_met'])<=int(r['checks_total']) for r in runs)
    funds=rows('funding')
    grants=[r for r in funds if r['overlap_parent_funding_id']=='F019']
    assert len(grants)==7 and all(r['currency']=='USD' and r['amount_qualifier']=='up_to' for r in grants)
    assert sum(int(r['amount']) for r in grants)==183500000
    assert next(r['amount'] for r in funds if r['funding_id']=='F019')=='175300000'
    print('Phase C snapshot checks passed')

if __name__=='__main__':
    check()
