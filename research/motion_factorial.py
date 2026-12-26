"""MF1 paired generator, label broker and scorer. Standard library plus MS1's sandbox helper."""
import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

import factorial_reader as fr
from motion_subset import DENIAL_PROBE, PYTHON, ROOT, sandbox

PLAN = "e6ed8a65b8e05b48889a1cf4b1679f2545eece220e86c358d6cced077d85096c"
SEEDS = {"dev": range(412901, 412903), "eval": range(927401, 927413)}
FACTORS = list(itertools.product((0, 1), repeat=4))
MASKS = ("intact", "leading", "trailing", "opposed")
TARGETS = ("intact", "uniform", "leading")
GRIDS = {"four": (0, 6, 8, 12), "five": (0, 3, 6, 9, 12), "ends": (0, 12)}
RATES = (-2, -1, 1, 2)
METHODS = ("fixed", "targets", "inner", "outer", "symmetry")
PLAN_PATH = ROOT/"reports/motion-factorial-plan.md"
SOURCE = ROOT/"research/factorial_reader.py"


def parameters(split, seed):
    rng = random.Random(seed)
    limits = ([(.10, .15), (.02, .04), (7, 11), (.04, .08)] if split == "dev" else
              [(.21, .28), (.08, .12), (18, 26), (.14, .22)])
    return (rng.random()*math.tau/5, rng.random()*math.tau/10, rng.random()*math.tau,
            tuple(rng.uniform(lo, hi) for lo, hi in limits))


def geometry(params, bits, rate, tick):
    a, b, heading, peaks = params
    c, d, trans, zoom = [flag*p for flag, p in zip(bits, peaks)]
    q = (1-math.cos(math.pi*tick/6))/2
    def point(angle, radius):
        scale = radius*(1+zoom*q)
        x = 42*scale*((1-c*q/3)*math.cos(angle) + d*q*math.cos(2*angle))
        y = 34*scale*(1-c*q)*math.sin(angle)
        return round(128+x+q*trans*math.cos(heading)), round(128+y+q*trans*math.sin(heading))
    step, offset = divmod(rate*tick, 12)
    # Index by physical ID, evaluate on canonical slots so opposite aliases are exact.
    targets = [point(a+((i+step) % 5 + offset/12)*math.tau/5, 1) for i in range(5)]
    refs = [[point(b+i*math.tau/10, r) for i in range(10)] for r in (.55, 1.50)]
    return targets, *refs


def visible(frame):
    return tuple(tuple(sorted(channel)) for channel in frame)


def masks(frame, heading, rank):
    targets, inner, outer = frame
    def order(points):
        return sorted(range(len(points)), key=lambda i: (
            -(points[i][0]*math.cos(heading)+points[i][1]*math.sin(heading)), points[i]))
    lead = order(outer)
    hidden = ((), lead[:2], lead[-2:], (lead[0], (lead[0]+5) % 10))
    ordered = sorted(range(5), key=targets.__getitem__)
    for name, omitted in zip(TARGETS, ([None], ordered, order(targets)[:1])):
        for repeat, lost in enumerate(omitted):
            keep = [i for i in ordered if i != lost]
            for mask, missing in zip(MASKS, hidden):
                refs = [tuple(sorted(p for i, p in enumerate(ring) if i not in missing))
                        for ring in (inner, outer)]
                yield (name, mask, repeat), (tuple(targets[i] for i in keep), *refs), tuple(rank[i] for i in keep)


def generate(params):
    start = geometry(params, FACTORS[0], 1, 0)
    angles = [math.atan2((y-128)/34, (x-128)/42) % math.tau for x, y in start[0]]
    rank = [sorted(angles).index(x) for x in angles]
    first = visible(start)
    bank, trials = {}, {}
    def add(tick, view):
        return bank.setdefault((tick, view), len(bank))
    for bits in FACTORS:
        for rate in RATES:
            frames = {t: geometry(params, bits, rate, t) for t in (0, 3, 6, 8, 9, 12)}
            if visible(frames[0]) != first or visible(frames[12]) != first:
                raise ValueError("anchor geometry changed")
            shared = {t: add(t, visible(f)) for t, f in frames.items() if t != 6}
            for (name, mask, rep), view, truth in masks(frames[6], params[2], rank):
                panels = {**shared, 6: add(6, view)}
                trials[bits, name, mask, rep, rate] = panels, truth
    if len(trials) != 16*7*4*4:
        raise ValueError("incomplete design")
    check_collisions(trials)
    return first, list(bank), trials


def check_collisions(trials):
    for bits, name, mask, rep, rate in trials:
        if rate != 1:
            continue
        paths = [trials[bits, name, mask, rep, r][0] for r in RATES]
        def signatures(grid):
            return [tuple(p[t] for t in grid) for p in paths]
        five = signatures(GRIDS["five"])
        if (len(set(signatures(GRIDS["four"]))) != 4 or len(set(five)) != 3 or
                five[0] != five[3] or len(set(signatures(GRIDS["ends"]))) != 1):
            raise ValueError("unexpected motion collision")


def gate():
    ready = sandbox([*PYTHON, 'print("mf1-ready")'])
    if ready.returncode or ready.stdout != b"mf1-ready\n" or ready.stderr:
        raise RuntimeError("sandbox launch failed")
    for path in (Path(__file__).resolve(), PLAN_PATH, SOURCE, ROOT/".git/HEAD"):
        if not path.read_bytes():
            raise ValueError("missing broker input")
        probe = sandbox([*PYTHON, DENIAL_PROBE, str(path)])
        if probe.returncode or probe.stderr or probe.stdout != f"denied {path}\n".encode():
            raise RuntimeError("child denial unconfirmed")


def validate(bank, results):
    def number(x):
        return type(x) in (int, float) and math.isfinite(x)
    if not isinstance(results, list) or len(results) != len(bank):
        raise ValueError("missing frame")
    for (t, frame), (binding, reply) in zip(bank, results):
        if binding != fr.binding(t, frame):
            raise ValueError("unmatched frame")
        if set(reply) != set(METHODS):
            raise ValueError("method mismatch")
        for scores, ids, shift in reply.values():
            if len(scores) != 4 or not all(number(x) and x >= 0 for x in scores):
                raise ValueError("invalid loss")
            if len(shift) != 2 or not all(number(x) for x in shift):
                raise ValueError("invalid translation")
            if len(ids) != (4 if t == 6 else 0):
                raise ValueError("missing assignment")
            for assigned in ids:
                if (len(assigned) != len(frame[0]) or len(set(assigned)) != len(assigned)
                        or any(type(k) != int or not 0 <= k < 5 for k in assigned)):
                    raise ValueError("invalid injection")


def measure(first, bank, local):
    # Deduplicate identical single frames only. The stateless measure function never sees a trial.
    order = list(range(len(bank)))
    random.Random(97531).shuffle(order)
    batch = [bank[i] for i in order]
    if local:
        reader = fr.Reader(first)
        answers = [(fr.binding(t, frame), reader.measure(t, frame)) for t, frame in batch]
    else:
        job = json.dumps([first, batch], separators=(",", ":")).encode()
        proc = sandbox([*PYTHON, SOURCE.read_text()], job)
        if proc.returncode or proc.stderr:
            raise RuntimeError("reader failed without fallback")
        answers = json.loads(proc.stdout)
    validate(batch, answers)
    restored = [None]*len(bank)
    for index, (_, reply) in zip(order, answers):
        restored[index] = reply
    return restored


def identity(truth, predicted):
    links = dict(zip(truth, predicted))
    wrong = sum(i != j for i, j in links.items())
    swaps = sum(i < j and links.get(j) == i for i, j in links.items())
    return wrong/len(truth), swaps


def linked_rms(points, truth, angles, rate, shift):
    dx, dy = shift
    squared = []
    for (x, y), slot in zip(points, truth):
        a = angles[slot]+rate*math.pi/5
        u, v = 128+42*math.cos(a)+dx, 128+34*math.sin(a)+dy
        squared.append((x-u)**2 + (y-v)**2)
    return math.sqrt(mean(squared))


def decode(scores):
    return scores.index(min(scores)), int(scores.count(min(scores)) > 1)


def score(first, bank, trials, results):
    angles = sorted(math.atan2((y-128)/34, (x-128)/42) % math.tau for x, y in first[0])
    records = {}
    for bits, name, mask, rep, rate in trials:
        if rate != 1:
            continue
        for method in METHODS:
            totals = Counter()
            correct = {view: [] for view in GRIDS}
            for i, r in enumerate(RATES):
                panels, truth = trials[bits, name, mask, rep, r]
                mid = panels[6]
                losses, assignments, shift = results[mid][method]
                totals["rms"] += math.sqrt(losses[i])/4
                totals["linked"] += linked_rms(bank[mid][1][0], truth, angles, r, shift)/4
                totals["oracle_wrong"] += identity(truth, assignments[i])[0]/4
                for view, grid in GRIDS.items():
                    scores = [sum(v) for v in zip(*(results[panels[t]][method][0] for t in grid))]
                    choice, tie = decode(scores)
                    totals[view+"_hit"] += (choice == i)/4
                    totals[view+"_tie"] += tie/4
                    if view != "ends":
                        wrong, swaps = identity(truth, assignments[choice])
                        totals[view+"_wrong"] += wrong/4
                        totals[view+"_swaps"] += swaps/4
                    correct[view].append(choice == i)
            for view, hits in correct.items():
                totals[view+"_pair"] = ((hits[0] and hits[3]) + (hits[1] and hits[2]))/2
            records[bits, name, mask, method, rep] = totals
    cells = {}
    for key in itertools.product(FACTORS, TARGETS, MASKS, METHODS):
        repeats = [records[key+(k,)] for k in range(5 if key[1] == "uniform" else 1)]
        cells[key] = {metric: mean(row[metric] for row in repeats) for metric in repeats[0]}
    return cells


def primary(cells, bits):
    def gap(mask):
        return (cells[bits, "leading", mask, "outer"]["rms"] -
                cells[bits, "leading", mask, "inner"]["rms"])
    return gap("leading") - gap("intact")


def interval(values):
    rng = random.Random(71139)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(5000))
    return draws[124], draws[4874]


def table(parents):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    keys = list(parents[0])
    metrics = sorted(parents[0][keys[0]])
    writer.writerow(["C", "D", "T", "Z", "targets", "references", "correction", *metrics])
    for key in keys:
        values = [mean(p[key][k] for p in parents) for k in metrics]
        writer.writerow([*key[0], *key[1:], *(f"{v:.8f}" for v in values)])
    return out.getvalue()


def report(parents):
    contrasts = [[primary(p, b) for b in FACTORS] for p in parents]
    scores = list(map(mean, contrasts))
    def show(label, values):
        print(label, *(f"{x:.6f}" for x in values))
    show("parent contrasts", scores)
    show("mean and bootstrap interval", [mean(scores), *interval(scores)])
    omit = [mean(scores[:i]+scores[i+1:]) for i in range(len(scores))]
    show("leave one out", [min(omit), max(omit)])
    show("cells in binary CDTZ order", map(mean, zip(*contrasts)))
    for i, factor in enumerate("CDTZ"):
        effects = [mean(v for b, v in zip(FACTORS, row) if b[i]) -
                   mean(v for b, v in zip(FACTORS, row) if not b[i]) for row in contrasts]
        show(factor+" on minus off", [mean(effects), min(effects), max(effects)])


def run(split, local, cells_only):
    if hashlib.sha256(PLAN_PATH.read_bytes()).hexdigest() != PLAN:
        raise ValueError("plan mismatch")
    if not local:
        gate()
    parents = []
    frames = 0
    digest = hashlib.sha256()
    starts = set()
    for seed in SEEDS[split]:
        first, bank, trials = generate(parameters(split, seed))
        if first in starts:
            raise ValueError("duplicate starting geometry")
        starts.add(first)
        digest.update(json.dumps([first, bank], separators=(",", ":")).encode())
        frames += len(bank)
        results = measure(first, bank, local)
        parents.append(score(first, bank, trials, results))
    data = table(parents)
    if cells_only:
        sys.stdout.write(data)
    else:
        print(split, "in-process" if local else "sandbox", "parents", len(parents),
              "distinct tick/frame inputs", frames)
        print("inputs", digest.hexdigest(), "cells", hashlib.sha256(data.encode()).hexdigest())
        report(parents)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SEEDS)
    parser.add_argument("--in-process", action="store_true", help="no transport claim")
    parser.add_argument("--cells", action="store_true", help="emit balanced aggregate CSV only")
    args = parser.parse_args()
    run(args.split, args.in_process, args.cells)
