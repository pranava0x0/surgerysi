"""PV26. Distinguish a late exchange from shared tag inversion at slot deadlines."""
import hashlib
import json
import random

import paired_crossing as pc

ROOT = pc.ROOT
PLAN = '1cc709635362a49bb31d400f00caf748fc56ca2144c71e6a7495fdb3621f3766'
N = 80
BASES = dict(ring=44100000, ports=44110000)
CASES = ('exchange', 'invert', 'steady', 'both', 'clock', 'warp', 'glare', 'fault')
METHODS = ('running', 'current', 'corrected', 'unanimous', 'known')
DEADLINES = (7, 8, 9)
CONTRASTS = [(case+'/corrected', case+'/current', slot, field)
             for case in ('exchange', 'invert')
             for slot, field in ((8, 'correct'), (9, 'hit'), (9, 'false'))] + [
                 ('fault/corrected', 'fault/current', 8, 'correct'),
                 ('exchange/current', 'exchange/running', 8, 'correct'),
                 ('invert/unanimous', 'invert/corrected', 9, 'hit'),
                 ('invert/unanimous', 'invert/corrected', 9, 'false'),
                 ('clock/corrected', 'exchange/corrected', 9, 'hit')]


def capture(frames, rates, seed, inputs, case):
    packets, truth = pc.capture(frames, rates, seed, inputs, 'cross', 'warp' if case == 'warp' else 'noisy')
    rng = random.Random(seed*100+75)
    for i, p in enumerate(packets[8:]):
        slot = 6+i//2
        center = sum(p['cols'])//2
        radius = 4 if slot in (6, 9) else 2
        p['cols'] = [center-radius, center+radius]
        exchange = slot >= 8 and case in ('exchange', 'both', 'clock', 'warp')
        invert = slot >= 8 and case in ('invert', 'both', 'glare')
        if exchange:
            label, physical, errors = truth[i+8]
            truth[i+8] = (1-label, physical, errors)
        if exchange != invert:
            p['tags'] = [3-v for v in p['tags']]
        ref = sum(rng.random() >= .15 for _ in range(3))
        if invert or (slot >= 8 and case == 'fault'):
            ref = 3-ref
        p['ref'] = None if slot == 8 and case == 'glare' else ref
        if slot >= 8 and case == 'clock':
            p['row'] += inputs[2]
    return packets, truth


def choose(pair, method, prior):
    votes = [pc.vote(p) for p in pair]
    if method in ('corrected', 'unanimous'):
        votes = [0 if p['ref'] is None else v if p['ref'] >= 2 else -v for p, v in zip(pair, votes)]
        if method == 'unanimous' and votes[0]*votes[1] <= 0:
            return None
    total = sum(votes)+(prior if method == 'running' else 0)
    return int(total < 0) if total else None


def replay(packets, truth, method, command, neighbor, delay):
    """Never revisit earlier picks. The truth sequence drives the optical simulator."""
    picks, snapshots, prior = [], {}, 0
    for stop in range(10, len(packets)+1, 2):
        slot = stop//2+1
        pair = packets[stop-2:stop]
        pick = truth[stop-1][0] if method == 'known' else choose(pair, method, prior)
        prior += sum(pc.vote(p) for p in pair)
        picks.extend((pick, pick))
        if slot in DEADLINES:
            active, inactive = [pc.timing(packets[:stop], truth[:stop], picks, t, neighbor, delay)
                                for t in (command, None)]
            snapshots[slot] = dict(pick=pick, active=active, inactive=inactive)
    return picks[::2], snapshots


def path(kind, seed, examples=None):
    rates = pc.po.du.speeds(seed)
    frames = pc.po.du.pv.render(kind, seed, rates)
    inputs = pc.po.source(seed)
    command = inputs[0]+8
    neighbor = command+random.Random(seed*100+72).choice((-1, 1))*2.5
    delay = inputs[1] if kind == 'ports' else 0
    result = {}
    for case in CASES:
        packets, truth = capture(frames, rates, seed, inputs, case)
        labels = [t[0] for t in truth[8::2]]
        if examples is not None:
            demo = examples[case] = dict(command=command, neighbor=neighbor, packets=packets[8:],
                                         labels=labels, readers={})
        for method in METHODS:
            picks, snapshots = replay(packets, truth, method, command, neighbor, delay)
            if examples is not None:
                demo['readers'][method] = dict(picks=picks, times={str(k): v for k, v in snapshots.items()})
            for slot, record in snapshots.items():
                pick = record['pick']
                correct = pick == labels[slot-6]
                score = pc.po.score(record['active'], command)
                result[f'{case}/{method}/{slot}'] = dict(
                    assigned=int(pick is not None), correct=int(correct), wrong=int(pick is not None and not correct),
                    issued=score['issued'], hit=score['hit'], false=int(record['inactive'] is not None))
    return result


def aggregate(paths, draws):
    table, effects = {}, {}
    for key, row in paths[0].items():
        table[key] = {m: sum(p[key][m] for p in paths) for m in row}
    for a, b, slot, field in CONTRASTS:
        delta = [100*(p[f'{a}/{slot}'][field]-p[f'{b}/{slot}'][field]) for p in paths]
        ordered = sorted(sum(delta[i] for i in sample)/N for sample in draws)
        effects[f'{a}/{slot}/{field}'] = [sum(delta)/N, ordered[49], ordered[1949]]
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-reference-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV26 design changed')
    rng = random.Random(2626)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, examples[kind] if not i else None) for i in range(N)]
        results[kind] = aggregate(paths, draws)
    return pc.pf.pa.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, contrasts=CONTRASTS,
                                         results=results, examples=examples))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-reference.json').write_text(data+'\n')
    (ROOT/'docs/paired-reference-data.js').write_text('const referenceStudy = '+data+';\n')
