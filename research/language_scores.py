"""Aggregate local, forced-choice SurgAtlas predictions. No raw question text is emitted."""
import argparse
import csv
import json
from pathlib import Path
import sys
import numpy as np
from specialty_items import load_items


def aggregate(root, names):
    rows = load_items('disjoint',root/'ss-specialty') + load_items('expert',root/'ss-specialty')
    idx={row['item_id']:i for i,row in enumerate(rows)}
    assert len(idx)==len(rows)==232
    keys=np.array([r['key'] for r in rows])
    choices=np.array([list(map(len,r['choices'])) for r in rows])
    longest=choices==choices.max(1,keepdims=True)
    length_score=longest[np.arange(len(rows)),keys]/longest.sum(1)
    answers={}
    for name in names:
        preds={c:np.full((len(rows),4),-1) for c in ['question','choices']}
        for line in (root/(name+'.jsonl')).read_text().splitlines():
            r=json.loads(line)
            a=preds[r['condition']][idx[r['item']]]
            assert r['model']==name and len(r['answers'])==4 and (a==-1).all()
            a[:]=r['answers']
        for condition,val in preds.items():
            assert ((val>=0)&(val<4)).all()
            answers[name,condition]=(val+np.arange(4))%4  # letter to original answer identity
    for release in ['disjoint','expert']:
        for group in ['heart','gyn']:
            subsets=['scene','all']
            if release=='disjoint':
                subsets+=['scene_unique_longest_correct','scene_shorter_correct']
            for subset in subsets:
                sel=np.array([r['release']==release and r['group']==group and
                         (r['visible_task'] or subset=='all') for r in rows])
                if subset=='scene_unique_longest_correct':
                    sel &= length_score==1
                if subset=='scene_shorter_correct':
                    sel &= length_score==0
                n=int(sel.sum())
                _,source=np.unique([r['source_group'] for i,r in enumerate(rows) if sel[i]],return_inverse=True)
                k=source.max()+1
                # Resample whole source videos. Use the same draws in every paired comparison.
                weights=np.random.default_rng(620).multinomial(k,np.ones(k)/k,size=5000)[:,source]
                def interval(x):
                    if k<2: return '', ''
                    v=(weights*x).sum(1)/weights.sum(1)
                    return tuple(np.quantile(v,[.025,.975]))
                def report(name,condition,original,score,stable=None,always=None,gain=None,a_count=None):
                    low,high=interval(score)
                    gl,gh=interval(gain) if gain is not None else ('','')
                    return dict(release=release,specialty=group,subset=subset,model=name,input=condition,
                        questions=n,sources=int(k),a_choices=a_count if a_count is not None else '',original=original.mean(),rotated=score.mean(),
                        lower=low,upper=high,source_macro=np.mean([score[source==i].mean() for i in range(k)]),
                        same_answer=stable.mean() if stable is not None else '',
                        all_correct=always.mean() if always is not None else '',
                        gain=gain.mean() if gain is not None else '',gain_lower=gl,gain_upper=gh)
                yield report('Always A','rule',keys[sel]==0,np.full(n,.25))
                yield report('Longest','rule',length_score[sel],length_score[sel])
                for (name,condition),ids in answers.items():
                    a=ids[sel]
                    correct=a==keys[sel,None]
                    score=correct.mean(1)
                    gain=score-(answers[name,'choices'][sel]==keys[sel,None]).mean(1) if condition=='question' else None
                    yield report(name,condition,correct[:,0],score,(a==a[:,0:1]).all(1),correct.all(1),gain,int((a==np.arange(4)).sum()))
                if len(names)==2:
                    one,two=[(answers[m,'question'][sel]==keys[sel,None]).mean(1) for m in names]
                    orig=[(answers[m,'question'][sel,0]==keys[sel]).astype(float) for m in names]
                    yield report('Larger minus smaller','paired',orig[1]-orig[0],two-one,gain=two-one)
                    yield report('Larger minus longest','paired',orig[1]-length_score[sel],two-length_score[sel])


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('work',type=Path)
    ap.add_argument('models',nargs='*',default=['Qwen2.5-0.5B','Qwen2.5-1.5B'])
    args=ap.parse_args()
    results=list(aggregate(args.work,args.models))
    w=csv.DictWriter(sys.stdout,fieldnames=list(results[0]),lineterminator='\n')
    w.writeheader()
    for r in results:
        w.writerow({k:f'{v:.6f}' if isinstance(v,float) else v for k,v in r.items()})
