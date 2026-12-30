"""PV10. Decide between two peaks when the second camera delivers a frame."""
import hashlib
import json
import math
import random
from statistics import mean

import paired_scan as scan

ROOT = scan.ROOT
PLAN = '95c3015b1a4a27beb14ef48ba8bcd8b93e36e80b7a3617ba5f8e8a66e03addee'
BASES = dict(ring=28700000, ports=28710000)
FIT, N = 64, 96
CASES = ('single', 'glare', 'equal', 'wide', 'jump', 'copied', 'warp', 'both')
SCHEDULES = ('prompt', 'late')
METHODS = ('bright', 'nearest', 'stamp', 'row', 'fit', 'shuffle', 'offline')
PAD = 12
WIDTH = scan.W+2*PAD


def packets(kind, seed, warp=False):
    offsets = (-.75, .75)
    frames = scan.camera(kind, seed, offsets=offsets)('warp' if warp else 'opposed')
    return [dict(slot=i, side=s, stamp=t+offsets[s], delivered=t+offsets[s]+1.45,
                 image=image, strip=strip)
            for i, (t, pair) in enumerate(frames) for s, (image, strip) in enumerate(pair)]


def receive(frames, slot, schedule):
    target = frames[2*slot+1]
    prior = []
    for f in frames:
        when = f['delivered']+2*int(schedule == 'late' and f['slot'] == slot and not f['side'])
        if when < target['delivered']:
            prior.append((when, f))
    return [observe(f) for when, f in sorted(prior, key=lambda p: p[0])[-4:]], target


def clock(strip, y):
    slope = sum(a*b for a, b in zip(scan.ROWS, strip))/(8*scan.SS)
    return sum(strip)/(8*scan.H)+slope*(y-scan.MID)


def observe(f):
    image = f['image']
    y, x = divmod(image.index(max(image)), scan.W)
    return dict(x=x, row=clock(f['strip'], y), stamp=f['stamp'], side=f['side'], slot=f['slot'])


def image_pair(f, case, sign):
    """Build the decision image. Reference position is kept outside the readers."""
    image = f['image']
    top = image.index(max(image))
    dx = sign*(10 if case == 'wide' else 6)
    out = bytearray(WIDTH*scan.H)
    for k, value in enumerate(image):
        if not value:
            continue
        y, x = divmod(k, scan.W)
        j = y*WIDTH+x+PAD
        out[j] = max(out[j], value)
        if case != 'single':
            v = value+int(k == top and case != 'equal')
            out[j+dx] = max(out[j+dx], v)
    jump = 2 if case in ('jump', 'copied', 'both') else 0
    strip = bytes(v+16 for v in f['strip']) if case in ('copied', 'both') else f['strip']
    return bytes(out), f['stamp']+jump, strip


def peaks(image):
    level = max(image)
    y, x = divmod(image.index(level), WIDTH)
    choices = [(x-PAD, level)]
    # One connected bright patch can have a weak tail outside the mask.
    # Require a second local maximum, with leftmost raster tie resolution.
    row = image[y*WIDTH:(y+1)*WIDTH]
    others = [(value, -i) for i, value in enumerate(row) if abs(i-x) >= 4 and value
              and value > row[i-1] and value >= row[i+1]]
    if others:
        strength, neg = max(others)
        choices.append((-neg-PAD, strength))
    return y, sorted(choices)


def gap(t):
    return min(3, max(.75, t))


def inputs(prior, row):
    horizon = gap(row-prior[-1]['row'])
    steps = [(b['x']-a['x'])*horizon/gap(b['row']-a['row']) for a, b in zip(prior, prior[1:])]
    return steps+[v*horizon for v in steps]


def ridge(xs, ys):
    """Centered normal equations with a positive diagonal penalty."""
    mx = list(map(mean, zip(*xs)))
    my = mean(ys)
    cols = [[x[i]-v for x in xs] for i, v in enumerate(mx)]
    mat = [[sum(a*b for a, b in zip(u, v))+10*(i == j) for j, v in enumerate(cols)]
           + [sum(a*(b-my) for a, b in zip(u, ys))] for i, u in enumerate(cols)]
    for i in range(len(mat)):
        row = [v/mat[i][i] for v in mat[i]]
        for j in range(len(mat)):
            if j != i:
                mat[j] = [a-mat[j][i]*b for a, b in zip(mat[j], row)]
        mat[i] = row
    weights = [r[-1] for r in mat]
    return [my-sum(a*b for a, b in zip(mx, weights))]+weights


def training():
    xs, ys = [], []
    for kind, base in BASES.items():
        for seed in range(base, base+FIT):
            frames = packets(kind, seed)
            for slot in range(3, 7):
                for schedule in SCHEDULES:
                    prior, f = receive(frames, slot, schedule)
                    mark = observe(f)
                    xs.append(inputs(prior, mark['row']))
                    ys.append(mark['x']-prior[-1]['x'])
    return xs, ys


def train():
    xs, ys = training()
    fit = ridge(xs, ys)
    random.Random(1107).shuffle(ys)
    return dict(fit=fit, shuffle=ridge(xs, ys))


def predict(prior, frame, models):
    image, stamp, strip = frame
    y, choices = peaks(image)
    row = clock(strip, y)
    a, b = prior[-2:]
    forecasts = dict(nearest=b['x'])
    for key, t in [('stamp', stamp), ('row', row)]:
        forecasts[key] = b['x']+(b['x']-a['x'])*gap(t-b[key])/gap(b[key]-a[key])
    for name, w in models.items():
        forecasts[name] = b['x']+w[0]+sum(v*z for v, z in zip(inputs(prior, row), w[1:]))
    return dict(row=row, stamp=stamp, y=y, choices=choices, forecasts=forecasts)


def choose(d, offline):
    calls, ties = {}, {}
    for method in METHODS:
        x = offline if method == 'offline' else d['forecasts'].get(method)
        scores = [(-v if method == 'bright' else abs(p-x), p) for p, v in d['choices']]
        calls[method] = min(scores)[1]
        ties[method] = int(len(scores) == 2 and scores[0][0] == scores[1][0])
    return calls, ties


def layout(kind, seed, models, demo=None):
    slot = random.Random(seed*100+99).randrange(3, 7)
    t = scan.T[slot]+.75
    x, y, z = [scan.pv.shape(kind, seed, t+dt)[0][0] for dt in (-1.5, 0, 1.5)]
    out = dict(turn=(y-x)*(z-y) < 0)
    for warp in (False, True):
        frames = packets(kind, seed, warp)
        offline = mean(observe(frames[j])['x'] for j in (2*slot, 2*slot+2))
        for case in CASES:
            if warp != (case in ('warp', 'both')):
                continue
            for schedule in SCHEDULES:
                prior, f = receive(frames, slot, schedule)
                truth = observe(f)['x']
                key = schedule+'/'+case
                results = []
                for sign in ((1,) if case == 'single' else (-1, 1)):
                    frame = image_pair(f, case, sign)
                    d = predict(prior, frame, models)
                    calls, ties = choose(d, offline)
                    results.append((calls, ties))
                    if demo is not None:
                        demo[key+'/'+str(sign)] = dict(**d, calls=calls, truth=truth, slot=slot, prior=prior,
                                                       offline=offline, deadline=f['delivered'],
                                                       pixels=[[i, v] for i, v in enumerate(frame[0]) if v])
                out[key] = {m: (int(all(c[m] == truth for c, _ in results)),
                                sum(c[m] == truth for c, _ in results), sum(ties[m] for _, ties in results))
                            for m in METHODS}
    return out


def summarize(rows):
    def counts(group, key):
        return {m: [sum(r[key][m][j] for r in group) for j in range(3)] for m in METHODS}
    table = {s+'/'+c: counts(rows, s+'/'+c) for s in SCHEDULES for c in CASES}
    splits = {}
    for turn in (True, False):
        group = [r for r in rows if r['turn'] == turn]
        splits['turn' if turn else 'steady'] = dict(n=len(group), **{
            s: counts(group, s+'/glare') for s in SCHEDULES})
    contrasts = {}

    def compare(name, first, a, second, b):
        delta = [r[first][a][0]-r[second][b][0] for r in rows]
        rng = random.Random(1108)
        boot = sorted(100*sum(rng.choices(delta, k=N))/N for _ in range(2000))
        contrasts[name] = [100*mean(delta), boot[49], boot[1949]]

    for s in SCHEDULES:
        key = s+'/glare'
        for m in ('nearest', 'row', 'shuffle'):
            compare(s+'_'+m, key, 'fit', key, m)
        compare(s+'_offline', key, 'offline', key, 'fit')
    for c in ('glare', 'wide'):
        compare(c, 'prompt/'+c, 'fit', 'late/'+c, 'fit')
    for c, m in [('jump', 'stamp'), ('copied', 'row'), ('copied', 'fit'), ('warp', 'fit')]:
        compare(c+'_'+m, 'prompt/glare', m, 'prompt/'+c, m)
    return dict(table=table, splits=splits, contrasts=contrasts)


def run():
    models = train()
    results, demos = {}, {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        results[kind] = summarize([layout(kind, base+1000+i, models, demo if not i else None) for i in range(N)])
    return scan.pv.rounded(dict(plan_sha256=PLAN, weights=models, n=N, results=results)), scan.pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-arrival-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV10 design changed')
    report, demos = run()
    (ROOT/'reports/paired-arrival.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-arrival-data.js').write_text('const arrivalStudy = '+data+';\n')
