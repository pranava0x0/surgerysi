"""EE1. Train two spatial encoders on original simulated arrays. No network or file writes."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import sys

for key in ('VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LOCK = '76d2dd1a954003cad362ca37d7d666102e592c6acc70afe7bb2db3d9ae706b5a'
SPLITS = dict(train=range(9541000,9541768), cal=range(9542000,9542192),
              test=range(9543000,9543256), demo=range(9544000,9544006))
SCENES = ('ordinary','shadow','shift','both','reverse')
X = np.arange(48)
Y = np.arange(32)[:, None]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def render(seed, family):
    # r(x) defines a tube. XY integrates z. The side section follows y center.
    r = np.random.default_rng(seed)
    centers = np.array([10,24,38]) + r.uniform(-1.5,1.5,3)
    widths = r.uniform(2.5,4,3)
    d = (X-centers[:,None])/widths[:,None]
    if family == 'smooth':
        basis = np.exp(-.5*d*d)
    elif family == 'terrace':
        basis = np.clip(3*(1.25-abs(d)),0,1)
    elif family == 'notch':
        basis = -np.exp(-.5*((abs(d)-.72)/.35)**2)
    else:
        raise ValueError(family)
    heights = r.uniform([.3,1,3.8],[2.3,4,5.1])
    if r.random() < .5:
        heights = heights[::-1]
    base = r.uniform(8.2,9.5) if family=='notch' else r.uniform(3.4,4.9)
    taper = np.clip(np.minimum(X-2,45-X)/3,0,1)
    axes = [15.5+r.uniform(-2,2)+r.uniform(.3,2.1)*np.sin(X/10+r.uniform(0,6.28))
            for _ in range(2)]
    views = []
    for amps in (heights, heights[::-1]):
        radius = (base+amps@basis)*taper
        ray = np.sqrt(np.maximum(0,radius**2-(Y-axes[0])**2))/10
        p = ray*r.uniform(.77,1.1)+r.normal(.035,.041,ray.shape)
        depth = abs(Y-axes[1])
        shell = np.exp(-.5*((depth-radius)/.8)**2)*(radius>0)
        echo = (.045+.74*shell+.10*(depth<radius))*np.exp((12-Y)/43)
        e = echo*r.rayleigh(.83,ray.shape)+r.normal(.016,.025,ray.shape)
        views.append(np.clip(np.rint(np.stack((p,e))*255),0,255).astype('uint8'))
    return np.stack(views), int(r.integers(4,29)), int(r.choice([-4,4]))


def materialize(part):
    rows = [render(seed, ('terrace','notch')[i%2] if part in ('test','demo') else 'smooth')
            for i,seed in enumerate(SPLITS[part])]
    imgs, starts, shifts = zip(*rows)
    return np.stack(imgs), starts, shifts


def corrupt(batch, scene):
    images, starts, shifts = batch
    out = images.copy()
    for item, start, step in zip(out,starts,shifts):
        e = item[:,1]
        if scene in ('shadow','both'):
            e[:,:,start:start+16] //= 10
        if scene in ('shift','both'):
            e[:] = np.roll(e,step,axis=-1)
            e[:,:,slice(0,step) if step>0 else slice(step,None)] = 0
        if scene == 'reverse':
            e[:] = e[:,:,::-1].copy()
    return out


def patches(imgs):
    # Parent × object × column × local receptive field, left to right.
    s = imgs.astype(float).reshape(-1,2,16,2,24,2).mean((3,5)).swapaxes(2,3)/255
    pad = np.pad(s, ((0,0),(0,0),(1,1),(0,0)))
    return np.concatenate([pad[:,:,k:k+24] for k in range(3)],axis=-1)


def inputs(batch):
    return [patches(batch[:,:,k]) for k in range(2)]


def initialize():
    rand = np.random.default_rng(9545000)
    return [[rand.normal(0,.18,(48,16)), np.zeros(16), rand.normal(0,.25,(16,6))]
            for _ in range(2)]


def encode(x, params, pool=False):
    w,b,v = params
    h = np.tanh(x.reshape(-1,48)@w + b)
    z = (h@v).reshape(*x.shape[:-1],6)
    mean = z.mean(2,keepdims=True)
    return (mean if pool else z-mean), h


def learned(xs, params, pool=False):
    p,e = [encode(x,w,pool)[0] for x,w in zip(xs, params)]
    return (p*(e[:,0:1]-e[:,1:2])).sum(-1).mean(-1)


def gradient(xs, params, labels):
    (p,hp),(e,he) = [encode(x,w) for x,w in zip(xs,params)]
    diff = e[:,0:1]-e[:,1:2]
    logit = (p*diff).sum(-1).mean(-1)
    delta = (1/(1+np.exp(-logit))-labels)[:,:,None,None]/(24*labels.size)
    de = (p*delta).sum(1,keepdims=True)
    grads = []
    for x, w, h, dz in zip(xs,params,[hp,he],[delta*diff,np.concatenate([de,-de],1)]):
        g = (dz-dz.mean(2,keepdims=True)).reshape(-1,6)
        dh = (g@w[2].T)*(1-h*h)
        grads.append([x.reshape(-1,48).T@dh,dh.sum(0),h.T@g])
    return grads


def train(xs, shuffle=False):
    n = len(xs[0])
    labels = np.tile([1.,0.], (n,1))
    if shuffle:
        labels = np.random.default_rng(9545001).integers(0,2,(n,2))
    rng = np.random.default_rng(9545000)
    params = initialize()
    m,s = [[[np.zeros_like(v) for v in arm] for arm in params] for _ in range(2)]
    t=0
    for _ in range(18):
        for idx in rng.permutation(n).reshape(-1,32):
            t+=1
            grads = gradient([x[idx] for x in xs],params,labels[idx])
            for i, arm in enumerate(grads):
                for j, g in enumerate(arm):
                    m[i][j] = .9*m[i][j]+.1*g
                    s[i][j] = .999*s[i][j]+.001*g*g
                    params[i][j] -= .004*(m[i][j]/(1-.9**t))/(np.sqrt(s[i][j]/(1-.999**t))+1e-8)
    return [[v.round(9) for v in arm] for arm in params]


def column(img):
    c = img.astype(float).sum(-2)
    c -= c.mean(-1,keepdims=True)
    return c/np.maximum(np.linalg.norm(c,axis=-1,keepdims=True),1e-9)


def scores(batch, models):
    xs = inputs(batch)
    p,e = column(batch[:,:,0]),column(batch[:,:,1])
    avg = batch[:,:,1].mean((-2,-1))
    blank = np.zeros_like(avg)
    return {**{k:learned(xs,v) for k,v in models.items()},
            'pooled':learned(xs,models['paired'],True),
            'columns':(p*(e[:,0:1]-e[:,1:2])).sum(-1),
            'echo':blank+avg[:,0:1]-avg[:,1:2], 'projection':blank,
            'blank':blank, 'oracle':blank+[1,-1]}


def decide(gap, cut):
    # Presentation order is permuted after pairwise scores, ties take slot 1.
    both = gap[:,:,None]*np.array([1,-1])
    correct = (both>=0)==np.eye(2,dtype=bool)
    return correct, (abs(both)>=cut)&(both!=0)


def metrics(ok, keep):
    n = ok.size
    calls = int(keep.sum())
    wrong = int((keep&~ok).sum())
    return dict(n=n,hits=int(ok.sum()),complete=int(ok.all((1,2)).sum()),
                complete_accepted=int((ok&keep).all((1,2)).sum()),calls=calls,
                withheld=n-calls,wrong=wrong,coverage=round(calls/n,6),
                error=round(wrong/calls,6) if calls else None,
                gate=bool(calls>=.70*n and wrong<=.05*calls))


def timing(ok, keep):
    # Attach a synthetic common exposure index post-decision, never to the encoder.
    x = np.arange(100000,100000+ok.size*100,100).reshape(ok.shape)
    out = {}
    for name,y in [('clean',x),('stale77',x-77),('missing',None),
                   ('receiptCopy',x),('signError',x)]:
        row = {}
        for rule in ('vision','periodic','index'):
            valid = True if rule=='vision' else False if y is None else (
                (x%7==y%7)&(x%11==y%11) if rule=='periodic' else x==y)
            accepted = keep & valid
            row[rule] = dict(calls=int(accepted.sum()),wrong=int(
                (accepted&(~ok if name=='clean' else True)).sum()))
        out[name] = row
    return out


def build():
    if sha((ROOT/'reports/echo-encoder-plan.md').read_bytes())!=LOCK:
        raise ValueError('Plan changed')
    record = dict(plan=LOCK,script=sha(Path(__file__).read_bytes()),numpy=np.__version__,
                  python=sys.version.split()[0],hashes={},results={})
    seen=set()
    def load(part):
        data=materialize(part)
        imgs=data[0]
        keys={sha(x.tobytes()) for x in imgs.reshape(-1,32,48)}
        if seen & keys or len(keys)!=len(imgs)*4:
            raise ValueError('Duplicate raster')
        seen.update(keys)
        record['hashes'][part]=sha(imgs.tobytes())
        return data
    train_x=inputs(load('train')[0])
    models=dict(paired=train(train_x), random=initialize(), shuffled=train(train_x,True))
    del train_x
    cal=scores(load('cal')[0],models)
    cuts={k:float(np.quantile(abs(v),.2)) for k,v in cal.items()}
    record['cuts']=cuts
    test=load('test')
    for scene in SCENES:
        images=corrupt(test,scene)
        record['hashes']['test_'+scene]=sha(images.tobytes())
        decisions={k:decide(v,cuts[k]) for k,v in scores(images,models).items()}
        record['results'][scene]={k:metrics(*d) for k,d in decisions.items()}
        if scene=='ordinary':
            record['timing']=timing(*decisions['paired'])
            record['families']={name:{k:metrics(ok[i::2],keep[i::2])
                for k,(ok,keep) in decisions.items()} for i,name in enumerate(('terrace','notch'))}
            complete={k:v[0].all((1,2)).astype(int) for k,v in decisions.items()}
            delta=complete['paired']-complete['columns']
            rng=np.random.default_rng(9546000)
            means=sum(rng.choice(delta[i::2],(4000,128)).mean(1) for i in (0,1))/2
            lo,hi=np.quantile(means,[.025,.975])
            gains={k:float((complete['paired']-v).mean()) for k,v in complete.items()}
            record['contrast']=dict(gains=gains,interval=[float(lo),float(hi)],
                paired_only=int((delta==1).sum()),columns_only=int((delta==-1).sum()))
            record['primary']=bool(min(gains['random'],gains['shuffled'])>=.15 and
                gains['columns']>=.05 and lo>0 and record['results'][scene]['paired']['gate'])
    demo=load('demo')
    record['unique_base_images']=len(seen)
    ui=dict(weights=[[w.tolist() for w in arm] for arm in models['paired']],
            cut=cuts['paired'],starts=list(demo[1]),shifts=list(demo[2]),
            pixels=base64.b64encode(demo[0].tobytes()).decode())
    js='window.echoEncoder = '+json.dumps(ui,separators=(',',':'))+';\n'
    record['demo_sha256']=sha(js.encode())
    return json.dumps(record,sort_keys=True,indent=2)+'\n',js


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo',action='store_true')
    print(build()[int(parser.parse_args().demo)],end='')
