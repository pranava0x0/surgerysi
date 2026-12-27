"""RP4. Clock and pixel evidence under missing, repeated and asynchronous samples."""
import argparse
import json
from pathlib import Path
import numpy as np
import sys
import ring_sync as rs
from ring_sync import rp, rr

ROOT = rp.ROOT
PLAN = '480e4c37b8b509a1f21ba944248a0bea447038c9913e584603a66e3ae83d510b'
PRIOR = ROOT/'reports/ring-sync-receipt.json'
if rp.sha(PRIOR.read_bytes())!='fa0f2e3c1cb375e31aff50ffc9cf055bdee9e1fdb6e7917875556b08445c227f':
    raise ValueError('RP3 receipt changed')
RP3 = json.loads(PRIOR.read_text())
MODEL = (np.array(RP3['mean']),np.array(RP3['sd']),{'learned':np.array(RP3['weights']['learned'])})
INV = rr.inverse(rp.MIX)
BLOCK = dict(cal=(15100000,144),test=(15200000,288),demo=(15300000,1))
AMP = (0.,.25,.85)
IDS = np.arange(15)
SYNC = [0,2,4,8,10,12]
PAD = [0,2,2,8,10,12]
CONTIG = [0,2,4,6,8,10]
SCHEDULES = dict(valid=(SYNC,SYNC),slip=(SYNC,[0,2,6,8,10,12]),
                 half=(SYNC,[0,2,5,8,10,12]),pad=(SYNC,PAD),both=(PAD,PAD),
                 tail=(SYNC,[0,2,4,10,12,14]),donor=(SYNC,SYNC),common=(CONTIG,CONTIG))
TIMING = ('slip','half','pad','both','tail')
POLICIES = {
    'learned':('learned',None),'physics':('consistency',None),'local':('local',None),
    'spatial':('paired',None),'fine_spatial':('paired','fine'),'fine_learned':('learned','fine'),
    'coarse':('paired','coarse'),'missing':('paired','missing'),'arrival':('paired','arrival'),
    'fallback':('learned','fallback')}


def design(part):
    start,n = BLOCK[part]
    idx = np.arange(n)
    if part=='demo':
        return np.array([[start,0,2,1,1,-1,8,0]])
    r = np.random.default_rng(start+1000000)
    return np.column_stack([start+idx,idx//9%2,idx//3%3,idx%3,r.integers(2,size=n),
                            r.choice([-1,1],n),r.choice([-8,-7,7,8],n),r.integers(2,size=n)])


def render(seed,kind,regime,amplitudes):
    r = np.random.default_rng(seed)
    base,u,v = [rs.pattern(r,kind) for _ in range(3)]
    t = IDS[:,None,None,None]/2
    if regime==0:
        steps = r.uniform(.12,1.1,(len(t),2,1,2))
        angle = steps.cumsum(0)+r.uniform(0,2*np.pi,(2,1,2))
        a,b = np.sin(angle),np.cos(angle)
    else:
        z = (t-r.uniform(1.2,4.8,(2,1,2)))/r.uniform(.55,1.6,(2,1,2))
        a = np.maximum(0,1-z*z)**2
        b = a*z*3
    signals = .85*base+np.array(amplitudes)[None,:,None,None]*(a*u+b*v)
    bg = np.stack([rp.signals(r,'smooth') for _ in range(2)]) @ rr.BG
    noise = 125+16*bg+r.normal(0,12,(len(t),2,2,40,8))
    return rs.movie(signals,noise,rp.MIX)


def sources(part,seen):
    d = design(part)
    frames,donors = [],[]
    for i,(seed,reg,a,b,*_) in enumerate(d):
        kind = (('smooth','ridge') if part=='cal' else ('arc','caps'))[i//18%2]
        for stack,offset in [(frames,0),(donors,10000)]:
            x = render(seed+offset,kind,reg,(AMP[a],AMP[b]))
            digest = rp.sha(x.tobytes())
            if digest in seen:
                raise ValueError('Parent reused')
            seen.add(digest)
            stack.append(x)
    # Source exposure records exist before transport. A shared trigger labels both streams.
    stamps = np.broadcast_to(IDS[None,None,:],(len(d),2,len(IDS))).copy()
    return d,np.stack(frames),np.stack(donors),stamps


def observe(src,case,constant=False):
    d,raw,donors,stamps = src
    left,right = SCHEDULES[case]
    a = np.stack([raw[:,left,0],raw[:,right,1]],axis=2)
    tags = np.stack([stamps[:,0,left],stamps[:,1,right]],axis=1)
    if case=='donor':
        ix = np.arange(len(d))
        a[ix,:,1,d[:,7]] = donors[ix,:,1,d[:,7]][:,right]
    if constant:
        a = np.repeat(a[:,:1],6,axis=1)
    a = rp.observe(a.reshape(-1,2,2,40,8),np.repeat(d[:,4:7],6,axis=0)).reshape(a.shape)
    return a,tags


def metadata(tags,mode):
    if mode=='arrival':
        return np.broadcast_to(np.arange(6),tags.shape)
    if mode=='coarse':
        return tags//2
    out = tags.copy()
    if mode in ('missing','fallback'):
        out[:,1,2] = -1
    elif mode!='fine':
        raise ValueError(mode)
    return out


def witness(tags):
    return ((tags>=0).all((1,2)) & (tags[:,0]==tags[:,1]).all(1)
            & (np.diff(tags,axis=2)>0).all((1,2)))


def check(tags,kind):
    if kind is None:
        return np.ones(len(tags),bool)
    t = metadata(tags,kind)
    if kind=='fallback':
        # Only the missing pair is waived. Known contradictions still veto the movie.
        t = np.delete(t,2,axis=2)
    return witness(t)


def local(a,pose):
    b,d,s = pose.T
    z = (a-a.mean(-2,keepdims=True)) @ INV[None,None,:,None]
    aligned = z[np.arange(len(z))[:,None,None,None],rs.T[None,:,None,None],1,
                (b[:,None]^np.arange(2))[:,None,:,None],
                ((d[:,None]*rp.X+s[:,None])%40)[:,None,None,:]]
    return -np.sqrt(((z[:,:,0]-aligned)**2).mean((-2,-1))).max((1,2))


def extract(a,tags,d):
    f = rs.extract(a,INV,d[:,4:7],True)
    scores = rs.score(f,MODEL)
    scores['local'] = local(a,f['pose'])
    return dict(scores=scores,valid=f['valid'],exact=f['ok'],tags=tags,
                pixels=rp.sha(a.tobytes()),index=rp.sha(tags.astype('<i8').tobytes()))


def collect(src):
    return {k:extract(*observe(src,k),src[0]) for k in SCHEDULES}


def decisions(rows,name,budget,cuts):
    key,kind = POLICIES[name]
    def eligible(row):
        return row['valid'] & check(row['tags'],kind)
    valid = rows['valid']
    n = len(valid['exact'])
    if budget=='equal':
        rank = np.argsort(-valid['scores'][key],kind='stable')
        ids = rank[eligible(valid)[rank]]
        if len(ids)<n*3//4:
            return None,None
        last = ids[n*3//4-1]
        cut = valid['scores'][key][last]
    elif budget=='rp3':
        cut = RP3['cuts'][key]
    else:
        cut = cuts[key]
    calls = {}
    for k,row in rows.items():
        score = row['scores'][key]
        passed = score>cut
        if budget=='equal':
            passed |= (score==cut)&(np.arange(n)<=last)
        calls[k] = eligible(row)&passed
    return calls,float(cut)


def counts(rows,calls,ix):
    outcome = {k:int(v[ix].sum()) for k,v in calls.items()}
    good = calls['valid'] & rows['valid']['exact']
    correct = int(good[ix].sum())
    total = outcome['valid']
    wrong = total-correct
    n = len(good[ix])
    outcome.update(n=n,correct=correct,wrong=wrong,missed=n-correct,withheld=n-total,
                   risk=wrong/total if total else None,coverage=total/n,
                   common_correct=int((calls['common']&rows['common']['exact'])[ix].sum()),
                   paired=int((good&~calls['slip'])[ix].sum()),
                   passed=bool(total>=.65*n and wrong<=.05*total and
                               all(outcome[k]<=.05*n for k in TIMING+('donor',))))
    return outcome


def evaluate(rows,d,budget,cuts,detail=False):
    results,pairs = {},{}
    for name in (['learned','physics'] if budget=='rp3' else POLICIES):
        calls,cut = decisions(rows,name,budget,cuts)
        if calls is None:
            results[name] = {'incomplete':True}
            continue
        result = counts(rows,calls,slice(None))
        result['cut'] = cut
        if detail and name in ('learned','fine_learned','physics','local','fine_spatial'):
            result['regimes'] = [counts(rows,calls,d[:,1]==r) for r in range(2)]
            result['amplitudes'] = {f'{a},{b}':counts(rows,calls,(d[:,2]==a)&(d[:,3]==b))
                                    for a in range(3) for b in range(3)}
        results[name] = result
        pairs[name] = calls['valid']&rows['valid']['exact']&~calls['slip']
    delta = pairs['fine_learned'].astype(int)-pairs['learned'] if budget!='rp3' else None
    return results,delta


def bootstrap(delta):
    r = np.random.default_rng(15400000)
    sums = np.zeros(4000)
    for j in range(18):
        cell = delta[j::18]
        sums += r.choice(cell,(4000,len(cell))).sum(1)
    return [float(delta.mean()),*np.quantile(sums/len(delta),[.025,.975]).tolist()]


def ambiguity(src,cuts):
    rows = {}
    out = {}
    for k in ('valid','slip','half'):
        a,t = observe(src,k,True)
        rows[k] = extract(a,t,src[0])
    if len({r['pixels'] for r in rows.values()})!=1:
        raise ValueError('Ambiguous pixels differ')
    for mode in ('fine','missing','arrival','coarse'):
        signals = [metadata(v['tags'],mode) for v in rows.values()]
        out[mode] = dict(slip_equal=np.array_equal(signals[0],signals[1]),
                         half_equal=np.array_equal(signals[0],signals[2]))
    calls = {k:{j:int(c.sum()) for j,c in decisions(rows,k,'cal',cuts)[0].items()} for k in POLICIES}
    return dict(pixel_hash=rows['valid']['pixels'],observations=out,calls=calls)


def build():
    if rp.sha((ROOT/'reports/exposure-gap-plan.md').read_bytes())!=PLAN:
        raise ValueError('Protocol changed')
    seen = set()
    cal = sources('cal',seen)
    valid = extract(*observe(cal,'valid'),cal[0])
    cuts = {k:float(np.quantile(v,.25)) for k,v in valid['scores'].items()}
    src = sources('test',seen)
    rows = collect(src)
    prospective,delta = evaluate(rows,src[0],'cal',cuts,True)
    equal,_ = evaluate(rows,src[0],'equal',cuts)
    original,_ = evaluate(rows,src[0],'rp3',cuts)
    ci = bootstrap(delta)
    result = dict(plan=PLAN,script=rp.sha(Path(__file__).read_bytes()),python=sys.version.split()[0],
                  numpy=np.__version__,dependencies={p.name:rp.sha(p.read_bytes()) for p in
                  (Path(rs.__file__),Path(rr.__file__),Path(rp.__file__),PRIOR,rr.ARCHIVE)},
                  hashes={k:[r['pixels'],r['index']] for k,r in rows.items()},
                  cal_hash=valid['pixels'],unique_movies=len(seen),cuts=cuts,
                  prospective=prospective,equal=equal,rp3=original,paired_gain=ci,
                  primary=prospective['fine_learned']['passed'] and ci[0]>=.2 and ci[1]>0,
                  constant=ambiguity(src,cuts),
                  witness_only={k:int(witness(row['tags']).sum()) for k,row in rows.items()})
    return json.dumps(result,sort_keys=True,indent=2)+'\n'


def demo():
    # Practice only. Display a reconstructed channel in reference orientation.
    src = sources('demo',set())
    out = {}
    for k in SCHEDULES:
        a,t = observe(src,k)
        z = (a[0]-a[0].mean(-2,keepdims=True)) @ INV[None,:,None]
        swap,d,s = src[0][0,4:7]
        ref = z[:,0,0,:,0]
        echo = z[:,1,swap,:,0][:,(d*rp.X+s)%40]
        out[k] = dict(t=t[0].tolist(),bands=np.stack([ref,echo]).round(3).tolist())
    return 'window.exposureDemo = '+json.dumps(out,separators=(',',':'))+';\n'


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo',action='store_true')
    print(demo() if parser.parse_args().demo else build(),end='')
