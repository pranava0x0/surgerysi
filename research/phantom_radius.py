"""PE6. Stream procedural scenes to unmodified PE5 readers. No stored images."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
import phantom_appearance as pe5

pe4 = pe5.pe4
ROOT = pe4.ROOT
PLAN = '7075d8b35cfb7400ecbf964aee86dd00a66b9ce145d171556ab5465109c2851d'
CHECK, DEV, TEST = range(740000,740004), range(740100,740132), range(740200,740264)
FACTORS = ('far-aligned','near-aligned','far-biased','near-biased')
RULES, ARMS, TIMES = pe5.RULES, pe5.ARMS, pe5.TIMES
sha, digest = pe5.sha, pe5.digest


def blend(im, tile, cx, cy):
    """Shift premultiplied texture and its alpha over the same four neighbors."""
    ix,iy = math.floor(cx),math.floor(cy)
    left,top = ix-6,iy-6
    if left>=pe5.W:
        return
    weights = np.zeros((14,14))
    values = np.zeros_like(weights)
    for x,wx in enumerate((1-(cx-ix),cx-ix)):
        for y,wy in enumerate((1-(cy-iy),cy-iy)):
            weights[y:y+13,x:x+13] += wx*wy
            values[y:y+13,x:x+13] += wx*wy*tile
    region = im[top:top+14,left:left+14]
    width = region.shape[1]
    region[:] = region*(1-weights[:,:width])+values[:,:width]


class Scene:
    def __init__(self,seed):
        rng = np.random.default_rng(seed)
        self.x,self.y = map(int,rng.integers([180,84],[205,173]))
        self.amp = rng.uniform([7,5,5,3],[14,10,8,6])
        self.freq = rng.uniform(.04,.16,6)
        self.bg = rng.random((pe5.H+64,pe5.W+64))
        self.target = rng.random((13,13))
        self.copy = .82*self.target+.18*rng.random((13,13))
        self.shutter = np.full_like(self.target,.5)

    def state(self,t,factor,arm):
        a,b,k,j,u,v = self.freq
        dx = float(self.amp[0])*math.sin(a*t)
        dy = float(self.amp[1])*math.sin(b*t)
        sx = float(self.amp[2])*(1-math.cos(k*t))/2
        sy = float(self.amp[3])*math.sin(j*t)
        if arm=='exit':
            sx += 180*min(1,max(0,(t-30)/35))
        distance = 15 if factor.startswith('near') else 40
        tx,ty = self.x+dx+sx,self.y+dy+sy
        cx = self.x+dx-distance+.4*math.sin(u*t)
        cy = self.y+dy+.4*math.sin(v*t)
        hidden = arm=='cover' and 35<=t<=65
        z,d = (tx*4,ty*4),(cx*4,cy*4)
        label = 'out' if not pe4.inside(z) else 'hidden' if hidden else 'seen'
        nominal = ((self.x+dx)*4,(self.y+dy)*4)
        bias = 11*min(t/20,1) if factor.endswith('biased') else 0
        return (z,d,label),nominal,(dx-bias,dy,tx,ty,cx,cy,hidden)

    def image(self,motion):
        dx,dy,tx,ty,cx,cy,hidden = motion
        u,v = 32-dx,32-dy
        x,y = math.floor(u),math.floor(v)
        fx,fy = u-x,v-y
        b = self.bg[y:y+pe5.H+1,x:x+pe5.W+1]
        strip = b[:,:-1]*(1-fx)+b[:,1:]*fx
        image = strip[:-1]*(1-fy)+strip[1:]*fy
        blend(image,self.copy,cx,cy)
        blend(image,self.shutter if hidden else self.target,tx,ty)
        return image*255


def episode(scene,factor,arm):
    samples = [scene.state(t,factor,arm) for t in TIMES]
    pixels = (scene.image(motion) for _,_,motion in samples)
    predictions = pe5.read((scene.x*4,scene.y*4),pixels)
    return list(zip(TIMES[1:],(v[0] for v in samples[1:]),predictions,strict=True)), samples[1:]


def ticket(i,factor):
    return sha(f'pe6/{i}/{factor}'.encode())


def geometry(records,states,counts):
    for (t,(z,d,label),pred),(_,nominal,_) in zip(records,states,strict=True):
        direct = pred[1][0]
        counts['total'] += 1
        if direct is None:
            counts['missing'] += 1
            continue
        gap = math.dist(direct,d)
        counts['inside'] += int(gap<=64)
        if label=='seen':
            counts['visible'] += 1
            counts['target_inside'] += int(math.dist(direct,z)<=64)
        if t>=20:
            counts['after'] += 1
            counts['distance'] += math.dist(direct,nominal)


def row_for(cells,returns,rule):
    seen = pe5.blank()
    for arm in ARMS:
        pe5.add(seen,cells[rule,arm])
    def take(arm,j):
        return [cells[rule,arm][k] for k in (0,1,j)]
    return (seen[:6]+take('hidden',5)+take('out',5)+take('open',5)
            +[cells[rule,'open'][4],returns[rule][3]])


def measures(rows,weights):
    metrics = {}
    for factor in FACTORS:
        inside,total,dist,after = (weights @ np.array([r[factor]['geometry'] for r in rows])).T
        metrics[factor+'/inside'] = inside/total
        metrics[factor+'/distance'] = dist/after
        for rule in RULES:
            vals = weights @ np.array([r[factor][rule] for r in rows])
            n,c,o,e,hit,dec,h,f,fd,x,g,gd,a,b,bd,bh,prompt = vals.T
            with np.errstate(divide='ignore',invalid='ignore'):
                values = dict(coverage=c/n,error=e/c,correct=hit/c,decoy=dec/c,
                              hidden=f/h,out=g/x,hidden_copy=fd/f,out_copy=gd/g,
                              open_calls=b/a,open_copy=bd/a,open_correct=bh/a,
                              prompt=prompt/weights.sum(axis=1),outside=o/c)
            metrics.update({factor+'/'+rule+'/'+k:v for k,v in values.items()})
    for key in ('hidden','out'):
        metrics['near_gain/'+key] = (metrics['near-aligned/hybrid/'+key]
                                     -metrics['far-aligned/hybrid/'+key])
    for prefix in ('near','far'):
        metrics[prefix+'_bias'] = (metrics[prefix+'-biased/distance']
                                  -metrics[prefix+'-aligned/distance'])
    for key in ('open_copy','open_correct'):
        metrics['bias_gain/'+key] = (metrics['near-biased/hybrid/'+key]
                                    -metrics['near-aligned/hybrid/'+key])
    return metrics


def analyze(rows):
    n = len(rows)
    draws = np.random.default_rng(746601).integers(n,size=(5000,n))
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
    checks = {}
    robust = {}
    for factor in FACTORS:
        inside = v[factor+'/inside']
        checks[factor] = inside>=.95 if factor.startswith('near') else inside<=.05
        for rule in RULES[3:]:
            key = factor+'/'+rule
            c,e,d,h,o,r = [v[key+'/'+k] for k in
                            ('coverage','error','decoy','hidden','out','prompt')]
            robust[key] = None if None in (e,d) else (
                c>=.70 and e<=12 and d<=.05 and h<=.10 and o<=.10 and r>=.70)
    checks['bias'] = min(v['near_bias'],v['far_bias'])>=32
    proximity = all(v['near_gain/'+k]>=.20 and
                    (v['near-aligned/hybrid/'+k+'_copy'] or 0)>=.80 for k in ('hidden','out'))
    registration = v['bias_gain/open_copy']>=.10 and v['bias_gain/open_correct']<=-.10
    return dict(checks=checks,robust=robust,
                proximity=proximity if all(checks[f] for f in FACTORS) else None,
                registration=registration if all(checks.values()) else None)


def run():
    start = time.monotonic()
    receipt = pe4.environment()
    receipt['pe4_plan_sha256'] = receipt['plan_sha256']
    receipt['plan_sha256'] = sha((ROOT/'reports/phantom-radius-plan.md').read_bytes())
    if receipt['plan_sha256'] != PLAN:
        raise ValueError('protocol changed')
    for path in (Path(pe5.__file__),Path(__file__)):
        receipt['code_sha256'][path.name] = sha(path.read_bytes())
    if receipt['code_sha256']['phantom_appearance.py'] != (
            '40b95b63c4b7a16b43b23dd06ae807fee99c6bd47e78f2c28a0efd3a76ef23c3'):
        raise ValueError('PE5 reader changed')
    print('Freeze',receipt,file=sys.stderr,flush=True)
    ids = set(CHECK)|set(DEV)|set(TEST)
    if len(ids)!=100 or any(ids.intersection(s) for module in (pe4,pe5)
                            for s in (module.CHECK,module.DEV,module.TEST)):
        raise ValueError('partition collision')
    starts = set()

    def layout(i):
        pe4.check_pressure(start)
        scene = Scene(i)
        for factor in FACTORS[:2]:
            initial = scene.image(scene.state(0,factor,'open')[2])
            h = sha(initial.tobytes())
            if h in starts:
                raise ValueError('duplicate image')
            starts.add(h)
        return scene

    dev = defaultdict(list)
    for i in DEV:
        scene = layout(i)
        for factor in FACTORS:
            records,_ = episode(scene,factor,'open')
            for t,_,pred in records:
                for rule,(xy,cost) in zip(RULES[3:],pred[3:],strict=True):
                    if xy is not None and cost is not None:
                        dev[rule].append((cost,ticket(i,factor),t))
    cuts = pe5.fit(dev)
    lock = digest(cuts)
    receipt.update(cuts=cuts,cut_sha256=lock,development_sha256=digest(dev),
                   calibration={k:dict(eligible=len(v),calls=sum(x<=cuts[k] for x in v),
                                       tied=sum(x[0]==cuts[k][0] for x in v)) for k,v in dev.items()})
    print('Calibration',lock,receipt['calibration'],file=sys.stderr,flush=True)
    del dev
    total = defaultdict(pe5.blank)
    recovered = defaultdict(lambda:[0]*6)
    geometry_counts = defaultdict(Counter)
    rows = []
    traces = hashlib.sha256()
    for i in TEST:
        scene = layout(i)
        row = {}
        for factor in FACTORS:
            cells = defaultdict(pe5.blank)
            returns = defaultdict(lambda:[0]*6)
            counts = Counter()
            for arm in ARMS:
                records,states = episode(scene,factor,arm)
                traces.update(digest(records).encode())
                geometry(records,states,counts)
                pe5.score(records,arm,ticket(i,factor),cuts,cells,returns)
            if counts['missing']:
                raise ValueError('incomplete manipulation audit')
            geometry_counts[factor].update(counts)
            row[factor] = {'geometry':[counts[k] for k in ('inside','total','distance','after')]}
            for rule in RULES:
                row[factor][rule] = row_for(cells,returns,rule)
                pe5.add(recovered[factor,rule],returns[rule])
            for (rule,group),values in cells.items():
                pe5.add(total[factor,rule,group],values)
        rows.append(row)
        if len(rows)%8==0:
            print('Layouts',len(rows),file=sys.stderr,flush=True)
    if digest(cuts)!=lock or len(starts)!=192 or any(
            sum(v[0] for k,v in total.items() if k[1]==rule)!=15360 for rule in RULES):
        raise ValueError('incomplete or altered run')
    stats = analyze(rows)
    receipt.update(stats=stats,decision=decide(stats),geometry=geometry_counts,
                   starts_sha256=digest(sorted(starts)),trace_sha256=traces.hexdigest(),layouts=rows,
                   cells=[[*k,*v] for k,v in sorted(total.items())],
                   returns=[[*k,*v] for k,v in sorted(recovered.items())])
    pe4.check_pressure(start)
    print(json.dumps(receipt,allow_nan=False,separators=(',',':')))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulate',action='store_true',required=True)
    parser.parse_args()
    run()
