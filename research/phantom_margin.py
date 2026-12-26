"""PE7. Streaming simulated match competition. No network or media access."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
import phantom_radius as pe6

pe5, pe4 = pe6.pe5, pe6.pe4
sha, digest = pe6.sha, pe6.digest
PLAN = '7ff4934fe23f55c7522ec8f3cee4f83f6309863171fed4bc6afc5af3c35fc5c9'
CHECK, DEV, TEST = range(750000,750004), range(750100,750132), range(750200,750264)
FACTORS = tuple(texture+'-'+f for texture in ('ambiguous','distinct') for f in pe6.FACTORS)
PRIMARY = ('ambiguous-near-aligned','ambiguous-near-biased')
RULES = ('local','hybrid','margin','temporal')
TIMES, ARMS = pe6.TIMES, pe6.ARMS
MISSING = (None,None)


class Scene(pe6.Scene):
    def __init__(self,seed):
        super().__init__(seed)
        rng = np.random.default_rng([seed,7])
        self.other = rng.random((2,13,13))
        self.jitter = rng.uniform(.04,.16,(2,2))

    def sample(self,t,condition,arm):
        texture,factor = condition.split('-',1)
        (z,_,state),ref,motion = self.state(t,factor,arm)
        dx,dy,tx,ty,_,_,hidden = motion
        distance = 14.15 if factor.startswith('near') else 40
        copies = []
        for sign,(a,b) in zip((-1,1),self.jitter):
            x = ref[0]/4-distance+.1*math.sin(a*t)
            y = ref[1]/4+sign*7.15+.1*math.sin(b*t)
            copies.append((x,y))
        truth = z,[(4*x,4*y) for x,y in copies],state
        alpha = .82 if texture=='ambiguous' else .15
        return truth,(dx,dy,tx,ty,hidden,copies,alpha)

    def image(self,params):
        dx,dy,tx,ty,hidden,copies,alpha = params
        u,v = 32-dx,32-dy
        x,y = math.floor(u),math.floor(v)
        fx,fy = u-x,v-y
        bg = self.bg[y:y+pe5.H+1,x:x+pe5.W+1]
        strip = bg[:,:-1]*(1-fx)+bg[:,1:]*fx
        image = strip[:-1]*(1-fy)+strip[1:]*fy
        for (cx,cy),other in zip(copies,self.other):
            pe6.blend(image,alpha*self.target+(1-alpha)*other,cx,cy)
        pe6.blend(image,self.shutter if hidden else self.target,tx,ty)
        return image*255


def alternatives(scores,center,winner,previous,step):
    """Costs are negative confidence. Winner and center are native pixel estimates."""
    point,cost = winner
    if point is None or center is None:
        return MISSING,MISSING
    x,y = center[0]//4-7,center[1]//4-7
    x0,y0 = max(0,x-16),max(0,y-16)
    x1,y1 = min(scores.shape[1],x+17),min(scores.shape[0],y+17)
    yy,xx = np.ogrid[y0:y1,x0:x1]
    wx,wy = point[0]//4-7,point[1]//4-7
    eligible = ((xx-x)**2+(yy-y)**2<=256) & ((xx-wx)**2+(yy-wy)**2>=64)
    runner = float(np.max(scores[y0:y1,x0:x1],where=eligible,initial=-np.inf))
    if not math.isfinite(runner):
        return MISSING,MISSING
    margin = (point,cost+runner)
    if previous is None or step is None:
        return margin,MISSING
    residual = math.dist(point,(previous[0]+step[0],previous[1]+step[1]))
    return margin,(point,cost+runner+.30*min(1,residual/64))


def read(q,pixels):
    first = prev = next(pixels)
    template = pe5.Template(q,first)
    previous = q
    for image in pixels:
        step = pe4.pe3.pe1.translation(prev,image)
        delta = step if prev is first else pe4.pe3.pe1.translation(first,image)
        center = None if delta is None else (q[0]+delta[0],q[1]+delta[1])
        scores = template.scores(image)
        local = pe5.peak(scores)
        hybrid = pe5.peak(scores,center) if center is not None else MISSING
        margin,temporal = alternatives(scores,center,hybrid,previous,step)
        yield center,(local,hybrid,margin,temporal)
        previous,prev = hybrid[0],image


def episode(scene,factor,arm):
    samples = [scene.sample(t,factor,arm) for t in TIMES]
    pixels = (scene.image(motion) for _,motion in samples)
    predictions = read((scene.x*4,scene.y*4),pixels)
    return list(zip(TIMES[1:],(s[0] for s in samples[1:]),predictions,strict=True))


def ticket(seed,factor):
    return sha(f'pe7/{seed}/{factor}'.encode())


def fit(dev):
    cuts = {}
    for rule in RULES:
        ranks = sorted(dev[rule])
        if len(ranks)<4096:
            raise ValueError('insufficient eligible calls')
        cut = ranks[4095]
        if sum(r<=cut for r in ranks)!=4096:
            raise ValueError('ambiguous calibration rank')
        cuts[rule] = cut
    return cuts


def changes(counts,baseline,current):
    # Lost and gained events on identical opportunities.
    counts[0] += int(baseline and not current)
    counts[1] += int(current and not baseline)


def score(records,arm,key,cuts,cells,recovery,paired,geometry):
    first,correct,affected,prompt = set(),set(),set(),set()
    for t,(z,copies,state),(center,pred) in records:
        if center is not None:
            geometry[sum(math.dist(center,d)<=64 for d in copies)] += 1
        else:
            geometry[3] += 1
        group = arm if state=='seen' else state
        events = {}
        for rule,result in zip(RULES,pred,strict=True):
            v = cells[rule,group]
            v[0] += 1
            v[6] += int(None in result)
            xy = pe5.call(rule,result,key,t,cuts)
            call = xy is not None
            hit = call and state=='seen' and math.dist(xy,z)<=8
            wrong = call and min(math.dist(xy,d) for d in copies)<=8
            events[rule] = {'correct':hit,'substitute':wrong,'visible':call} if state=='seen' else {state:call}
            if not call:
                continue
            v[1] += 1
            v[2] += int(not pe4.inside(xy))
            v[5] += int(wrong)
            if state!='seen':
                v[7] += int(rule not in affected)
                affected.add(rule)
                continue
            v[3] += math.dist(xy,z)
            v[4] += int(hit)
            if arm=='cover' and t>=70:
                r = recovery[rule]
                if rule not in first:
                    r[0] += 1
                    r[1] += t-70
                    r[2] += int(hit)
                    if hit and t<=75:
                        r[3] += 1
                        prompt.add(rule)
                    first.add(rule)
                if hit and rule not in correct:
                    r[4] += 1
                    r[5] += t-70
                    correct.add(rule)
        for rule in ('margin','temporal'):
            for event,value in events[rule].items():
                changes(paired[rule,event],events['hybrid'][event],value)
    if arm=='cover':
        for rule in ('margin','temporal'):
            changes(paired[rule,'prompt'],'hybrid' in prompt,rule in prompt)


def primary_row(cells,recovery,k):
    visible = pe5.blank()
    for arm in ARMS:
        pe5.add(visible,cells[k,arm])
    return visible[:6]+cells[k,'hidden'][:2]+cells[k,'out'][:2]+recovery[k]


def measures(rows,weights):
    values = {}
    for k in RULES:
        n,c,o,e,h,d,b,f,x,g,a,t,i,p,r,s = (weights @ np.array([row[k] for row in rows])).T
        episodes = weights.sum(axis=1)*len(PRIMARY)
        with np.errstate(divide='ignore',invalid='ignore'):
            rates = dict(coverage=c/n,outside=o/c,error=e/c,correct=h/n,wrong=d/n,
                         hidden=f/b,out=g/x,prompt=p/episodes,first=i/episodes,
                         eventual=r/episodes,delay=s/r,silent=1-a/episodes)
        for key,v in rates.items():
            values[k+'/'+key] = v
    for k,base in [('margin','hybrid'),('temporal','hybrid'),('temporal','margin')]:
        for key in rates:
            values[k+'-'+base+'/'+key] = values[k+'/'+key]-values[base+'/'+key]
    return values


def analyze(rows):
    n = len(rows)
    draws = np.random.default_rng(756701).integers(n,size=(5000,n))
    boot = np.array([np.bincount(v,minlength=n) for v in draws])
    weights = np.vstack((np.ones(n),boot,1-np.eye(n)))
    results = {}
    for key,v in measures(rows,weights).items():
        b,l = v[1:5001],v[5001:]
        b,l = b[np.isfinite(b)],l[np.isfinite(l)]
        results[key] = dict(point=float(v[0]) if np.isfinite(v[0]) else None,
                            ci=np.percentile(b,[2.5,97.5]).tolist() if len(b) else None,
                            draws=len(b),loo=[float(min(l)),float(max(l))] if len(l) else None,
                            omissions=len(l))
    return results


def decide(stats):
    v = {k:r['point'] for k,r in stats.items()}
    absolute = {k:dict(hidden=v[k+'/hidden']<=.1,out=v[k+'/out']<=.1,prompt=v[k+'/prompt']>=.70)
                for k in RULES}
    benefit = {}
    for k in ('margin','temporal'):
        prefix = k+'-hybrid/'
        benefit[k] = (v[prefix+'wrong']<=-.05 and v[prefix+'error'] is not None and
                      v[prefix+'error']<0 and v[prefix+'hidden']<=-.1 and v[prefix+'out']<=-.1
                      and v[k+'/coverage']>=.7 and v[prefix+'coverage']>=-.1 and v[prefix+'prompt']>=-.05)
    delta = 'temporal-margin/'
    incremental = (v[delta+'wrong']<=-.03 and v[delta+'hidden']<=0 and v[delta+'out']<=0
                   and v[delta+'coverage']>=-.05 and v[delta+'prompt']>=-.05)
    return dict(absolute=absolute,benefit=benefit,incremental=incremental)


def run():
    start = time.monotonic()
    receipt = pe4.environment()
    receipt['pe4_plan_sha256'] = receipt['plan_sha256']
    receipt['plan_sha256'] = sha((pe6.ROOT/'reports/phantom-margin-plan.md').read_bytes())
    if receipt['plan_sha256'] != PLAN:
        raise ValueError('plan changed')
    for path in (Path(pe5.__file__),Path(pe6.__file__),Path(__file__)):
        receipt['code_sha256'][path.name] = sha(path.read_bytes())
    print('Freeze',receipt,file=sys.stderr,flush=True)
    ids = set(CHECK)|set(DEV)|set(TEST)
    if len(ids)!=100 or any(ids.intersection(s) for module in (pe4,pe5,pe6)
                            for s in (module.CHECK,module.DEV,module.TEST)):
        raise ValueError('partition overlap')
    starts = set()

    def layout(seed):
        pe4.check_pressure(start)
        scene = Scene(seed)
        for factor in FACTORS:
            if factor.endswith('aligned'):
                h = sha(scene.image(scene.sample(0,factor,'open')[1]).tobytes())
                if h in starts:
                    raise ValueError('duplicate initial image')
                starts.add(h)
        return scene

    dev = defaultdict(list)
    for seed in DEV:
        scene = layout(seed)
        for factor in FACTORS:
            key = ticket(seed,factor)
            for t,_,(_,pred) in episode(scene,factor,'open'):
                for rule,(xy,cost) in zip(RULES,pred,strict=True):
                    if xy is not None and cost is not None:
                        dev[rule].append((cost,key,t))
    cuts = fit(dev)
    lock = digest(cuts)
    receipt.update(cuts=cuts,cut_sha256=lock,development_sha256=digest(dev),
                   calibration={k:dict(eligible=len(v),calls=sum(x<=cuts[k] for x in v),
                                       tied=sum(x[0]==cuts[k][0] for x in v)) for k,v in dev.items()})
    print('Calibration',lock,receipt['calibration'],file=sys.stderr,flush=True)
    del dev
    total = defaultdict(pe5.blank)
    recovered = defaultdict(lambda:[0]*6)
    geometry = defaultdict(lambda:[0]*4)
    paired = defaultdict(lambda:[0,0])
    traces = hashlib.sha256()
    rows = []
    for seed in TEST:
        scene = layout(seed)
        row = {k:[0]*16 for k in RULES}
        for factor in FACTORS:
            cells = defaultdict(pe5.blank)
            returns = defaultdict(lambda:[0]*6)
            contrasts = defaultdict(lambda:[0,0])
            for arm in ARMS:
                records = episode(scene,factor,arm)
                traces.update(digest(records).encode())
                score(records,arm,ticket(seed,factor),cuts,cells,returns,contrasts,geometry[factor])
            for rule in RULES:
                if factor in PRIMARY:
                    pe5.add(row[rule],primary_row(cells,returns,rule))
                pe5.add(recovered[factor,rule],returns[rule])
            for (rule,group),v in cells.items():
                pe5.add(total[factor,rule,group],v)
            for (rule,event),v in contrasts.items():
                pe5.add(paired[factor,rule,event],v)
        rows.append(row)
        if len(rows)%8==0:
            print('Layouts',len(rows),file=sys.stderr,flush=True)
    if digest(cuts)!=lock or len(starts)!=384 or any(
            sum(v[0] for k,v in total.items() if k[1]==rule)!=30720 for rule in RULES):
        raise ValueError('incomplete or altered run')
    stats = analyze(rows)
    receipt.update(stats=stats,decision=decide(stats),geometry=geometry,
                   starts_sha256=digest(sorted(starts)),trace_sha256=traces.hexdigest(),layouts=rows,
                   cells=[[*k,*v] for k,v in sorted(total.items())],
                   paired=[[*k,*v] for k,v in sorted(paired.items())],
                   returns=[[*k,*v] for k,v in sorted(recovered.items())])
    pe4.check_pressure(start)
    print(json.dumps(receipt,allow_nan=False,separators=(',',':')))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulate',action='store_true',required=True)
    parser.parse_args()
    run()
