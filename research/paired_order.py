"""PV4. Learn a single-transposition ranking rule on paired synthetic motion."""
import base64
import hashlib
import itertools
import json
import math
import random

import paired_view as pv

ROOT = pv.ROOT
PLAN = '3c979931766f8e67a1af4cc4d85cf2ce31316e5a474a968ff2fe3688ec572fdb'
BASES = {'ring': 21900000, 'ports': 21910000}
TRAIN, TEST = range(48), range(1000, 1096)
TWINS = ('turn', 'return')
SCENES = ('clean', 'glare', 'bend')
CASES = ('intact', 'jump', 'swap', 'both', 'repaint')
METHODS = ('endpoints', 'recorded', 'bits', 'smooth', 'model', 'known')
PAIRS = [(0, 0), *itertools.combinations(range(1, 6), 2)]


def exchange(xs, index):
    ys = list(xs)
    i, j = PAIRS[index]
    ys[i], ys[j] = ys[j], ys[i]
    return ys


def design(seed):
    r = random.Random(seed)
    words = [r.randrange(64) for _ in range(7)]
    strip = [w ^ sum(1 << b for b in range(6) if r.random() < .12) for w in words]
    return dict(words=words, strip=strip, swap=r.randint(1, 10),
                jump=r.randint(2, 4), flash=r.randint(1, 5))


def draw(kind, seed, tick, twin, scene):
    """The camera endpoints are identical across twins. Labels live outside the image."""
    r = random.Random(seed*100+20)
    phase, start = r.random()*math.tau, r.random()*math.tau
    span = r.uniform(4.8, 6.3) if kind == 'ring' else r.uniform(10.5, 14)
    direction = r.choice((-1, 1))
    swing = r.uniform(1.05, 1.95)
    u = tick/6
    angle = start
    if 0 < tick < 6:
        angle += direction*(math.pi*u*u*(3-2*u) if twin == 'turn' else swing*math.sin(math.pi*u)**2)
    cx = 39+5*math.sin(phase+u*3.4)
    cy = 27+4*math.cos(phase+u*4.8)
    radius = span*(1+.12*math.cos(phase+tick))
    noise = random.Random(seed*100+tick)
    frame = bytearray(pv.W*pv.H)
    for sign in (1, -1):
        x = cx+sign*radius*math.cos(angle)
        y = cy+sign*radius*.88*math.sin(angle)
        if scene == 'bend' and 0 < tick < 6:
            x += 5*math.sin(math.tau*y/pv.H+phase+.8*tick)
        xy = (x+noise.uniform(-.65, .65), y+noise.uniform(-.65, .65))
        pv.spot(frame, xy, 210, 1)
        if sign == 1:
            first = tuple(map(round, xy))
    if scene == 'glare' and tick == design(seed)['flash']:
        pv.spot(frame, (noise.randint(12, 67), noise.randint(9, 46)), 255, 2)
    return bytes(frame), first


def label(frame, word):
    return bytes(240 if word & (1 << b) else 20 for b in range(6))+frame[6:]


def observe(frame):
    word = sum(1 << b for b, v in enumerate(frame[:6]) if v > 128)
    field = bytearray(frame)
    field[:6] = bytes(6)
    peaks = []
    for _ in range(2):
        level = max(field)
        if not level:
            raise ValueError('unresolved pair')
        y, x = divmod(field.index(level), pv.W)
        peaks.append((x, y))
        for j in range(y-2, y+3):
            for i in range(x-2, x+3):
                if (j-y)**2+(i-x)**2 <= 4:
                    field[j*pv.W+i] = 0
    return word, sorted(peaks)


def sq(a, b):
    return (a[0]-b[0])**2+(a[1]-b[1])**2


def axis(pair):
    (x, y), (u, v) = pair
    dx, dy = x-u, y-v
    size = dx*dx+dy*dy
    return ((dx*dx-dy*dy)/size, 2*dx*dy/size)


def follow(path, first):
    """Minimize two-point displacement. Only the initial identity is supplied."""
    ids, movement = [first], 0
    for a, b in zip(path, path[1:]):
        direct = sq(a[0], b[0])+sq(a[1], b[1])
        cross = sq(a[0], b[1])+sq(a[1], b[0])
        movement += min(direct, cross)/(sq(*a)+sq(*b))
        ids.append(ids[-1] ^ int(cross < direct))
    return ids, movement


def candidates(observations, reference, first):
    rows = []
    for i in range(len(PAIRS)):
        words, points = zip(*exchange(observations, i))
        ids, movement = follow(points, first)
        axes = list(map(axis, points))
        curve = sum((a-2*b+c)**2 for triple in zip(axes, axes[1:], axes[2:])
                    for a, b, c in zip(*triple))
        bits = sum(bin(w ^ v).count('1') for w, v in zip(words, reference))
        rows.append(((bits/3, movement, curve/4, int(i != 0)), ids))
    return rows


def input_order(info, case):
    return info['swap'] if case in ('swap', 'both', 'repaint') else 0


def present(fields, info, case):
    order = input_order(info, case)
    strip = info['strip'] if case == 'repaint' else exchange(info['strip'], order)
    stamps = [t+2*int(case in ('jump', 'both') and t >= info['jump']) for t in range(7)]
    return [label(field, word) for field, word in zip(exchange(fields, order), strip)], stamps


def movie(kind, seed, twin, scene):
    frames, endpoints = zip(*(draw(kind, seed, i, twin, scene) for i in range(7)))
    a, b = [observe(frames[i])[1].index(endpoints[i]) for i in (0, 6)]
    return frames, a, b ^ int(twin == 'turn')


def dot(row, weights):
    return sum(x*w for x, w in zip(row, weights))


def train():
    samples = []
    for kind, base in BASES.items():
        for offset, twin in itertools.product(TRAIN, TWINS):
            seed = base+offset
            info = design(seed)
            frames, first, _ = movie(kind, seed, twin, 'clean')
            for case in ('intact', 'swap'):
                images, _ = present(frames, info, case)
                rows = candidates(list(map(observe, images)), info['words'], first)
                samples.append(([x for x, _ in rows], input_order(info, case)))
    weights = [0.0]*4
    for _ in range(200):
        grad = [0.0]*4
        for rows, target in samples:
            scores = [dot(x, weights) for x in rows]
            highest = max(scores)
            probs = [math.exp(v-highest) for v in scores]
            total = sum(probs)
            for i, (p, x) in enumerate(zip(probs, rows)):
                err = p/total-int(i == target)
                for j in range(4):
                    grad[j] += err*x[j]
        weights = [w-.25*(g/len(samples)+.01*w) for w, g in zip(weights, grad)]
    return [round(x, 8) for x in weights]


def predict(images, reference, first, weights):
    obs = list(map(observe, images))
    rows = candidates(obs, reference, first)
    ends = follow([obs[0][1], obs[-1][1]], first)[0]
    choices = dict(recorded=0, bits=min(range(11), key=lambda i: rows[i][0][0]),
                   smooth=min(range(11), key=lambda i: sum(rows[i][0][1:3])),
                   model=max(range(11), key=lambda i: dot(rows[i][0], weights)))
    calls = dict(endpoints=dict(edit=None, ids=ends))
    for name, edit in choices.items():
        calls[name] = dict(edit=edit, ids=rows[edit][1])
    return calls, rows


def evaluate(kind, seed, weights, demo=None):
    info, result = design(seed), {}
    if demo is not None:
        demo.update(info, frames={}, examples={})
    for twin, scene in itertools.product(TWINS, SCENES):
        fields, first, last = movie(kind, seed, twin, scene)
        if demo is not None:
            demo['frames'][twin+'/'+scene] = [base64.b64encode(f).decode() for f in fields]
        for case in CASES:
            images, stamps = present(fields, info, case)
            calls, rows = predict(images, info['words'], first, weights)
            true = input_order(info, case)
            calls['known'] = dict(edit=true, ids=rows[true][1])
            key = scene+'/'+case
            if demo is not None:
                demo['examples'][twin+'/'+key] = dict(calls=calls, stamps=stamps, final=last,
                                                      points=[observe(f)[1] for f in images])
            for name, call in calls.items():
                right = call['ids'][-1] == last
                ordered = call['edit'] == true
                result.setdefault(key, {}).setdefault(name, []).append((ordered, right))
    return result


def summarize(parents):
    tables = {}
    for key in parents[0]:
        table = tables[key] = {}
        for name in METHODS:
            pairs = [p[key][name] for p in parents]
            cases = [c for pair in pairs for c in pair]
            counts = dict(identity=sum(b for a, b in cases), twins=sum(all(b for a, b in pair) for pair in pairs))
            if name != 'endpoints':
                counts.update(order=sum(a for a, b in cases), joint=sum(a and b for a, b in cases))
            table[name] = counts
    effects = {}
    for other, key in [('recorded', 'clean/swap'), ('bits', 'clean/swap'), ('smooth', 'clean/swap'),
                       ('model', 'clean/intact'), ('model', 'clean/repaint'),
                       ('model', 'glare/swap'), ('model', 'bend/swap')]:
        delta = [int(all(b for a, b in p['clean/swap']['model'])) -
                 int(all(b for a, b in p[key][other])) for p in parents]
        r = random.Random(419)
        n = len(delta)
        draws = sorted(100*sum(r.choices(delta, k=n))/n for _ in range(2000))
        effects[key+'/'+other] = [100*sum(delta)/n, draws[49], draws[1949]]
    return dict(tables=tables, effects=effects)


def run(weights):
    results, demos = {}, {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        parents = [evaluate(kind, base+i, weights, demo if i == TEST.start else None) for i in TEST]
        results[kind] = summarize(parents)
    return pv.rounded(dict(weights=weights, plan_sha256=PLAN, layouts=len(TEST), results=results)), demos


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-order-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV4 design changed')
    weights = train()
    print('Frozen ranker coefficients', weights, flush=True)
    report, demos = run(weights)
    (ROOT/'reports/paired-order.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos, edits=PAIRS), separators=(',', ':'))
    (ROOT/'docs/paired-order-data.js').write_text('const pairingStudy = '+data+';\n')
