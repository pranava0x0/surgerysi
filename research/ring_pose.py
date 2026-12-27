"""RP1. Fit two sensor maps from joint pose labels. NumPy only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LOCK = '0499bcbf1f48f2094aacfdda9a9850e185d08866c8ec4d85f7d2006d2eae9e33'
SPLITS = dict(train=(9931000,768),cal=(9932000,192),test=(9933000,320),
              demo=(9934000,8),null=(9937000,320))
X = np.arange(40)
POSE = np.array([(d,s) for d in (1,-1) for s in range(-8,9)])
INDEX = (POSE[:,0,None]*X+POSE[:,1,None])%40
INVERSE = np.argsort(INDEX,axis=1)
# Eight radial bins respond to two embedded signals in different proportions.
MIX = np.array([[[4,3,-2,-3,1,-2,3,-4],[-1,4,2,-3,4,1,-3,-2]],
                [[-2,3,4,-2,3,-4,-1,1],[3,-1,2,4,-3,1,-4,-2]]],float)
TOL = 1e-9
rng = np.random.default_rng


def sha(b):
    return hashlib.sha256(b).hexdigest()


def signals(r,fam):
    dist = abs((X-r.uniform(0,40,(2,2,5,1))+20)%40-20)
    z = dist/r.uniform(1.5,4,(2,2,5,1))
    if fam=='smooth':
        bumps = np.exp(-.5*z**2)
    elif fam=='ridge':
        bumps = np.maximum(0,1-z/1.4)
    else:
        bumps = (z<.85)
    a = (bumps*r.uniform(-1,1,(2,2,5,1))).sum(2).transpose(0,2,1)
    return a/np.maximum(.5,abs(a).max(1,keepdims=True))


def render(seed,fam):
    r = rng(seed)
    z = signals(r,fam)
    # Object-specific background fields are independent between sensors.
    frames = []
    for mix in MIX:
        background = signals(r,'smooth') @ np.array([[1]*8,[1,2,2,1,-1,-2,-2,-1]])
        a = 125 + 11*z @ mix + 17*background + r.normal(0,12,(2,40,8))
        frames.append(np.clip(a.round(),0,255).astype(np.uint8))
    return np.stack(frames)


def generate(part):
    start,n = SPLITS[part]
    return np.stack([render(start+i,'smooth' if part in ('train','cal')
                            else ('ridge','arc')[i%2]) for i in range(n)])


def poses(part):
    start,n = SPLITS[part]
    r = rng(start+100000)
    swap = r.integers(2,size=n)
    d = r.choice([-1,1],n)
    s = (r.integers(-4,5,n) if part in ('train','cal') else
         r.choice([-1,1],n)*r.integers(5,9,n))
    return np.stack([swap,d,s],axis=1)


def observe(a,y,mode='ordinary',other=None):
    b = a.copy()
    if mode=='mirror':
        b[:,:,1] = b[:,:,0,(-X)%40]
    if mode=='erased':
        b[:,1] = b[:,1].mean(1,keepdims=True)
    if mode=='null':
        b[:,1] = other[:,1]
    for pair,(swap,d,s) in zip(b,y):
        if mode=='outside':
            s += int(np.sign(s))*7
        pair[1] = pair[1,np.arange(2)^swap][:,(d*(X-s))%40]
    return b


def inputs(a):
    return [b-b.mean(2,keepdims=True) for b in (a[:,0],a[:,1])]


def encode(x,w):
    v = x @ w
    scale = np.maximum(1e-12,np.sqrt((v*v).sum((2,3),keepdims=True)))
    return v/scale,scale


def corr(p,e):
    # n × reference object × candidate object × pose
    return (p.reshape(len(p),2,-1) @
            e[:,:,INDEX].reshape(len(e),68,-1).transpose(0,2,1)).reshape(-1,2,2,34)


def phase(p,e):
    out = []
    for d in (1,-1):
        f = np.fft.fft(p[:,:,d*X],axis=2)
        g = np.fft.fft(e,axis=2)
        cross = f.conj()[:,:,None]*g[:,None]
        cross /= np.maximum(1e-10,abs(cross))
        cross[:,:,:,0] = 0
        c = np.fft.ifft(cross,axis=3).real.mean(-1)
        out.append(c[:,:,:,np.arange(-8,9)])
    return np.concatenate(out,axis=-1)


def joint(c,first=False):
    pairs = c[:,0] if first else (c[:,0]+c[:,1,::-1])/2
    return pairs.reshape(-1,68)


def init():
    return rng(9935000).normal(0,.3,(2,8,4))


def objective(xs,w,target):
    (p,pn),(e,en) = [encode(x,v) for x,v in zip(xs,w)]
    logits = 24*joint(corr(p,e))
    logits -= logits.max(1,keepdims=True)
    prob = np.exp(logits)
    prob /= prob.sum(1,keepdims=True)
    ix = np.arange(len(target)),target
    loss = -np.log(prob[ix]).mean()
    prob[ix] -= 1
    g = prob.reshape(-1,2,34)*(12/len(target))
    grad = []
    for x,z,n,peer,idx in zip(xs,(p,e),(pn,en),(e,p),(INDEX,INVERSE)):
        aligned = peer[:,:,idx].reshape(len(g),2,34,-1)
        dz = sum(g[:,s:s+1,None,:] @ aligned[:,np.arange(2)^s] for s in (0,1))
        dz = dz.reshape(z.shape)
        raw = (dz-z*(dz*z).sum((2,3),keepdims=True))/n
        grad.append(x.reshape(-1,8).T @ raw.reshape(-1,4))
    return loss,np.stack(grad)


def train(a,y):
    xs = inputs(a)
    target = y[:,0]*34+(y[:,1]<0)*17+y[:,2]+8
    w = init()
    r = rng(9935000)
    t,m,v = 0,0,0
    losses = []
    for _ in range(16):
        epoch = []
        for i in r.permutation(len(y)).reshape(-1,32):
            loss,grad = objective([x[i] for x in xs],w,target[i])
            epoch.append(loss)
            t += 1
            m = .9*m+.1*grad
            v = .999*v+.001*grad**2
            w -= .015*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8)
        losses.append(round(float(np.mean(epoch)),8))
    return w.round(9),losses


def policies(w):
    return dict(learned=w,known=np.linalg.pinv(MIX),random=init(),
                radial=np.tile(np.array([1]*4+[-1]*4)[None,:,None],(2,1,1)),
                raw=np.stack([np.eye(8)]*2))


def scores(a,w):
    xs = inputs(a)
    out = {}
    for key,arms in policies(w).items():
        p,e = [encode(x,v)[0] for x,v in zip(xs,arms)]
        c = corr(p,e)
        out[key] = joint(c)
        if key=='learned':
            out['first'] = joint(c,True)
        if key=='known':
            out['phase'] = joint(phase(p,e))
    out['blank'] = np.zeros_like(out['learned'])
    return out


def read(a):
    best = a.argmax(1)
    top = np.sort(a,axis=1)[:,-2:]
    gap = top[:,1]-top[:,0]
    confidence = np.minimum(top[:,1],3*gap)
    return np.column_stack([best//34,POSE[best%34]]),confidence,gap>TOL


def metrics(pred,conf,valid,y,cut,mode):
    keep = valid & (conf>=cut)
    n = int(keep.sum())
    out = dict(n=len(y),calls=n,withheld=len(y)-n,ties=int((~valid).sum()))
    if mode!='ordinary':
        out['pass'] = n==0 if mode in ('mirror','erased') else n<=.05*len(y)
        return out,None
    equal = pred==y
    ok = equal.all(1)
    k = int(.8*len(y))
    rank = np.argsort(-conf,kind='stable')
    matched = rank[valid[rank]][:k]
    wrong = int((keep&~ok).sum())
    out.update(forced=int(ok.sum()),components=equal.sum(0).tolist(),
               called_components=equal[keep].sum(0).tolist(),wrong=wrong,
               risk=wrong/n if n else None,matched_n=len(matched),
               matched_wrong=int((~ok[matched]).sum()),
               gate=bool(n>=.7*len(y) and wrong<=.1*n))
    return out,keep&ok


def evaluate(base,y,other,w,cal):
    cuts = {k:float(np.quantile(read(a)[1],.2)) for k,a in scores(cal,w).items()}
    result = {}
    good = {}
    for mode in ('ordinary','erased','mirror','outside','null'):
        a = observe(base,y,mode,other)
        rows = {}
        for key,score in scores(a,w).items():
            pred,conf,valid = read(score)
            rows[key],passed = metrics(pred,conf,valid,y,cuts[key],mode)
            if mode=='ordinary':
                good[key] = passed
                for j,f in enumerate(('ridge','arc')):
                    rows[key][f] = metrics(pred[j::2],conf[j::2],valid[j::2],
                                           y[j::2],cuts[key],mode)[0]
        result[mode] = rows
    ci = {}
    for key in ('radial','known'):
        delta = good['learned'].astype(int)-good[key]
        r = rng(9936000)
        sample = sum(r.choice(delta[j::2],(4000,160)).mean(1) for j in (0,1))/2
        ci[key] = [float(delta.mean()),*np.quantile(sample,[.025,.975]).tolist()]
    o = result['ordinary']
    def better(key,threshold):
        return (o[key]['matched_n']==o['learned']['matched_n']==256 and
                o[key]['matched_wrong']-o['learned']['matched_wrong']>=threshold)
    return dict(cuts=cuts,results=result,paired=ci,
                ordinary=o['learned']['gate'] and better('radial',26),
                advantage=ci['known'][1]>0 and better('known',1),
                rejection=all(v['learned']['pass'] for k,v in result.items() if k!='ordinary'))


def build():
    if sha((ROOT/'reports/ring-pose-plan.md').read_bytes())!=LOCK:
        raise ValueError('Plan mismatch')
    seen = set()
    hashes = {}
    def load(part):
        a = generate(part)
        keys = {sha(im.tobytes()) for im in a.reshape(-1,40,8)}
        if keys&seen or len(keys)!=4*len(a):
            raise ValueError('Repeated strip')
        seen.update(keys)
        hashes[part] = [sha(a.tobytes()),sha(poses(part).astype('<i8').tobytes())]
        return a
    w,loss = train(observe(load('train'),poses('train')),poses('train'))
    cal = observe(load('cal'),poses('cal'))
    result = evaluate(load('test'),poses('test'),load('null'),w,cal)
    demo = load('demo')
    data = dict(w=w.tolist(),inverse=np.linalg.pinv(MIX).round(12).tolist(),
                cuts=result['cuts'],demo=demo.tolist(),poses=poses('demo').tolist())
    js = 'window.ringPose = '+json.dumps(data,separators=(',',':'))+';\n'
    result.update(loss=loss,plan=LOCK,hashes=hashes,unique=len(seen),
                  python=sys.version.split()[0],numpy=np.__version__,demo=sha(js.encode()),
                  script=sha(Path(__file__).read_bytes()))
    return json.dumps(result,indent=2,sort_keys=True)+'\n',js


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo',action='store_true')
    print(build()[int(parser.parse_args().demo)],end='')
