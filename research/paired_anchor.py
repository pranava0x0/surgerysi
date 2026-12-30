"""PV19. Online time conversion from asynchronous matched electrical events."""
import hashlib
import json
import random
from itertools import combinations
from statistics import median

import paired_dual as du

pv = du.pv
pg = pv.pb.pg
ROOT = du.ROOT
PLAN = 'e54a05b2e1c8f5e4735b3506760eee2f2160c5200a944e6a9f61d9cda4ca49df'
BASES = dict(ring=37100000, ports=37110000)
N = 96
CASES = ('drift', 'no_step', 'step_only', 'stable', 'inner', 'warp', 'clear',
         'late', 'early', 'absent', 'single', 'copied', 'persistent')
READERS = ('raw', 'offset', 'line', 'median')
METHODS = ('center', *READERS, 'reapply', 'truth')
CONTRASTS = ([(c, 'time', 'raw', 'median') for c in ('drift', 'step_only', 'copied')]
             + [(c, 'probe', 'line', 'median') for c in ('single', 'persistent')]
             + [(c, *spec) for c in ('drift', 'single')
                for spec in (('interval', 'median', 'reapply'), ('hits', 'reapply', 'median'))])


def rate(case):
    return 1 if case in ('stable', 'step_only') else 1.04


def events(seed, case):
    rng = random.Random(seed*100+89)
    pairs, probes = [], []
    for i, base in enumerate((*range(1, 23, 3), *range(11, 24, 3))):
        t = base+rng.uniform(-.6, .6)
        x = rate(case)*t+rng.uniform(-.03, .03)
        y = t+rng.uniform(-.08, .08)
        due = t+rng.uniform(.2, 1.8)
        if i >= 8:
            probes.append((due, x, t))
            continue
        if case == 'absent' or (case == 'early' and i >= 2):
            continue
        if case == 'copied':
            y += .04*t
        elif (case == 'single' and i == 3) or (case == 'persistent' and i >= 3):
            y += 1
        pairs.append((due+4*(case == 'late'), x, y))
    return pairs, probes


def fit(pairs):
    """Pairs contain delivered controller and recorder observations only."""
    result = dict.fromkeys(READERS, (1, 0))
    if not pairs:
        return result
    x, y = pairs[-1]
    result['offset'] = (1, y-x)
    if len(pairs) == 1:
        result['line'] = result['median'] = result['offset']
        return result
    mx, my = [sum(v)/len(v) for v in zip(*pairs)]
    denom = sum((x-mx)**2 for x, y in pairs)
    if denom == 0:
        result['line'] = result['median'] = result['offset']
        return result
    slope = sum((x-mx)*(y-my) for x, y in pairs)/denom
    result['line'] = (slope, my-slope*mx)
    slopes = [(v-y)/(u-x) for (x, y), (u, v) in combinations(pairs, 2) if u != x]
    slope = median(slopes) if slopes else 1
    result['median'] = (slope, median(y-slope*x for x, y in pairs))
    return result


def calibration(pairs):
    # Minimum separation exceeds the latency range, so delivery preserves event order.
    if any(a[0] > b[0] for a, b in zip(pairs, pairs[1:])):
        raise ValueError('calibration pairs must be ordered by due time')
    fits = {}

    def current(deadline):
        n = sum(due <= deadline for due, _, _ in pairs)
        if n not in fits:
            fits[n] = fit([(x, y) for _, x, y in pairs[:n]])
        return fits[n]

    return current


def convert(value, params):
    a, b = params
    return a*value+b


def held_out(current, probes):
    return {m: sum(abs(convert(x, current(due)[m])-truth) for due, x, truth in probes)/len(probes)
            for m in READERS}


def stream(inputs, scans, seed, side, case):
    start, sign, _ = pv.pb.pr.design(seed)
    packets, labels, truth = [], {}, {}
    for k, (t, x, y, peaks, short, long) in enumerate(inputs):
        slot, s = divmod(k, 2)
        step = s == side and slot >= start and case not in ('stable', 'no_step')
        stamp = t+step*sign/2
        raw = du.read(short, long, stamp, y)[0]['dual']
        packet = dict(index=k, side=s, arrival=t+2, raw=raw, center=stamp)
        truth[k] = t+scans[s]*(y-pv.scan.MID)/pv.scan.MID
        if s == side and 3 <= slot <= 7:
            labels[k] = x
            packet['peaks'] = peaks
        else:
            packet['x'] = x
        packets.append(packet)
    queue = [p for p in pg.queue(packets, seed, 'jitter') if p['index'] != 16+side]
    return queue, labels, truth


def track(queue, current, method, weights, diagnostic=None):
    history, calls = [], []
    for packet in queue:
        p = packet.copy()
        if method == 'truth':
            p['row'] = diagnostic[p['index']]
        elif method == 'center':
            p['row'] = p['center']
        else:
            fits = current(p['delivered'])
            params = fits['median' if method == 'reapply' else method]
            p['row'] = convert(p['raw'], params)
            if method == 'reapply' and 'peaks' in p:
                for past in history:
                    past['row'] = convert(past['raw'], params)
        if 'peaks' in p:
            ref = next(r for r in reversed(history) if r['side'] != p['side'])
            predicted = pg.other(history, p, 'switch', weights)
            p['x'] = min(p['peaks'], key=lambda x: (abs(x-predicted), x))
            calls.append((p['index'], p['x'], p['row'], ref['index'], ref['row']))
        history.append(p)
    return calls


def score(calls, labels, truth):
    errors, gaps = [], []
    hits = 0
    for k, x, t, j, reference in calls:
        hits += x == labels[k]
        errors.append(abs(t-truth[k]))
        gaps.append(abs((t-reference)-(truth[k]-truth[j])))
    return dict(time=sum(errors)/5, interval=sum(gaps)/5, hits=hits,
                misses=sum(v > .5 for v in errors), frames=errors, gaps=gaps)


def path(kind, seed, weights):
    scans = du.speeds(seed)
    frames = pv.render(kind, seed, scans)
    extra = du.long_light(frames, seed, scans)
    images = {k: pv.prepare(frames, seed, k) for k in ('full', 'warp', 'clear')}
    rows, tests, cache = {}, {}, {}
    for case in CASES:
        pairs, probes = events(seed, case)
        current = calibration(pairs)
        tests[case] = held_out(current, probes)
        motion = case if case in ('warp', 'clear') else 'full'
        mask = 'inner' if case == 'inner' else 'outer'
        acquisition = (rate(case), motion, mask, case in ('stable', 'no_step'))
        if acquisition not in cache:
            inputs = []
            for k, (t, x, y, peaks, _) in enumerate(images[motion]):
                short = pv.visible(frames[k][2][rate(case)], mask)
                long = pv.visible(extra[k][rate(case)], mask)
                inputs.append((t, x, y, peaks, short, long))
            cache[acquisition] = [stream(inputs, scans, seed, s, case) for s in range(2)]
        for side, (queue, labels, truth) in zip('AB', cache[acquisition]):
            cell = rows[side+'/'+case] = {}
            for m in METHODS:
                calls = track(queue, current, m, weights, truth if m == 'truth' else None)
                cell[m] = score(calls, labels, truth)
    return rows, tests


def aggregate(paths, draws):
    table, probes, effects = {}, {}, {}
    for case in CASES:
        probes[case] = {m: sum(t[case][m] for _, t in paths)/N for m in READERS}
    for key in paths[0][0]:
        cell = table[key] = {}
        for m in METHODS:
            rows = [r[key][m] for r, _ in paths]
            cell[m] = {v: sum(r[v] for r in rows) for v in ('hits', 'misses')}
            for v in ('time', 'interval'):
                cell[m][v] = sum(r[v] for r in rows)/N
            for v in ('frames', 'gaps'):
                cell[m][v] = [sum(col)/N for col in zip(*(r[v] for r in rows))]
    for case, metric, a, b in CONTRASTS:
        for prefix in (('',) if metric == 'probe' else ('A/', 'B/')):
            key = prefix+case
            if metric == 'probe':
                delta = [t[case][a]-t[case][b] for _, t in paths]
            else:
                scale = 20 if metric == 'hits' else 1
                delta = [scale*(r[key][a][metric]-r[key][b][metric]) for r, _ in paths]
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[key+'/'+metric] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, probes=probes, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-anchor-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV19 design changed')
    rng = random.Random(1919)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    weights = pg.pd.pf.weights()
    results = {k: aggregate([path(k, base+i, weights) for i in range(N)], draws)
               for k, base in BASES.items()}
    return pv.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, model_sha256=pg.pd.pf.MODEL,
                                   contrasts=CONTRASTS, results=results))


if __name__ == '__main__':
    payload = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-anchor.json').write_text(payload+'\n')
    (ROOT/'docs/paired-anchor-data.js').write_text('const anchorStudy = '+payload+';\n')
