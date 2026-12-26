"""BE2 optical simulation. Run from the repository root. No image output."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import sys

import numpy as np

import bilateral_events as be1

ROOT = Path(__file__).resolve().parents[1]
CHECK, DEV, TEST = range(780000, 780004), range(780100, 780116), range(780200, 780240)
FIELDS = ('band', 'stripes', 'spot')
ARMS = ('motion', 'zero', 'weak', 'clear')
RULES = ('count', 'recut', 'contrast')
GRID = {'recut': range(55, 206, 10), 'contrast': range(5, 126, 5)}
TRANSMISSION = dict(motion=None, zero=0., weak=.3, clear=1.)
X, Y = be1.X, be1.Y


def scene(seed):
    rng = np.random.default_rng(seed)
    u = rng.uniform
    onset, port = int(rng.integers(10, 33)), int(rng.integers(2))
    angle, radius, spin = u(0, 2*math.pi), u(17, 21), u(-.043, .043)
    phase = u(0, 2*math.pi)
    centers = []
    for t in range(48):
        a = angle + t*spin
        x = 48+3*math.sin(t/6+phase)
        y = 40+2*math.cos(t/7+phase)
        centers.append(tuple((x+s*radius*math.cos(a), y+s*radius*math.sin(a)) for s in (1,-1)))
    return dict(onset=onset, port=port, centers=centers, pulse=u(92, 165), direction=u(0, 2*math.pi),
                light=u(0, 2*math.pi), speed=u(2.4, 4.2), band=u(90, 145),
                stripes=u(72, 118), glint=u(75, 165), mimic=int(rng.integers(2)),
                offset=u(-5, 5), moment=int(rng.integers(5, 42)), phase=phase)


def images(seed, state, field, arm):
    """Paired rasters with common random numbers. No optical labels in either channel."""
    rng = np.random.default_rng([seed, 37])
    c, s = math.cos(state['light']), math.sin(state['light'])
    axis = (X-48)*c+(Y-40)*s
    other = (Y-40)*c-(X-48)*s
    for t, centers in enumerate(state['centers']):
        blue, green = rng.integers(14, 35, size=(2, 80, 96), dtype=np.uint8).astype(float)
        for x, y in centers:
            blue[(X-x)**2+(Y-y)**2 <= 10] += 180
        dt = t-state['moment']
        drift = dt*state['speed']
        if field == 'band':
            green += state['band']*np.exp(-.5*((axis-drift)/8)**2)
        elif field == 'stripes':
            wave = .5+.5*np.cos((axis-drift)/3.8+state['phase'])
            green += state['stripes']*wave**2*(.82+.18*np.sin(other/6+t/5))
        elif field == 'spot':
            x, y = centers[state['mimic']]
            dx, dy = X-x, Y-y
            d2 = (dx*c+dy*s-.55*drift)**2 + (dy*c-dx*s-state['offset'])**2
            green += state['glint']*np.exp(-.5*d2/2.7**2)
        else:
            raise ValueError(field)
        k = t-state['onset']
        gain = TRANSMISSION[arm]
        if gain and 0 <= k < 6:
            x, y = centers[state['port']]
            dx = X-x-(1+.5*k)*math.cos(state['direction'])
            dy = Y-y-(1+.5*k)*math.sin(state['direction'])
            green += gain*state['pulse']*np.exp(-.5*(dx**2+dy**2)/(2.1+.24*k)**2)
        yield np.rint(np.stack((blue, green))).clip(0, 255).astype(np.uint8)


def response(image):
    """Both features are local measurements at BE1's segmented port centers."""
    found = be1.segment(image)
    if found is None:
        return (0., None), (0., None)
    centers, brightness = found
    contrast = []
    for x, y in centers:
        d2 = (X-x)**2+(Y-y)**2
        core = image[1][d2 <= 16]
        ring = image[1][(d2 >= 49) & (d2 <= 144)]
        contrast.append(float(core.mean()-ring.mean()))

    def best(values):
        point = None if values[0] == values[1] else centers[int(values[1] > values[0])]
        return max(values), point
    return best(brightness), best(contrast)


def detect(features, rule, threshold):
    column = int(rule == 'contrast')
    return list(be1.triggers((row[column] for row in features), threshold))


def paired(seed, state, field, seen):
    features, hashes, outside = {}, {}, []
    for arm in ARMS:
        h, rest = hashlib.sha256(), hashlib.sha256()
        stream = features[arm] = []
        for t, image in enumerate(images(seed, state, field, arm)):
            if t == 0:
                first = be1.digest(image.tobytes())
                if first in seen and seen[first] != seed:
                    raise ValueError('Initial image shared across layouts')
                seen[first] = seed
            h.update(image)
            if not 0 <= t-state['onset'] < 6:
                rest.update(image)
            stream.append(response(image))
        assert len(stream) == 48
        hashes[arm] = h.hexdigest()
        outside.append(rest.digest())
    assert len(set(outside)) == 1
    assert hashes['motion'] == hashes['zero'] and features['motion'] == features['zero']
    assert len(set(hashes.values())) == 3
    return features, hashes


def score(state, arm, calls, control):
    """Apply time, localization and counterfactual tests only after detection."""
    row = Counter(clips=1, calls=len(calls), answered=int(bool(calls)), empty=int(not calls))
    if arm == 'motion':
        return row
    start = state['onset']
    hits = 0
    for t, pos in calls:
        if t < start:
            row['early'] += 1
        elif t >= start+6:
            row['late'] += 1
        elif pos is None or math.dist(pos, state['centers'][t][state['port']]) > 6:
            row['wrong'] += 1
        else:
            hits += 1
    row['duplicates'] = max(0, hits-1)
    if arm == 'zero':
        row['incidental'] = int(hits > 0)
    elif not hits:
        row['miss'] = 1
    else:
        row['raw'] = 1
        if len(calls) != 1:
            row['lost_extra'] = 1
        elif any(start <= t < start+6 for t, _ in control):
            row['lost_control'] = 1
        else:
            row['strict'] = 1
    return row


def select(grid):
    def rank(cut):
        hits, false = grid[cut]
        if hits*5 >= len(DEV)*len(FIELDS)*4:
            return (1, -false, hits, cut)
        return (0, hits, -false, cut)
    return max(grid, key=rank)


def calibrate(seen):
    grids = {r: {cut: [0, 0] for cut in grid} for r, grid in GRID.items()}
    for seed, field in itertools.product(DEV, FIELDS):
        state = scene(seed)
        f, _ = paired(seed, state, field, seen)
        for rule, grid in grids.items():
            for cut, stats in grid.items():
                neg = detect(f['motion'], rule, cut)
                pos = detect(f['clear'], rule, cut)
                stats[0] += score(state, 'clear', pos, neg)['raw']
                stats[1] += bool(neg)
    return grids, dict(count=95, **{r: select(grid) for r, grid in grids.items()})


def summarize(records):
    cells, counts = {}, {}
    for rec in records:
        seed, field = rec['seed'], rec['field']
        state = scene(seed)
        for rule, outputs in rec['calls'].items():
            assert outputs['motion'] == outputs['zero']
            for arm, calls in outputs.items():
                row = score(state, arm, calls, outputs['motion'])
                counts[seed, field, rule, arm] = row
                for scope in ('all', field):
                    cells.setdefault('/'.join((scope,rule,arm)), Counter()).update(row)
    assert len(counts) == len(TEST)*len(FIELDS)*len(RULES)*len(ARMS)
    draws = np.random.default_rng(780300).integers(len(TEST), size=(5000, len(TEST)))

    def interval(values):
        low, high = np.percentile(values[draws].mean(1)*100, [2.5, 97.5])
        return [float(values.mean()*100), float(low), float(high)]

    estimates = {}
    for arm, metric in [('motion','answered'), ('clear','strict')]:
        rates = {rule: np.array([sum(counts[s,f,rule,arm][metric] for f in FIELDS)/len(FIELDS)
                                 for s in TEST]) for rule in RULES}
        for rule in RULES:
            estimates[arm+'/'+rule] = interval(rates[rule])
        for ref in ('count','recut'):
            estimates[arm+'/contrast-'+ref] = interval(rates['contrast']-rates[ref])
    gates = {r: cells['all/'+r+'/motion']['answered'] <= 6 and
             cells['all/'+r+'/clear']['strict'] >= 96 for r in RULES}
    return dict(cells=cells, estimates=estimates, gates=gates,
                claim=gates['contrast'] and estimates['motion/contrast-count'][0] < 0)


def run():
    meta = dict(study='BE2', python=platform.python_version(), numpy=np.__version__,
                machine=platform.machine(), script=be1.digest(Path(__file__).read_bytes()),
                reader=be1.digest(Path(be1.__file__).read_bytes()),
                plan=be1.digest((ROOT/'reports/pulse-evidence-plan.md').read_bytes()))
    print(meta, file=sys.stderr, flush=True)
    assert len(set(CHECK)|set(DEV)|set(TEST)) == 60
    seen = {}
    grids, cuts = calibrate(seen)
    print('Frozen thresholds', cuts, file=sys.stderr, flush=True)
    records = []
    for seed, field in itertools.product(TEST, FIELDS):
        state = scene(seed)
        features, hashes = paired(seed, state, field, seen)
        calls = {r:{a:detect(features[a], r, cuts[r]) for a in ARMS} for r in RULES}
        records.append(dict(seed=seed, field=field, onset=state['onset'], port=state['port'],
                            hashes=hashes, calls=calls))
    assert len(records) == 120 and set(seen.values()) == set(DEV)|set(TEST)
    return dict(meta=meta, development=grids, thresholds=cuts, initial_sha256=seen,
                **summarize(records), records=records)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False, separators=(',', ':')))
