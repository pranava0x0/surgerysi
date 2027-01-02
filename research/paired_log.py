"""PV3. Compare hidden clock changes, stale signals and independent exposure logs."""
import hashlib
import json
import math
import random
import statistics as st

import paired_signal as ps
import paired_view as pv

ROOT = pv.ROOT
PLAN = '88f6be679750177be7aabd63a4f9c48d5ec2753b13d71f8bcc8c2a21a102cef8'
BASES = {'ring': 20800000, 'ports': 20810000}
N = 96
STARTS = range(3, 8)
TICKS = range(8, 32)
DELAYS = ('none', 'same', 'separate')
SCENES = ('clean', 'shared', 'stationary', 'glare', 'dim')
CLOCKS = ('recorded', 'pulse', 'log', 'stale', 'known')


def step(times, onset, jump):
    return [t + (jump if i >= onset else 0) for i, t in enumerate(times)]


def fit(stamps, cost):
    """Use only the received stamps and the loss for the channel under test."""
    candidates = [stamps]
    for onset in STARTS:
        for d in (-2, 2):
            times = step(stamps, onset, -d)
            if all(a < b for a, b in zip(times, times[1:])):
                candidates.append(times)
    scores = [cost(t) for t in candidates]
    best = min(scores)
    tie = scores.count(best) > 1
    return dict(times=stamps if tie else candidates[scores.index(best)], tie=tie)


def read(stamps, ref, words, log, stale):
    def pulse_loss(times):
        return sum(bin(ref[t] ^ word).count('1') for t, word in zip(times, words))

    def logger(observed):
        return fit(stamps, lambda times: sum(abs(t-x) for t, x in zip(times, observed)
                                             if x is not None))

    return dict(recorded=dict(times=stamps, tie=False), pulse=fit(stamps, pulse_loss),
                log=logger(log), stale=logger(stale))


def acquisition(seed):
    r = ps.stream(seed, 0)
    times = [4]
    for _ in range(10):
        times.append(times[-1]+r.choice((3, 4, 5)))
    onset, other = r.choice(STARTS), r.choice(STARTS)
    ref = [r.randrange(8) for _ in range(64)]
    flips = [sum(1 << j for j in range(3) if r.random() < .15) for _ in times]
    jitter = [None if r.random() < .2 else r.choices((-1, 0, 1), (15, 70, 15))[0]
              for _ in times]

    def log(source):
        return [None if e is None else t+e for t, e in zip(source, jitter)]

    traces = {}
    for delay, start in zip(DELAYS, (len(times), onset, other)):
        received = step(times, start, -2)
        words = [ref[t] ^ mask for t, mask in zip(received, flips)]
        for jump in ps.JUMPS:
            stamps = step(times, onset, jump)
            clocks = read(stamps, ref, words, log(times), log(received))
            traces[f'{jump}/{delay}'] = dict(words=words, stale=log(received), clocks=clocks)
    return dict(seed=seed, times=times, ref=ref, log=log(times), traces=traces,
                onset=onset, other=other)


def frames(kind, seed, times):
    flash = ps.stream(seed, 2).randint(3, 6)
    scenes = {k: [] for k in SCENES}
    for i, tick in enumerate(times):
        clean, rail = ps.render(kind, seed, tick, False, False)
        bent, moving = ps.render(kind, seed, tick, True, False)
        bright = dim = clean
        if i == flash:
            bright, _ = ps.render(kind, seed, tick, False, True)
            dim = bytes(max(c, b-15) for c, b in zip(clean, bright))
        for name, pair in zip(SCENES, ((clean, rail), (bent, moving), (bent, rail),
                                      (bright, rail), (dim, rail))):
            scenes[name].append(pair)
    return scenes


def score(points, clock, truth, method='local'):
    errors = []
    kept = []
    for tick, label in zip(TICKS, truth):
        xy, saturated, _ = ps.estimate(points, clock, tick, method)
        errors.append(math.dist(xy, label))
        if not saturated:
            kept.append(errors[-1])
    return dict(error=sum(errors)/len(errors), kept=len(kept), misses=sum(x > 2 for x in kept))


def parent(kind, seed, demo=None):
    capture = acquisition(seed)
    times = capture['times']
    truth = [pv.shape(kind, seed, t)[0] for t in TICKS]
    scenes = frames(kind, seed, times)
    points = {k: list(map(ps.observe, frameset)) for k, frameset in scenes.items()}
    if demo is not None:
        demo.update(capture, truth=truth, points=points)
    # Different timing channels often return the same time vector.
    cache = {}
    results = {}
    for key, trace in capture['traces'].items():
        timings = {}
        for name, clock in trace['clocks'].items():
            estimates = clock['times']
            timings[name] = dict(exact=estimates == times, tie=clock['tie'],
                                 mae=sum(abs(a-b) for a, b in zip(estimates, times))/len(times))
        clocks = {k: v['times'] for k, v in trace['clocks'].items()}
        clocks['known'] = times
        spatial = {}
        for scene, obs in points.items():
            values = spatial[scene] = {}
            for method, ticks in dict(**clocks, raw=times).items():
                reader = 'raw' if method == 'raw' else 'local'
                index = (scene, reader, tuple(ticks))
                if index not in cache:
                    cache[index] = score(obs, ticks, truth, reader)
                values[method] = cache[index]
        results[key] = dict(timing=timings, spatial=spatial)
    return results


def mean(rows, key):
    return st.mean(x[key] for x in rows)


def summarize(rows):
    timing, errors = {}, {}
    for name in CLOCKS[:-1]:
        scores = [p['timing'][name] for p in rows]
        timing[name] = dict(exact=sum(x['exact'] for x in scores),
                            ties=sum(x['tie'] for x in scores), mae=mean(scores, 'mae'))
    for scene in SCENES:
        errors[scene] = {name: mean([p['spatial'][scene][name] for p in rows], 'error')
                         for name in (*CLOCKS, 'raw')}
    return dict(timing=timing, errors=errors)


def interval(diff):
    r = random.Random(2083)
    n = len(diff)
    draws = sorted(sum(r.choices(diff, k=n))/n for _ in range(2000))
    return [st.mean(diff), draws[49], draws[1949]]


def run():
    results, demos = {}, {}
    for kind, base in BASES.items():
        demo = demos[kind] = {}
        parents = [parent(kind, base+i, demo if not i else None) for i in range(N)]
        tests = {key: summarize([p[key] for p in parents]) for key in parents[0]}
        spatial = [p['0/none']['spatial'] for p in parents]
        coverage = {s: {k: sum(x[s]['known'][k] for x in spatial) for k in ('kept', 'misses')}
                    for s in SCENES}
        effects = {}
        for key, method in [('2/none', 'pulse'), ('0/same', 'pulse'),
                            ('-2/same', 'pulse'), ('0/same', 'stale')]:
            rows = [p[key]['spatial']['clean'] for p in parents]
            effects[key+'/'+method] = interval([x[method]['error']-x['log']['error'] for x in rows])
        for s in ('shared', 'stationary'):
            effects[s] = interval([x[s]['raw']['error']-x[s]['known']['error'] for x in spatial])
        effects['misses'] = interval([x['dim']['known']['misses']-x['glare']['known']['misses']
                                      for x in spatial])
        results[kind] = dict(tests=tests, coverage=coverage, effects=effects)
    return pv.rounded(dict(plan_sha256=PLAN, parents=N, queries=N*len(TICKS), results=results)), pv.rounded(demos)


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-log-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV3 design changed')
    report, demos = run()
    (ROOT/'reports/paired-log.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-log-data.js').write_text('const exposureStudy = '+data+';\n')
