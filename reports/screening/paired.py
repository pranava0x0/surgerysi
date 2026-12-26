"""Paired accuracy differences for the three response protocols, using existing item scores."""
import sys
import json
import csv
from pathlib import Path
import numpy as np
from itertools import combinations
from specialty_items import load_items

def tests(work):
    methods=['gpt-6.3-astra','Nemotron-3-Nano-4B','Gemma-4-E4B']
    items=load_items('disjoint',work/'ss-specialty')
    for group in ('heart','gyn'):
        cases=[r for r in items if r['visible_task'] and r['group']==group]
        target=np.array([r['key'] for r in cases])
        _,idx=np.unique([r['source_group'] for r in cases],return_inverse=True)
        k=max(idx)+1
        w=np.random.default_rng(620).multinomial(k,np.ones(k)/k,size=5000)[:,idx]
        for c in ['question','choices']:
            scores={}
            for name in methods:
                data=[json.loads(s) for s in (work/(name+'.jsonl')).read_text().splitlines()]
                lookup={r['item']:r['answers'] for r in data if r['condition']==c}
                if not all(row['item_id'] in lookup for row in cases): break
                ans=np.array([lookup[row['item_id']] for row in cases])
                assert ans.shape==(len(cases),4)
                scores[name]=(((ans+np.arange(4))%4)==target[:,None]).mean(1)
            else:
                for a,b in combinations(methods,2):
                    d=scores[a]-scores[b]
                    draw=(w*d).sum(1)/w.sum(1)
                    lower,upper=np.quantile(draw,[.025,.975])
                    yield [group,c,a,b,len(cases),k,*(f'{n:.6f}' for n in (d.mean(),lower,upper)),
                           sum(d>0),sum(d==0),sum(d<0)]

if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['specialty','input','first','second','questions','sources','first_minus_second','lower','upper','first_wins','equal','second_wins'])
    w.writerows(tests(Path(sys.argv[1])))
