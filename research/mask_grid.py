"""MG1. Nonhuman public binary masks only. No media is written."""
import argparse
import hashlib
import io
import json
import math
import statistics

import numpy as np
from PIL import Image
import porcine_endpoint as pe


def coordinates(raw, expected, threshold=1):
    with Image.open(io.BytesIO(raw)) as im:
        if im.format != 'PNG' or im.size != (1280, 1024):
            raise ValueError('unexpected mask')
        mask = np.asarray(im.convert('L'))
    if list(np.unique(mask)) != expected:
        raise ValueError('unexpected levels')
    return np.argwhere(mask >= threshold)


def centroid(points):
    return points.mean(axis=0) if len(points) else None


def change(points, stride):
    native = [centroid(p) for p in points]
    if any(p is None for p in native):
        return dict(empty_reference=True)
    vector = native[1]-native[0]

    def error(pair):
        return round(math.hypot(*(pair[1]-pair[0]-vector)), 6)

    block = [centroid(p//stride)*stride+(stride-1)/2 for p in points]
    origin = [(p[:, 0] % stride)*stride + p[:, 1] % stride for p in points]
    shifts = []
    for i in range(stride**2):
        pair = [centroid(p[o == i]) for p, o in zip(points, origin)]
        if all(x is not None for x in pair):
            shifts.append(error(pair))
    return dict(block=error(block), empty=stride**2-len(shifts),
                median=statistics.median(shifts) if shifts else None,
                maximum=max(shifts, default=None))


def run():
    ranges = pe.Ranges()

    def fetch(start, size):
        if ranges.bytes + size > 1_000_000:
            raise ValueError('range budget')
        return ranges.get(start, size)

    entries = pe.directory(fetch)
    cases = {}
    for name in sorted(entries):
        parts = name.split('/')
        if (len(parts) != 6 or parts[0] != 'STIRTest_2025' or parts[1] not in ('01', '03', '04', '07')
                or parts[2] != 'left' or not parts[3].startswith('seq')
                or parts[4:] != ['segmentation', 'icgstartseg.png']):
            continue
        raw = [pe.member(fetch, entries, name.replace('icgstart', 'icg'+phase))
               for phase in ('start', 'end')]
        key = (parts[1], parts[3][3:])
        name = '/'.join(key)
        levels = [0, 254, 255] if name == '07/00' else [0, 255]
        points = [coordinates(raw[0], [0, 255]), coordinates(raw[1], levels)]
        cases[name] = dict(previous=key in pe.PAIRS, end_levels=levels,
            hashes=[hashlib.sha256(b).hexdigest() for b in raw],
            sizes=[len(p) for p in points], grids={s: change(points, s) for s in [4, 8]})
        if name == '07/00':
            points[1] = coordinates(raw[1], levels, 255)
            cases[name]['white_only'] = {s: change(points, s) for s in [4, 8]}
    if set(cases) != {'01/03', '03/04', '03/06', '04/05', '07/00', '07/04'}:
        raise ValueError('missing session')
    return dict(directory=pe.DIRECTORY, body_bytes=ranges.bytes, cases=cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch-masks', required=True, action='store_true')
    parser.parse_args()
    print(json.dumps(run(), indent=2))
