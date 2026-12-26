"""PE5. Explicit simulation only. No media or external services."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
import phantom_duration as pe4

PLAN = '90d7743b2bfa4f65a570a72904afdf9332e9aacecf150a13dfea3d600b2f4900'
CHECK, DEV, TEST = range(730000,730004), range(730100,730132), range(730200,730264)
VARIANTS = ('stable-plain','stable-copy','change-plain','change-copy')
RULES = ('fixed','direct','chain','guarded','local','hybrid')
ARMS = ('open','cover','exit')
TIMES = range(0,101,5)
W, H, SIDE = 320, 256, 15
sha, digest = pe4.sha, pe4.digest


class Scene:
    def __init__(self, seed):
        rng = np.random.default_rng(seed)
        self.x,self.y,self.dy = map(int,rng.integers([183,80,-12],[216,177,13]))
        self.amp = rng.uniform([8,6,5,3],[18,14,12,8])
        self.freq = rng.uniform(.035,.16,4)
        self.bg = rng.random((H+48,W+48))
        self.target,self.other,self.alt = rng.random((3,21,21))
        self.noise = rng.integers(0,2**48,len(TIMES))

    def state(self, t, arm):
        dx,dy,sx,sy = map(int,np.rint(self.amp*np.sin(t*self.freq)))
        if arm == 'exit':
            sx += round(180*min(1,max(0,(t-30)/35)))
        x,y = self.x+dx+sx,self.y+dy+sy
        z = (4*x,4*y)
        d = (4*(self.x-68+dx),4*(self.y+self.dy+dy))
        label = ('out' if not pe4.inside(z) else
                 'hidden' if arm=='cover' and 35<=t<=65 else 'seen')
        return (z,d,label),(dx,dy,sx,sy)

    def raster(self,t,variant,motion,cover):
        dx,dy,sx,sy = motion
        x,y = self.x+dx,self.y+dy
        im = self.bg[24-dy:24-dy+H,24-dx:24-dx+W].copy()
        decoy = .65*self.target+.35*self.other if variant.endswith('copy') else self.other
        im[y+self.dy-10:y+self.dy+11,x-78:x-57] = decoy
        f = .75*min(1,t/70) if variant.startswith('change') else 0.
        tile = (1-f)*self.target+f*self.alt
        if t:
            rng = np.random.default_rng(self.noise[t//5])
            a = rng.uniform(.1,.4)
            tile = (1-a)*tile+a*rng.random((21,21))
        if cover:
            tile.fill(.5)
        left,top = x+sx-10,y+sy-10
        if left < W:
            im[top:top+21,left:left+21] = tile[:,:W-left]
        return im*255


def sums(a):
    c = np.pad(a.cumsum(0).cumsum(1), ((1,0),(1,0)))
    return c[SIDE:,SIDE:]-c[:-SIDE,SIDE:]-c[SIDE:,:-SIDE]+c[:-SIDE,:-SIDE]


class Template:
    def __init__(self, q, first):
        x,y = q[0]//4,q[1]//4
        tile = first[y-7:y+8,x-7:x+8]
        zero = tile-tile.mean()
        norm = math.sqrt(float((zero**2).sum()))
        self.kernel = None if norm==0 else np.fft.rfft2(zero/norm,s=(H,W),axes=(0,1)).conj()

    def scores(self, im):
        if self.kernel is None:
            return None
        dot = np.fft.irfft2(np.fft.rfft2(im)*self.kernel)
        energy = sums(im**2)-sums(im)**2/SIDE**2
        out = np.full_like(energy,-np.inf)
        valid = energy > 1e-5  # suppress integral-image roundoff for flat gray
        out[valid] = np.round(dot[:H-SIDE+1,:W-SIDE+1][valid]/np.sqrt(energy[valid]),10)
        return out


def peak(scores, center=None):
    if scores is None:
        return None,None
    x0=y0=0
    if center is not None:
        x,y = center[0]//4-7,center[1]//4-7
        x0,y0 = max(0,x-16),max(0,y-16)
        x1,y1 = min(scores.shape[1],x+17),min(scores.shape[0],y+17)
        if x0>=x1 or y0>=y1:
            return None,None
        yy,xx = np.ogrid[y0:y1,x0:x1]
        scores = np.where((xx-x)**2+(yy-y)**2<=256,scores[y0:y1,x0:x1],-np.inf)
    top = float(scores.max())
    if not math.isfinite(top) or np.count_nonzero(scores==top)!=1:
        return None,None
    y,x = divmod(int(scores.argmax()),scores.shape[1])
    return ((x+x0+7)*4,(y+y0+7)*4),-top


def read(q, pixels):
    """Only a query and an iterator of intensities enter the tracker."""
    first = prev = next(pixels)
    template = Template(q,first)
    chain, worst = q,0
    for im in pixels:
        step = pe4.pe3.pe1.translation(prev,im)
        delta = step if prev is first else pe4.pe3.pe1.translation(first,im)
        prev = im
        direct = None if delta is None else (q[0]+delta[0],q[1]+delta[1])
        chain = None if chain is None or step is None else (chain[0]+step[0],chain[1]+step[1])
        if worst is None or chain is None or direct is None:
            worst = None
        else:
            worst = max(worst,sum((a-b)**2 for a,b in zip(direct,chain)))
        scores = template.scores(im)
        yield ((q,0),(direct,0),(chain,0),(chain,worst),peak(scores),
               peak(scores,direct) if direct is not None else (None,None))


def episode(scene, variant, arm):
    states = [scene.state(t,arm) for t in TIMES]
    pixels = (scene.raster(t,variant,motion,arm=='cover' and 35<=t<=65)
              for t,(_,motion) in zip(TIMES,states))
    return list(zip(TIMES[1:],(s[0] for s in states[1:]),read((scene.x*4,scene.y*4),pixels),strict=True))


def ticket(i, variant):
    return sha(f'pe5/{i}/{variant}'.encode())


def fit(dev):
    cuts = {}
    for rule in RULES[3:]:
        ranks = sorted(dev[rule])
        if len(ranks)<2048:
            raise ValueError('insufficient calls for 80%')
        cuts[rule] = ranks[2047]
        if sum(r<=cuts[rule] for r in ranks)!=2048:
            raise ValueError('ambiguous rank')
    return cuts


def call(rule, result, key, t, cuts):
    xy,cost = result
    if xy is None or cost is None:
        return None
    return xy if rule not in cuts or (cost,key,t)<=tuple(cuts[rule]) else None


# Observations, calls, outside, error sum, within 8 of target, within 8 of decoy,
# missing raw estimates, affected absence episodes.
def blank():
    return [0,0,0,0.,0,0,0,0]


def score(records, arm, key, cuts, cells, returns):
    affected,first,correct = set(),set(),set()
    for t,(z,d,state),pred in records:
        group = arm if state=='seen' else state
        for rule,result in zip(RULES,pred,strict=True):
            cell = cells[rule,group]
            cell[0] += 1
            cell[6] += int(None in result)
            xy = call(rule,result,key,t,cuts)
            if xy is None:
                continue
            cell[1] += 1
            cell[2] += int(not pe4.inside(xy))
            cell[5] += int(math.dist(d,xy)<=8)
            if state!='seen':
                cell[7] += int(rule not in affected)
                affected.add(rule)
                continue
            error = math.dist(z,xy)
            hit = error<=8
            cell[3] += error
            cell[4] += int(hit)
            if arm=='cover' and t>=70:
                r = returns[rule]
                if rule not in first:
                    r[0] += 1
                    r[1] += t-70
                    r[2] += int(hit)
                    r[3] += int(hit and t<=75)
                    first.add(rule)
                if hit and rule not in correct:
                    r[4] += 1
                    r[5] += t-70
                    correct.add(rule)


def add(a,b):
    for j,v in enumerate(b):
        a[j] += v


def row_for(cells, returns, rule):
    seen = blank()
    for arm in ARMS:
        add(seen,cells[rule,arm])
    return (cells[rule,'open'][:2]+seen[:4]+cells[rule,'hidden'][:2]+
            cells[rule,'out'][:2]+[returns[rule][3]])


def measures(rows, weights):
    result = {}
    for rule in RULES:
        a,b,n,c,o,e,h,f,d,g,r = (weights @ np.array([row[rule] for row in rows])).T
        with np.errstate(invalid='ignore',divide='ignore'):
            for name,val in zip(('open','visible','outside','error','hidden','out','return'),
                                (b/a,c/n,o/c,e/c,f/h,g/d,r/(4*weights.sum(1)))):
                result[rule+'_'+name] = val
    for other in ('guarded','local'):
        for name in ('hidden','out','error','visible','return'):
            result['minus_'+other+'_'+name] = result['hybrid_'+name]-result[other+'_'+name]
    return result


def analyze(rows):
    n = len(rows)
    draws = np.random.default_rng(735501).integers(n,size=(5000,n))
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


def verdict(stats, layouts):
    v = {k:r['point'] for k,r in stats.items()}
    primary = None
    if v['hybrid_error'] is not None and v['guarded_error'] is not None:
        primary = (v['hybrid_open']>=.7 and v['hybrid_visible']>=.6 and layouts>=32
                   and v['hybrid_error']<=12 and v['minus_guarded_error']<0
                   and v['hybrid_outside']<=.05 and all(
                       v['hybrid_'+s]<=.10 and v['minus_guarded_'+s]<=-.30 for s in ('hidden','out')))
    return dict(primary=primary,return_gate=v['hybrid_return']>=.7,layouts_called=layouts)


def run():
    start = time.monotonic()
    receipt = pe4.environment()
    receipt['pe4_plan_sha256'] = receipt['plan_sha256']
    receipt['plan_sha256'] = sha((pe4.ROOT/'reports/phantom-appearance-plan.md').read_bytes())
    if receipt['plan_sha256'] != PLAN:
        raise ValueError('plan changed')
    receipt['code_sha256'][Path(__file__).name] = sha(Path(__file__).read_bytes())
    print('Freeze',receipt,file=sys.stderr,flush=True)
    if len(set(CHECK)|set(DEV)|set(TEST))!=100 or (set(CHECK)|set(DEV)|set(TEST)) & (
            set(pe4.CHECK)|set(pe4.DEV)|set(pe4.TEST)):
        raise ValueError('seed collision')
    starts = set()

    def layout(i):
        pe4.check_pressure(start)
        scene = Scene(i)
        for variant in VARIANTS[:2]:
            h = sha(scene.raster(0,variant,(0,0,0,0),False).tobytes())
            if h in starts:
                raise ValueError('shared raster')
            starts.add(h)
        return scene

    dev = defaultdict(list)
    for i in DEV:
        scene = layout(i)
        for variant in VARIANTS:
            for t,_,pred in episode(scene,variant,'open'):
                for rule, (xy,cost) in zip(RULES[3:],pred[3:],strict=True):
                    if xy is not None and cost is not None:
                        dev[rule].append((cost,ticket(i,variant),t))
    cuts = fit(dev)
    lock = digest(cuts)
    receipt.update(cuts=cuts,cut_sha256=lock,development_sha256=digest(dev),
                   calibration={k:[len(v),sum(x<=cuts[k] for x in v)] for k,v in dev.items()})
    print('Calibration',lock,receipt['calibration'],file=sys.stderr,flush=True)
    del dev
    total = defaultdict(blank)
    recovered = defaultdict(lambda:[0]*6)
    rows = []
    traces = hashlib.sha256()
    for i in TEST:
        scene = layout(i)
        row = defaultdict(lambda:[0]*11)
        for variant in VARIANTS:
            cells = defaultdict(blank)
            returns = defaultdict(lambda:[0]*6)
            for arm in ARMS:
                records = episode(scene,variant,arm)
                traces.update(digest(records).encode())
                score(records,arm,ticket(i,variant),cuts,cells,returns)
            for rule in RULES:
                add(row[rule],row_for(cells,returns,rule))
                add(recovered[variant,rule],returns[rule])
            for (rule,group),counts in cells.items():
                add(total[variant,rule,group],counts)
        rows.append(dict(row))
        if len(rows)%8==0:
            print('Layouts',len(rows),file=sys.stderr,flush=True)
    if digest(cuts)!=lock or len(starts)!=192 or any(
            sum(v[0] for k,v in total.items() if k[1]==rule)!=15360 for rule in RULES):
        raise ValueError('incomplete or altered run')
    stats = analyze(rows)
    receipt.update(stats=stats,decision=verdict(stats,sum(r['hybrid'][3]>0 for r in rows)),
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
