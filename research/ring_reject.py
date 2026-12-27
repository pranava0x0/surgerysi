"""RP2. Learn to reject invalid joint ring poses, using synthetic strips only."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
import ring_pose as rp

ROOT = rp.ROOT
LOCK = '758383319959a39d3f1d83c9c1b8a683c37afa477745e66c4924987f7ccbbe35'
SPLIT = dict(train=(12100000,512),cal=(12200000,192),test=(12300000,320))
STRATA = ('ordinary','unrelated','partial','outside')
SENSORS = ('base','gain','new','stale')
BG = np.array([[1]*8,[1,2,2,1,-1,-2,-2,-1]])
REMIX = np.stack([rp.MIX[0][:,[3,1,6,4,0,7,5,2]],rp.MIX[1][:,[7,2,3,6,5,1,0,4]]])
GAIN = np.array([[.5,1.45,.7,1.3,.6,1.5,.55,1.35],
                 [1.45,.5,1.35,.65,1.35,.6,1.5,.7]])
POSE = np.array([[b,d,s] for b in (0,1) for d in (1,-1) for s in range(-20,20)])
INSIDE = abs(POSE[:,2])<=8
INDEX = (POSE[:80,1,None]*rp.X+POSE[:80,2,None])%40
NAMES = ('peak','weak','gap','outside','guard_gap','other_order','regret_low','regret_high',
         'spread','imbalance')
ARCHIVE = ROOT/'docs/ring-weights.js'
OLD = json.loads(ARCHIVE.read_text().split(' = ')[1][:-2])
rng = np.random.default_rng


def inverse(mix):
    # The background directions are supplied. Discard their fitted coefficients.
    return np.stack([np.linalg.pinv(np.vstack([m,BG]))[:,:2] for m in mix]).round(12)


def draw(seed,fam):
    r = rng(seed)
    signal = rp.signals(r,fam)
    noise = []
    for _ in (0,1):
        background = rp.signals(r,'smooth') @ BG
        noise.append(125 + 17*background + r.normal(0,12,(2,40,8)))
    return signal,np.stack(noise)


def source(part,key,donor=False):
    start,n = SPLIT[part]
    offset = start+10000*STRATA.index(key)+5000*int(donor)
    return [np.stack(v) for v in zip(*(draw(offset+i,('ridge','arc')[i%2]
                                     if part=='test' else 'smooth') for i in range(n)))]


def pixels(source_data,sensor):
    z,noise = source_data
    mix = REMIX if sensor in ('new','stale') else rp.MIX*GAIN if sensor=='gain' else rp.MIX
    return np.clip((11*z[:,None] @ mix[None,:,None]+noise).round(),0,255).astype(np.uint8)


def poses(part,key):
    start,n = SPLIT[part]
    r = rng(start+10000*STRATA.index(key)+1000000)
    swap = r.integers(2,size=n)
    d = r.choice([-1,1],n)
    if key=='outside':
        s = r.choice([-1,1],n)*r.integers(*( (9,11) if part=='test' else (12,19) ),size=n)
    else:
        s = r.integers(-8,9,n)
    return np.stack([swap,d,s],axis=1),r.integers(2,size=n)


def combine(a,donor,key,replace):
    b = a.copy()
    if key=='partial':
        ix = np.arange(len(b))
        b[ix,1,replace] = donor[ix,1,replace]
    if key=='unrelated':
        b[:,1] = donor[:,1]
    return b


def evidence(a,inv):
    # All 160 hypotheses use the same observations. No ground truth or family argument.
    p,e = [rp.encode(x,w)[0] for x,w in zip(rp.inputs(a),inv)]
    sim = (p.reshape(len(p),2,-1) @
           e[:,:,INDEX].reshape(len(e),160,-1).transpose(0,2,1)).reshape(-1,2,2,80)
    individual = np.stack([sim[:,0],sim[:,1,::-1]],axis=-1).reshape(-1,160,2)
    joint = individual.mean(-1)
    ix = np.arange(len(a))
    best = np.where(INSIDE,joint,-np.inf).argmax(1)
    peak = joint[ix,best]
    weak,strong = np.sort(individual[ix,best],axis=1).T
    other = joint.reshape(-1,2,80)[ix,1-best//80].max(1)
    gap = peak-np.sort(joint[:,INSIDE],axis=1)[:,-2]
    outside = joint[:,~INSIDE].max(1)
    regret = individual.max(1)-individual[ix,best]
    lo,hi = np.sort(regret,axis=1).T
    features = np.stack([peak,weak,gap,outside,peak-outside,peak-other,lo,hi,
                         joint.std(1),strong-weak],axis=1)
    return features,POSE[best]


def prepare(a,y,key,inv,archived=True):
    f,pred = evidence(a,inv)
    ok = (pred==y).all(1) & (key=='ordinary')
    row = dict(x=f,ok=ok)
    if archived:
        p,e = [rp.encode(x,np.array(w))[0] for x,w in zip(rp.inputs(a),OLD['w'])]
        pose,conf,valid = rp.read(rp.joint(rp.corr(p,e)))
        row['old'] = (conf,valid,(pose==y).all(1)&(key=='ordinary'))
    return row


def init():
    r = rng(12400000)
    return [r.normal(0,.3,(len(NAMES),12)),np.zeros(12),r.normal(0,.3,12),np.zeros(1)]


def forward(x,params):
    a,b,c,d = params
    h = np.tanh(x @ a+b)
    return 1/(1+np.exp(-(h @ c+d))),h


def grads(x,y,weight,params):
    score,h = forward(x,params)
    g = (score-y)*weight/len(y)
    dh = g[:,None]*params[2]*(1-h*h)
    return [x.T @ dh,dh.sum(0),h.T @ g,np.array([g.sum()])]


def fit(x,y,weight,shuffle=False):
    params = init()
    r = rng(12400000)
    if shuffle:
        # Permute labels and their weights together to retain the weighted class prior.
        perm = rng(12400001).permutation(len(y))
        y,weight = y[perm],weight[perm]
    m,v = [[np.zeros_like(w) for w in params] for _ in range(2)]
    t = 0
    for _ in range(30):
        for ix in r.permutation(len(y)).reshape(-1,64):
            t += 1
            for j,g in enumerate(grads(x[ix],y[ix],weight[ix],params)):
                m[j] = .9*m[j]+.1*g
                v[j] = .999*v[j]+.001*g*g
                params[j] -= .01*m[j]/(1-.9**t)/(np.sqrt(v[j]/(1-.999**t))+1e-8)
    return [w.round(10) for w in params]


def learn(rows):
    a = np.concatenate([rows[k]['x'] for k in STRATA])
    y = np.concatenate([rows[k]['ok'] for k in STRATA]).astype(float)
    weight = np.repeat([2.,2/3,2/3,2/3],len(y)//4)
    mu,sd = a.mean(0),a.std(0)
    x = (a-mu)/sd
    models = dict(learned=fit(x,y,weight),shuffled=fit(x,y,weight,True),untrained=init())
    return mu,sd,models


def scores(row,model):
    mu,sd,networks = model
    x = row['x']
    peak,weak,gap,_,guard = x.T[:5]
    scores = {k:forward((x-mu)/sd,p)[0] for k,p in networks.items()}
    scores.update(robust=np.minimum(weak,4*np.minimum(gap,guard)),
                  local=np.minimum(weak,4*gap),margin=np.minimum(peak,3*gap))
    return {**{k:(v,gap>rp.TOL,row['ok']) for k,v in scores.items()},'rp1':row['old']}


def calibrate(rows):
    cuts,quantiles = {},{}
    for name in rows['ordinary']:
        if name=='rp1':
            cuts[name] = OLD['cuts']['learned']
            continue
        q = {k:float(np.quantile(rows[k][name][0],.2 if k=='ordinary' else .95))
             for k in STRATA}
        cuts[name] = max(q.values())
        quantiles[name] = q
    return cuts,quantiles


def ci(delta):
    r = rng(12410000)
    boot = sum(r.choice(delta[j::2],(4000,len(delta)//2)).mean(1) for j in (0,1))/2
    return [float(delta.mean()),*np.quantile(boot,[.025,.975]).tolist()]


def evaluate(rows,cuts):
    results,events = {},{}
    for name,cut in cuts.items():
        table = {}
        events[name] = {}
        v,valid,_ = rows['ordinary'][name]
        indices = np.argsort(-v,kind='stable')
        keep = indices[valid[indices]][:int(.8*len(v))]
        boundary = float(v[keep[-1]]) if len(keep) else None
        for k,s in rows.items():
            conf,valid,ok = s[name]
            calls = valid & ((conf>=cut) if name=='rp1' else (conf>cut))
            selected = valid & (conf>=boundary) if boundary is not None else np.zeros_like(valid)
            if k=='ordinary':
                selected[:] = False
                selected[keep] = True
            n,c = len(ok),int(calls.sum())
            row = dict(n=n,calls=c,ties=int((~valid).sum()),withheld=n-c,
                       median=float(np.median(conf)),top80_calls=int(selected.sum()))
            if name in ('learned','untrained','shuffled'):
                row['brier'] = float(np.mean((conf-ok)**2))
                row['mean_score'] = float(conf.mean())
            if k=='ordinary':
                right = calls&ok
                wrong = int((calls&~ok).sum())
                row.update(correct=int(right.sum()),wrong=wrong,misses=int((~right).sum()),
                           correct_withheld=int((~calls&ok).sum()),forced=int(ok.sum()),
                           top80_wrong=int((selected&~ok).sum()),top80_boundary=boundary,
                           coverage=c/n,risk=wrong/c if c else None,
                           passed=bool(c>=.70*n and wrong<=.05*c))
                events[name][k] = right
            else:
                row['passed'] = c==0 if k in ('mirror','erased') else c<=.05*n
                events[name][k] = calls
            table[k] = row
        results[name] = dict(rows=table,passed=all(v['passed'] for v in table.values()))
    paired = {k:ci(events['learned'][k].astype(int)-events['robust'][k]) for k in STRATA}
    return dict(policies=results,paired=paired)


def build():
    if rp.sha((ROOT/'reports/ring-reject-plan.md').read_bytes())!=LOCK:
        raise ValueError('Plan changed')
    seen,hashes = set(),{}
    def block(part,sensors):
        out = {s:{} for s in sensors}
        for k in STRATA:
            base = source(part,k)
            donor = source(part,k,True) if k in ('partial','unrelated') else None
            y,replace = poses(part,k)
            for sensor in sensors:
                inv = inverse(REMIX if sensor=='new' else rp.MIX)
                pair = pixels(base,sensor)
                alt = pixels(donor,sensor) if donor else None
                if sensor=='base':
                    for batch in [pair,alt]:
                        if batch is None:
                            continue
                        keys = {rp.sha(strip.tobytes()) for strip in batch.reshape(-1,40,8)}
                        if keys&seen or len(keys)!=4*len(batch):
                            raise ValueError('Repeated source strip')
                        seen.update(keys)
                b = combine(pair,alt,k,replace)
                a = rp.observe(b,y)
                digest = rp.sha(a.tobytes())
                if sensor=='stale' and digest!=hashes[f'{part}/new/{k}']:
                    raise ValueError('Mismatched sensor replay')
                hashes[f'{part}/{sensor}/{k}'] = digest
                out[sensor][k] = prepare(a,y,k,inv,part!='train')
                if k=='ordinary' and part=='test':
                    for mode in ('mirror','erased'):
                        out[sensor][mode] = prepare(rp.observe(b,y,mode),y,mode,inv)
        return out
    train = block('train',['base'])['base']
    model = learn(train)
    cal = block('cal',['base'])['base']
    dev = {k:scores(v,model) for k,v in cal.items()}
    cuts,quantiles = calibrate(dev)
    test = block('test',SENSORS)
    results = {s:evaluate({k:scores(v,model) for k,v in data.items()},cuts)
               for s,data in test.items()}
    mu,sd,nets = model
    data = dict(mu=mu.tolist(),sd=sd.tolist(),params=[w.tolist() for w in nets['learned']],
                cuts=cuts,inverse=inverse(rp.MIX).tolist())
    js = 'window.ringReject = '+json.dumps(data,separators=(',',':'))+';\n'
    record = dict(plan=LOCK,script=rp.sha(Path(__file__).read_bytes()),unique_base_strips=len(seen),
                  dependencies={p.name:rp.sha(p.read_bytes()) for p in (ARCHIVE,Path(rp.__file__))},
                  hashes=hashes,export=rp.sha(js.encode()),cuts=cuts,quantiles=quantiles,
                  python=sys.version.split()[0],numpy=np.__version__,features=NAMES,
                  training_correct=int(train['ordinary']['ok'].sum()),
                  calibration=evaluate(dev,cuts),results=results,
                  transfer=all(v['policies']['learned']['passed'] for v in results.values()))
    return json.dumps(record,sort_keys=True,indent=2)+'\n',js


def chart(receipt):
    # Browser displays the locked aggregate outcomes, with no fitting or scoring.
    data = {}
    for sensor,suite in json.loads(receipt)['results'].items():
        data[sensor] = {}
        for method in ('learned','robust','rp1','untrained'):
            rows = suite['policies'][method]['rows']
            data[sensor][method] = [
                [rows['ordinary'][prefix+field] for field in ('calls','wrong')] +
                [rows[k][prefix+'calls'] for k in STRATA[1:]]
                for prefix in ('','top80_')]
    return 'window.ringOutcomes = '+json.dumps(data,separators=(',',':'))+';\n'


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--weights',action='store_true')
    mode.add_argument('--chart',action='store_true')
    args = parser.parse_args()
    receipt,weights = build()
    print(chart(receipt) if args.chart else weights if args.weights else receipt,end='')
