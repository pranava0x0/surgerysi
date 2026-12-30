"""PV12. Decide when the ambiguous image arrives, on either side of a clear delivery."""
import hashlib
import json
import random

import paired_feedback as pf

pa = pf.pa
ROOT = pf.ROOT
PLAN = '8ebe5498a6652b1ac4c43f80204309265085a993b13085372cac7894ada62198'
BASES = dict(ring=30100000, ports=30110000)
N = 96
CASES = ('fixed', 'moving', 'clean', 'jump', 'copied', 'warp', 'both')
METHODS = ('latest', 'fit', 'prior', 'mid', 'stamp', 'row')
DELAYS = dict(early=1.49, late=1.51)


def prepare(frames, donor, side, case, sign):
    events, truth, offsets = [], [], []
    for k, f in enumerate(frames):
        obs = pa.observe(f)
        if k % 2 == side and 3 <= f['slot'] <= 7:
            x = obs.pop('x')
            truth.append(x)
            image, _, _ = pa.image_pair(f, 'single', 1)
            if case != 'clean':
                other = pa.observe(donor[k])['x'] if case == 'moving' else x+sign*6
                offsets.append(other-x)
                pixels = bytearray(image)
                y = image.index(max(image))//pa.WIDTH
                pixels[y*pa.WIDTH+pa.PAD+other] = max(image)+1
                image = bytes(pixels)
            y, peaks = pa.peaks(image)
            obs['peaks'] = [col for col, _ in peaks]
            if f['slot'] >= 4 and case in ('jump', 'copied', 'both'):
                obs['stamp'] += 2
                if case != 'jump':
                    obs['row'] = pa.clock(bytes(v+16 for v in f['strip']), y)
        events.append(dict(obs, index=k, arrival=f['delivered']))
    return events, truth, offsets


def interpolate(a, b, target, method):
    if method == 'mid' or b[method] <= a[method]:
        fraction = .5
    else:
        fraction = (target[method]-a[method])/(b[method]-a[method])
    return a['x']+(b['x']-a['x'])*max(0, min(1, fraction))


def track(events, delay, method, weights):
    history, calls = [], []
    for r in sorted(events, key=lambda e: e['arrival']+(delay if 'peaks' in e else 0)):
        if 'peaks' in r:
            if method in ('fit', 'prior'):
                past = history
                if method == 'prior':
                    past = sorted((h for h in history if h['index'] < r['index']),
                                  key=lambda h: h['index'])
                x = pf.forecast(past[-4:], r, 'fit', weights)
            else:
                clear = [h for h in history if h['side'] != r['side']]
                a, b = clear[-2:]
                x = b['x']
                if method != 'latest' and b['index'] > r['index']:
                    x = interpolate(a, b, r, method)
            choice = min(r['peaks'], key=lambda p: (abs(p-x), p))
            calls.append(choice)
            r = dict(r, x=choice)
        history.append(r)
    return calls


def path(kind, seed, weights):
    plain, warp, donor = pa.packets(kind, seed), pa.packets(kind, seed, True), pa.packets(kind, seed+100000)
    sign = random.Random(seed*100+99).choice((-1, 1))
    result = {}
    for side, name in enumerate('AB'):
        for case in CASES:
            frames = warp if case in ('warp', 'both') else plain
            events, truth, offsets = prepare(frames, donor, side, case, sign)
            absent = sum(x not in r['peaks'] for x, r in zip(truth, (e for e in events if 'peaks' in e)))
            scores = {}
            for schedule, delay in DELAYS.items():
                scores[schedule] = {m: [int(x == y) for x, y in zip(track(events, delay, m, weights), truth)]
                                    for m in METHODS}
            result[name+'/'+case] = dict(scores=scores, absent=absent, coincident=offsets.count(0))
    return result


def aggregate(paths, draws, contrasts):
    out = {k: sum(p[k] for p in paths) for k in ('absent', 'coincident')}
    for t in DELAYS:
        out[t] = {}
        for m in METHODS:
            seqs = [p['scores'][t][m] for p in paths]
            out[t][m] = dict(hits=sum(map(sum, seqs)), final=sum(s[-1] for s in seqs),
                             full=sum(all(s) for s in seqs))
    if contrasts:
        effects = {}
        for m, ref, t in [('fit', 'fit', 'early'), ('mid', 'mid', 'early'), ('mid', 'fit', 'late')]:
            diff = [20*(sum(p['scores']['late'][m])-sum(p['scores'][t][ref])) for p in paths]
            boot = sorted(sum(diff[i] for i in draw)/N for draw in draws)
            effects[m+'_'+t+'_'+ref] = [sum(diff)/N, boot[49], boot[1949]]
        out['effects'] = effects
    return out


def run():
    if hashlib.sha256((ROOT/'reports/paired-deadline-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV12 plan changed')
    w = pf.weights()
    rng = random.Random(1212)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results = {}
    for kind, base in BASES.items():
        paths = [path(kind, base+i, w) for i in range(N)]
        results[kind] = {k: aggregate([p[k] for p in paths], draws, k.endswith(('/fixed', '/moving')))
                         for k in paths[0]}
    return pa.scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=pf.MODEL, n=N, results=results))


if __name__ == '__main__':
    report = run()
    (ROOT/'reports/paired-deadline.json').write_text(json.dumps(report, indent=2)+'\n')
    payload = json.dumps(report, separators=(',', ':'))
    (ROOT/'docs/paired-deadline-data.js').write_text('const deadlineStudy = '+payload+';\n')
