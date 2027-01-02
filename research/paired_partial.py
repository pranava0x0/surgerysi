"""PV6. Matched single-mark evidence and a switch of visible identity."""
import hashlib
import itertools
import json
import math
import random

import paired_recovery as pr

ROOT = pr.ROOT
PLAN = 'ee7853ae2cb97d3d449ba0e01c5823aa7e7556546f9dfe6cbf7a6dfa8ff2c876'
BASES = {'ring': 24100000, 'ports': 24110000}
N = 128
METHODS = ('nearest', 'recorded', 'log', 'fixed', 'axis', 'logged')
VISIBILITY = ('fixed', 'switch')
CLOCKS = ('accurate', 'step')


def schedule(seed):
    r = random.Random(seed*100+35)
    times, jitter = pr.timing(seed)
    start, reversal, jump = r.randint(4, 6), r.randint(4, 8), r.randint(3, 9)
    slots = list(range(start-2, start+4))
    return dict(slots=slots, reversal=reversal, jump=jump, first=r.randrange(2),
                switch=r.choice((1, 2)), glare=(r.choice((8, 71)), r.randint(10, 45)),
                accurate=[times[i] for i in slots], log=[times[i]+jitter[i] for i in slots],
                step=[times[i]+6*int(i >= jump) for i in slots])


def images(kind, seed, design, motion, scene, visibility):
    times, _ = pr.timing(seed)
    _, labels = pr.render(kind, seed, times, motion, 'visible',
                          'bend' if scene == 'bend' else 'clean', reversal=design['reversal'])
    frames, truth = [], []
    for j, i in enumerate(design['slots']):
        pair = list(labels[i])
        if 2 <= j <= 4:
            flip = visibility == 'switch' and j-2 >= design['switch']
            visible = design['first'] ^ int(flip)
            pair[1-visible] = None
        field = bytearray(pr.pv.W*pr.pv.H)
        for p in pair:
            if p is not None:
                pr.pv.spot(field, p, 210, 1)
        if j == 3 and scene == 'glare':
            pr.pv.spot(field, design['glare'], 255, 1)
        truth.append(pair)
        frames.append(bytes(field))
    return frames, truth


def observations(frames):
    rows = []
    for j, frame in enumerate(frames):
        if 2 <= j <= 4:
            y, x = divmod(frame.index(max(frame)), pr.pv.W)
            rows.append([complex(x, y)])
        else:
            rows.append([complex(*p) for p in pr.peaks(frame)])
    return rows


def signed(a, b):
    # A zero projection keeps the first orientation.
    norm = abs(a)*abs(b)
    return round((a*b.conjugate()).real/norm, 12) if norm else 0.0


def closest(pair, p):
    d, e = [abs(q-p)**2 for q in pair]
    return int(e < d), abs(d-e)/(d+e) if d+e else 0.0


def read(points, initial, recorder, log):
    prev, anchor, end = points[0], points[1], points[-1]
    a = anchor.index(complex(*initial))
    direction = anchor[a]-anchor[1-a]
    before, finish = prev[0]-prev[1], end[0]-end[1]
    alignment = signed(direction, before)
    if alignment < 0:
        before = -before

    def result(pick, margin):
        z = end[pick]
        return dict(point=[int(z.real), int(z.imag)], margin=round(margin, 10))

    def choose(vector, confidence=1.0):
        projection = signed(vector, finish)
        return result(int(projection < 0), min(confidence, abs(projection)))

    def extrapolate(ts):
        dt = ts[1]-ts[0]
        if dt <= 0:
            return choose(direction)
        diff = direction*before.conjugate()
        turn = math.atan2(diff.imag, diff.real)*(ts[-1]-ts[1])/dt
        return choose(direction*complex(math.cos(turn), math.sin(turn)), abs(alignment))

    def orient(ts):
        left, right = sum(anchor)/2, sum(end)/2
        vector, margin = direction, 1.0
        for j in (2, 3, 4):
            fraction = (ts[j]-ts[1])/(ts[-1]-ts[1])
            axis = points[j][0]-(left+(right-left)*fraction)
            dot = signed(vector, axis)
            margin = min(margin, abs(dot))
            vector = -axis if dot < 0 else axis
        return choose(vector, margin)

    first, start_gap = closest(anchor, points[2][0])
    last, end_gap = closest(end, points[4][0])
    fixed = result(last if first == a else 1-last, min(start_gap, end_gap))
    return dict(nearest=choose(direction), recorded=extrapolate(recorder), log=extrapolate(log),
                fixed=fixed, axis=orient(recorder), logged=orient(log))


def layout(kind, seed, demo=None):
    design = schedule(seed)
    if demo is not None:
        demo.update(design, movies={})
    cases = {}
    for motion, scene, visibility in itertools.product(pr.MOTIONS, pr.SCENES, VISIBILITY):
        frames, truth = images(kind, seed, design, motion, scene, visibility)
        points = observations(frames)
        key = '/'.join((motion, scene, visibility))
        if demo is not None:
            sparse = [[[i, v] for i, v in enumerate(f) if v] for f in frames]
            movie = demo['movies'][key] = dict(pixels=sparse, labels=truth, trials={})
        for clock in CLOCKS:
            calls = read(points, truth[1][0], design[clock], design['log'])
            for row in calls.values():
                row['correct'] = tuple(row['point']) == truth[-1][0]
            cases[key+'/'+clock] = calls
            if demo is not None:
                movie['trials'][clock] = calls
    return cases


def summarize(rows):
    # Same deterministic priority for every comparison, without using outcomes.
    priority = random.Random(631).sample(range(N), N)
    ranked = {m: sorted(range(N), key=lambda i: (-rows[i][m]['margin'], priority[i]))
              for m in METHODS}
    scores = {}
    for m, order in ranked.items():
        def margin(i):
            return rows[order[i]][m]['margin']
        scores[m] = dict(correct=[sum(rows[i][m]['correct'] for i in order[:k]) for k in (64, 96, N)],
                         tied=[margin(k-1) == margin(k) for k in (64, 96)])
        common = set(order[:96]).intersection(ranked['logged'][:96])
        wins = sum(rows[i]['logged']['correct'] and not rows[i][m]['correct'] for i in common)
        losses = sum(rows[i][m]['correct'] and not rows[i]['logged']['correct'] for i in common)
        scores[m]['overlap'] = [len(common), wins, losses]
    return scores


def effects(parents):
    def compare(left, right):
        def value(p, condition):
            key, method = condition.split(':')
            return int(p[key][method]['correct'])
        delta = [value(p, left)-value(p, right) for p in parents]
        rng = random.Random(637)
        draws = sorted(100*sum(rng.choices(delta, k=N))/N for _ in range(2000))
        return [100*sum(delta)/N, draws[49], draws[1949]]

    key = 'reverse/clean/switch/step'
    contrasts = {m: compare(key+':logged', key+':'+m) for m in ('fixed', 'log')}
    contrasts['visibility'] = compare('reverse/clean/fixed/step:logged', key+':logged')
    for scene in ('glare', 'bend'):
        contrasts[scene] = compare(key+':logged', 'reverse/'+scene+'/switch/step:logged')
    for m in ('recorded', 'axis'):
        contrasts[m] = compare('turn/clean/switch/accurate:'+m, 'turn/clean/switch/step:'+m)
    return contrasts


def reversal_groups(base, parents):
    """Exploratory split after scoring. Includes turns outside the observed gap."""
    groups = {'before': [], 'inside': [], 'after': []}
    for i, parent in enumerate(parents):
        timing = schedule(base+i)
        t, slots = timing['reversal'], timing['slots']
        group = 'before' if t <= slots[1] else 'after' if t >= slots[-1] else 'inside'
        groups[group].append(parent['reverse/clean/switch/step'])
    return {g: dict(n=len(rows), correct={m: sum(x[m]['correct'] for x in rows) for m in METHODS})
            for g, rows in groups.items()}


def run():
    results, demos = {}, {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        parents = [layout(kind, base+i, demo if not i else None) for i in range(N)]
        tables = {key: summarize([p[key] for p in parents]) for key in parents[0]}
        results[kind] = dict(tables=tables, effects=effects(parents),
                             exploratory=reversal_groups(base, parents))
    return pr.pv.rounded(dict(plan_sha256=PLAN, layouts=N, results=results)), pr.pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-partial-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV6 design changed')
    report, demos = run()
    (ROOT/'reports/paired-partial.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-partial-data.js').write_text('const partialStudy = '+data+';\n')
