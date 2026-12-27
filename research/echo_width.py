"""Exploratory EE1 control. Read-only, reuses the already exposed test."""
import json
from pathlib import Path
import echo_encoder as ee
import numpy as np


def width(img):
    x=np.maximum(0,img/255.-.15)
    mass=np.maximum(x.sum(-2,keepdims=True),1e-12)
    y=np.arange(32)[:,None]
    center=(x*y).sum(-2,keepdims=True)/mass
    return np.sqrt((x*(y-center)**2).sum(-2,keepdims=True)/mass).squeeze(-2)


def outer(x):
    n=x.shape[-1]//3
    return np.concatenate([x[...,:n],x[...,-n:]],-1)


def profile(x):
    a=x-x.mean(-1,keepdims=True)
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)


def scores(batch,model):
    p,e=[ee.encode(x,w)[0] for x,w in zip(ee.inputs(batch),model)]
    contrib=(p*(e[:,0:1]-e[:,1:2])).sum(-1)
    out={'learnedOuter':outer(contrib).mean(-1)}
    widths=width(batch)
    for key,a in [('width',widths),('widthOuter',outer(widths))]:
        p,e=profile(a).transpose(2,0,1,3)
        out[key]=(p*(e[:,0:1]-e[:,1:2])).sum(-1)
    return out


def run():
    plan=ee.sha((ee.ROOT/'reports/echo-width-plan.md').read_bytes())
    assert plan=='6d210443f9e0c15d3d549660a098369f64300d64172a39e857493ebc235c4ea1'
    raw=(ee.ROOT/'docs/echo-weights.js').read_text()
    assert ee.sha(raw.encode())==json.loads((ee.ROOT/'reports/echo-encoder-receipt.json').read_text())['demo_sha256']
    model=[[np.array(w) for w in arm] for arm in json.loads(raw.split(' = ')[1][:-2])['weights']]
    cal=scores(ee.materialize('cal')[0],model)
    test=scores(ee.materialize('test')[0],model)
    cuts={k:float(np.quantile(abs(v),.2)) for k,v in cal.items()}
    return dict(plan=plan,script=ee.sha(Path(__file__).read_bytes()),cuts=cuts,
                scores={k:ee.metrics(*ee.decide(v,cuts[k])) for k,v in test.items()})


if __name__=='__main__':
    print(json.dumps(run(),sort_keys=True,indent=2))
