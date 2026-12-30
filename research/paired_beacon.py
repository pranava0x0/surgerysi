"""PV15. Clock attribution and motion tracking with two periodic optical samples."""
import hashlib
import json
import math
import random

import paired_replay as pr

pg = pr.pg
pa = pg.pd.pa
ROOT = pr.ROOT
PLAN = '2fe9066a2a67a43b0b5bfd9fb0d568caa3577cca085d87552f0c0f73d5da121c'
BASES = dict(ring=33100000, ports=33110000)
N = 96
CASES = ('stable', 'strip', 'trigger', 'shared', 'beacon', 'all', 'offgrid', 'warp', 'warped_step', 'clear')
METHODS = ('raw', 'trigger', 'beacon', 'agree')
CONTRASTS = [('shared', '5/beacon', '5/trigger'), ('trigger', '5/beacon', '5/trigger'),
             ('strip', '5/beacon', '4/beacon'), ('strip', '4/agree', '4/beacon')]


def design(seed):
    rng = random.Random(seed*100+96)
    shifts = [rng.choice((-.5, .5)) for _ in pa.scan.T]
    noise = [(rng.uniform(-.35, .35), rng.randint(-4, 4), rng.randint(-4, 4), rng.random() >= .15)
             for _ in range(5)]
    return shifts, noise


def render(kind, seed, shifts):
    """Select matched rasters from early and late exposures with the same pixel noise."""
    outputs = {False: [], True: []}
    for dt in (-.5, .5):
        offsets = (-.75+dt, .75+dt)
        camera = pa.scan.camera(kind, seed, offsets=offsets)
        for warp, packets in outputs.items():
            for i, (t, views) in enumerate(camera('warp' if warp else 'opposed')):
                if shifts[i] != dt:
                    continue
                for side, (image, strip) in enumerate(views):
                    stamp = t+offsets[side]
                    packets.append(dict(slot=i, side=side, stamp=stamp, delivered=stamp+1.45,
                                        image=image, strip=strip))
    return {key: sorted(frames, key=lambda f: (f['slot'], f['side'])) for key, frames in outputs.items()}


def encode(t, period, noise):
    dt, dx, dy, keep = noise
    if not keep:
        return None
    angle = math.tau*(t+dt)/period
    return bytes((max(0, min(255, 128+round(100*math.cos(angle))+dx)),
                  max(0, min(255, 128+round(100*math.sin(angle))+dy))))


def candidates(t, samples, period):
    if samples is None or t is None:
        return ()
    phase = math.atan2(samples[1]-128, samples[0]-128)*period/math.tau
    return tuple(d for d in (-2, 0, 2) if abs(math.remainder(t-d-phase, period)) <= .5)


def resolve(strip, trigger, samples, period):
    a = candidates(strip, samples, period)
    b = candidates(trigger, samples, period)
    pair = (a[0], b[0]) if len(a) == len(b) == 1 else None
    delta = pr.estimate(strip-trigger) if trigger is not None else None
    return pair, dict(raw=0, trigger=delta, beacon=a[0] if len(a) == 1 else None,
                      agree=delta if delta in a else None)


def faults(case, step):
    image = step if case in ('strip', 'shared', 'all', 'warped_step', 'clear') else 0
    if case == 'offgrid':
        image = step*.625
    log = -step if case == 'trigger' else step if case in ('shared', 'all') else 0
    light = step if case in ('beacon', 'all') else 0
    return image, log, light


def evaluate(queue, labels, frames, setting, noise, case, period, weights):
    start, step, records = setting
    estimates = {m: [] for m in METHODS}
    truth, pairs, packets = [], [], []
    for r in queue:
        if 'peaks' in r:
            i = r['slot']-3
            f = frames[r['index']]
            image, log, light = faults(case, step if r['slot'] >= start else 0)
            center = sum(f['strip'])/(8*len(f['strip']))+image
            err, keep = records[i]
            trigger = f['stamp']+err+log if keep else None
            samples = encode(f['stamp']+light, period, noise[i])
            pair, offsets = resolve(center, trigger, samples, period)
            pairs.append(None if pair is None else pair == (image, log))
            truth.append(image)
            for m, d in offsets.items():
                estimates[m].append(d)
            r = dict(r, stamp=r['stamp']+image, row=r['row']+image)
        packets.append(r)
    out = dict(right=pairs.count(True), wrong=pairs.count(False), unresolved=pairs.count(None))
    out['clean'] = sum(x == y for x, y in zip(pr.decide(queue, [0]*5, [], weights), labels))
    for m, offsets in estimates.items():
        applied = [d if d is not None else 0 for d in offsets]
        calls = pr.decide(packets, applied, [], weights)
        out[m] = dict(accepted=sum(d is not None for d in offsets),
                      errors=sum(d is not None and d != t for d, t in zip(offsets, truth)),
                      exact=sum(d == t for d, t in zip(applied, truth)),
                      false=sum(d != 0 and t == 0 for d, t in zip(applied, truth)),
                      hits=sum(x == y for x, y in zip(calls, labels)))
    return out


def path(kind, seed, weights):
    shifts, noise = design(seed)
    frames = render(kind, seed, shifts)
    setting = pr.design(seed)
    sign = random.Random(seed*100+99).choice((-1, 1))
    result = {}
    for side, name in enumerate('AB'):
        for warp, clear in ((False, False), (True, False), (False, True)):
            events, labels, _ = pg.pd.prepare(frames[warp], None, side, 'clean' if clear else 'fixed', sign)
            # Frame nine supplies only the clear neighbor after the last decision.
            queue = [r for r in pg.queue(events, seed, 'jitter') if r['slot'] < 8 or r['side'] != side]
            for case in CASES:
                if warp != (case in ('warp', 'warped_step')) or clear != (case == 'clear'):
                    continue
                for period in (4, 5):
                    result[f'{name}/{case}/{period}'] = evaluate(
                        queue, labels, frames[warp], setting, noise, case, period, weights)
    return result


def aggregate(rows, draws):
    table, effects = {}, {}
    for key in rows[0]:
        total = table[key] = {k: sum(p[key][k] for p in rows) for k in ('right', 'wrong', 'unresolved', 'clean')}
        for m in METHODS:
            total[m] = {k: sum(p[key][m][k] for p in rows) for k in rows[0][key][m]}
    for side in 'AB':
        for case, a, b in CONTRASTS:
            prefix = side+'/'+case+'/'

            def score(row, rule):
                period, method = rule.split('/')
                return row[prefix+period][method]['hits']

            diff = [20*(score(p, a)-score(p, b)) for p in rows]
            boot = sorted(sum(diff[i] for i in draw)/N for draw in draws)
            effects[prefix+a+'-'+b] = [sum(diff)/N, boot[49], boot[1949]]
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-beacon-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV15 design changed')
    rng = random.Random(1515)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    weights = pg.pd.pf.weights()
    results = {kind: aggregate([path(kind, base+i, weights) for i in range(N)], draws)
               for kind, base in BASES.items()}
    return pa.scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=pg.pd.pf.MODEL, n=N, results=results))


if __name__ == '__main__':
    report = run()
    (ROOT/'reports/paired-beacon.json').write_text(json.dumps(report, indent=2)+'\n')
    payload = json.dumps(report, separators=(',', ':'))
    (ROOT/'docs/paired-beacon-data.js').write_text('const beaconStudy = '+payload+';\n')
