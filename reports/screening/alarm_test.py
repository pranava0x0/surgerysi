"""Offline evidence classification. Input summaries are rewritten, not raw narratives."""
import csv
import json
from pathlib import Path
import random
import re
import sys
from collections import Counter
from astra_eval import query
import astra_eval
import time

directory=Path(__file__).resolve().parent
choices=['The account explicitly identifies a device error or fault message or log entry.',
         'The account explicitly says no related device errors were reported or found.',
         'The account leaves device error messages and error logs unspecified.']
labels=['positive','negative','unknown']
question='What does the text document about machine error or fault indications at ANY time, including later log review? A malfunction alone does not imply an error indication. '
def inputs():
    with (directory/'alarm-vignettes.csv').open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==len(set(r['report'] for r in rows))==29
    return rows

if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    (root/'empty').mkdir(parents=True,exist_ok=True)
    astra_eval.start=time.monotonic()
    astra_eval.root=root
    astra_eval.condition='question'
    astra_eval.letters='ABC'
    rng=random.Random(193)
    rows=inputs()
    pred={r['report']:[] for r in rows}
    rotations={k:rng.sample(range(3),3) for k in pred}
    for j in range(3):
        items=[(dict(stem=question+r['summary'],choices=choices,item_id=r['report']),rotations[r['report']][j]) for r in rows]
        rng.shuffle(items)
        for k,shift,answer in query((j,items)):
            pred[k].append(labels[(answer+shift)%3])
    with (root/'alarm-scores.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['specialty','label','n','correct_over_rotations','always_correct','keyword_positive'])
        for group in ('heart','gyn'):
            for label in labels:
                sub=[r for r in rows if r['specialty']==group and r['label']==label]
                scores=[pred[r['report']].count(label) for r in sub]
                kw=sum(bool(re.search(r'\b(?:errors?|faults?|faulted)\b',r['summary'],re.I)) for r in sub)
                w.writerow([group,label,len(scores),sum(scores),scores.count(3),kw])
