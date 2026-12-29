"""PV1. Rebuild synthetic paired images, labels, evaluation and browser examples."""
import base64
import csv
import json
import math
import random
import statistics as st
from bisect import bisect_left
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W, H = 80, 56
TIMES = tuple(range(-8, 21, 2))
GAP = tuple(range(8, 14))
CASES = ('accurate', 'offset', 'slip', 'donor')
KINDS = ('ring', 'ports')
SPLITS = {'train': (0, 32), 'calibration': (1000, 24), 'test': (2000, 64)}
BASE = 18600000


def seeds(kind, split):
    start, count = SPLITS[split]
    first = BASE + KINDS.index(kind)*10000 + start
    return range(first, first+count)


def shape(kind, seed, tick):
    """Return continuous target and context marks, in camera coordinates."""
    r = random.Random(seed)
    x, y = r.uniform(34, 46), r.uniform(23, 33)
    a = r.uniform(0, math.tau) + tick*r.uniform(.28, .55)
    b = r.uniform(0, math.tau) + tick*r.uniform(.13, .38)
    x += 5*math.sin(b)
    y += 4*math.cos(a)
    if kind == 'ring':
        rx, ry = 15+4*math.cos(a), 10+3*math.sin(a)
        angle = r.uniform(0, math.tau) + .35*math.sin(b)
        marks = [(x+rx*math.cos(angle+t/24), y+ry*math.sin(angle+t/24))
                 for t in range(151)]
    else:
        angle = r.uniform(-.5, .5) + r.uniform(.4, 1)*math.sin(a)
        dx, dy = 13*math.cos(angle), 13*math.sin(angle)
        marks = [(x-dx, y-dy), (x+dx, y+dy)]
    return marks[0], marks


def spot(frame, point, level, radius):
    x, y = map(round, point)
    for j in range(max(0, y-radius), min(H, y+radius+1)):
        for i in range(max(0, x-radius), min(W, x+radius+1)):
            d = (x-i)**2 + (y-j)**2
            if d <= radius**2:
                k = j*W+i
                frame[k] = max(frame[k], level-14*d)


def render(kind, seed, tick, section):
    target, marks = shape(kind, seed, tick)
    r = random.Random(seed*1000 + tick + (100 if section else 50))
    noise = 64 if section else 18
    image = bytearray(r.randbytes(W*H).translate(bytes(10+i%noise for i in range(256))))
    covered = not section and tick in GAP
    if not covered:
        for point in marks:
            spot(image, point, 125, 1 if kind == 'ring' else 3)
        sigma = .7 if section else .25
        spot(image, [x+r.gauss(0, sigma) for x in target], r.randint(190, 239), 2)
        if section and r.random() < .16:
            spot(image, (r.randrange(18, 62), r.randrange(12, 44)), 250, 2)
    if section:
        return b''.join(image[k:k+W][::-1] for k in range(0, W*H, W))
    return bytes(image)


def detect(image, section):
    value = max(image)
    if value < 180:
        return None
    y, x = divmod(image.index(value), W)
    return (W-1-x if section else x, y, value)


def interpolate(points, stamps, t):
    if not stamps[0] <= t <= stamps[-1]:
        raise ValueError('time outside recorded section')
    k = max(1, bisect_left(stamps, t))
    w = (t-stamps[k-1])/(stamps[k]-stamps[k-1])
    p, q = points[k-1:k+1]
    xy = tuple((1-w)*x+w*y for x, y in zip(p[:2], q[:2]))
    return xy, math.dist(p[:2], q[:2])/(stamps[k]-stamps[k-1]), min(p[2], q[2]), k


def schedule(case, seed):
    offset = 0 if case == 'accurate' else 3 if seed % 2 else -3
    # A clock jump always increases the displayed time, preserving strict order.
    return [t+offset+(2 if case == 'slip' and t >= 8 else 0) for t in TIMES]


def fit(camera, points, stamps):
    candidates = []
    for delta in range(-3, 4):
        errors = [math.dist(p[:2], interpolate(points, stamps, t+delta)[0])
                  for t, p in enumerate(camera)]
        candidates.append((st.median(errors), abs(delta), delta))
    best, second = sorted(candidates)[:2]
    return best[2], best[0], second[0]-best[0]


def predict(camera, points, stamps):
    """Only observed coordinates and displayed times. No truth or case flag."""
    delta, residual, separation = fit(camera, points, stamps)
    last = camera[-1][:2]
    velocity = [(a-b)/3 for a, b in zip(last, camera[-4])]
    rows = []
    for t in GAP:
        pos, speed, strength, k = interpolate(points, stamps, t+delta)
        dt = t-len(camera)+1
        guesses = {'hold': last, 'linear': [a+dt*b for a, b in zip(last, velocity)],
                   'recorded': interpolate(points, stamps, t)[0], 'fit': pos}
        rows.append((guesses, (residual, separation, speed, strength, dt), k))
    return delta, rows


def sequence(kind, seed, example=None):
    camera = [render(kind, seed, t, False) for t in range(14)]
    visible = [detect(frame, False) for frame in camera[:8]]
    if example is not None:
        example['camera'] = pack(camera)
    result = {}
    for donor in (False, True):
        frames = [render(kind, seed+50000*donor, t, True) for t in TIMES]
        section = [detect(frame, True) for frame in frames]
        if example is not None:
            example['unpaired' if donor else 'section'] = pack(frames)
        for case in (('donor',) if donor else CASES[:3]):
            stamps = schedule(case, seed)
            delta, rows = predict(visible, section, stamps)
            scored, replay = [], []
            for t, (guesses, features, k) in zip(GAP, rows):
                label = shape(kind, seed, t)[0]
                guesses['capture'] = interpolate(section, TIMES, t)[0]
                errors = {name: math.dist(p, label) for name, p in guesses.items()}
                scored.append((features, errors))
                if example is not None:
                    replay.append(dict(positions=guesses, truth=label, right=k))
            result[case] = scored
            if example is not None:
                example[case] = dict(delta=delta, stamps=stamps, replay=replay)
    return result


def pack(frames):
    return [base64.b64encode(frame).decode('ascii') for frame in frames]


def probability(weights, vector):
    z = sum(w*x for w, x in zip(weights, vector))
    return 1/(1+math.exp(-max(-40, min(40, z))))


def train(rows):
    means = list(map(st.mean, zip(*(x for x, _ in rows))))
    scales = list(map(st.pstdev, zip(*(x for x, _ in rows))))
    model = dict(means=means, scales=scales, weights=[0.]*6)
    design = [(standardize(model, x), int(e['fit'] <= 2)) for x, e in rows]
    weights = model['weights']
    for _ in range(200):
        grad = [0.]+[.01*w for w in weights[1:]]
        for x, y in design:
            error = (probability(weights, x)-y)/len(design)
            for j, v in enumerate(x):
                grad[j] += error*v
        for j, g in enumerate(grad):
            weights[j] -= .5*g
    return model


def standardize(model, x):
    return [1.]+[(v-m)/s for v, m, s in zip(x, model['means'], model['scales'])]


def scores(model, x):
    return {'residual': -x[0], 'learned': probability(model['weights'], standardize(model, x))}


def reference(split):
    return [item for kind in KINDS for seed in seeds(kind, split)
            for case, rows in sequence(kind, seed).items() if case in CASES[:2] for item in rows]


def summarize(parents, model, thresholds):
    rows = [row for parent in parents for row in parent]
    means = {name: st.mean(e[name] for _, e in rows) for name in rows[0][1]}
    differences = [st.mean(e['recorded']-e['fit'] for _, e in parent) for parent in parents]
    r = random.Random(30419)
    samples = sorted(st.mean(r.choices(differences, k=len(parents))) for _ in range(2000))
    calls = {}
    for key, limit in thresholds.items():
        selected = [e['fit'] for x, e in rows if scores(model, x)[key] >= limit]
        calls[key] = dict(accepted=len(selected), wrong=sum(d > 2 for d in selected))
    brier = st.mean((scores(model, x)['learned']-(e['fit'] <= 2))**2 for x, e in rows)
    return dict(mean=means, gain=st.mean(differences), interval=[samples[49], samples[1949]],
                calls=calls, brier=brier, locations=len(rows), sequences=len(parents))


def bounds(n, with_stem, without_stem):
    if not 0 <= min(with_stem, without_stem) <= max(with_stem, without_stem) <= n:
        raise ValueError('invalid margins')
    return [max(0, with_stem-without_stem), min(with_stem, n-without_stem)]


def archived():
    data = {}
    with (ROOT/'reports/screening/model-scores.csv').open() as f:
        for row in csv.DictReader(f):
            if row['subset'] != 'scene' or row['model'] not in ('Nemotron-3-Nano-4B', 'Gemma-4-E4B'):
                continue
            key = ' '.join([row['release'], row['specialty'], row['model']])
            n = int(row['questions'])
            d = data.setdefault(key, dict(n=n))
            count = n*float(row['all_correct'])
            if n != d['n'] or row['input'] in d or abs(round(count)-count) > n*.00000051:
                raise ValueError('inconsistent count')
            d[row['input']] = round(count)
    for d in data.values():
        d['possible'] = bounds(d['n'], d['question'], d['choices'])
    return data


def run():
    model = train(reference('train'))
    cal = [scores(model, x) for x, _ in reference('calibration')]
    thresholds = {k: sorted(row[k] for row in cal)[len(cal)//4] for k in cal[0]}
    result = dict(model=model, thresholds=thresholds, archive=archived(), tests={})
    demos = {}
    for kind in KINDS:
        seeds_ = seeds(kind, 'test')
        demo = demos[kind] = dict(seed=seeds_[0], times=TIMES)
        parents = [sequence(kind, seed, demo if seed == seeds_[0] else None) for seed in seeds_]
        result['tests'][kind] = {k: summarize([p[k] for p in parents], model, thresholds) for k in CASES}
        for sign, subset in [('negative', parents[::2]), ('positive', parents[1::2])]:
            result['tests'][kind]['slip_'+sign] = summarize([p['slip'] for p in subset], model, thresholds)
        for key in CASES:
            for row, (x, _) in zip(demo[key]['replay'], parents[0][key]):
                row['score'] = scores(model, x)['learned']
    return result, demos


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [rounded(v) for v in obj]
    return round(obj, 8) if isinstance(obj, float) else obj


if __name__ == '__main__':
    results, demos = run()
    (ROOT/'reports/paired-view.json').write_text(json.dumps(rounded(results), indent=2)+'\n')
    payload = dict(demos=demos, tests=results['tests'], cutoff=results['thresholds']['learned'])
    (ROOT/'docs/paired-data.js').write_text('const pairedData = '+json.dumps(rounded(payload), separators=(',', ':'))+';\n')
