"""Prepare 2026 FDA descriptions for local inference or score predictions. No network model."""
from pathlib import Path
import csv,hashlib,json,sys
from fda_screen import identify,retrieve
from error_language import classify
from collections import Counter

here=Path(__file__).resolve().parent
SELF_TEST='25142310'
with (here/'later-labels.csv').open() as f:
    gold={r['key']:r['label'] for r in csv.DictReader(f)}
assert gold[SELF_TEST]=='positive'
assert Counter(gold.values())=={'positive':12,'negative':2,'unknown':9}
labels=['positive','negative','unknown']

def score(name,pred):
    assert pred.keys()==gold.keys()
    for lab in labels:
        subset=[k for k in gold if gold[k]==lab]
        ncorrect=sum(pred[k].count(lab) for k in subset)
        yield (name,lab,len(subset),sum(len(pred[k]) for k in subset),ncorrect,
              sum(set(pred[k])=={lab} for k in subset),sum(pred[k].count('negative') for k in subset),
              sum(set(pred[k])=={lab} for k in subset if k!=SELF_TEST))

def summary(rows):
    """The archive provides all-order counts for both scopes, decisions only for all 23."""
    counts=Counter(gold.values())
    assert len(rows)==len(counts) and {r['label']:int(r['descriptions']) for r in rows}==counts
    return (sum(int(r['always_correct_excluding_self_test']) for r in rows), len(gold)-1,
            sum(int(r['always_correct']) for r in rows), len(gold))

def test_scopes():
    # Both possible treatments of the disputed item leave the other 22 unchanged.
    assert classify('The instrument failed its self-test.')=='unknown'
    for answer,correct in [('positive',23),('unknown',22)]:
        pred={k:[v]*3 for k,v in gold.items()}
        pred[SELF_TEST]=[answer]*3
        rows=[dict(zip(fields,row)) for row in score('fixture',pred)]
        assert summary(rows)==(22,22,correct,23)
    with (here/'later-scores.csv').open() as f:
        saved=list(csv.DictReader(f))
    expected={'keyword with negation':22,'Gemma-4-E4B':21,'Nemotron-3-Nano-4B':13}
    assert {r['method'] for r in saved}==expected.keys()
    for name,n in expected.items():
        assert summary([r for r in saved if r['method']==name])==(n,22,n,23)
    print('PASS later FDA prompt sensitivity and broader reference')

fields='method,label,descriptions,responses,correct,always_correct,predicted_negative,always_correct_excluding_self_test'.split(',')

def report(name,pred):
    for row in score(name,pred):
        print(*row,sep=',')

if __name__=='__main__':
    if sys.argv[1:]==['--test']:
        test_scopes()
        sys.exit(0)
    work=Path(sys.argv[1])
    cache=work/'review-descriptions.json'
    if not cache.exists():
        descriptions={}
        for group in ('gyn','heart'):
            selected=[r for r in retrieve(group,'20260101 TO 20260930') if r['type']=='Malfunction' and
                       identify(group,r)!='unmatched' and (group=='heart' or 'Failure to Seal' in r['problems'])]
            print(group,len(selected),file=sys.stderr)
            descriptions.update({r['key']:r['desc'].replace('\n',' ') for r in selected})
        assert set(descriptions)==set(gold)
        cache.write_text(json.dumps(descriptions))
    data=json.loads(cache.read_text())
    assert data.keys()==gold.keys()
    fingerprint=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if fingerprint!='ce55bb1410e8f9e16f604f100624f73248dfe0d18f968af244bed51cb80361d1':
        raise ValueError('FDA text changed. Recheck labels and rerun with a clean cache.')
    print(*fields,sep=',')
    report('keyword with negation',{k:[classify(t)] for k,t in data.items()})
    if '--prepare' not in sys.argv:
        for model in ('Nemotron-3-Nano-4B','Gemma-4-E4B'):
            rows=[json.loads(t) for t in (work/(model+'-later.jsonl')).read_text().splitlines()]
            assert len(rows)==23 and all(len(r['answers'])==3 and r['model']==model and
                r['condition']=='question' and set(r['answers'])<={0,1,2} for r in rows)
            report(model,{r['item']:[labels[(a+i)%3] for i,a in enumerate(r['answers'])] for r in rows})
