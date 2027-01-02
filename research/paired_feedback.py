"""PV11. Replay the same camera packets after replacing one memory entry."""
import hashlib
import json
import random
from statistics import mean

import paired_arrival as pa

ROOT = pa.ROOT
PLAN = 'c7a1fe6e6d7f88ed61fc9bdff38f15bd63008fd9689ce8463d2a45757fe65ccb'
MODEL = '80b22e8afbd77f90e6da0348e464d29fc575a1fe7bcd23cc12e4bc52327be0af'
BASES = dict(ring=29800000, ports=29810000)
N = 96
SCHEDULES = ('prompt', 'late', 'reordered', 'missing')
CASES = ('fixed', 'alternate', 'clear', 'jump', 'copied', 'warp', 'both')
READERS = ('nearest', 'stamp', 'row', 'fit', 'oracle')
STARTS = ('original', 'copy')


def weights():
    data = (ROOT/'reports/paired-arrival.json').read_bytes()
    if hashlib.sha256(data).hexdigest() != MODEL:
        raise ValueError('PV10 result changed')
    return json.loads(data)['weights']['fit']


def observations(frames, case, sign):
    records = []
    labels = []
    for f in frames:
        i = f['slot']
        if not f['side'] or i < 3:
            o = pa.observe(f)
        else:
            test = 'glare'
            if case == 'clear' and i == 5:
                test = 'single'
            if i >= 4 and case in ('jump', 'copied', 'both'):
                test = case
            direction = -sign if case == 'alternate' and (i-3) % 2 else sign
            image, stamp, strip = pa.image_pair(f, test, direction)
            y, peaks = pa.peaks(image)
            o = dict(slot=i, side=1, row=pa.clock(strip, y), stamp=stamp,
                     peaks=[x for x, v in peaks])
            labels.append(pa.observe(f)['x'])
        records.append(dict(**o, delivered=f['delivered']))
    return records, labels


def deliver(records, schedule):
    queue = []
    for r in records:
        affected = r['side'] == 0 and r['slot'] >= 3
        if affected and schedule == 'missing':
            continue
        delay = 2 if affected and schedule in ('late', 'reordered') else 0
        queue.append(dict(r, delivered=r['delivered']+delay))
    return sorted(queue, key=lambda r: r['delivered'])


def forecast(history, now, reader, w):
    a, b = history[-2:]
    if reader == 'nearest':
        return b['x']
    if reader in ('stamp', 'row'):
        return b['x']+(b['x']-a['x'])*pa.gap(now[reader]-b[reader])/pa.gap(b[reader]-a[reader])
    return b['x']+w[0]+sum(x*y for x, y in zip(pa.inputs(history, now['row']), w[1:]))


def track(queue, reorder, reader, w, *, initial=None, corrections=None):
    """Only the seeded and oracle experiments take externally supplied columns."""
    history, calls = [], []
    for r in queue:
        if 'peaks' in r:
            if initial is not None and not calls:
                choice = initial
            else:
                x = forecast(history[-4:], r, reader, w)
                choice = min(r['peaks'], key=lambda p: (abs(p-x), p))
            stored = choice if corrections is None else corrections[len(calls)]
            calls.append(choice)
            r = dict(r, x=stored)
        history.append(r)
        if reorder:
            history.sort(key=lambda o: (o['slot'], o['side']))
    return calls


def evaluate(records, labels, schedule, w, demo=None):
    queue = deliver(records, schedule)
    reorder = schedule == 'reordered'
    calls = {m: track(queue, reorder, m, w, corrections=labels if m == 'oracle' else None)
             for m in READERS}
    choices = [r['peaks'] for r in queue if 'peaks' in r]
    copy = next(x for x in choices[0] if x != labels[0])
    for name, x in zip(STARTS, (labels[0], copy)):
        calls[name] = track(queue, reorder, 'fit', w, initial=x)
    if demo is not None:
        demo.update(labels=labels, choices=choices, calls=calls)
    return {m: [int(x == y) for x, y in zip(seq, labels)] for m, seq in calls.items()}


def layout(kind, seed, w, demo=None):
    frames = [pa.packets(kind, seed, warp) for warp in (False, True)]
    sign = random.Random(seed*100+99).choice((-1, 1))
    scores = {}
    for case in CASES:
        obs, labels = observations(frames[case in ('warp', 'both')], case, sign)
        for schedule in SCHEDULES:
            key = schedule+'/'+case
            example = {} if demo is not None else None
            scores[key] = evaluate(obs, labels, schedule, w, example)
            if demo is not None:
                demo[key] = example
    return scores


def cell(paths):
    result = {}
    for reader in READERS+STARTS:
        seqs = [p[reader][int(reader in STARTS):] for p in paths]
        result[reader] = dict(first=sum(s[0] for s in seqs), last=sum(s[-1] for s in seqs),
                              all=sum(all(s) for s in seqs), errors=sum(s.count(0) for s in seqs))
    first = [0]*6
    relapse = differs = final_loss = final_win = 0
    for p in paths:
        a, b = p['original'][1:], p['copy'][1:]
        differs += a != b
        final_loss += a[-1] > b[-1]
        final_win += a[-1] < b[-1]
        j = b.index(1) if any(b) else 5
        first[j] += 1
        relapse += 0 in b[j+1:]
    result['paired'] = dict(differ=differs, final_loss=final_loss, final_win=final_win,
                            final_differ=final_loss+final_win, first_return=first, relapse=relapse)
    return result


def summarize(rows):
    table = {k: cell([r[k] for r in rows]) for k in rows[0]}
    rng = random.Random(1109)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]
    effects = {}

    def contrast(name, score, scale=100):
        delta = [scale*score(r) for r in rows]
        boot = sorted(sum(delta[i] for i in indices)/N for indices in draws)
        effects[name] = [mean(delta), boot[49], boot[1949]]

    def extra(r, key):
        return sum(r[key]['original'][1:])-sum(r[key]['copy'][1:])

    for s in SCHEDULES:
        k = s+'/fixed'
        contrast(s+'_extra', lambda r: extra(r, k), 1)
        contrast(s+'_oracle', lambda r: sum(r[k]['oracle'])-sum(r[k]['fit']), 1)
        contrast(s+'_nearest', lambda r: r[k]['fit'][-1]-r[k]['nearest'][-1])
    for a, b in [('prompt', 'late'), ('reordered', 'late'), ('reordered', 'missing')]:
        contrast(a+'_'+b, lambda r: r[a+'/fixed']['fit'][-1]-r[b+'/fixed']['fit'][-1])
    for case in ('alternate', 'clear'):
        contrast(case, lambda r: extra(r, 'reordered/fixed')-extra(r, 'reordered/'+case), 1)
    contrast('clear_final', lambda r: r['reordered/clear']['copy'][-1]-r['reordered/fixed']['copy'][-1])
    for case, m in [('warp', 'fit'), ('copied', 'fit'), ('jump', 'stamp')]:
        contrast(case, lambda r: r['prompt/fixed'][m][-1]-r['prompt/'+case][m][-1])
    return dict(table=table, effects=effects)


def run():
    w = weights()
    results, demos = {}, {}
    for kind, base in BASES.items():
        examples = demos[kind] = {}
        results[kind] = summarize([layout(kind, base+i, w, examples if not i else None) for i in range(N)])
    return pa.scan.pv.rounded(dict(plan_sha256=PLAN, model_sha256=MODEL, n=N, results=results)), demos


if __name__ == '__main__':
    if hashlib.sha256((ROOT/'reports/paired-feedback-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('PV11 design changed')
    report, demos = run()
    (ROOT/'reports/paired-feedback.json').write_text(json.dumps(report, indent=2)+'\n')
    data = json.dumps(dict(**report, demos=demos), separators=(',', ':'))
    (ROOT/'docs/paired-feedback-data.js').write_text('const feedbackStudy = '+data+';\n')
