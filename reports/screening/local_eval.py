"""Text scoring, official GGUF snapshots. Runs a child accelerator process, no network services."""
from pathlib import Path
from jinja2.sandbox import ImmutableSandboxedEnvironment
import argparse, json, random, subprocess, time
from specialty_items import load_items
import alarm_test

names={'nvidia':'Nemotron-3-Nano-4B','google':'Gemma-4-E4B'}
def fail(msg):raise ValueError(msg)

def trials(root,phase):
    if phase=='later':
        data=json.loads((root/'review-descriptions.json').read_text())
        return [dict(item_id=k,stem=alarm_test.question+v,choices=alarm_test.choices) for k,v in sorted(data.items())]
    rows=load_items('disjoint',root/'ss-specialty')+load_items('expert',root/'ss-specialty')
    assert len(rows)==232
    if phase=='alarms':
        return [dict(item_id=r['report'],stem=alarm_test.question+r['summary'],choices=alarm_test.choices) for r in alarm_test.inputs()]
    scene=[r for r in rows if r['visible_task'] and r['release']=='disjoint']
    assert len(scene)==111
    order=random.Random(631)
    order.shuffle(scene)
    return scene if phase=='scene' else [r for r in rows if r not in scene]

def run(root,publisher,phase,condition,limit):
    model=names[publisher]
    start=time.monotonic()
    rows=trials(root,phase)
    suffix={'alarms':'-alarms' if alarm_test.original else '-alarms-short','later':'-later'}
    out=root/(model+suffix.get(phase,'')+'.jsonl')
    done={(r['item'],r['condition']) for r in map(json.loads,out.read_text().splitlines())} if out.exists() else set()
    todo=[r for r in rows if (r['item_id'],condition) not in done][:limit]
    if not todo:return
    with open(root/(publisher+'.runlog'),'a') as log, subprocess.Popen([str(root/'score'),str(root/(publisher+'.gguf'))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log) as worker:
        raw=worker.stdout.read(int(worker.stdout.readline())).decode()
        env=ImmutableSandboxedEnvironment(trim_blocks=True,lstrip_blocks=True,extensions=['jinja2.ext.loopcontrols'])
        template=env.from_string(raw)
        def choose(row,j,preview=False):
            opts=row['choices'][j:]+row['choices'][:j]
            letters='ABC' if len(opts)==3 else 'ABCD'
            text=(row['stem'] if condition=='question' else 'Which option is correct?')+'\n'
            text+='\n'.join(f'{c}. {v}' for c,v in zip(letters,opts))
            text+='\nReply with just the letter '+('A, B or C.' if len(opts)==3 else 'A, B, C or D.')
            msgs=[dict(role='user',content=text)]
            prompt=template.render(messages=msgs,add_generation_prompt=True,enable_thinking=False,
                             bos_token='<bos>' if publisher=='google' else '',raise_exception=fail)
            if preview:print('template boundaries',repr(prompt.split(text)[0][:180]),repr(prompt.split(text)[-1][-105:]),flush=True)
            data=prompt.encode()
            worker.stdin.write(f'{len(data)} {len(opts)}\n'.encode()+data);worker.stdin.flush()
            ans,size=map(int,worker.stdout.readline().split())
            assert ans in range(len(opts)) and 10<size<=512
            return ans
        with out.open('a') as f:
            for i,row in enumerate(todo):
                predictions=[choose(row,j,i==0 and j==0) for j in range(len(row['choices']))]
                if i==0:assert predictions[0]==choose(row,0)
                print(json.dumps(dict(model=model,item=row['item_id'],condition=condition,answers=predictions)),file=f,flush=True)
                if i%10==0 or i+1==len(todo):
                    print(model,phase,condition,i+1,len(todo),round(time.monotonic()-start,2),flush=True)
        worker.stdin.close()
        if worker.wait(): raise RuntimeError(worker.returncode)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('publisher',choices=names)
    p.add_argument('phase',choices=['scene','other','alarms','later'])
    p.add_argument('condition',choices=['choices','question'])
    p.add_argument('--limit',type=int)
    a=p.parse_args()
    run(a.root.resolve(),a.publisher,a.phase,a.condition,a.limit)
