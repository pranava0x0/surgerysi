"""PV14. Delayed trigger records, internal history replay and immutable decisions."""
import hashlib
import json
import random

import paired_gaps as pg

ROOT = pg.ROOT
PLAN = '8df2e189a576ab5499207e4744f3c2c5926da7535d66dd771642878d9b45cfdf'
BASES = dict(ring=32100000, ports=32110000)
N = 96
CASES = ('immediate', 'delayed', 'sparse', 'stable', 'stamp', 'common', 'trigger',
         'brief', 'warp', 'warped_step', 'clear')
METHODS = ('raw', 'forward', 'retime', 'replay', 'clean')
PAIRS = (('forward', 'raw'), ('retime', 'forward'), ('replay', 'retime'), ('replay', 'raw'))


def design(seed):
    rng = random.Random(seed*100+97)
    start = rng.randrange(3, 6)
    step = rng.choice((-2, 2))
    records = [(rng.uniform(-.35, .35), rng.random() >= .25) for _ in range(5)]
    return start, step, records


def instrument(events, frames, setting, case):
    """Separate the image stream, delivered metadata and scorer-only strip labels."""
    start, step, records = setting
    packets, offsets, log = [], [], []
    for e in events:
        if 'peaks' not in e:
            packets.append(e)
            continue
        slot = e['slot']
        f = frames[e['index']]
        fault = step if slot >= start and (case != 'brief' or slot == start) else 0
        stamp = 0 if case in ('stable', 'trigger', 'warp') else fault
        strip = 0 if case == 'stamp' else stamp
        trigger = fault if case == 'common' else -fault if case == 'trigger' else 0
        noise, keep = records[slot-3]
        if keep or case in ('immediate', 'delayed'):
            log.append((slot+int(case != 'immediate'), slot, f['stamp']+noise+trigger))
        # Adding a constant to every strip sample shifts the fitted intercept only.
        center = sum(f['strip'])/(8*len(f['strip']))
        packets.append(dict(e, stamp=e['stamp']+stamp, row=e['row']+strip, center=center+strip))
        offsets.append(strip)
    return packets, log, offsets


def estimate(delta):
    return 2 if delta > 1 else -2 if delta < -1 else 0


def decide(prefix, shifts, fixed, w):
    """Replay deliveries in their original order. Optional fixed columns are past calls."""
    history, calls = [], []
    for e in prefix:
        if 'peaks' in e:
            r = dict(e, row=e['row']-shifts[len(calls)])
            if len(calls) < len(fixed):
                x = fixed[len(calls)]
            else:
                forecast = pg.other(history, r, 'switch', w)
                x = min(r['peaks'], key=lambda p: (abs(p-forecast), p))
            calls.append(x)
            e = dict(r, x=x)
        history.append(e)
    return calls


def track(queue, log, w):
    issued = {m: [] for m in METHODS[:-1]}
    applied, revisions, centers = [], [], {}
    memory = []
    for i, r in enumerate(queue):
        if 'peaks' not in r:
            continue
        slot = r['slot']
        centers[slot] = r['center']
        known = {k: estimate(centers[k]-time) for due, k, time in log if due <= slot}
        shifts = []
        for k in centers:
            shifts.append(known.get(k, shifts[-1] if shifts else 0))
        applied.append(shifts[-1])
        for m, correction in [('raw', [0]*len(shifts)), ('forward', applied),
                              ('retime', shifts), ('replay', shifts)]:
            fixed = [] if m == 'replay' else issued[m]
            calls = decide(queue[:i+1], correction, fixed, w)
            if m == 'replay':
                revisions.append(sum(x != y for x, y in zip(calls, memory)))
                memory = calls
            issued[m].append(calls[-1])
    return issued, applied, revisions


def path(kind, seed, weights):
    frames = {warp: pg.pd.pa.packets(kind, seed, warp) for warp in (False, True)}
    sign = random.Random(seed*100+99).choice((-1, 1))
    setting = design(seed)
    out = {}
    for side, name in enumerate('AB'):
        for warp, clear in ((False, False), (True, False), (False, True)):
            images = frames[warp]
            events, labels, _ = pg.pd.prepare(images, None, side, 'clean' if clear else 'fixed', sign)
            queue = pg.queue(events, seed, 'jitter')
            clean = decide(queue, [0]*len(labels), [], weights)
            for case in CASES:
                if warp != (case in ('warp', 'warped_step')) or clear != (case == 'clear'):
                    continue
                packets, log, offsets = instrument(events, images, setting, case)
                calls, applied, revised = track(pg.queue(packets, seed, 'jitter'), log, weights)
                calls['clean'] = clean
                scores = {m: [int(a == b) for a, b in zip(cols, labels)] for m, cols in calls.items()}
                out[name+'/'+case] = dict(scores=scores, applied=applied, truth=offsets, revised=revised)
    return out


def aggregate(rows, draws):
    r = dict(changed=sum(any(p['truth']) for p in rows), flagged=sum(any(p['applied']) for p in rows),
             exact=sum(sum(x == y for x, y in zip(p['applied'], p['truth'])) for p in rows),
             revisions=sum(sum(p['revised']) for p in rows))
    counts = r['counts'] = {}
    for m in METHODS:
        pairs = [(a, b) for p in rows for a, b in zip(p['scores'][m], p['scores']['raw'])]
        counts[m] = dict(hits=sum(a for a, _ in pairs), gained=sum(a > b for a, b in pairs),
                         lost=sum(a < b for a, b in pairs))
    if draws:
        effects = r['effects'] = {}
        for a, b in PAIRS:
            diff = [20*(sum(p['scores'][a])-sum(p['scores'][b])) for p in rows]
            boot = sorted(sum(diff[i] for i in draw)/N for draw in draws)
            effects[a+'-'+b] = [sum(diff)/N, boot[49], boot[1949]]
    return r


def run():
    if hashlib.sha256((ROOT/'reports/paired-replay-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV14 design changed')
    weights = pg.pd.pf.weights()
    rng = random.Random(1414)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results = {}
    for kind, base in BASES.items():
        paths = [path(kind, base+i, weights) for i in range(N)]
        results[kind] = {k: aggregate([p[k] for p in paths], draws if k.endswith('/sparse') else None)
                         for k in paths[0]}
    return pg.pd.pa.scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=pg.pd.pf.MODEL, n=N, results=results))


if __name__ == '__main__':
    report = run()
    (ROOT/'reports/paired-replay.json').write_text(json.dumps(report, indent=2)+'\n')
    payload = json.dumps(report, separators=(',', ':'))
    (ROOT/'docs/paired-replay-data.js').write_text('const replayStudy = '+payload+';\n')
