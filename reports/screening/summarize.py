"""Aggregate blinded inputs. Never exports individual SurgAtlas predictions."""
import argparse
import csv
import json
import sys
from pathlib import Path
import runpy
import later

here=Path(__file__).resolve().parent
root=here.parents[1]
labels={'gpt-6.3-astra':'GPT-6.3 Astra','Nemotron-3-Nano-4B':'Nemotron 3 Nano 4B','Gemma-4-E4B':'Gemma 4 E4B'}

def read(name):
    with (here/name).open(newline='') as f:
        return list(csv.DictReader(f))

def write(name,rows):
    with (here/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def summarize(work,names):
    from language_scores import aggregate
    scored=[{k:f'{v:.6f}' if isinstance(v,float) else v for k,v in r.items()}
            for r in aggregate(work,names) if r['model'] in names]
    assert len(scored)==24*len(names)
    # Only the original local response files are comparable to the frozen Astra scores.
    if any(work.glob('*-alarms-short.jsonl')):
        raise ValueError('Shortened quiz responses cannot refresh the historical tables')
    gold=read('alarm-vignettes.csv')  # stable report IDs, specialties and labels only
    results=[]
    for m in names:
        if m=='gpt-6.3-astra':
            results.extend(dict(model=m,**r) for r in read('alarm-scores.csv'))
            continue
        rows=[json.loads(t) for t in (work/(m+'-alarms.jsonl')).read_text().splitlines()]
        by_id={r['item']:r['answers'] for r in rows}
        assert len(rows)==len(by_id)==29
        for ref in read('alarm-scores.csv'):
            chosen=[r for r in gold if (r['specialty'],r['label'])==(ref['specialty'],ref['label'])]
            truth=['positive','negative','unknown'].index(ref['label'])
            scores=[]
            for r in chosen:
                answers=by_id[r['report']]
                assert len(answers)==3 and all(0<=a<3 for a in answers)
                scores.append(sum((a+j)%3==truth for j,a in enumerate(answers)))
            assert len(scores)==int(ref['n'])
            ref.update(correct_over_rotations=sum(scores),always_correct=scores.count(3))
            results.append(dict(model=m,**ref))
    write('model-scores.csv',scored)
    write('alarm-models.csv',results)

def build():
    scores=read('model-scores.csv')
    summary=[]
    alarm=[]
    totals=read('alarm-models.csv')
    for m in dict.fromkeys(r['model'] for r in scores):
        data=dict(name=labels[m])
        for specialty,scene,generated,expert in [('heart',78,156,25),('gyn',33,48,3)]:
            for release,subset,n,prefix in [('disjoint','scene',scene,''),('disjoint','all',generated,'all-'),('expert','all',expert,'expert-')]:
                rows={r['input']:r for r in scores if r['model']==m and r['release']==release
                      and r['subset']==subset and r['specialty']==specialty}
                assert len(rows)==2 and all(int(r['questions'])==n for r in rows.values())
                data[prefix+specialty]=[float(rows[k]['rotated']) for k in ['question','choices']]
        summary.append(data)
        assert sum(int(r['n']) for r in totals if r['model']==m)==29
        alarm.append([labels[m],sum(int(r['always_correct']) for r in totals if r['model']==m),29])
    lesions=runpy.run_path(str(here/'tissue-gyn-metrics.py'))['ROWS'][2:6]
    counts=[['Red and white together',10,44,13]]+[list(v[:4]) for v in lesions]
    assert [sum(r[j] for r in lesions[1:3]) for j in (1,2,3)]==counts[0][1:]
    grafts=[list(map(int,r.values())) for r in read('tissue-heart-paired.csv')]
    assert sum(r[-1] for r in grafts)==139
    sensitivity=[]
    broader=[]
    descriptions=read('later-scores.csv')
    for name in dict.fromkeys(r['method'] for r in descriptions):
        subset=[r for r in descriptions if r['method']==name]
        prompt,n,full,total=later.summary(subset)
        title='Keyword rule' if name=='keyword with negation' else labels[name]
        sensitivity.append([title,prompt,n])
        broader.append([title,full,total])
    assert len(sensitivity)==3
    payload=dict(later=sensitivity,broader=broader,lesions=counts,grafts=grafts,scores=summary,alarms=alarm,
        note='Astra answered 29 items at once. The local models scored one item at a time. The answer orders and questions match, but the different formats limit direct comparisons.')
    (root/'docs/screening-data.js').write_text('const screenResults = '+json.dumps(payload,separators=(',',':'))+';\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--work',type=Path)
    args=ap.parse_args()
    if args.work:summarize(args.work,list(labels))
    build()
