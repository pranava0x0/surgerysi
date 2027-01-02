"""PV7. Balanced turns and a mismatched pair of oblique projections."""
import hashlib
import json
import math
import random

import paired_partial as pp

pr = pp.pr
ROOT = pp.ROOT
PLAN = 'b36cc935ac540b799234ff475e0ba8c5f83d7d1aa2ca5b89a244deb0b8763609'
BASES = {'ring': 25200000, 'ports': 25210000}
N = 96
TIMINGS = ('before', 'inside', 'after')
CASES = ('aligned', 'parallel', 'late', 'previous', 'step', 'glare', 'bend', 'anchor', 'both')
METHODS = ('nearest', 'single', 'pair', 'checked')
CENTER = (pr.pv.W-1)/2


def geometry(kind, seed, timing, bend):
    design = pp.schedule(seed)
    slots = design['slots']
    r = random.Random(seed*100+40)
    reversal = dict(before=slots[0], inside=r.choice(slots[2:5]), after=slots[-1]+1)[timing]
    times = pr.timing(seed)[0]
    _, labels = pr.render(kind, seed, times, 'reverse', 'visible', 'bend' if bend else 'clean',
                          reversal=reversal)
    phase = r.random()*math.tau
    offset = r.uniform(3, 8)*r.choice((-1, 1))
    world = []
    for t in slots:
        shared = 4*math.sin(phase+.16*times[t])
        world.append([(*p, shared+sign*offset) for sign, p in zip((1, -1), labels[t])])
    visible = [design['first'] ^ int(j >= design['switch']) for j in range(3)]
    return dict(slots=slots, reversal=reversal, switch=design['switch'], visible=visible,
                times=design['accurate'], world=world, glare=design['glare'])


def project(point, angle, noise, glare=None):
    x, y, z = point
    theta = math.radians(angle)
    u = CENTER+(x-CENTER)*math.cos(theta)+z*math.sin(theta)+noise
    image = bytearray(pr.pv.W*pr.pv.H)
    pr.pv.spot(image, (u, y), 210, 1)
    if glare is not None:
        pr.pv.spot(image, glare, 255, 1)
    return bytes(image)


def capture(seed, g, case):
    angle = 0 if case == 'parallel' else 35
    views = []
    for j, mark in enumerate(g['visible']):
        lag = j == g['switch'] and case in ('late', 'previous', 'both')
        k = j-int(lag)
        right_mark = g['visible'][k] if case != 'late' else mark
        glare = g['glare'] if j == g['switch'] and case == 'glare' else None
        first = project(g['world'][2+j][mark], angle, random.Random(seed*100+50+j).uniform(-.6, .6))
        second = project(g['world'][2+k][right_mark], -angle,
                         random.Random(seed*100+60+k).uniform(-.6, .6), glare)
        views.append((first, second))
    complete = []
    for i in (0, 1, 5):
        field = bytearray(pr.pv.W*pr.pv.H)
        for p in g['world'][i]:
            pr.pv.spot(field, p[:2], 210, 1)
        complete.append(bytes(field))
    stamps = [t+6*int(i >= 3 and case in ('step', 'both')) for i, t in enumerate(g['times'])]
    initial = g['world'][1][int(case == 'anchor')][:2]
    return complete, views, angle, stamps, initial


def detect(frame):
    level = max(frame)
    y, x = divmod(frame.index(level), pr.pv.W)
    return complex(x, y), level


def reconstruct(views, angle):
    estimates = dict(single=[], pair=[], checked=[])
    flags = []
    c = math.cos(math.radians(angle))
    for left, right in views:
        a, _ = detect(left)
        b, level = detect(right)
        mono = complex(CENTER+(a.real-CENTER)/c, a.imag)
        mid = (a+b)/2
        both = complex(CENTER+(mid.real-CENTER)/c, mid.imag)
        flag = level == 255 or abs(a.imag-b.imag) > 2
        flags.append(flag)
        estimates['single'].append(mono)
        estimates['pair'].append(both)
        estimates['checked'].append(mono if flag else both)
    return estimates, flags


def read(complete, views, angle, stamps, initial):
    estimates, flags = reconstruct(views, angle)
    front = [[complex(*p) for p in pr.peaks(frame)] for frame in complete]
    calls = {}
    for name, points in estimates.items():
        sequence = front[:2]+[[p] for p in points]+front[2:]
        result = pp.read(sequence, initial, stamps, stamps)
        calls[name] = result['axis']['point']
        calls['nearest'] = result['nearest']['point']
    return calls, estimates, flags


def sparse(frame):
    return [[i, v] for i, v in enumerate(frame) if v]


def layout(kind, seed, demo=None):
    output = {}
    for timing in TIMINGS:
        geometries = {bend: geometry(kind, seed, timing, bend) for bend in (False, True)}
        for case in CASES:
            g = geometries[case == 'bend']
            complete, views, angle, stamps, initial = capture(seed, g, case)
            calls, estimates, flags = read(complete, views, angle, stamps, initial)
            truth = [complex(*g['world'][j+2][m][:2]) for j, m in enumerate(g['visible'])]
            target = g['world'][-1][0][:2]
            errors = {m: [abs(p-q) for p, q in zip(path, truth)] for m, path in estimates.items()}
            key = timing+'/'+case
            output[key] = dict(correct={m: int(tuple(p) == target) for m, p in calls.items()},
                               error={m: sum(e)/3 for m, e in errors.items()},
                               switch_error={m: e[g['switch']] for m, e in errors.items()},
                               fallback=sum(flags))
            if demo is not None:
                demo[key] = dict(**g, calls=calls, flags=flags, angle=angle, stamps=stamps, initial=initial,
                                 estimates={m: [[z.real, z.imag] for z in path] for m, path in estimates.items()},
                                 views=[[sparse(f) for f in pair] for pair in views],
                                 complete=list(map(sparse, complete)))
    return output


def summary(rows):
    correct = {m: sum(r['correct'][m] for r in rows) for m in METHODS}
    metrics = {key: {m: sum(r[key][m] for r in rows)/len(rows) for m in METHODS[1:]}
               for key in ('error', 'switch_error')}
    wins = {}
    for a, b in [('pair', 'single'), ('pair', 'nearest'), ('checked', 'pair')]:
        delta = [r['correct'][a]-r['correct'][b] for r in rows]
        wins[a+'-'+b] = [delta.count(1), delta.count(-1)]
    return dict(correct=correct, **metrics, wins=wins, fallback=sum(r['fallback'] for r in rows))


def contrasts(parents):
    result = {}

    def compare(name, left, right, metric='correct', timings=TIMINGS):
        def value(row, key):
            case, method = key.split(':')
            return sum(row[t+'/'+case][metric][method] for t in timings)/len(timings)
        n = len(parents)
        scale = 100 if metric == 'correct' else 1
        diff = [scale*(value(p, left)-value(p, right)) for p in parents]
        rng = random.Random(733)
        boot = sorted(sum(rng.choices(diff, k=n))/n for _ in range(2000))
        result[name] = [sum(diff)/n, boot[49], boot[1949]]

    for timing in TIMINGS:
        compare(timing, 'aligned:pair', 'aligned:nearest', timings=(timing,))
    compare('projection', 'aligned:pair', 'aligned:single')
    compare('localization', 'aligned:single', 'aligned:pair', 'error')
    compare('stale', 'aligned:pair', 'previous:pair')
    compare('neighbor', 'late:pair', 'previous:pair')
    compare('step', 'aligned:pair', 'step:pair')
    compare('check', 'previous:checked', 'previous:pair')
    compare('check_error', 'previous:pair', 'previous:checked', 'error')
    compare('anchor', 'aligned:pair', 'anchor:pair')
    return result


def run():
    results, demos = {}, {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        parents = [layout(kind, base+i, demo if not i else None) for i in range(N)]
        tables = {key: summary([p[key] for p in parents]) for key in parents[0]}
        pooled = {case: summary([p[t+'/'+case] for p in parents for t in TIMINGS]) for case in CASES}
        results[kind] = dict(tables=tables, pooled=pooled, contrasts=contrasts(parents))
    return pr.pv.rounded(dict(plan_sha256=PLAN, layouts=N, results=results)), pr.pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-angle-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV7 design changed')
    report, demos = run()
    (ROOT/'reports/paired-angle.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-angle-data.js').write_text('const angleStudy = '+data+';\n')
