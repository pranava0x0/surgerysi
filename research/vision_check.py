"""Post-hoc diagnostic for vision_eval. Score solid swatches under two answer formats."""
import argparse
import csv
from pathlib import Path
import sys
import mlx.core as mx
from mlx_vlm import load
from mlx_vlm.prompt_utils import apply_chat_template
from vision_eval import PINS, LETTERS

COLORS={'blue':(0,0,255),'red':(255,0,0),'green':(0,190,0),'yellow':(255,255,0)}


def check(root,name):
    model,processor=load(str(root/'ss-weights'/name),trust_remote_code=False)
    def encode(text):
        return processor.tokenizer.encode(text,add_special_tokens=False)
    def query(image,question,choices):
        prompt=apply_chat_template(processor,model.config,question,num_images=1)
        seq=encode(prompt.replace('<image>','<fake_token_around_image><global-img>'+'<image>'*64+'<fake_token_around_image>'))
        ids=[encode(' '+c) for c in choices]
        assert all(len(x)==1 for x in ids),ids
        logits=model(mx.array([seq]),image).logits[0,-1,[x[0] for x in ids]]
        return choices[mx.argmax(logits).item()]
    names=list(COLORS)
    for value,rgb in COLORS.items():
        image=mx.broadcast_to(mx.array([v/127.5-1 for v in rgb],dtype=mx.float16)[None,None,:,None,None],(1,1,3,512,512))
        prompt='What color fills the picture?'
        word=query(image,prompt+' Reply with one color word.',names)
        yield [name,value,'word',int(word==value),1]
        hits=0
        for j in range(4):
            ordered=names[j:]+names[:j]
            options='\n'.join(f'{c}. {s.title()}' for c,s in zip(LETTERS,ordered))
            answer=query(image,prompt+'\n'+options+'\nAnswer with only the letter A, B, C or D.',LETTERS)
            hits+=ordered[LETTERS.index(answer)]==value
        yield [name,value,'letter',hits,4]


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('work',type=Path)
    args=ap.parse_args()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['model','color','response','correct','total'])
    for m in PINS:
        w.writerows(check(args.work,m))
        mx.clear_cache()
