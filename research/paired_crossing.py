"""PV25. Test mark identity and switch timing after a hidden crossing."""
import hashlib
import json
import random

import paired_feedback as pf
import paired_onset as po

ROOT = po.ROOT
PLAN = '6ba0c8f43379b6310fe0ef2fe007d44cfae7484784bfd422c8beab7f8a4a6967'
N = 64
BASES = dict(ring=43100000, ports=43110000)
CASES = ('noisy', 'perfect', 'none', 'glare', 'warp', 'clock', 'invert', 'shared')
TWINS = ('cross', 'return')
METHODS = ('motion', 'local', 'pool', 'agree', 'known')
CONTRASTS = [(a, b, metric) for a, b in [('noisy/pool', 'noisy/local'),
                                        ('noisy/agree', 'noisy/pool'),
                                        ('invert/agree', 'invert/pool'),
                                        ('shared/pool', 'noisy/pool')]
             for metric in ('hit', 'false')] + [('clock/pool', 'noisy/pool', 'hit')]


def capture(frames, rates, seed, inputs, twin, case):
    _, _, sign, noise = inputs
    initial = random.Random(seed*100+73).choice((0, 1))
    rng = random.Random(seed*100+74)
    packets, truth = [], []
    for k, (center, images, _) in enumerate(frames):
        slot, side = divmod(k, 2)
        if slot == 4:
            continue
        image = images[case == 'warp']
        y, x = divmod(image.index(max(image)), pf.pa.scan.W)
        physical = center+(y-pf.pa.scan.MID)*rates[side]/pf.pa.scan.MID
        step = sign if case == 'clock' and slot > 4 else 0
        radius = 2*abs(slot-4)
        target = initial ^ int(twin == 'cross' and slot > 4)
        p = dict(row=physical+noise[k][0]+step, cols=[x-radius, x+radius], side=side)
        if slot < 4:
            p['anchor'] = initial
        else:
            tags = []
            invert = case == 'shared' or (case == 'invert' and side == 1)
            for j in range(2):
                bits = [int((j == target) ^ invert ^ (rng.random() < .22 and case != 'perfect'))
                        for _ in range(3)]
                tags.append(sum(bits))
            p['tags'] = None if case == 'none' or (case == 'glare' and slot < 7) else tags
        packets.append(p)
        truth.append((target, physical, noise[k][1:]))
    return packets, truth


def vote(packet):
    tags = packet['tags']
    return tags[0]-tags[1] if tags else 0


def choose(packets, method, weights):
    if method in ('pool', 'agree'):
        a, b = [sum(vote(p) for p in packets[8:] if p['side'] == side) for side in (0, 1)]
        abstain = (a+b == 0) if method == 'pool' else (a*b <= 0)
        return [None if abstain else int(a+b < 0)]*8
    history, decisions = [], []
    for p in packets:
        if 'anchor' in p:
            j = p['anchor']
        else:
            signal = vote(p) if method == 'local' else 0
            if signal:
                j = int(signal < 0)
            else:
                prediction = pf.forecast(history[-4:], p, 'fit', weights)
                j = min((0, 1), key=lambda i: abs(p['cols'][i]-prediction))
            decisions.append(j)
        history.append(dict(x=p['cols'][j], row=p['row']))
    return decisions


def timing(packets, truth, picks, command, neighbor, delay):
    samples = []
    for i, (p, (label, physical, errors)) in enumerate(zip(packets, truth)):
        pick = p['anchor'] if i < 8 else picks[i-8]
        if pick is None:
            continue
        source = command if pick == label else neighbor
        values = [24+err if source is None else po.exposure(physical, source+j*delay, 1, err)
                  for j, err in zip((1, 3), errors)]
        samples.append(dict(side=p['side'], stamp=p['row'], shift=0, values=values))
    return po.read(samples, 'joint')


def path(kind, seed, weights, examples=None):
    rates = po.du.speeds(seed)
    frames = po.du.pv.render(kind, seed, rates)
    inputs = po.source(seed)
    command = inputs[0]+8
    neighbor = command+random.Random(seed*100+72).choice((-1, 1))*2.5
    delay = inputs[1] if kind == 'ports' else 0
    result = {}
    for twin in TWINS:
        for case in CASES:
            packets, truth = capture(frames, rates, seed, inputs, twin, case)
            labels = [v[0] for v in truth[8:]]
            key = twin+'/'+case
            if examples is not None:
                demo = examples[key] = dict(command=command, neighbor=neighbor, packets=packets,
                                            labels=labels, readers={})
            for method in METHODS:
                picks = labels if method == 'known' else choose(packets, method, weights)
                active = timing(packets, truth, picks, command, neighbor, delay)
                inactive = timing(packets, truth, picks, None, neighbor, delay)
                correct = sum(i == j for i, j in zip(labels, picks))
                result[key+'/'+method] = dict(used=sum(j is not None for j in picks),
                                               correct=correct, perfect=int(correct == 8),
                                               issued=int(active is not None), hit=po.score(active, command)['hit'],
                                               false=int(inactive is not None))
                if examples is not None:
                    demo['readers'][method] = dict(picks=picks, active=active, inactive=inactive)
    return result


def aggregate(paths, draws):
    table, effects = {}, {}
    for key, row in paths[0].items():
        table[key] = {k: sum(p[key][k] for p in paths) for k in row}
    for case in CASES:
        for method in METHODS:
            key = case+'/'+method
            table[key] = {k: sum(table[t+'/'+key][k] for t in TWINS) for k in table['cross/'+key]}
    for a, b, metric in CONTRASTS:
        delta = [50*sum(p[t+'/'+a][metric]-p[t+'/'+b][metric] for t in TWINS) for p in paths]
        ordered = sorted(sum(delta[i] for i in sample)/N for sample in draws)
        effects[a+'/'+metric] = [sum(delta)/N, ordered[49], ordered[1949]]
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-crossing-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV25 design changed')
    weights = pf.weights()
    rng = random.Random(2525)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, weights, examples[kind] if not i else None) for i in range(N)]
        results[kind] = aggregate(paths, draws)
    return pf.pa.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, tracker_sha256=pf.MODEL,
                                      contrasts=CONTRASTS, results=results, examples=examples))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-crossing.json').write_text(data+'\n')
    (ROOT/'docs/paired-crossing-data.js').write_text('const crossingStudy = '+data+';\n')
