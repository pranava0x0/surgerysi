"""MF1 deterministic coordinate reader. No trial keys, labels or factor settings."""
import hashlib
import itertools
import json
import math
import sys

RATES = (-2, -1, 1, 2)
METHODS = ("fixed", "targets", "inner", "outer", "symmetry")
PERMS = {n: list(itertools.permutations(range(5), n)) for n in (4, 5)}


def check(frame, complete):
    if len(frame) != 3:
        raise ValueError("channel count")
    for n, channel in zip((5, 10, 10), frame):
        if len(channel) != n and (complete or len(channel) != n*4//5):
            raise ValueError("channel size")
        if any(len(p) != 2 or any(type(x) is not int or not 0 <= x < 256 for x in p)
               for p in channel):
            raise ValueError("invalid coordinates")
        if any(a >= b for a, b in zip(channel, channel[1:])):
            raise ValueError("expected unique sorted points")


def center(points):
    return tuple(sum(axis)/len(points) for axis in zip(*points))


def symmetry(points):
    mids = sorted(((x+u)/2, (y+v)/2) for (x, y), (u, v) in itertools.combinations(points, 2))
    # Count coincident midpoints with multiplicity. max keeps the earliest tied candidate.
    groups = ([m for m in mids if (m[0]-x)**2 + (m[1]-y)**2 <= 2.25] for x, y in mids)
    return center(max(groups, key=len))


def centers(frame):
    return [(0, 0), *map(center, frame), symmetry(frame[2])]


def assignment(observed, template, dx, dy):
    costs = [[(x-u-dx)**2 + (y-v-dy)**2 for u, v in template] for x, y in observed]
    # Exact rectangular assignment, with no predicted slot used twice.
    def cost(indices):
        return sum(row[j] for row, j in zip(costs, indices))
    best = min(PERMS[len(observed)], key=cost)
    return cost(best)/len(observed), best


class Reader:
    def __init__(self, first):
        check(first, True)
        self.origin = centers(first)
        # Canonical initial IDs are angular ranks about the known starting center.
        angles = sorted(math.atan2((y-128)/34, (x-128)/42) % math.tau for x, y in first[0])
        self.templates = [[(128+42*math.cos(a+k*math.tau/60), 128+34*math.sin(a+k*math.tau/60))
                           for a in angles] for k in range(12)]

    def measure(self, tick, frame):
        if tick not in (0, 3, 6, 8, 9, 12):
            raise ValueError("invalid tick")
        check(frame, tick != 6)
        output = {}
        for method, (u, v), (x, y) in zip(METHODS, self.origin, centers(frame)):
            dx, dy = x-u, y-v
            offsets = {}
            scores = []
            identities = []
            for rate in RATES:
                step, k = divmod(tick*rate, 12)
                if k not in offsets:
                    offsets[k] = assignment(frame[0], self.templates[k], dx, dy)
                loss, indices = offsets[k]
                scores.append(loss)
                if tick == 6:
                    identities.append([(j-step) % 5 for j in indices])
            output[method] = [scores, identities, (dx, dy)]
        return output


def binding(t, frame):
    return hashlib.sha256(json.dumps([t, frame], separators=(",", ":")).encode()).hexdigest()


if __name__ == "__main__":
    first, observations = json.load(sys.stdin)
    reader = Reader(first)
    json.dump([[binding(t, frame), reader.measure(t, frame)] for t, frame in observations], sys.stdout,
              allow_nan=False, separators=(",", ":"))
