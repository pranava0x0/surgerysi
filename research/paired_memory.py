"""PV11 follow-up. Change the value of one delivered position."""
import hashlib
import json
import random
from statistics import mean

import paired_feedback as pf

PLAN = 'bf9d3c5e3e14c0cd59446936abf542c339f68629bf3394a7cad1cdfbe53ad21f'
BASES = dict(ring=29900000, ports=29910000)
N = 96
ORDERS = ('late', 'reordered')


def layout(kind, seed, w):
    packets = pf.pa.packets(kind, seed)
    result = {}
    for order in ORDERS:
        stats = {m: dict(shift=0., correct=0., lost=0., gained=0.) for m in ('clean', 'A', 'B')}
        for sign in (-1, 1):
            records, labels = pf.observations(packets, 'fixed', sign)
            queue = pf.deliver(records, order)
            k = next(i for i, f in enumerate(queue) if f['slot'] == 4 and f['side'] == 1)
            now, prior = queue[k], queue[:k]
            if order == 'reordered':
                prior.sort(key=lambda o: (o['slot'], o['side']))
            prior = [dict(o, x=labels[0]) if 'peaks' in o else o for o in prior[-4:]]
            for name in stats:
                history = [dict(o) for o in prior]
                if name != 'clean':
                    index = next(i for i, o in enumerate(history) if o['slot'] == 3 and o['side'] == int(name == 'B'))
                    history[index]['x'] += sign*6
                x = pf.forecast(history, now, 'fit', w)
                correct = min(now['peaks'], key=lambda p: (abs(x-p), p)) == labels[1]
                if name == 'clean':
                    baseline, matched = x, correct
                else:
                    unit = [dict(o, x=int(i == index)) for i, o in enumerate(prior)]
                    gain = pf.forecast(unit, now, 'fit', w)-w[0]
                    if abs((x-baseline)*sign-6*gain) > 1e-8:
                        raise ValueError('Unexpected response to stored displacement')
                stats[name]['shift'] += sign*(x-baseline)/2
                stats[name]['correct'] += correct/2
                stats[name]['lost'] += (matched and not correct)/2
                stats[name]['gained'] += (correct and not matched)/2
        result[order] = stats
    return result


def run():
    w = pf.weights()
    rng = random.Random(1110)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results = {}
    for kind, base in BASES.items():
        rows = [layout(kind, base+i, w) for i in range(N)]
        cells = results[kind] = {}
        for order in ORDERS:
            table = {name: {k: mean(r[order][name][k] for r in rows) for k in metrics}
                     for name, metrics in rows[0][order].items()}
            last, previous = ('A', 'B') if order == 'late' else ('B', 'A')
            effects = {}
            for metric in ('shift', 'lost'):
                delta = [r[order][last][metric]-r[order][previous][metric] for r in rows]
                boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
                effects[metric] = [mean(delta), boot[49], boot[1949]]
            cells[order] = dict(table=table, effects=effects)
    return pf.pa.scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=pf.MODEL, n=N, results=results))


if __name__ == '__main__':
    if hashlib.sha256((pf.ROOT/'reports/paired-memory-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('Memory design changed')
    (pf.ROOT/'reports/paired-memory.json').write_text(json.dumps(run(), indent=2)+'\n')
