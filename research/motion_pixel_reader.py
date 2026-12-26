"""MS1 deterministic reader. Input on stdin is a JSON tick list, newline, then one PNG."""
import json
import math
import sys
from io import BytesIO
from statistics import mean

from PIL import Image

SCHEDULES = ((0, 6, 8, 12), (0, 3, 6, 9, 12), (0, 12))
RATES = (-2, -1, 1, 2)
W, H = 192, 168


def center(points):
    return tuple(map(mean, zip(*points)))


def components(points, lower, upper):
    centers = []
    while points:
        queue = [points.pop()]
        for x, y in queue:
            for i in range(x-1, x+2):
                for j in range(y-1, y+2):
                    if (i, j) in points:
                        points.remove((i, j))
                        queue.append((i, j))
        if lower <= len(queue) <= upper:
            centers.append(center(queue))
    return sorted(centers)


def detect(image):
    beads, dots = set(), set()
    for i, (r, g, b) in enumerate(image.getdata()):
        if g >= 220 and b >= 205 and g-r >= 45:
            beads.add((i % W, i // W))
        elif abs(r-56) <= 5 and abs(g-113) <= 5 and abs(b-123) <= 5:
            dots.add((i % W, i // W))
    targets = components(beads, 40, 120)
    refs = components(dots, 4, 12)
    if len(targets) != 5 or len(refs) != 16:
        raise ValueError(f"expected 5 targets and 16 references, found {len(targets)}, {len(refs)}")
    return targets, center(refs)


def templates(start):
    cx, cy = center(start)
    rx = math.sqrt(2*mean((x-cx)**2 for x, y in start))
    ry = math.sqrt(2*mean((y-cy)**2 for x, y in start))
    angles = [math.atan2((y-cy)/ry, (x-cx)/rx) for x, y in start]
    # Equivalent angular offsets share the exact same template, including roundoff.
    return [[(cx+rx*math.cos(a+math.tau*k/60), cy+ry*math.sin(a+math.tau*k/60))
             for a in angles] for k in range(12)]


def mse(points, expected, shift):
    dx, dy = shift
    return mean(min((x-u-dx)**2 + (y-v-dy)**2 for u, v in expected) for x, y in points)


def losses(frames, method, omit):
    start, ref = frames[0]
    targets = templates(start)
    errors = []
    for tick, (points, dots) in frames.items():
        if tick == 6 and omit is not None:
            points = points[:omit] + points[omit+1:]
        shift = {"fixed": (0, 0),
                 "targets": tuple(x-y for x, y in zip(center(points), center(start))),
                 "dots": tuple(x-y for x, y in zip(dots, ref))}[method]
        errors.append([mse(points, targets[tick*r % 12], shift) for r in RATES])
    result = {"all": list(map(mean, zip(*errors)))}
    if 6 in frames:
        result["mid"] = errors[list(frames).index(6)]
    return result


def read(ticks, png):
    if tuple(ticks) not in SCHEDULES or any(type(t) is not int for t in ticks):
        raise ValueError("unsupported schedule")
    with Image.open(BytesIO(png), formats=["PNG"]) as im:
        if im.mode != "RGB" or im.size != (W*len(ticks), H) or im.info:
            raise ValueError("invalid sheet")
        frames = {t: detect(im.crop((W*i, 0, W*(i+1), H))) for i, t in enumerate(ticks)}
    masks = [None] + (list(range(5)) if 6 in ticks else [])
    return {method: [losses(frames, method, m) for m in masks]
            for method in ("fixed", "targets", "dots")}


if __name__ == "__main__":
    schedule = json.loads(sys.stdin.buffer.readline())
    print(json.dumps(read(schedule, sys.stdin.buffer.read()), allow_nan=False))
