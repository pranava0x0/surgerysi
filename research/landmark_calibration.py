"""LR2 synthetic coordinate study. Standard library only. No network or media."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve()
REPORTS = HERE.parents[1] / "reports"
PLAN = REPORTS / "landmark-calibration-plan.md"
LOCK = REPORTS / "landmark-calibration-lock.json"
CAL = range(732101, 732125)
TEST = range(854901, 854933)
CELLS = tuple(itertools.product((0, 1), repeat=4))
GAPS = (0, 3, 7, 16)
METHODS = ("fixed", "stabilized", "two_tick")


def geometry(seed):
    if seed not in CAL and seed not in TEST:
        raise ValueError("unknown parent")
    rng = random.Random(seed)
    span = rng.uniform(28, 36) if seed in CAL else rng.uniform(40, 48)
    radius = rng.uniform(14, 20) if seed in CAL else rng.uniform(23, 29)
    angle = rng.uniform(0, math.tau)
    return span, (radius * math.cos(angle), radius * math.sin(angle))


def episode(seed, cell, gap):
    """Make all interventions on one underlying scene, preserving random draws."""
    pan, zoom, bend, cross = cell
    span, (x, y) = geometry(seed)
    rng = random.Random(seed + 2000000)
    heading = rng.uniform(0, math.tau)
    speed = rng.uniform(0.9, 1.8)
    magnification = rng.uniform(0.2, 0.45)
    phase = rng.uniform(0, math.tau)
    peak = rng.uniform(0.15, 0.36)
    crossing = rng.uniform(3, 13)
    offset = rng.uniform(-5, 5)
    for t in range(1, 17):
        shift = pan * speed * t
        scale = 1 + zoom * magnification * math.sin(t * math.pi / 20)
        u = bend * peak * (math.sin(phase + t * math.tau / 11) - math.sin(phase))

        def observe(a, b):
            return (scale * a + shift * math.cos(heading) + rng.uniform(-0.65, 0.65),
                    scale * b + shift * math.sin(heading) + rng.uniform(-0.65, 0.65))

        refs = (observe(-span, 0), observe(span, 0))
        target = observe(x * (1 + u), y * (1 - 0.65 * u))
        decoy = observe(x + (2.8 * (t - crossing) if cross else 32), y + offset)
        clutter = observe(x + rng.uniform(-23, 23), y + rng.uniform(-23, 23))
        points = tuple(sorted((decoy, target if t > gap else clutter)))
        if len({target, decoy, clutter}) != 3:
            raise ValueError("unresolved identity")
        yield (refs, points), points.index(target) if t > gap else None


def stabilize(span, refs, points):
    center = tuple((a+b)/2 for a, b in zip(*refs))
    scale = math.dist(*refs) / (2*span)
    if scale <= 0:
        raise ValueError("coincident references")
    return tuple(((x-center[0])/scale, (y-center[1])/scale) for x, y in points)


def read(start, observations):
    """Costs and candidate indices only. Keep input order through stabilization."""
    span, query = start
    previous = (query,)
    for refs, raw in observations:
        adjusted = stabilize(span, refs, raw)

        def nearest(points):
            return min((math.dist(query, p), i) for i, p in enumerate(points))

        def supported(p):
            best = min(max(math.dist(query, q), math.dist(q, p)) for q in previous)
            return max(math.dist(query, p), best)

        two = min((supported(p), i) for i, p in enumerate(adjusted))
        previous = adjusted
        yield dict(fixed=nearest(raw), stabilized=nearest(adjusted), two_tick=two)


def trial(seed, cell, gap):
    observations, truth = zip(*episode(seed, cell, gap))
    scores = list(read(geometry(seed), observations))
    if len(scores) != len(truth):
        raise ValueError("missing predictions")
    return scores, truth


def calibrate():
    costs = {m: [] for m in METHODS}
    for seed, cell, gap in itertools.product(CAL, CELLS, (3, 7)):
        scores, truth = trial(seed, cell, gap)
        for row, key in zip(scores, truth):
            if key is not None:
                for m in METHODS:
                    costs[m].append(row[m][0])
    limits = {}
    for method, values in costs.items():
        if len(values) != 8448:
            raise ValueError("calibration denominator")
        limits[method] = round(sorted(values)[6335], 6)
    return dict(plan_sha256=hashlib.sha256(PLAN.read_bytes()).hexdigest(),
                program_sha256=hashlib.sha256(HERE.read_bytes()).hexdigest(),
                calibration=[CAL.start, CAL.stop-1], evaluation=[TEST.start, TEST.stop-1],
                visible_per_reader=8448, cutoffs=limits)


def verified_limits(receipt):
    if receipt != calibrate():
        raise ValueError("calibration lock mismatch")
    return receipt["cutoffs"]


def decisions(rows, method, limit):
    return [row[method][1] if row[method][0] <= limit else None for row in rows]


def measure(calls, truth):
    if len(calls) != len(truth):
        raise ValueError("unpaired observations")
    visible = [(i, j) for i, j in zip(calls, truth) if j is not None]
    false = sum(i is not None and j is None for i, j in zip(calls, truth))
    accepted = [(t, i == j) for t, (i, j) in enumerate(visible) if i is not None]
    result = Counter(episodes=1, absent=len(truth)-len(visible), false=false, alarm=int(false > 0),
                     visible=len(visible), calls=len(accepted), wrong=sum(not ok for _, ok in accepted))
    if not visible:
        return result
    result["attempted"] = int(bool(accepted))
    result["first_wrong"] = int(bool(accepted) and not accepted[0][1])
    if truth[0] is None:
        result["returns"] = 1
        correct = [t for t, ok in accepted if ok]
        result["missed"] = int(not correct)
        if correct:
            delay = correct[0]
            result["delay_" + str(delay)] = 1
            result["early"] = int(delay <= 2)
            result["clean"] = int(false == 0 and accepted[0][1] and delay <= 2)
    return result


FIELDS = ("episodes absent false alarm visible calls wrong attempted first_wrong "
          "returns missed early clean").split() + ["delay_"+str(i) for i in range(13)]


def evaluate(limits):
    cells = defaultdict(Counter)
    paired = []
    for seed in TEST:
        clean = Counter()
        for cell, gap in itertools.product(CELLS, GAPS):
            scores, truth = trial(seed, cell, gap)
            for m in METHODS:
                result = measure(decisions(scores, m, limits[m]), truth)
                cells[m, cell, gap].update(result)
                if cell[-1] and gap in (3, 7):
                    clean[m] += result["clean"]
        paired.append((clean["two_tick"] - clean["stabilized"])/16)
    return cells, paired


def summary(cells, method, gaps, match=lambda cell: True):
    total = Counter()
    for (m, cell, gap), values in cells.items():
        if m == method and gap in gaps and match(cell):
            total.update(values)
    delays = [i for i in range(13) for _ in range(total["delay_"+str(i)])]
    return {**{k: total[k] for k in FIELDS[:13]},
            "median": statistics.median(delays) if delays else None}


def contrast(paired):
    rng = random.Random(92815)
    n = len(paired)
    boot = sorted(statistics.mean(rng.choices(paired, k=n)) for _ in range(5000))
    omitted = [(sum(paired)-x)/(n-1) for x in paired]
    return dict(mean=statistics.mean(paired), interval=[boot[125], boot[4874]],
                omission=[min(omitted), max(omitted)], parents=paired)


def export(cells):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["reader", "pan", "zoom", "deform", "cross", "absent_ticks"] + FIELDS)
    for (m, cell, gap), values in sorted(cells.items()):
        writer.writerow([m, *cell, gap] + [values[k] for k in FIELDS])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibrate", "evaluate", "cells"))
    mode = parser.parse_args().mode
    if mode == "calibrate":
        print(json.dumps(calibrate(), indent=2, sort_keys=True))
        return
    limits = verified_limits(json.loads(LOCK.read_text()))
    cells, paired = evaluate(limits)
    if mode == "cells":
        export(cells)
        return
    print(json.dumps(contrast(paired)))
    for m in METHODS:
        for gaps in ((3, 7), (16,), (0,)):
            print(m, gaps, summary(cells, m, gaps))


if __name__ == "__main__":
    main()
