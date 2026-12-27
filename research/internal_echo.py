"""EE2. Synthetic column correspondence. NumPy only. Outputs to stdout."""
import argparse
import base64
import json
import sys
from pathlib import Path
import echo_encoder as old
import echo_width as baseline
import numpy as np

ROOT = old.ROOT
LOCK = "8a119877a7ab42c79c303060bfbe9218fc6c6bdc6989a82003a5ac94aaccdfd4"
SPLITS = {k:range(start,start+n) for k,start,n in (
    ('train',9821000,896),('cal',9822000,224),('test',9823000,320),('demo',9824000,8))}
X = np.arange(48)
Y = np.arange(32)[:,None]
MODES = ('unknown','forward','reverse','roll','erased','mirror')
TOL = 1e-9


def filters(center,side):
    offsets = [[-7,-3,1,5],[-5,-1,3,7]] if not side else [[-6,-2,2,6],[-3,-1,1,3]]
    w=np.zeros((2,32),dtype=int)
    w[np.arange(2)[:,None],center+np.array(offsets)] = [1,-3,3,-1]
    if side:
        w[1] *= -1
    return w


def latent(r,family):
    loc=np.array([7,18,30,41])+r.uniform(-3,3,4)
    z=abs((X-loc[:,None])/r.uniform(3,6,(4,1)))
    if family=='smooth':
        basis=np.exp(-.5*z*z)
    elif family=='ridge':
        basis=np.maximum(0,1-z/1.5)
    else:
        basis=(z<.8).astype(float)
    u=r.uniform(-1,1,(2,4))@basis
    return np.rint(u/np.maximum(.5,abs(u).max(1,keepdims=True))*16).astype(int)


def render(seed,family):
    # The two sensors are coded measurements of a common lattice, not CT/US physics.
    r=np.random.default_rng(seed)
    center=int(r.integers(14,18))
    d=abs(Y-center)
    phase=r.uniform(0,6.28)
    if family=='smooth':
        radius=10+1.5*np.cos(X/9+phase)
    elif family=='ridge':
        radius=12-3.8*abs(X-23.5)/24
    else:
        radius=10+1.8*np.cos(X/3.3+phase)
    codes=[latent(r,family) for _ in range(2)]
    images=np.empty((2,2,32,48),np.uint8)
    for side in (0,1):
        # Shared outer texture within modality and parent. Keep support fixed after flooring.
        level=np.where(d+1>radius,225 if side else 81,129 if side else 151)
        jitter=20 if side else 7
        base=np.where(d<=radius,level+r.integers(-jitter,jitter+1,(32,48)),
                      r.integers(2,30 if side else 14,(32,48)))
        w=filters(center,side)
        for i,code in enumerate(codes):
            noise=r.integers(-5 if side else -2,6 if side else 3,(2,48))
            raw=base+w.T@(code+noise)
            assert raw.min()>=0 and raw.max()<=255
            images[i,side]=raw
    return images


def audit(images):
    # Supports and all three integer moments must agree even after the EE1 floor.
    if not np.array_equal(images[:,0]>38,images[:,1]>38):
        raise ValueError('Support mismatch')
    for a in (images, np.maximum(0,100*images.astype(np.int64)-3825)):
        diff=a[:,0].astype(np.int64)-a[:,1]
        for k in range(3):
            if np.any((diff*Y**k).sum(-2)):
                raise ValueError('Moment mismatch')


def generate(part):
    families=('ridge','step') if part in ('test','demo') else ('smooth','smooth')
    a=np.stack([render(s,families[i%2]) for i,s in enumerate(SPLITS[part])])
    audit(a)
    return a


def scene(base,mode,flips):
    a=base.copy()
    if mode=='mirror':
        a[:,1]=a[:,0,:,:,::-1]
    if mode=='erased':
        # Average both echo arrays. No object-specific pixels remain.
        a[:,:,1]=a[:,:,1].mean(axis=1,keepdims=True)
    if mode in ('unknown','roll','erased','mirror'):
        a[flips,:,1]=a[flips,:,1,:,::-1]
    if mode=='reverse':
        a[:,:,1]=a[:,:,1,:,::-1]
    if mode=='roll':
        a[:,:,1]=np.roll(a[:,:,1],8,axis=-1)
    return a


def features(a):
    return [a[:,:,i].swapaxes(-1,-2).astype(float)/255 for i in (0,1)]


def init():
    r=np.random.default_rng(9825000)
    return [[r.normal(0,.17,(32,24)),np.zeros(24),r.normal(0,.2,(24,8))]
            for _ in range(2)]


def unit(z):
    z=z-z.mean(-2,keepdims=True)
    size=np.maximum(np.sqrt((z*z).sum((-2,-1),keepdims=True)),1e-12)
    return z/size,size


def encode(x,weights):
    w,b,v=weights
    h=np.tanh(x.reshape(-1,32)@w+b)
    z,n=unit((h@v).reshape(*x.shape[:-1],8))
    return z,n,h


def affinity(p,e):
    return (p[:,:,None]*e[:,None]).sum((-2,-1))


def gap(p,e,search=True):
    a=affinity(p,e)
    if search:
        a=np.maximum(a,affinity(p,e[:,:,::-1]))
    return a[:,:,0]-a[:,:,1]


def gradients(xs,model,y):
    (p,np_,hp),(e,ne,he)=[encode(x,w) for x,w in zip(xs,model)]
    logit=10*gap(p,e,False)
    d=(1/(1+np.exp(-logit))-y)[:,:,None,None]*10/y.size
    g=(d*p).sum(1,keepdims=True)
    out=[]
    for x,weights,z,n,h,grad in zip(xs,model,[p,e],[np_,ne],[hp,he],
                   [d*(e[:,0:1]-e[:,1:2]),np.concatenate([g,-g],axis=1)]):
        grad=(grad-z*(z*grad).sum((-2,-1),keepdims=True))/n
        grad=(grad-grad.mean(2,keepdims=True)).reshape(-1,8)
        dh=(grad@weights[2].T)*(1-h*h)
        out.append([x.reshape(-1,32).T@dh,dh.sum(0),h.T@grad])
    return out


def train(xs,random_labels=False):
    n=len(xs[0])
    labels=np.tile([1.,0.],(n,1))
    if random_labels:
        labels=np.random.default_rng(9825001).integers(0,2,(n,2))
    params=init()
    m,v=[[[np.zeros_like(w) for w in arm] for arm in params] for _ in range(2)]
    rng=np.random.default_rng(9825000)
    t=0
    for _ in range(20):
        for i in rng.permutation(n).reshape(-1,32):
            t+=1
            for arm,gs in enumerate(gradients([x[i] for x in xs],params,labels[i])):
                for j,g in enumerate(gs):
                    m[arm][j]=.9*m[arm][j]+.1*g
                    v[arm][j]=.999*v[arm][j]+.001*g*g
                    params[arm][j]-=.003*(m[arm][j]/(1-.9**t))/(np.sqrt(v[arm][j]/(1-.999**t))+1e-8)
    return [[w.round(9) for w in arm] for arm in params]


def stencil(a,side):
    centers=np.rint(((a>38)*Y).sum((-2,-1))/(a>38).sum((-2,-1))).astype(int)
    w=np.array([[filters(c,side) for c in pair] for pair in centers])
    return unit(a.swapaxes(-2,-1)@w.swapaxes(-2,-1))[0]


def scores(a,models):
    xs=features(a)
    result={}
    for key,model in models.items():
        p,e=[encode(x,w)[0] for x,w in zip(xs,model)]
        result[key]=gap(p,e)
        if key=='learned':
            result['fixed']=gap(p,e,False)
            result['misaligned']=gap(p,np.roll(e,12,axis=2))
    wp,we=[baseline.profile(baseline.width(a[:,:,s]))[...,None] for s in (0,1)]
    result['width']=gap(wp,we)
    result['stencil']=gap(*(stencil(a[:,:,s],s) for s in (0,1)))
    brightness=a[:,:,1].mean((-2,-1))
    result['blank']=np.zeros_like(brightness)
    result['echo']=result['blank']+(brightness[:,0:1]-brightness[:,1:2])
    result['oracle']=result['blank']+[1,-1]
    return {k:np.where(abs(v)<=TOL,0.,v) for k,v in result.items()}


def summary(decisions,part=slice(None)):
    return {k:old.metrics(ok[part],keep[part]) for k,(ok,keep) in decisions.items()}


def evaluate(models,cal,base):
    dev=scores(cal,models)
    cuts={k:float(np.quantile(abs(v),.2)) for k,v in dev.items()}
    curve={k:float(np.quantile(abs(dev['learned']),k/100)) for k in (0,20,50,75,90)}
    flips=np.random.default_rng(9825002).random(len(base))<.5
    guesses=np.random.default_rng(9825003).integers(0,2,(len(base),2,2)).astype(bool)
    results={}
    for mode in MODES:
        batch=scene(base,mode,flips)
        raw=scores(batch,models)
        assert not raw['width'].any()
        d={k:old.decide(x,cuts[k]) for k,x in raw.items()}
        d['guesses']=(guesses==np.eye(2,dtype=bool),np.ones_like(guesses))
        results[mode]=dict(all=summary(d),ridge=summary(d,slice(0,None,2)),
                           step=summary(d,slice(1,None,2)),images=old.sha(batch.tobytes()),
                           risk={k:old.metrics(*old.decide(raw['learned'],t)) for k,t in curve.items()})
        if mode=='unknown':
            completed={k:(ok&keep).all((1,2)).astype(int) for k,(ok,keep) in d.items()}
            gains={k:float((completed['learned']-v).mean()) for k,v in completed.items()}
            delta=completed['learned']-completed['fixed']
            r=np.random.default_rng(9826000)
            boot=sum(r.choice(delta[i::2],(4000,160)).mean(1) for i in (0,1))/2
            interval=np.quantile(boot,[.025,.975]).tolist()
    primary=results['unknown']['all']['learned']['gate'] and interval[0]>0 and all(
        gains[k]>=.15 for k in ('fixed','misaligned','width','untrained','random_labels'))
    return dict(cuts=cuts,curve=curve,results=results,primary=primary,
                mirror=results['mirror']['all']['learned']['calls']==0,
                reversed_count=int(flips.sum()),gains=gains,interval=interval)


def build():
    if old.sha((ROOT/'reports/internal-echo-plan.md').read_bytes())!=LOCK:
        raise ValueError('Protocol changed')
    seen=set()
    hashes={}
    def load(part):
        a=generate(part)
        keys={old.sha(x.tobytes()) for x in a.reshape(-1,32,48)}
        if seen&keys or len(keys)!=4*len(a):
            raise ValueError('Repeated base image')
        seen.update(keys)
        hashes[part]=old.sha(a.tobytes())
        return a
    xs=features(load('train'))
    models=dict(learned=train(xs),random_labels=train(xs,True),untrained=init())
    del xs
    receipt=evaluate(models,load('cal'),load('test'))
    demo=load('demo')
    data=dict(weights=[[v.tolist() for v in arm] for arm in models['learned']],
              cut=receipt['cuts']['learned'],fixed=receipt['cuts']['fixed'],pixels=base64.b64encode(demo.tobytes()).decode())
    js='window.internalEcho = '+json.dumps(data,separators=(',',':'))+';\n'
    receipt.update(script=old.sha(Path(__file__).read_bytes()),plan=LOCK,hashes=hashes,
                   dependencies={Path(m.__file__).name:old.sha(Path(m.__file__).read_bytes())
                                 for m in (old,baseline)},unique_base_images=len(seen),
                   python=sys.version.split()[0],numpy=np.__version__,demo=old.sha(js.encode()))
    return json.dumps(receipt,sort_keys=True,indent=2)+'\n',js


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--demo',action='store_true')
    print(build()[int(p.parse_args().demo)],end='')
