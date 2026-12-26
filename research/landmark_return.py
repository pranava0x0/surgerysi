"""LR1, synthetic landmark re-entry. No files, models or network."""
import itertools
import math
import random
from statistics import mean, median

SEEDS = range(631201, 631217)
CELLS = tuple(itertools.product((False, True), repeat=2))


def episode(seed, camera, deform, returns):
    """Yield displacement, sorted anonymous candidates and separate scoring key."""
    rng = random.Random(seed)
    speed = rng.uniform(1.3, 2.7)
    amplitude = rng.uniform(4, 11)
    phase = rng.uniform(0, 2 * math.pi)
    crossing = rng.uniform(3, 10)
    offset = rng.uniform(-4, 4)
    # Query and reference start at (0,0) and (0,30). Reference moves rigidly.
    for tick in range(1, 13):
        shift = speed * tick if camera else 0.0
        wave = amplitude * (math.sin(phase + tick * math.pi / 5) - math.sin(phase)) if deform else 0.0

        def point(x, y):
            return shift + x + rng.uniform(-1, 1), y + rng.uniform(-1, 1)

        target = point(0.6 * wave, wave)
        crossing_point = point(2.5 * (crossing - tick), offset)
        replacement = point(rng.uniform(-20, 20), rng.uniform(-12, 12))
        visible = returns and tick >= (4 if seed % 2 else 8)
        candidates = sorted((target if visible else replacement, crossing_point))
        if candidates[0] == candidates[1]:
            raise ValueError("coincident candidates")
        yield shift, candidates, candidates.index(target) if visible else None


def read(shift, points, correct):
    """Single-frame reader. No tick, seed, gap marker or target index."""
    anchor = (shift if correct else 0.0, 0.0)
    return min((math.dist(anchor, p), i) for i, p in enumerate(points))


def score(rows, cutoff):
    # rows contain (distance, chosen slot, true slot or None) for one sequence.
    visible = [(d, i, j) for d, i, j in rows if j is not None]
    calls = [i == j if d <= cutoff else None for d, i, j in visible]
    return dict(false=sum(d <= cutoff and j is None for d, _, j in rows),
                absent=len(rows) - len(visible), calls=len(visible) - calls.count(None),
                wrong=calls.count(False), first=next((v for v in calls if v is not None), None),
                delay=calls.index(True) if True in calls else None)


def matched_cutoff(distances):
    values = sorted(distances)
    if len(values) != 112 or values[83] == values[84]:
        raise ValueError("unmatched visible coverage")
    return values[83]


def evaluate(camera, deform, correct):
    paths = {(seed, back): [(*read(delta, points, correct), key)
                            for delta, points, key in episode(seed, camera, deform, back)]
             for seed in SEEDS for back in (True, False)}
    limit = matched_cutoff(d for rows in paths.values() for d, _, j in rows if j is not None)
    back, never = [[score(paths[s, flag], limit) for s in SEEDS] for flag in (True, False)]
    delays = [r["delay"] for r in back if r["delay"] is not None]
    early = [int(r["delay"] is not None and r["delay"] <= 2) for r in back]
    summary = dict(limit=round(limit, 5), calls=sum(r["calls"] for r in back),
                   wrong=sum(r["wrong"] for r in back),
                   first_wrong=sum(r["first"] is False for r in back),
                   attempted=sum(r["first"] is not None for r in back),
                   by_third=sum(early), median=median(delays) if delays else None,
                   missed=len(back) - len(delays), gap=sum(r["false"] for r in back),
                   never=sum(r["false"] for r in never), affected=sum(r["false"] > 0 for r in never))
    return summary, early


if __name__ == "__main__":
    for cell in CELLS:
        fixed, corrected = [evaluate(*cell, mode) for mode in (False, True)]
        print("camera, deformation", cell, "\nfixed", fixed[0], "\ncorrected", corrected[0])
        diff = [b - a for a, b in zip(fixed[1], corrected[1])]
        omit = [mean(diff[:i] + diff[i+1:]) for i in range(len(diff))]
        print("paired difference, leave-one-out range", mean(diff), min(omit), max(omit))
