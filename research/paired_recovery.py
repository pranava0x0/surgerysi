"""PV5. Test per-image identity after partial cover using two timing channels."""
import hashlib
import itertools
import json
import math
import random

import paired_view as pv

ROOT = pv.ROOT
PLAN = 'f37eb256f5336a1a2970e9fca4d72275c931b3cc55f9346236026626c4f54ac6'
BASES = {'ring': 23000000, 'ports': 23010000}
N = 128
MOTIONS = ('turn', 'reverse')
COVERS = ('gap', 'visible')
SCENES = ('clean', 'glare', 'bend')
CLOCKS = ('step', 'shared', 'accurate')
METHODS = ('nearest', 'recorded', 'log', 'known', 'agree')
RETURN = 8


def timing(seed):
    r = random.Random(seed*100)
    times = [0]
    for _ in range(12):
        times.append(times[-1]+r.choice((2, 3, 4)))
    jitter = random.Random(seed*100+1).choices((-1, 0, 1), (1, 8, 1), k=13)
    return times, jitter


def clocks(times, jitter, clock):
    recorded = [t+6*int(i >= RETURN and clock != 'accurate') for i, t in enumerate(times)]
    reference = recorded if clock == 'shared' else times
    return dict(recorded=recorded, log=[t+e for t, e in zip(reference, jitter)], known=times)


def render(kind, seed, times, motion, cover, scene, *, reversal=6):
    r = random.Random(seed*100+2)
    span = r.uniform(5.5, 7) if kind == 'ring' else r.uniform(11, 14)
    start, phase = r.random()*math.tau, r.random()*math.tau
    speed = r.choice((-1, 1))*r.uniform(.095, .19)
    glint = (r.choice((8, 71)), r.randint(12, 43))
    frames, labels = [], []
    for i, t in enumerate(times):
        u = t if motion == 'turn' else times[reversal]-abs(t-times[reversal])
        angle = start+speed*u
        radius = span*(1+.12*math.sin(phase+t*.23))
        cx, cy = 39+4*math.cos(phase+t*.17), 27+3*math.sin(phase+t*.28)
        noise = random.Random(seed*100+10+i)
        field = bytearray(pv.W*pv.H)
        pair = []
        for sign in (1, -1):
            x = cx+sign*radius*math.cos(angle)
            y = cy+sign*radius*.9*math.sin(angle)
            if scene == 'bend' and 0 < i < 12:
                x += 5*math.sin(y*math.tau/pv.H+phase+.41*t)
            p = (round(x+noise.uniform(-.6, .6)), round(y+noise.uniform(-.6, .6)))
            if sign == 1 and cover == 'gap' and 5 <= i <= 7:
                pair.append(None)
            else:
                pair.append(p)
                pv.spot(field, p, 210, 1)
        if scene == 'glare' and i == RETURN:
            pv.spot(field, glint, 255, 1)
        frames.append(bytes(field))
        labels.append(pair)
    return frames, labels


def peaks(frame):
    """Read two strongest centers, breaking equal-intensity ties in raster order."""
    field = bytearray(frame)
    points = []
    for _ in range(2):
        level = max(field)
        if not level:
            break
        y, x = divmod(field.index(level), pv.W)
        points.append((x, y))
        for j in range(max(0, y-2), min(pv.H, y+3)):
            for i in range(max(0, x-2), min(pv.W, x+3)):
                if (j-y)**2+(i-x)**2 <= 4:
                    field[j*pv.W+i] = 0
    return sorted(points)


def track(points, first, stamps=None):
    """Predict the direction from B to A. No future frame or later identity input."""
    history, choices = [], []
    for i, pair in enumerate(points):
        if len(pair) < 2:
            choices.append(None)
            continue
        vec = complex(*pair[0])-complex(*pair[1])
        if not history:
            pick = pair.index(first)
        else:
            j, last = history[-1]
            predicted = last
            if stamps is not None and len(history) >= 2:
                k, previous = history[-2]
                dt = stamps[j]-stamps[k]
                if dt > 0:
                    change = last*previous.conjugate()
                    step = math.atan2(change.imag, change.real)*(stamps[i]-stamps[j])/dt
                    predicted = last*complex(math.cos(step), math.sin(step))
            pick = int((vec*predicted.conjugate()).real < 0)
        choices.append(pair[pick])
        history.append((i, -vec if pick else vec))
    return choices


def follow(points, first, channels):
    paths = {'nearest': track(points, first)}
    paths.update({name: track(points, first, ts) for name, ts in channels.items()})
    paths['agree'] = [a if a == b else None for a, b in zip(paths['recorded'], paths['log'])]
    return paths


def score(path, labels):
    states = ['hidden' if a is None else 'skip' if p is None else
              'A' if p == a else 'B' if p == b else 'glare'
              for p, (a, b) in zip(path, labels)]
    visible = [s for s in states[1:] if s != 'hidden']
    bad = sum(s in ('B', 'glare') for s in visible)
    last = states[-1] == 'A'
    wrong_return = states[RETURN] in ('B', 'glare')
    counts = dict(visible=len(visible), kept=len(visible)-visible.count('skip'),
                  other=visible.count('B'), glare=visible.count('glare'),
                  first_kept=int(states[RETURN] != 'skip'), first=int(states[RETURN] == 'A'),
                  final=int(last), continuous=int(all(s == 'A' for s in visible)),
                  temporary=int(last and bad > 0), recovered=int(last and wrong_return))
    return states, counts


def layout(kind, seed, demo=None):
    times, jitter = timing(seed)
    result = {}
    if demo is not None:
        demo.update(seed=seed, times=times, jitter=jitter, movies={})
    for motion, cover, scene in itertools.product(MOTIONS, COVERS, SCENES):
        frames, labels = render(kind, seed, times, motion, cover, scene)
        points = list(map(peaks, frames))
        key = '/'.join((motion, cover, scene))
        if demo is not None:
            pixels = [[[j, v] for j, v in enumerate(f) if v] for f in frames]
            movie = demo['movies'][key] = dict(pixels=pixels, labels=labels, trials={})
        for clock in CLOCKS:
            channels = clocks(times, jitter, clock)
            paths = follow(points, labels[0][0], channels)
            scores = {k: score(p, labels) for k, p in paths.items()}
            result[key+'/'+clock] = {k: v[1] for k, v in scores.items()}
            if demo is not None:
                movie['trials'][clock] = dict(channels=channels, paths=paths,
                                              states={k: v[0] for k, v in scores.items()})
    return result


def effects(parents):
    contrasts = {}

    def contrast(name, metric, left, right):
        def count(parent, condition):
            setting, method = condition.split(':')
            return parent[setting][method][metric]
        diffs = [count(p, left)-count(p, right) for p in parents]
        r = random.Random(573)
        n = len(diffs)
        draws = sorted(100*sum(r.choices(diffs, k=n))/n for _ in range(2000))
        contrasts[name] = [100*sum(diffs)/n, draws[49], draws[1949]]

    for motion in MOTIONS:
        key = motion+'/gap/clean/step'
        contrast(motion, 'first', key+':log', key+':recorded')
    contrast('nearest', 'first', 'turn/gap/clean/accurate:log', 'turn/gap/clean/accurate:nearest')
    contrast('shared', 'first', 'turn/gap/clean/step:log', 'turn/gap/clean/shared:log')
    for scene in ('glare', 'bend'):
        contrast(scene, 'continuous', 'turn/gap/clean/step:log', 'turn/gap/'+scene+'/step:log')
    return contrasts


def run():
    results, demos = {}, {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        parents = [layout(kind, base+i, demo if i == 0 else None) for i in range(N)]
        tables = {}
        for key, row in parents[0].items():
            tables[key] = {m: {k: sum(p[key][m][k] for p in parents) for k in row[m]} for m in METHODS}
        results[kind] = dict(tables=tables, effects=effects(parents))
    return pv.rounded(dict(plan_sha256=PLAN, layouts=N, results=results)), pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-recovery-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV5 design changed')
    report, demos = run()
    (ROOT/'reports/paired-recovery.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-recovery-data.js').write_text('const recoveryStudy = '+data+';\n')
