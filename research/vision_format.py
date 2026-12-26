"""Paired follow-up. Change the requested response on identical new motion sheets."""
import argparse
import csv
from collections import defaultdict
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import mlx.core as mx
from mlx_vlm import load
from mlx_vlm.prompt_utils import apply_chat_template
import paired_controls as controls
from vision_check import COLORS
from vision_eval import LETTERS, PINS, sheet


def stimuli(folder):
    # Replace the palette only while rendering this new seed. Both response arms
    # get the same images, question, list of four choices and random assignment.
    old=controls.PALETTE
    try:
        controls.PALETTE={k.title():v for k,v in COLORS.items()}
        with redirect_stdout(sys.stderr):
            controls.generate(folder,621)
    finally:
        controls.PALETTE=old
    trials={t['trial_id']:t for t in map(json.loads,(folder/'trials.jsonl').read_text().splitlines())}
    return [(trials[r['trial_id']],r) for r in controls.load_key(folder)
            if r['condition']=='full' and r['rotation']=='0']


def evaluate(root,folder,trials,name):
    model,processor=load(str(root/'ss-weights'/name),trust_remote_code=False)
    def encode(x):
        return processor.tokenizer.encode(x,add_special_tokens=False)
    results=defaultdict(dict)
    for i,(trial,row) in enumerate(trials):
        pixels=sheet(folder,trial['frames'])
        options=trial['choices']
        body='Read the pictures from left to right, then top to bottom. '+trial['question']+'\n'
        body+='\n'.join(f'{k}. {v}' for k,v in options.items())
        for mode,suffix,candidates in [
                ('letter','Answer with only the letter A, B, C or D.',LETTERS),
                ('word','Reply with one color word.',list(COLORS))]:
            prompt=apply_chat_template(processor,model.config,body+'\n'+suffix,num_images=1)
            seq=encode(prompt.replace('<image>','<fake_token_around_image><global-img>'+'<image>'*64+'<fake_token_around_image>'))
            assert seq.count(model.config.image_token_index)==64
            ids=[encode(' '+word) for word in candidates]
            assert all(len(x)==1 for x in ids)
            scores=model(mx.array([seq]),pixels).logits[0,-1,[x[0] for x in ids]]
            pred=candidates[mx.argmax(scores).item()]
            results[mode][row['pair'],row['twin']]=options[pred].lower() if mode=='letter' else pred
        if i%10==9:
            print(name,i+1,file=sys.stderr,flush=True)
    truth={(r['pair'],r['twin']):t['choices'][r['answer']].lower() for t,r in trials}
    pairs={p for p,t in truth}
    assert len(truth)==80 and len(pairs)==40
    for mode,guesses in results.items():
        assert guesses.keys()==truth.keys()
        hit={k:v==truth[k] for k,v in guesses.items()}
        both=sum(hit[p,'0'] and hit[p,'1'] for p in pairs)
        changed=sum(guesses[p,'0']!=guesses[p,'1'] for p in pairs)
        yield [name,mode,sum(hit.values()),len(hit),both,len(pairs),changed]


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('work',type=Path)
    args=ap.parse_args()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['model','response','correct','clips','both','pairs','changed'])
    mx.set_cache_limit(128*1024*1024)
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)/'paired621'
        trials=stimuli(folder)
        for m in PINS:
            w.writerows(evaluate(args.work,folder,trials,m))
            mx.clear_cache()
