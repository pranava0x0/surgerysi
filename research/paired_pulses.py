"""PV20. Pair independently delivered pulse streams before converting camera time."""
import hashlib
import json
import math
import random

import paired_anchor as pa

ROOT = pa.ROOT
PLAN = 'ab1a817d858aa93ac1567656bc05ff7fba052c45a6175cacd3770da6feb4e38e'
TRAIN = range(38100000, 38100064)
BASES = dict(ring=38110000, ports=38120000)
N = 96
STREAMS = ('loss', 'complete', 'recorder', 'controller', 'late', 'clean',
           'random', 'echo', 'jump', 'copied')
IMAGES = ('no_step', 'inner', 'warp', 'clear')
READERS = ('rank', 'fixed', 'time', 'coded', 'known')
METHODS = ('raw', *READERS)
CONTRASTS = [(c, *spec) for c in ('loss', 'random', 'jump')
             for spec in [('exact', 'coded', 'time'), ('time', 'time', 'coded')]]
CONTRASTS += [(c, 'probe', 'fixed', 'coded') for c in ('loss', 'jump')]


def simulate(seed, case):
    """Last field is a scorer-only event identity. A recorder echo has no counterpart."""
    rng = random.Random(seed*100+88)
    left, right = [], []
    for i in range(14):
        t = 1+1.65*i+rng.uniform(-.28, .28)
        code = rng.randrange(8)
        flipped = code ^ sum((1 << j) for j in range(3) if rng.random() < .10)
        unrelated = rng.randrange(8)
        x = 1.04*t+rng.uniform(-.03, .03)
        y = (1.04 if case == 'copied' else 1)*t+rng.uniform(-.08, .08)
        dx, dy = t+rng.uniform(.2, 2.8), t+rng.uniform(.2, 2.8)
        keep_x, keep_y = rng.random() >= .2, rng.random() >= .2
        if keep_x or case in ('complete', 'recorder'):
            left.append((dx, x, code, i))
        if keep_y or case in ('complete', 'controller'):
            received = code if case == 'clean' else unrelated if case == 'random' else flipped
            y += int(case == 'jump' and i >= 5)
            right.append((dy+4*(case == 'late'), y, received, i))
            if case == 'echo' and i == 3:
                right.append((dy+.35, y+.35, received, -1))
    return sorted(left), sorted(right)


def features(a, b):
    x, ca = a
    y, cb = b
    d = x-y
    return (1, abs(d), d, x/24, bin(ca ^ cb).count('1')/3)


def train():
    samples = []
    for seed in TRAIN:
        left, right = simulate(seed, 'loss')
        for a in left:
            for b in right:
                if abs(a[1]-b[1]) <= 2.5:
                    samples.append((features(a[1:3], b[1:3]), int(a[3] == b[3])))
    models = {}
    for name, count in [('time', 4), ('coded', 5)]:
        w = [0.0]*count
        for _ in range(200):
            grad = [0.0]*count
            for row, label in samples:
                z = sum(a*b for a, b in zip(w, row))
                residual = 1/(1+math.exp(-max(-40, min(40, z))))-label
                for j in range(count):
                    grad[j] += residual*row[j]
            w = [v-grad[j]/len(samples)-(.001*v if j else 0) for j, v in enumerate(w)]
        models[name] = w
    return dict(weights=models, pairs=len(samples), positive=sum(label for _, label in samples))


def align(scores):
    """Maximum summed link score with free skips, retaining the first choice on ties."""
    if not scores:
        return ()
    previous = [(0, ())]*(len(scores[0])+1)
    for i, row in enumerate(scores):
        current = [(0, ())]
        for j, score in enumerate(row):
            best = previous[j+1]
            if current[j][0] > best[0]:
                best = current[j]
            if score > 0 and previous[j][0]+score > best[0]:
                best = (previous[j][0]+score, previous[j][1]+((i, j),))
            current.append(best)
        previous = current
    return previous[-1][1]


def match(left, right, weights):
    # Only measured times and codes enter the matchers.
    matrices = {k: [] for k in ('fixed', 'time', 'coded')}
    for a in left:
        rows = {k: [] for k in matrices}
        for b in right:
            f = features(a, b)
            rows['fixed'].append(1-f[1]/1.25)
            for m in ('time', 'coded'):
                rows[m].append(sum(x*y for x, y in zip(f, weights[m])) if f[1] <= 2.5 else 0)
        for m in matrices:
            matrices[m].append(rows[m])
    return dict(rank=tuple(zip(range(len(left)), range(len(right)))),
                **{m: align(matrix) for m, matrix in matrices.items()})


def at_deadline(streams, weights):
    cache = {}

    def read(deadline):
        key = tuple(sum(e[0] <= deadline for e in stream) for stream in streams)
        if key not in cache:
            visible = [sorted(s[:n], key=lambda e: e[1]) for s, n in zip(streams, key)]
            a, b = [[e[1:3] for e in stream] for stream in visible]
            links = match(a, b, weights)
            links['known'] = tuple((i, j) for i, x in enumerate(visible[0])
                                   for j, y in enumerate(visible[1]) if x[3] == y[3])
            params = {'raw': (1, 0)}
            for m, pairs in links.items():
                params[m] = pa.fit([(a[i][0], b[j][0]) for i, j in pairs])['median']
            cache[key] = params, dict(left=a, right=b, links=links)
        return cache[key]

    return read


def observe(queue, labels, truth, reader, tracker):
    results = {}
    for m in METHODS:
        history = []
        calls = []
        correct = inferred = available = exact = 0
        for packet in queue:
            p = packet.copy()
            if 'peaks' in p:
                fits, example = reader(p['delivered'])
                if m != 'raw':
                    pairs = example['links'][m]
                    valid = example['links']['known']
                    correct += len(set(pairs).intersection(valid))
                    inferred += len(pairs)
                    available += len(valid)
                    exact += pairs == valid
                for h in [*history, p]:
                    h['row'] = pa.convert(h['raw'], fits[m])
                pred = pa.pg.other(history, p, 'switch', tracker)
                p['x'] = min(p['peaks'], key=lambda x: (abs(x-pred), x))
                ref = next(h for h in reversed(history) if h['side'] != p['side'])
                calls.append((p['index'], p['x'], p['row'], ref['index'], ref['row']))
            history.append(p)
        score = pa.score(calls, labels, truth)
        results[m] = {k: score[k] for k in ('time', 'interval', 'hits', 'misses')}
        if m != 'raw':
            results[m].update(correct=correct, inferred=inferred, available=available, exact=exact)
    return results, example


def images(seed, case, frames, extra, scans):
    mask = 'inner' if case == 'inner' else 'outer'
    prepared = pa.pv.prepare(frames, seed, case if case in ('warp', 'clear') else 'full')
    inputs = []
    for k, (t, x, y, peaks, _) in enumerate(prepared):
        short = pa.pv.visible(frames[k][2][1.04], mask)
        long = pa.pv.visible(extra[k][1.04], mask)
        inputs.append((t, x, y, peaks, short, long))
    return [pa.stream(inputs, scans, seed, s, case) for s in range(2)]


def path(kind, seed, weights, tracker, examples=None):
    scans = pa.du.speeds(seed)
    frames = pa.pv.render(kind, seed, scans)
    extra = pa.du.long_light(frames, seed, scans)
    probes = pa.events(seed, 'drift')[1]
    base = images(seed, 'loss', frames, extra, scans)
    table, held = {}, {}
    original = at_deadline(simulate(seed, 'loss'), weights)
    for case in STREAMS+IMAGES:
        if case in STREAMS:
            reader = original if case == 'loss' else at_deadline(simulate(seed, case), weights)
            held[case] = {m: sum(abs(pa.convert(x, reader(due)[0][m])-t) for due, x, t in probes)/5
                          for m in METHODS}
            streams = base
        else:
            reader = original
            held[case] = held['loss']
            streams = images(seed, case, frames, extra, scans)
        for side, inputs in zip('AB', streams):
            key = side+'/'+case
            table[key], example = observe(*inputs, reader, tracker)
            if examples is not None:
                examples[key] = example
    return table, held


def aggregate(paths, draws):
    table, probes, effects = {}, {}, {}
    for c in STREAMS+IMAGES:
        probes[c] = {m: sum(h[c][m] for _, h in paths)/N for m in METHODS}
    for key in paths[0][0]:
        table[key] = {}
        for m in METHODS:
            rows = [t[key][m] for t, _ in paths]
            cell = table[key][m] = {v: sum(r[v] for r in rows) for v in rows[0]}
            for v in ('time', 'interval'):
                cell[v] /= N
    for case, field, a, b in CONTRASTS:
        for prefix in (('',) if field == 'probe' else ('A/', 'B/')):
            key = prefix+case
            if field == 'probe':
                delta = [h[case][a]-h[case][b] for _, h in paths]
            else:
                scale = 20 if field == 'exact' else 1
                delta = [scale*(t[key][a][field]-t[key][b][field]) for t, _ in paths]
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[key+'/'+field] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, probes=probes, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-pulses-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV20 design changed')
    model = train()
    tracker = pa.pg.pd.pf.weights()
    rng = random.Random(2020)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results, examples = {}, {}
    for kind, base in BASES.items():
        examples[kind] = {}
        paths = [path(kind, base+i, model['weights'], tracker, examples[kind] if not i else None)
                 for i in range(N)]
        results[kind] = aggregate(paths, draws)
    return pa.pv.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, tracker_sha256=pa.pg.pd.pf.MODEL,
                                      model=model, results=results, examples=examples))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-pulses.json').write_text(data+'\n')
    (ROOT/'docs/paired-pulses-data.js').write_text('const pulseStudy = '+data+';\n')
