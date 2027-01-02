"""PV24. Couple causal peak selection to retrospective optical switch timing."""
import hashlib
import json
import random

import paired_feedback as pf
import paired_onset as po

ROOT = po.ROOT
PLAN = 'b151688adf437000e13451e725a8e323c6bf0f2a609c4dcac0edb0cfe80d5072'
N = 96
BASES = dict(ring=42100000, ports=42110000)
CASES = ('both', 'target', 'copy', 'off', 'warp', 'warp_copy', 'step', 'shared', 'glare', 'half')
METHODS = ('bright', 'nearest', 'ridge', 'select', 'known')
CONTRASTS = [(c, a, c, b, field) for c, field in [('both', 'hit'), ('copy', 'false')]
             for a, b in [('ridge', 'nearest'), ('select', 'ridge')]] + [
                 (c, 'ridge', 'both', 'ridge', 'hit') for c in ('warp', 'step', 'shared', 'glare', 'half')]


def observe(frames, rates, seed, warp):
    direction = random.Random(seed*100+99).choice((-1, 1))
    observations, labels = [], []
    for i, (t, images, _) in enumerate(frames):
        image = images[warp]
        y, x = divmod(image.index(max(image)), pf.pa.scan.W)
        dx = direction*6 if i >= 6 else 0
        raster, _, _ = pf.pa.image_pair(dict(image=image, slot=i//2, stamp=t, strip=b''),
                                        'glare' if dx else 'single', direction)
        row, choices = pf.pa.peaks(raster)
        if row != y or {col for col, _ in choices} != {x, x+dx}:
            raise ValueError('Unexpected candidate set')
        shift = (row-pf.pa.scan.MID)*rates[i%2]/pf.pa.scan.MID
        observations.append(dict(center=t, shift=shift, peaks=choices))
        labels.append(x)
    return observations, labels


def receive(observations, inputs, case):
    _, _, sign, noise = inputs
    packets = []
    for i, obs in enumerate(observations):
        jump = sign if i >= 8 and (case == 'shared' or (case == 'step' and i%2)) else 0
        packets.append(dict(row=obs['center']+obs['shift']+noise[i][0]+jump, peaks=obs['peaks']))
    return packets


def track(packets, method, weights):
    history, choices = [], []
    for p in packets:
        peaks = p['peaks']
        keep = True
        if len(peaks) == 1 or method == 'bright':
            x = max(peaks, key=lambda pair: pair[1])[0]
        else:
            prediction = (history[-1]['x'] if method == 'nearest'
                          else pf.forecast(history[-4:], p, 'fit', weights))
            distances = sorted((abs(col-prediction), col) for col, _ in peaks)
            x = distances[0][1]
            if method == 'select':
                keep = distances[1][0]-distances[0][0] >= 2
        history.append(dict(row=p['row'], x=x))
        choices.append((x, keep))
    return choices


def score(kind, inputs, copy_offset, case, observations, labels, packets, picks, demo):
    command, transit, _, noise = inputs
    target = None if case in ('off', 'copy', 'warp_copy') else command
    copy = None if case in ('target', 'off') else command+copy_offset
    delay = transit if kind == 'ports' else 0
    samples, calls, used = [], [], []
    for i, (x, keep) in enumerate(picks):
        obs = observations[i]
        correct = x == labels[i]
        source = target if correct else copy
        gain = .5 if case == 'half' and not correct else 1
        use = keep and not (case == 'glare' and 6 <= i < 12)
        values = None
        if use:
            t = obs['center']+obs['shift']
            values = [24+err if source is None else po.exposure(t, source+j*delay, gain, err)
                      for j, err in zip((1, 3), noise[i][1:])]
        samples.append(dict(side=i%2, stamp=packets[i]['row']-obs['shift'],
                            shift=obs['shift'], values=values))
        if i >= 6:
            calls.append(int(correct))
            used.append(int(use))
    interval = po.read(samples, 'joint')
    timing = po.score(interval, target)
    if demo is not None:
        demo.update(target=target, copy=copy, bounds=interval, used=used,
                    peaks=[[col for col, _ in p['peaks']] for p in packets[6:]],
                    labels=labels[6:], selected=[x for x, _ in picks[6:]])
    return dict(correct=sum(calls), used=sum(used), perfect=int(all(calls)),
                issued=timing['issued'], inside=timing['inside'], hit=timing['hit'],
                false=int(interval is not None and target is None), copy_hit=po.score(interval, copy)['hit'])


def path(kind, seed, weights, examples=None):
    rates = po.du.speeds(seed)
    frames = po.du.pv.render(kind, seed, rates)
    inputs = po.source(seed)
    copy_offset = random.Random(seed*100+72).choice((-1, 1))*2.5
    scenes = [observe(frames, rates, seed, warp) for warp in (False, True)]
    rows = {}
    for case in CASES:
        observations, labels = scenes[case in ('warp', 'warp_copy')]
        packets = receive(observations, inputs, case)
        for method in METHODS:
            key = case+'/'+method
            picks = ([(x, True) for x in labels] if method == 'known'
                     else track(packets, method, weights))
            demo = examples.setdefault(key, {}) if examples is not None else None
            rows[key] = score(kind, inputs, copy_offset, case, observations, labels, packets, picks, demo)
    return rows


def aggregate(paths, draws):
    table, effects = {}, {}
    for key, row in paths[0].items():
        table[key] = {m: sum(p[key][m] for p in paths) for m in row}
    for case, method, control, baseline, field in CONTRASTS:
        delta = [100*(p[case+'/'+method][field]-p[control+'/'+baseline][field]) for p in paths]
        boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
        effects[case+'/'+method] = [sum(delta)/N, boot[49], boot[1949]]
    return dict(table=table, effects=effects)


def run():
    if hashlib.sha256((ROOT/'reports/paired-attribution-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV24 design changed')
    weights = pf.weights()
    rng = random.Random(2424)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results, examples, indices = {}, {}, {}
    for kind, base in BASES.items():
        paths = [path(kind, base+i, weights) for i in range(N)]
        results[kind] = aggregate(paths, draws)
        index = next((i for i, p in enumerate(paths) if not p['both/ridge']['perfect']), 0)
        indices[kind] = index
        examples[kind] = {}
        path(kind, base+index, weights, examples[kind])
    return pf.pa.scan.pv.rounded(dict(n=N, plan_sha256=PLAN, tracker_sha256=pf.MODEL,
                                      contrasts=CONTRASTS, results=results, examples=examples, indices=indices))


if __name__ == '__main__':
    data = json.dumps(run(), separators=(',', ':'))
    (ROOT/'reports/paired-attribution.json').write_text(data+'\n')
    (ROOT/'docs/paired-attribution-data.js').write_text('const attributionStudy = '+data+';\n')
