"""PX1: relative displacement and peak selection on original geometric masks."""
import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT/'reports/pelvic-edge-plan.md'
LOCK = '294586b66c0a2bdb158f81e15a9ddb3e71687362d26e1a036f7128f032ba1966'
LAYOUTS = tuple(product((19,22,25,28,31,34), (12,15,18,21)))
TABS = tuple(product((1,3,5,9), (6,10,14)))
BIASES = (0,-4,4)
PATH = (0,1,2,4,6,4,2,1,0)
PAN = (0,2,4,2,0,-2,-4,-2,0)


def ellipse(rx, ry):
    return {(x,y) for x in range(-rx,rx+1) for y in range(-ry,ry+1)
            if x*x*ry*ry + y*y*rx*rx <= rx*rx*ry*ry}


def tab(ry, width, height, place):
    if width < 1 or width % 2 == 0 or height < 1 or place not in ('top','bottom','detached'):
        raise ValueError('Invalid tab')
    side = -1 if place == 'top' else 1
    return {(x,side*(ry+step+(place == 'detached'))) for x in range(-(width//2),width//2+1)
            for step in range(1,height+1)}


def move(mask, dy):
    return {(x,y+dy) for x,y in mask}


def anchor(y):
    return {(x,y+i) for x in range(-54,-41) for i in range(-6,7)}


def largest(mask):
    pending = set(mask)
    best = set()
    tied = False
    while pending:
        component = {pending.pop()}
        queue = list(component)
        while queue:
            x,y = queue.pop()
            for item in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if item in pending:
                    pending.remove(item)
                    component.add(item)
                    queue.append(item)
        if len(component) > len(best):
            best, tied = component, False
        elif len(component) == len(best):
            tied = True
    if not best or tied:
        raise ValueError('No unique largest component')
    return best


def measure(mask, reference):
    """The only reader inputs are observed foreground and reference coordinates."""
    if not reference or not mask or not mask.isdisjoint(reference):
        raise ValueError('Empty or overlapping masks')
    centroid = sum(y for _,y in reference) / len(reference)
    columns = {}
    for x,y in largest(mask):
        columns[x] = max(y, columns.get(x,y))
    if len(columns) < 5:
        raise ValueError('Too few occupied columns')
    deep = sorted(columns.values(), reverse=True)
    edge = max(y for _,y in mask)
    return dict(screen=edge, edge=edge-centroid, component=deep[0]-centroid,
                fifth=deep[4]-centroid)


def change(before, after):
    values = {name:after[name]-value for name,value in before.items()}
    a,b = values['component'], values['fifth']
    values['guard'] = a if a*b > 0 else None
    return values


def dice(a,b):
    return Fraction(2*len(a & b), len(a)+len(b))


def smooth(series):
    padded = [series[0], *series, series[-1]]
    return [median(padded[i:i+3]) for i in range(len(series))]


def peak(series, truth):
    if len(series) != len(truth) or truth.count(max(truth)) != 1:
        raise ValueError('Need aligned traces and one true peak')
    high = max(series)
    hit = series[truth.index(max(truth))] == high
    outcome = 'miss' if not hit else 'unique' if series.count(high) == 1 else 'tie'
    return high-series[0]-(max(truth)-truth[0]), outcome


def counter_table():
    return defaultdict(lambda: defaultdict(Counter))


def record(table, case, values, truth):
    for name,value in values.items():
        c = table[case][name]
        c['n'] += 1
        c['withheld'] += int(value is None)
        if value is not None:
            c['wrong'] += int(value*truth <= 0)
            c['ae'] += abs(value-truth)


def record_cine(table, case, observations, truth):
    for name in ('edge','fifth'):
        series = [v[name] for v in observations]
        for label,seq in ((name,series),(name+'_median',smooth(series))):
            error, status = peak(seq, truth)
            c = table[case][label]
            c['n'] += 1
            for outcome in ('unique','tie','miss'):
                c[outcome] += int(status == outcome)
            c['ae'] += abs(error)
            c['signed_sum'] += error


def finish(table):
    for readers in table.values():
        for c in readers.values():
            n = c['n']-c['withheld']
            c['mae'] = round(c.pop('ae')/n,6) if n else None
            if 'withheld' in c:
                c['coverage'] = round(n/c['n'],6)
    return table


def two_frame(base, ry, tables, pairs):
    before = measure(base,anchor(0))
    for pan in (-6,6):
        plain = move(base,pan-3)
        for bias in BIASES:
            record(tables[bias], 'clean', change(before,measure(plain,anchor(pan+bias))), -3)
        for width,height in TABS:
            masks = {place:plain | move(tab(ry,width,height,place),pan-3)
                     for place in ('top','bottom','detached')}
            overlap = {dice(plain,m) for m in masks.values()}
            if len(overlap) != 1:
                raise ValueError('Unmatched area')
            high = overlap.pop() >= Fraction(99,100)
            for bias in BIASES:
                ref = anchor(pan+bias)
                estimates = {place:change(before,measure(mask,ref)) for place,mask in masks.items()}
                for place,values in estimates.items():
                    record(tables[bias],place,values,-3)
                # Identical observed bottom tab, different latent status.
                record(tables[bias],'genuine',estimates['bottom'],height-3)
                if bias == 0:
                    for name,val in estimates['bottom'].items():
                        c = pairs[name]
                        other = estimates['top'][name]
                        opposite = val is not None and other is not None and val*other < 0
                        c['pairs'] += 1
                        c['opposite'] += int(opposite)
                        c['high_dice_pairs'] += int(high)
                        c['high_dice_opposite'] += int(high and opposite)
                        c['twin_pairs_withheld'] += int(val is None)
                        c['twin_pairs_with_error'] += int(
                            val is not None and (val*(-3) <= 0 or val*(height-3) <= 0))


def cine(base, ry, table):
    clean = [measure(move(base,y+shift),anchor(shift)) for y,shift in zip(PATH,PAN)]
    record_cine(table,'clean',clean,PATH)
    for (width,height),tick in product(TABS,(2,6)):
        seen = clean.copy()
        seen[tick] = measure(move(base | tab(ry,width,height,'bottom'), PATH[tick]+PAN[tick]),
                             anchor(PAN[tick]))
        record_cine(table,'bottom',seen,PATH)
        genuine = list(PATH)
        genuine[tick] += height
        record_cine(table,'genuine',seen,genuine)


def audit():
    if hashlib.sha256(PLAN.read_bytes()).hexdigest() != LOCK:
        raise ValueError('PX1 design changed')
    tables = {b:counter_table() for b in BIASES}
    pairs, sequences = defaultdict(Counter), counter_table()
    for rx,ry in LAYOUTS:
        base = ellipse(rx,ry)
        two_frame(base,ry,tables,pairs)
        cine(base,ry,sequences)
    return dict(study='PX1', scope='Geometric masks only, pixel units', plan_sha256=LOCK,
                code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                layouts=len(LAYOUTS), tab_sizes=len(TABS), matched_zero_bias=pairs,
                two_frame_by_reference_bias={b:finish(table) for b,table in tables.items()},
                cine=finish(sequences))


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
