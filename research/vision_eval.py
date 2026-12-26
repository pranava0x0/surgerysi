"""Score two real image-language models on synthetic paired motion, using contact sheets."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import time
import sys
import numpy as np
from PIL import Image
import mlx.core as mx
from mlx_vlm import load
from mlx_vlm.prompt_utils import apply_chat_template
from paired_controls import generate, load_key, score_rows, LETTERS

PINS={'SmolVLM-256M':'69cb5195f414ceb6398c5581254673d2c6c8d0d8',
      'SmolVLM-500M':'462811eef5e83cee4df69ef545b31cd6adf0cc50'}


def sheet(folder, frames):
    img=Image.new('RGB',(512,512),'white')
    for i,file in enumerate(frames):
        with Image.open(folder/file) as fr:
            img.paste(fr.resize((154,83),Image.Resampling.NEAREST),(9+169*(i%3),2+85*(i//3)))
    pixels=np.asarray(img,dtype=np.float32)/127.5-1
    return mx.array(pixels.transpose(2,0,1)[None,None],dtype=mx.float16)


def encode(processor, config, trial):
    visual=bool(trial['frames'])
    hint='Read the pictures from left to right, then top to bottom. ' if visual else ''
    body=hint+(trial['question'] or 'Which option is correct?')+'\n'
    body+='\n'.join(f'{key}. {word}' for key,word in trial['choices'].items())
    body+='\nAnswer with only the letter A, B, C or D.'
    prompt=apply_chat_template(processor,config,body,num_images=int(visual))
    # Exactly one global 512x512 image, 64 visual tokens. Disable automatic tile expansion.
    prompt=prompt.replace('<image>','<fake_token_around_image><global-img>'+'<image>'*64+'<fake_token_around_image>')
    seq=processor.tokenizer.encode(prompt,add_special_tokens=False)
    assert seq.count(config.image_token_index)==64*int(visual)
    return seq


def infer(model,processor,folder,trials):
    letters=[processor.tokenizer.encode(' '+c,add_special_tokens=False) for c in LETTERS]
    assert all(len(x)==1 for x in letters)
    index=[x[0] for x in letters]
    grouped=defaultdict(dict)
    for r in trials:
        tokens=tuple(encode(processor,model.config,r))
        grouped[tuple(r['frames'])].setdefault(tokens,[]).append(r['trial_id'])
    output={}
    start=time.monotonic()
    checked=False
    for i,(paths,unique) in enumerate(grouped.items()):
        pixels=sheet(folder,paths) if paths else None
        # Share the image embedding across answer rotations, never across distinct pictures.
        seqs=list(unique)
        for pos in range(0,len(seqs),4):
            batch=seqs[pos:pos+4]
            width=max(map(len,batch))
            x=mx.array([list(s)+[0]*(width-len(s)) for s in batch])
            lm=model.language_model
            h=lm.embed_tokens(x)
            if pixels is not None:
                one=model.get_input_embeddings(x[:1],pixels).inputs_embeds
                image_mask=x==model.config.image_token_index
                assert mx.all(image_mask==image_mask[:1]).item()
                h=mx.where(image_mask[:,:,None],one,h)
            h=h.astype(lm.norm.weight.dtype)
            for layer in lm.layers:
                h=layer(h,mask='causal')
            last=lm.norm(h[mx.arange(len(batch)),mx.array([len(s)-1 for s in batch]),:])
            scores=lm.lm_head(last)[:,index]
            predictions=mx.argmax(scores,axis=1).tolist()
            if pixels is not None and not checked:
                reference=model(mx.array([batch[0]]),pixels).logits[0,-1,index]
                assert mx.argmax(reference).item()==predictions[0]
                checked=True
            for seq,pred in zip(batch,predictions):
                for tid in unique[seq]:
                    output[tid]=LETTERS[pred]
        if i%20==0: print('image groups',i+1,len(grouped),round(time.monotonic()-start,1),file=sys.stderr,flush=True)
    return output


def run(name,root):
    folder=root/'paired620'
    if not folder.exists():
        generate(folder,620)
    trials=[json.loads(line) for line in (folder/'trials.jsonl').read_text().splitlines()]
    assert len(trials)==1600
    path=root/'ss-weights'/name
    if not path.is_dir():
        from huggingface_hub import snapshot_download
        snapshot_download('mlx-community/'+name+'-Instruct-4bit',revision=PINS[name],local_dir=path,
                          allow_patterns=['*.json','*.txt','*.safetensors'])
    mx.set_cache_limit(128*1024*1024)
    model,processor=load(str(path),trust_remote_code=False)
    predictions=infer(model,processor,folder,trials)
    scores=score_rows(load_key(folder),predictions)
    with (root/(name+'.csv')).open('w',newline='') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(['model','scope','input','correct','clips','both','pairs'])
        for (scope,condition),c in sorted(scores.items()):
            if condition!='full':
                assert c['pairs_correct']==0
            w.writerow([name,scope,condition,c['clips_correct'],c['clips'],c['pairs_correct'],c['pairs']])


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('model',choices=PINS)
    ap.add_argument('--work',type=Path,required=True)
    args=ap.parse_args()
    run(args.model,args.work)
