"""RP3. Timing witnesses in synthetic annular movies. Offline, NumPy only."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
import ring_pose as rp
import ring_reject as rr

ROOT = rp.ROOT
LOCK = 'b1c952016daa3cf38669fcd2e3deb08d134e8aa38ffb177194df8f8eb3780931'
BLOCK = {'fit':(14100000,256),'cal':(14200000,160),'test':(14300000,240)}
GROUPS = ('valid','outside','partial','unrelated')
CASES = GROUPS+('delay',)
VIEWS = ('base','updated','stale')
NEW = np.stack([rp.MIX[0][:,[4,0,7,2,5,3,6,1]],rp.MIX[1][:,[5,1,7,3,0,6,2,4]]])
T = np.arange(6)
NAMES = ('peak','weaker','spatial_lead','pose_gap','motion_mean','motion_min',
         'time_lead','ring_lead','joint_spread')
rng = np.random.default_rng


def pattern(r,kind):
    if kind!='caps':
        return rp.signals(r,kind)
    dist = abs((rp.X-r.uniform(0,40,(2,2,5,1))+20)%40-20)
    rad = r.uniform(3,7,(2,2,5,1))
    basis = (1+np.cos(np.pi*np.minimum(1,dist/rad)))/2
    z = (basis*r.uniform(-1,1,(2,2,5,1))).sum(2).transpose(0,2,1)
    return z/np.maximum(.5,abs(z).max(1,keepdims=True))


def source(seed,kind):
    r = rng(seed)
    static,u,v = [pattern(r,kind) for _ in range(3)]
    angle = (T[:,None,None,None]*np.pi/3+r.uniform(0,2*np.pi,(2,1,2)))
    z = .85*static+.66*(u*np.sin(angle)+v*np.cos(angle))
    bg = np.stack([rp.signals(r,'smooth') for _ in range(2)]) @ rr.BG
    noise = 125 + 16*bg + r.normal(0,12,(6,2,2,40,8))
    return z,noise


def movie(z,noise,mix):
    return np.clip((11*z[:,None] @ mix[:,None]+noise).round(),0,255).astype(np.uint8)


def plan(part,group):
    start,n = BLOCK[part]
    seeds = start+10000*GROUPS.index(group)+np.arange(n)
    r = rng(seeds[0]+1000000)
    offset = (r.integers(0,2,n)+(9 if group=='outside' else 7))*r.choice([-1,1],n)
    pose = np.stack([r.integers(0,2,n),r.choice([-1,1],n),offset],axis=1)
    return seeds,pose,r.integers(0,2,n),r.choice([-1,1],n)


def make(part,group,mix):
    seeds,pose,replaced,lag = plan(part,group)
    kinds = ('arc','caps') if part=='test' else ('smooth','ridge')
    obs = []
    keys = []
    for i,seed in enumerate(seeds):
        kind = kinds[i%2]
        a = movie(*source(seed,kind),mix)
        keys.append(rp.sha(a.tobytes()))
        if group in ('partial','unrelated'):
            donor = movie(*source(seed+5000,kind),mix)
            keys.append(rp.sha(donor.tobytes()))
            which = replaced[i] if group=='partial' else slice(None)
            a[:,1,which] = donor[:,1,which]
        obs.append(rp.observe(a,np.tile(pose[i],(6,1))))
    return np.stack(obs),pose,lag,keys


def delay(a,lag):
    b = a.copy()
    b[:,:,1] = a[np.arange(len(a))[:,None],(T-lag[:,None])%6,1]
    return b


def correlations(p,e):
    # n × time × 2 objects × 40 sectors × 2 recovered channels
    n,t = p.shape[:2]
    p,e = [v.reshape(-1,2,40,2) for v in (p,e)]
    p,e = [v/np.maximum(1e-12,np.linalg.norm(v,axis=(2,3),keepdims=True)) for v in (p,e)]
    c = (p.reshape(n*t,2,80) @
         e[:,:,rr.INDEX].reshape(n*t,160,80).transpose(0,2,1)).reshape(n,t,2,2,80)
    c = c.mean(1)
    return np.stack([c[:,0],c[:,1,::-1]],axis=-1).reshape(n,160,2)


def propose(c):
    joint = c.mean(-1)
    best = np.where(rr.INSIDE,joint,-np.inf).argmax(1)
    ix = np.arange(len(c))
    peak = joint[ix,best]
    weak = c[ix,best].min(1)
    gap = peak-np.sort(joint[:,rr.INSIDE],axis=1)[:,-2]
    lead = np.minimum(gap,peak-joint[:,~rr.INSIDE].max(1))
    spatial = np.minimum(weak,4*lead)
    return rr.POSE[best],gap>rp.TOL,spatial,(peak,weak,lead,gap,joint.std(1))


def motion(p,e,pose):
    # Per-ring temporal residuals. Reuse the spatial proposal at every lag.
    b,d,s = pose.T
    aligned = e[np.arange(len(e))[:,None,None,None],T[None,:,None,None],
                (b[:,None]^np.arange(2))[:,None,:,None],
                ((d[:,None]*rp.X+s[:,None])%40)[:,None,None,:]]
    def unit(v):
        v = v-v.mean(1,keepdims=True)
        scale = np.sqrt((v*v).sum((1,3,4),keepdims=True))
        return v/np.maximum(scale,1e-10)
    p,e = unit(p),unit(aligned)
    return np.stack([(p*np.roll(e,l,axis=1)).sum((1,3,4)) for l in T],axis=1)


def features(a,inv):
    b = a.astype(float)
    def decode(x):
        z = (x-x.mean(-2,keepdims=True)) @ inv[None,None,:,None]
        return z[:,:,0],z[:,:,1]
    blind,t0,s0,_ = propose(correlations(*decode(b.mean(1,keepdims=True))))
    p,e = decode(b)
    pose,tie_free,spatial,(peak,weak,lead,gap,spread) = propose(correlations(p,e))
    time = motion(p,e,pose)
    sync = time[:,0]
    mean = time.mean(-1)
    time_lead = mean[:,0]-mean[:,1:].max(1)
    ring_lead = (sync-time[:,1:].max(1)).min(1)
    confidence = np.minimum.reduce([spatial,sync.min(1),2*time_lead])
    x = np.stack([peak,weak,lead,gap,mean[:,0],sync.min(1),time_lead,ring_lead,spread],axis=1)
    return dict(x=x,pose=pose,valid=tie_free,paired=spatial,consistency=confidence,
                blind_pose=blind,blind_valid=t0,blind=s0,lag=mean)


def extract(a,inv,y,positive):
    blocks = [features(a[i:i+16],inv) for i in range(0,len(a),16)]
    row = {k:np.concatenate([v[k] for v in blocks]) for k in blocks[0]}
    row.update(ok=(row['pose']==y).all(1)&positive,
               blind_ok=(row['blind_pose']==y).all(1)&positive,mag=abs(y[:,2]))
    return row


def collect(part,view,seen,hashes):
    rows = {}
    mix = rp.MIX if view=='base' else NEW
    inv = rr.inverse(mix if view!='stale' else rp.MIX)
    for group in GROUPS:
        a,y,lag,keys = make(part,group,mix)
        if view=='base':
            if len(set(keys))!=len(keys) or seen.intersection(keys):
                raise ValueError('Source movie repeated')
            seen.update(keys)
        cases = {group:a}
        if group=='valid':
            cases['delay'] = delay(a,lag)
            if part=='test':
                cases['joint'] = np.roll(a,1,axis=1)
                still = np.repeat(a[:,:1],6,axis=1)
                if not np.array_equal(delay(still,lag),still):
                    raise ValueError('Static twins differ')
                cases['still'] = still
        for k,v in cases.items():
            digest = rp.sha(v.tobytes())
            if view=='stale' and hashes[f'{part}/updated/{k}']!=digest:
                raise ValueError('Changed transfer input')
            hashes[f'{part}/{view}/{k}'] = digest
            rows[k] = extract(v,inv,y,k in ('valid','joint','still'))
    if not np.array_equal(rows['valid']['blind'],rows['delay']['blind']):
        raise ValueError('Time averaging changed under cyclic shift')
    return rows


def sigmoid(a):
    return 1/(1+np.exp(-np.clip(a,-60,60)))


def fit(rows):
    x = np.concatenate([rows[k]['x'] for k in CASES])
    y = np.concatenate([rows[k]['ok'] for k in CASES]).astype(float)
    mu,sd = x.mean(0),x.std(0)
    z = np.column_stack([(x-mu)/sd,np.ones(len(x))])
    weights = np.repeat([2.5]+[.625]*4,len(y)//5)
    models = {}
    for method in ('learned','shuffled'):
        w = np.zeros(z.shape[1])
        ix = np.arange(len(x)) if method=='learned' else rng(14500000).permutation(len(x))
        for _ in range(600):
            err = (sigmoid(z @ w)-y[ix])*weights[ix]
            g = z.T @ err/len(x)
            g[:-1] += .002*w[:-1]
            w -= .12*g
        models[method] = w
    return mu,sd,models


def score(row,model):
    mu,sd,models = model
    v = (row['x']-mu)/sd
    out = {name:sigmoid(v @ w[:-1]+w[-1]) for name,w in models.items()}
    out.update({name:row[name] for name in ('blind','paired','consistency')})
    return out


def thresholds(rows,model):
    q = {}
    for k in CASES:
        for name,a in score(rows[k],model).items():
            q.setdefault(name,{})[k] = float(np.quantile(a,.1 if k=='valid' else .975))
    return {name:max(t.values()) for name,t in q.items()},q


def bootstrap(delta):
    r = rng(14510000)
    n = len(delta)//2
    b = sum(r.choice(delta[i::2],(4000,n)).mean(1) for i in (0,1))/2
    return [float(delta.mean()),*np.quantile(b,[.025,.975]).tolist()]


def metrics(ok,called,score):
    n = len(ok)
    c = int(called.sum())
    wrong = int((called&~ok).sum())
    return dict(n=n,calls=c,withheld=n-c,exact=int((ok&called).sum()),
                forced=int(ok.sum()),wrong=wrong,median=float(np.median(score)),
                risk=wrong/c if c else None)


def evaluate(rows,model,cuts):
    events = {}
    policies = {}
    for k,row in rows.items():
        for name,s in score(row,model).items():
            prefix = 'blind_' if name=='blind' else ''
            ok = row[prefix+'ok']
            called = (s>cuts[name]) & row[prefix+'valid']
            m = metrics(ok,called,s)
            if k in ('valid','outside'):
                edge = row['mag']==(8 if k=='valid' else 9)
                m['boundary'] = metrics(ok[edge],called[edge],s[edge])
            if name in ('learned','shuffled'):
                m['brier'] = float(((s-ok)**2).mean())
            policies.setdefault(name,{})[k] = m
            events.setdefault(name,{})[k] = (called,called&ok)
    gates = {}
    controls = {}
    for name,table in policies.items():
        v = table['valid']
        gates[name] = (v['calls']>=.75*v['n'] and v['wrong']<=.05*v['calls']
                       and all(table[k]['calls']<=.05*table[k]['n'] for k in CASES[1:]))
        if 'joint' in rows:
            both = events[name]
            controls[name] = dict(joint_changes=int((both['valid'][0]!=both['joint'][0]).sum()),
                                   still_delay_calls=int(both['still'][0].sum()),
                                   valid_accepted_delay_rejected=int((both['valid'][1]&~both['delay'][0]).sum()))
    pairs = {}
    for a,b in [('consistency','blind'),('consistency','paired'),('learned','consistency')]:
        pairs[a+'-'+b] = {k:bootstrap(events[a][k][i].astype(int)-events[b][k][i])
                          for k,i in [('valid',1),('delay',0)]}
    return dict(policies=policies,gates=gates,controls=controls,paired=pairs)


def build():
    if rp.sha((ROOT/'reports/ring-sync-plan.md').read_bytes())!=LOCK:
        raise ValueError('Plan mismatch')
    hashes,seen = {},set()
    train = collect('fit','base',seen,hashes)
    model = fit(train)
    cal = collect('cal','base',seen,hashes)
    cuts,q = thresholds(cal,model)
    test = {}
    for view in VIEWS:
        rows = collect('test',view,seen,hashes)
        test[view] = evaluate(rows,model,cuts)
    primary = True
    for view in VIEWS[:2]:
        diff = test[view]['paired']['consistency-blind']['valid']
        primary &= test[view]['gates']['consistency'] and diff[0]>=.2 and diff[1]>0
    mu,sd,models = model
    record = dict(plan=LOCK,script=rp.sha(Path(__file__).read_bytes()),hashes=hashes,
                  dependencies={p.name:rp.sha(p.read_bytes()) for p in
                                (Path(rp.__file__),Path(rr.__file__),rr.ARCHIVE)},
                  unique_base_movies=len(seen),python=sys.version.split()[0],numpy=np.__version__,
                  features=NAMES,mean=mu.tolist(),sd=sd.tolist(),cuts=cuts,quantiles=q,
                  weights={k:w.tolist() for k,w in models.items()},primary=primary,
                  calibration=evaluate(cal,model,cuts),test=test)
    return json.dumps(record,sort_keys=True,indent=2)+'\n'


def demo(receipt):
    # Independent teaching movie. Display one ring at the simulator's reference pose.
    record = json.loads(receipt)
    model = (np.array(record['mean']),np.array(record['sd']),
             {k:np.array(w) for k,w in record['weights'].items()})
    a = movie(*source(14400000,'arc'),rp.MIX)
    b = rp.observe(a,np.tile([1,-1,8],(6,1)))[None]
    inv = rr.inverse(rp.MIX)
    rings = []
    for i in range(2):
        z = a[:,i,0].astype(float) @ inv[i]
        rings.append((z-z.mean(1,keepdims=True))[:,:,0].round(4).tolist())
    states = {}
    for name,v in [('sync',b),('late',delay(b,np.array([1]))),
                   ('still',np.repeat(b[:,:1],6,axis=1))]:
        row = features(v,inv)
        scores = score(row,model)
        states[name] = {key:[float(scores[key][0]),
                             bool(scores[key][0]>record['cuts'][key] and
                                  row['blind_valid' if key=='blind' else 'valid'][0])]
                        for key in ('blind','paired','learned')}
    return 'window.syncRings = '+json.dumps(dict(rings=rings,states=states),
                                             separators=(',',':'))+';\n'


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo',action='store_true')
    receipt = build()
    print(demo(receipt) if parser.parse_args().demo else receipt,end='')
