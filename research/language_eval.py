"""Force-choice, text-only negative controls for the two SurgAtlas specialties.
Run with MLX on Apple silicon. Input, scores and model files stay outside the repo.
"""
import argparse
import json
import time
from pathlib import Path
import mlx.core as mx
from mlx_lm import load
from specialty_items import load_items

LETTERS = 'ABCD'
PINS = {'Qwen2.5-0.5B':'a5339a4131f135d0fdc6a5c8b5bbed2753bbe0f3',
        'Qwen2.5-1.5B':'8b403126fc14f14cfc99bb4cfa72ecbc129ea677'}


def render(row, rotation, condition):
    options = row['choices'][rotation:] + row['choices'][:rotation]
    title = row['stem'] if condition == 'question' else 'Which option is correct?'
    return title + '\n' + '\n'.join(f'{l}. {o}' for l,o in zip(LETTERS,options)) + '\nReply with just the letter A, B, C or D.'


def run(name, root, out):
    rows = load_items('disjoint', root/'ss-specialty') + load_items('expert', root/'ss-specialty')
    assert len(rows) == 232 and len({r['item_id'] for r in rows}) == len(rows)
    path = root/'ss-weights'/name
    if not path.is_dir():
        from huggingface_hub import snapshot_download
        snapshot_download('mlx-community/'+name+'-Instruct-4bit',revision=PINS[name],local_dir=path,
                          allow_patterns=['*.json','*.txt','*.safetensors'])
    model, tokenizer = load(str(path))
    def encode(text):
        return tokenizer.apply_chat_template([{'role':'system','content':'You are a helpful assistant.'},
            {'role':'user','content':text}], add_generation_prompt=True, tokenize=True)
    letters = [tokenizer.encode(c,add_special_tokens=False) for c in LETTERS]
    assert all(len(l)==1 for l in letters)
    def predict(seqs):
        # Right padding cannot affect earlier positions in causal attention.
        width = max(map(len,seqs))
        x = mx.array([seq+[0]*(width-len(seq)) for seq in seqs])
        h = model.model(x)[mx.arange(len(seqs)),mx.array([len(s)-1 for s in seqs]),:]
        logits = model.model.embed_tokens.as_linear(h) if model.args.tie_word_embeddings else model.lm_head(h)
        vals = logits[:,[l[0] for l in letters]]
        return mx.argmax(vals, axis=1).tolist()
    mx.set_cache_limit(256*1024*1024)
    start=time.monotonic()
    with out.open('w') as f:
        for condition in ('question','choices'):
            for i,row in enumerate(rows):
                tokens = [encode(render(row,r,condition)) for r in range(4)]
                predictions = predict(tokens)
                if i==0:
                    for j in range(4):
                        logits = model(mx.array([tokens[j]]))[0,-1,[l[0] for l in letters]]
                        assert mx.argmax(logits).item()==predictions[j]
                f.write(json.dumps(dict(model=name,condition=condition,item=row['item_id'],answers=predictions))+'\n')
                if i%20==0 or i==len(rows)-1:
                    f.flush()
                    print(name,condition,i+1,round(time.monotonic()-start,1),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('model',choices=PINS)
    ap.add_argument('--work',type=Path,required=True)
    args=ap.parse_args()
    run(args.model,args.work,args.work/(args.model+'.jsonl'))
