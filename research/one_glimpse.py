"""PM2. Python standard library. No network or persistent images."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import argparse
import json
import math
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'd7281a23cd82c9f76bb7341aa248ed30a5512e167f4b7b265d7a6e26d68bc3d7'
PART = dict(train=range(8431000, 8431512), cal=range(8432000, 8432256),
            test=range(8433000, 8433384))
TIMES = range(1, 8)
SIGNS = (-1, 1)
BLANK = bytes(4096)


def world(seed):
    r = Random(seed)
    mid = r.uniform(2, 6)
    eclipse = mid + r.uniform(-2.5, 2.5)
    rails = []
    for crossing in (mid, eclipse):
        v = r.uniform(4, 9)
        rails.append(tuple(bytes(int(x == round(96+(t-crossing)*v))
                                 for x in range(128)) for t in (-1, 0)))
    # Read-only preview, hidden program and mount.
    return tuple(rails), (mid, eclipse, r.choice(SIGNS)), (
        r.uniform(30, 34), r.uniform(30, 34), r.uniform(14, 18),
        r.uniform(2.4, 3.3), r.uniform(0, math.pi), r.uniform(16, 21))


def crossing(rail):
    old, now = (row.index(1) for row in rail)
    return (96-now)/(now-old)


def pair(img, x, y, radius, angle, size):
    for sign in SIGNS:
        cx = x + sign*radius*math.cos(angle)
        cy = y + sign*radius*math.sin(angle)
        for j in range(math.ceil(cy-size), math.floor(cy+size)+1):
            for i in range(math.ceil(cx-size), math.floor(cx+size)+1):
                if (i-cx)**2+(j-cy)**2 <= size**2:
                    img[64*j+i] = 1


def render(program, mount, t, sign, hard=False):
    mid, eclipse, lag = program
    if t in TIMES and abs(t-eclipse-hard*lag) <= .85:
        return BLANK
    u = (t-mid+2)/4
    angle = 0 if u <= 0 else math.pi/2 if u >= 1 else sign*u*math.pi/2
    x, y, radius, size, glare, dist = mount
    img = bytearray(BLANK)
    pair(img, x, y, radius, angle, size)
    pair(img, x, y, dist, glare, 2.8 if hard else 1.25)
    return bytes(img)


def moment(img):
    n = x = y = xy = total = 0
    k = img.find(b'\x01')
    while k >= 0:
        u, v = k % 64, k // 64
        n += 1
        x += u
        y += v
        xy += u*v
        total += u*u + v*v
        k = img.find(b'\x01', k+1)
    scale = total*n-x*x-y*y
    return 2*(xy*n-x*y)/scale if scale else 0.


def cell(preview, t):
    a, b = map(crossing, preview)
    return (bisect_right((.5, 1, 1.5, 2), abs(t-a)),
            bisect_right((.5, 1, 1.5), abs(t-b)))


def bucket(z):
    return bisect_right((.15, .30, .45, .60, .75, .90), abs(z))


def choose(preview, rates):
    target = crossing(preview[0])
    return min(TIMES, key=lambda t: (-rates[cell(preview, t)], abs(t-target), t))


def timing(preview):
    return min(TIMES, key=lambda t: (abs(t-crossing(preview[0])), t))


def read(z, calibration):
    p = max(.5, calibration[bucket(z)]) if z else .5
    return (p if z >= 0 else 1-p), p >= .95


def observe(images, calibration):
    rows = [read(moment(img), calibration) for img in images]
    hits = wrong = 0
    loss = 0
    for (p, answer), sign in zip(rows, SIGNS):
        correct = (p > .5) == (sign > 0)
        hits += int(answer and correct)
        wrong += int(answer and not correct)
        loss += (p-int(sign > 0))**2
    same = images[0] == images[1]
    return dict(recovered=int(hits == 2), hits=hits, wrong=wrong, loss=loss,
                identical=int(same), identical_calls=(hits+wrong)*same)


def smoothed(counts):
    return {k: (win+1)/(n+2) for k, (win, n) in counts.items()}


def update(counts, key, win):
    counts[key][0] += int(win)
    counts[key][1] += 1


def build():
    if sha256((ROOT/'reports/one-glimpse-plan.md').read_bytes()).hexdigest() != LOCK:
        raise ValueError('Plan changed')
    training = {(i, j): [0, 0] for i in range(5) for j in range(4)}
    support = {i: [0, 0] for i in range(7)}
    hashes, repeats = {}, {}
    seen_cues, seen_films = set(), set()
    results, differences = {}, {}
    for split in ('train', 'cal', 'test', 'hard'):
        seeds = PART.get(split, PART['test'])
        pool = [world(i) for i in seeds]
        digest, cues, films = sha256(), set(), set()
        totals, joint, tick_counts = {}, {}, {}
        fresh = []
        rng = Random(8435000)
        if split in ('test', 'hard'):
            values, cal = smoothed(training), smoothed(support)
        for idx, (preview, program, mount) in enumerate(pool):
            cue = b''.join(row for rail in preview for row in rail)
            fresh.append(cue not in seen_cues)
            digest.update(cue)
            cues.add(cue)
            if split in ('test', 'hard'):
                # Commit all single-glimpse times before rendering either path.
                choices = dict(active=choose(preview, values), timing=timing(preview),
                               fixed=4, random=rng.choice(TIMES),
                               mismatch=choose(pool[(idx+1) % len(pool)][0], values),
                               endpoint=8, withheld=None, blackout=None)
            # Counterfactual bank for offline scoring only. No image goes to choose().
            bank = {t: tuple(render(program, mount, t, s, split == 'hard')
                             for s in SIGNS) for t in range(9)}
            for t in (0, 8):
                assert bank[t][0] == bank[t][1]
            for j in range(2):
                data = b''.join(bank[t][j] for t in range(9))
                digest.update(data)
                films.add(sha256(data).digest())
            if split == 'train':
                for t in TIMES:
                    win = all(s*moment(img) > .45 for s, img in zip(SIGNS, bank[t]))
                    update(training, cell(preview, t), win)
                continue
            if split == 'cal':
                for t in TIMES:
                    for sign, img in zip(SIGNS, bank[t]):
                        z = moment(img)
                        update(support, bucket(z), sign*z > 0)
                continue
            bank[None] = (BLANK, BLANK)
            scores = {t: observe(imgs, cal) for t, imgs in bank.items()}
            choices['oracle'] = max(TIMES, key=lambda t: (scores[t]['hits'], -scores[t]['wrong']))
            for name, tick in choices.items():
                row = scores[tick]
                totals.setdefault(name, Counter()).update(row)
                joint.setdefault(name, []).append(row['recovered'])
                tick_counts.setdefault(name, Counter())[tick] += 1
        hashes[split] = digest.hexdigest()
        repeats[split] = dict(unique_previews=len(cues), earlier_previews=len(cues & seen_cues),
                              unique_movies=len(films), earlier_movies=len(films & seen_films))
        if seen_films & films:
            raise ValueError('Cross-partition raster match')
        seen_cues.update(cues)
        seen_films.update(films)
        if split in ('train', 'cal'):
            continue
        n = len(pool)
        results[split] = {}
        for name, row in totals.items():
            calls = row['hits'] + row['wrong']
            assert all(x <= y for x, y in zip(joint[name], joint['oracle']))
            results[split][name] = dict(**row, calls=calls, withheld=2*n-calls,
                brier=round(row['loss']/(2*n), 7), coverage=round(calls/(2*n), 6),
                error=round(row['wrong']/calls, 6) if calls else None,
                times=[tick_counts[name][t] for t in TIMES])
            del results[split][name]['loss']
        diff = [a-b for a,b in zip(joint['active'], joint['timing'])]
        rng = Random(8436000)
        boot = sorted(sum(rng.choices(diff, k=n)) for _ in range(4000))
        gains = {name: sum(joint['active'])-sum(joint[name])
                 for name in ('timing', 'fixed', 'random', 'oracle')}
        row = results[split]['active']
        good = row['calls'] >= 2*n*.60 and row['wrong']*20 <= row['calls']
        differences[split] = dict(gains=gains, active_only=diff.count(1), timing_only=diff.count(-1),
            interval_pairs=[boot[99], boot[3899]], coverage_error_pass=good)
        if split == 'test':
            differences[split]['posthoc_novel_preview'] = dict(
                n=sum(fresh), pairs={k:sum(v for v,ok in zip(row, fresh) if ok)
                                     for k,row in joint.items()})
            primary = good and gains['timing'] >= n*.1 and boot[99] > 0 and min(
                gains['fixed'], gains['random']) >= .15*n
    return dict(plan=LOCK, script=sha256(Path(__file__).read_bytes()).hexdigest(),
        inputs=hashes, collisions=repeats, n_parents={k:len(v) for k,v in PART.items()},
        training=list(training.values()), calibration=list(support.values()),
        results=results, contrasts=differences, primary=primary,
        stress=differences['hard']['coverage_error_pass'])


def demo(receipt):
    # Six separate teaching layouts. No scored examples or stored frames.
    layouts = []
    for seed in range(8434000, 8434006):
        rails, program, mount = world(seed)
        positions = [[row.index(1) for row in rail] for rail in rails]
        layouts.append([positions, program, mount])
    data = dict(layouts=layouts, training=receipt['training'], calibration=receipt['calibration'])
    return 'window.glimpseData = ' + json.dumps(data, separators=(',', ':')) + ';'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo', action='store_true', help='Export browser teaching layouts')
    args = parser.parse_args()
    result = build()
    print(demo(result) if args.demo else json.dumps(result, sort_keys=True, indent=2))
