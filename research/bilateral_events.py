"""BE1. Procedural optical signals only. Numerical JSON on stdout."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CHECK, DEV, TEST = range(770000, 770004), range(770100, 770112), range(770200, 770224)
PATTERNS = ('AA', 'BB', 'AB', 'BA', 'motion')
VIEWS = ('clear', 'turn', 'obscured')
RULES = ('count', 'screen', 'track', 'guard')
CUTS = tuple(range(65, 171, 15))
Y, X = np.ogrid[:80, :96]


def digest(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class Tick:
    centers: tuple
    phase: int
    active: str
    glint: str
    strength: float
    highlight: float
    transmission: float
    blank: bool


def script(seed, pattern, view):
    """Latent state first. A denotes a physical port regardless of image x."""
    assert pattern in PATTERNS and view in VIEWS
    rng = np.random.default_rng(seed)
    u = rng.uniform
    angle = u(-math.pi/2, math.pi/2) + math.pi*int(rng.integers(2))
    radius, cx, cy = u(18, 23), u(44, 52), u(38, 42)
    delta = math.radians(u(105, 180))*rng.choice([-1, 1])
    starts = (int(rng.integers(12, 22)), int(rng.integers(53, 63)))
    strength, shine = u(80, 175, 2), u(40, 107, 2)
    glints = rng.choice(['A', 'B'], 2)
    cover = int(rng.integers(2, 7))
    tint = float(rng.choice([0., .3]))
    ticks = []
    for t in range(80):
        j = next((i for i, a in enumerate(starts) if a <= t < a+6), None)
        phase = -1 if j is None else t-starts[j]
        pulse = 0 if j is None else math.sin(math.pi*(phase+1)/7)
        theta = angle+.07*math.sin(t/8)
        if view != 'clear':
            theta += delta*min(1, max(0, (t-30)/15))
        r = radius + 1.8*pulse
        centers = tuple((cx+2*math.sin(t/10)+sign*r*math.cos(theta),
                         cy+1.5*math.cos(t/9)+sign*r*math.sin(theta)) for sign in (1, -1))
        blank = view == 'obscured' and seed % 2 == 0 and 30 <= t <= 45
        attenuated = view == 'obscured' and j == 1 and phase < cover
        ticks.append(Tick(centers, phase, '' if j is None or pattern == 'motion' else pattern[j],
                          '' if j is None else str(glints[j]), 0 if j is None else strength[j],
                          0 if j is None else shine[j], 0 if blank else tint if attenuated else 1, blank))
    return ticks


def frames(seed, ticks):
    rng = np.random.default_rng([seed, 71])
    for z in ticks:
        blue, green = rng.integers(16, 35, (2, 80, 96), dtype=np.uint8).astype(float)
        for side, (x, y) in zip('AB', z.centers):
            dx, dy = X-x, Y-y
            if not z.blank:
                blue[dx*dx+dy*dy <= 10] += 180
            if side == z.glint:
                green += z.highlight*np.exp(-((dx-3+z.phase)**2 + (dy+3)**2)/6)
            if side == z.active:
                green += z.strength*z.transmission*np.exp(-((dx-1-z.phase)**2+dy**2)/(8+2*z.phase))
        yield np.rint(np.stack((blue, green))).clip(0, 255).astype(np.uint8)


def segment(image):
    blue, green = image
    y, x = np.nonzero(blue > 150)
    if not x.size:
        return None
    axis = x if np.ptp(x) >= np.ptp(y) else y
    half = axis < (int(axis.min())+int(axis.max()))/2
    if not half.any() or half.all():
        return None
    centers, signals = [], []
    for mask in (half, ~half):
        a, b = float(x[mask].mean()), float(y[mask].mean())
        centers.append((a, b))
        patch = green[(X-a)**2 + (Y-b)**2 <= 144]
        signals.append(float(np.partition(patch, -12)[-12:].mean()))
    return centers, signals


def link(reference, current):
    """Indices of current detections in physical A/B order."""
    if reference is None:
        return None
    d, e = [sum(math.dist(r, c) for r, c in zip(reference, order))
            for order in (current, current[::-1])]
    if abs(d-e) <= 1e-9:
        return None
    return (0, 1) if d < e else (1, 0)


def features(initial, images):
    last, missing, guard = initial, 0, True
    for image in images:
        found = segment(image)
        if found is None:
            missing += 1
            guard &= missing <= 3
            yield 0., '---'
            continue
        current, signals = found
        missing = 0
        track = link(last, current)
        if track is None:
            # Track retries from the last unambiguous pair. Guard stays silent.
            guard = False
        else:
            last = tuple(current[i] for i in track)
        winner = int(signals[1] > signals[0])
        labels = ''.join('-' if order is None or signals[0] == signals[1]
                         else 'AB'[order.index(winner)]
                         for order in (link(initial, current), track, track if guard else None))
        yield max(signals), labels


def triggers(stream, cut):
    high = low = 0
    ready = True
    for t, (signal, labels) in enumerate(stream):
        if signal >= cut:
            low, high = 0, high+1
            if ready and high >= 2:
                yield t, labels
                ready = False
        else:
            high, low = 0, low+1
            if low >= 2:
                ready = True


def windows(ticks):
    return [(i, z.active, ''.join({0: 'H', .3: 'U', 1: 'V'}[v.transmission]
                                  for v in ticks[i:i+6]))
            for i, z in enumerate(ticks) if z.phase == 0 and z.active]


def evaluate(truth, calls, rule):
    def label(call):
        return '-' if rule == 'count' else call[1][RULES.index(rule)-1]

    verdict = 'abstain'
    if len(calls) >= 2:
        a, b = map(label, calls[:2])
        if rule == 'count':
            verdict = 'both'
        elif '-' not in (a, b):
            verdict = 'both' if a != b else 'repeat'
    row = Counter(clips=1, events=len(truth), calls=len(calls), extras=len(calls),
                  any_call=int(bool(calls)))
    row[verdict] += 1
    matched = []
    for start, side, visibility in truth:
        state = ('clear' if visibility == 'V'*6 else 'partial' if 'V' in visibility
                 else 'uncertain' if 'U' in visibility else 'hidden')
        row[state+'_events'] += 1
        found = next((j for j, (t, _) in enumerate(calls) if start <= t < start+6), None)
        if found is None:
            row['miss'] += 1
            continue
        call = calls[found]
        row['extras'] -= 1
        row['matched'] += 1
        row[state+'_matched'] += 1
        row['at_'+visibility[call[0]-start]] += 1
        if rule == 'count':
            continue
        if label(call) == side:
            row['correct'] += 1
            matched.append(found)
        elif label(call) == '-':
            row['unknown'] += 1
        else:
            row['wrong'] += 1
    if matched == [0, 1]:
        row['supported'] = 1
        row['lag_ticks'] = calls[1][0]-truth[1][0]
    return row


def trials(seeds, hashes):
    for seed in seeds:
        for pattern, view in itertools.product(PATTERNS, VIEWS):
            ticks = script(seed, pattern, view)
            truth = windows(ticks)
            stream = frames(seed, ticks)
            first = next(stream)
            key = digest(first.tobytes())
            if seed not in hashes:
                assert key not in hashes.values()
                hashes[seed] = key
            assert hashes[seed] == key
            yield seed, pattern, view, truth, list(features(ticks[0].centers,
                                                          itertools.chain([first], stream)))


def choose(grid):
    def objective(cut):
        row = grid[cut]
        return Fraction(2*row['matched'], row['calls']+row['events']), cut
    return max(grid, key=objective)


def analyze(records):
    groups = {}
    matrices = {}
    for view in (*VIEWS, 'gap', 'continuous', 'all'):
        for group, patterns in [('repeat', ('AA','BB')), ('both', ('AB','BA')), ('motion', ('motion',))]:
            for rule in RULES:
                cells = [row for row in records if row[1] in patterns and (
                    view in ('all', row[2]) or (row[2] == 'obscured' and
                    view == ('gap' if row[0] % 2 == 0 else 'continuous')))]
                total = Counter()
                per = {i: Counter() for i in TEST}
                for seed, _, _, truth, calls in cells:
                    scores = evaluate(truth, calls, rule)
                    total.update(scores)
                    per[seed].update(scores)
                groups[f'{view}/{group}/{rule}'] = dict(total)
                if view not in ('gap','continuous'):
                    for metric in ('both','supported'):
                        matrices[view, group, rule, metric] = np.array(
                            [d[metric]/d['clips'] for d in per.values()])
    draws = np.random.default_rng(770300).integers(len(TEST), size=(5000, len(TEST)))
    def estimate(values):
        lo, hi = np.percentile(values[draws].mean(1)*100, [2.5, 97.5])
        return [float(values.mean()*100), float(lo), float(hi)]
    gates = {}
    for rule in RULES:
        false = estimate(matrices['all','repeat',rule,'both'])
        recall = estimate(matrices['clear','both',rule,'both'])
        gates[rule] = dict(false_pct=false, recall_pct=recall,
                           passes=false[0] <= 5 and recall[0] >= 80)
    contrasts = {}
    for view, group, metric, first, second in (
            ('turn','repeat','both','track','screen'),
            ('obscured','repeat','both','guard','track'),
            ('obscured','both','supported','guard','track')):
        contrasts[f'{view}/{group}/{metric}/{first}-{second}'] = estimate(
            matrices[view,group,first,metric] - matrices[view,group,second,metric])
    return dict(groups=groups, gates=gates, contrasts_pp=contrasts)


def run():
    meta = dict(study='BE1', python=platform.python_version(), numpy=np.__version__,
                machine=platform.machine(), script=digest(Path(__file__).read_bytes()),
                plan=digest((ROOT/'reports/bilateral-events-plan.md').read_bytes()))
    print(meta, file=sys.stderr, flush=True)
    assert len(set(CHECK)|set(DEV)|set(TEST)) == 40
    grid = {c: Counter() for c in CUTS}
    hashes = {}
    for _, _, _, truth, stream in trials(DEV, hashes):
        for cut in CUTS:
            grid[cut].update(evaluate(truth, list(triggers(stream, cut)), 'count'))
    assert all(row['clips'] == 180 and row['events'] == 288 for row in grid.values())
    cut = choose(grid)
    print('Frozen cutoff', cut, file=sys.stderr, flush=True)
    records = [(seed, pattern, view, truth, list(triggers(stream, cut)))
               for seed, pattern, view, truth, stream in trials(TEST, hashes)]
    assert len(records) == len({r[:3] for r in records}) == 360 and len(hashes) == 36
    return dict(meta=meta, initial_sha256=hashes, development=grid, threshold=cut,
                **analyze(records), records=records)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False, separators=(',', ':')))
