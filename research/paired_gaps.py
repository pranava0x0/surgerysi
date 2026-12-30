"""PV13. Isolate gap direction on matched histories and in closed-loop tracking."""
import hashlib
import json
import random

import paired_deadline as pd

ROOT = pd.ROOT
PLAN = 'c568bda32a17a976eea3a63558e0daaa3185c46d1dcafcbb0c044f5b5b4746e7'
BASES = dict(ring=31100000, ports=31110000)
N = 96
CASES = ('fixed', 'clean', 'jump', 'copied', 'warp', 'both')
GAPS = ('fit', 'horizon', 'past', 'both', 'absolute', 'signed')
OTHERS = ('latest', 'row', 'prior', 'switch')
PAIRS = [('shared/both', 'shared/fit'), ('own/both', 'own/fit'),
         ('shared/signed', 'shared/absolute'), ('own/switch', 'own/prior')]


def queue(events, seed, schedule):
    rng = random.Random(seed*100+98)
    times = []
    for e in events:
        delay = 0
        if schedule == 'jitter':
            delay = rng.uniform(0, .8)+1.5*('peaks' in e)
        elif 'peaks' in e:
            delay = pd.DELAYS[schedule]
        times.append(dict(e, delivered=e['arrival']+delay))
    return sorted(times, key=lambda e: e['delivered'])


def gap(dt, mode, horizon):
    magnitude = pd.pa.gap(abs(dt) if mode in ('absolute', 'signed') else dt)
    flip = mode in ('both', 'signed') or mode == ('horizon' if horizon else 'past')
    return -magnitude if dt < 0 and flip else magnitude


def predict(prior, target, mode, weights):
    h = gap(target['row']-prior[-1]['row'], mode, True)
    steps = [(b['x']-a['x'])*h/gap(b['row']-a['row'], mode, False)
             for a, b in zip(prior, prior[1:])]
    inputs = steps+[v*h for v in steps]
    return prior[-1]['x']+weights[0]+sum(a*b for a, b in zip(inputs, weights[1:]))


def other(history, target, method, weights):
    a, b = [e for e in history if e['side'] != target['side']][-2:]
    if method == 'latest':
        return b['x']
    if method in ('switch', 'row') and b['index'] > target['index']:
        return pd.interpolate(a, b, target, 'row')
    if method == 'row':
        return b['x']
    earlier = sorted((e for e in history if e['index'] < target['index']), key=lambda e: e['index'])
    return pd.pf.forecast(earlier[-4:], target, 'fit', weights)


def play(packets, weights):
    """No labels in the replay. Shared variants never update the reference state."""
    history = {m: [] for m in GAPS+OTHERS}
    choices = {'own/'+m: [] for m in history}
    choices.update({'shared/'+m: [] for m in GAPS})
    later = negative = 0
    for r in packets:
        if 'peaks' not in r:
            for past in history.values():
                past.append(r)
            continue
        ref = history['fit'][-4:]
        later += any(e['index'] > r['index'] for e in ref)
        negative += r['row'] < ref[-1]['row']

        def pick(x):
            return min(r['peaks'], key=lambda p: (abs(p-x), p))

        for m in GAPS:
            choices['shared/'+m].append(pick(predict(ref, r, m, weights)))
        for m, past in history.items():
            x = predict(past[-4:], r, m, weights) if m in GAPS else other(past, r, m, weights)
            col = pick(x)
            past.append(dict(r, x=col))
            choices['own/'+m].append(col)
    return choices, later, negative


def path(kind, seed, weights):
    frames = {warp: pd.pa.packets(kind, seed, warp) for warp in (False, True)}
    sign = random.Random(seed*100+99).choice((-1, 1))
    result = {}
    for side, name in enumerate('AB'):
        for case in CASES:
            images = frames[case in ('warp', 'both')]
            events, labels, _ = pd.prepare(images, None, side, case, sign)
            for schedule in (('jitter', 'early', 'late') if case == 'fixed' else ('jitter',)):
                calls, later, negative = play(queue(events, seed, schedule), weights)
                scores = {m: [int(a == b) for a, b in zip(cols, labels)] for m, cols in calls.items()}
                result[name+'/'+case+'/'+schedule] = dict(later=later, negative=negative, scores=scores)
    return result


def aggregate(rows, draws):
    stats = {k: sum(r[k] for r in rows) for k in ('later', 'negative')}
    seqs = [r['scores'] for r in rows]
    baseline = [x for s in seqs for x in s['own/fit']]
    counts = stats['counts'] = {}
    for m in seqs[0]:
        seq = [x for s in seqs for x in s[m]]
        counts[m] = dict(hits=sum(seq), gained=sum(a > b for a, b in zip(seq, baseline)),
                         lost=sum(a < b for a, b in zip(seq, baseline)))
    if draws:
        effects = stats['effects'] = {}
        for a, b in PAIRS:
            delta = [20*(sum(s[a])-sum(s[b])) for s in seqs]
            boot = sorted(sum(delta[i] for i in draw)/N for draw in draws)
            effects[a+'-'+b] = [sum(delta)/N, boot[49], boot[1949]]
    return stats


def run():
    if hashlib.sha256((ROOT/'reports/paired-gaps-plan.md').read_bytes()).hexdigest() != PLAN:
        raise ValueError('PV13 design changed')
    weights = pd.pf.weights()
    rng = random.Random(1313)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    results = {}
    for kind, base in BASES.items():
        paths = [path(kind, base+i, weights) for i in range(N)]
        results[kind] = {k: aggregate([p[k] for p in paths], draws if k.endswith('/fixed/jitter') else None)
                         for k in paths[0]}
    return pd.pa.scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=pd.pf.MODEL, n=N, results=results))


if __name__ == '__main__':
    report = run()
    (ROOT/'reports/paired-gaps.json').write_text(json.dumps(report, indent=2)+'\n')
    payload = json.dumps(report, separators=(',', ':'))
    (ROOT/'docs/paired-gaps-data.js').write_text('const gapStudy = '+payload+';\n')
