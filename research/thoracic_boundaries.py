"""TB1: offline scoring audit on symbolic traces. No images or model inputs."""
import hashlib
import json
from fractions import Fraction
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'reports/thoracic-boundaries-plan.md'
PLAN_SHA = '6f6eaeeb4d5d1a689794602253d1726138a58a93adf340bba4a5e5a4743f0031'
REVISION = '8d534c52cc5f53fa4edd426377accb2ec3b4299d'
SOURCE_SHA = '301bc72b1d4e0457647a671242fdcb9b099a025ad000bd7a3b0cf08ca1d8bdb3'
WIDTHS = range(1, 13)
RADII = (0, 1, 3, 5)
POLICIES = ('strict', 'ordered', 'union', 'anchored')
FLANK = 12


def traces():
    """Yield family, width, switch, reference and prediction. No random samples."""
    a, c = 'A'*FLANK, 'C'*FLANK
    for w in WIDTHS:
        ref = a + 'B'*w + c
        for q in range(w+1):
            yield 'missing', w, q, ref, a + 'A'*q + 'C'*(w-q) + c
        yield 'perfect', w, None, ref, ref
        yield 'alien', w, None, ref, a + 'D'*w + c
        yield 'return', w, None, a + 'B'*w + a, a + 'A'*w + a
        left = (w-1)//2
        yield 'one_hit', w, None, ref, a + 'A'*left + 'B' + 'C'*(w-left-1) + c


def single_boundary(lag):
    if not 0 <= lag < FLANK:
        raise ValueError('Invalid lag')
    return 'A'*FLANK + 'C'*FLANK, 'A'*(FLANK+lag) + 'C'*(FLANK-lag)


def runs(trace):
    offset = 0
    for label, values in groupby(trace):
        end = offset + sum(1 for _ in values)
        yield label, offset, end
        offset = end


def score_trace(ref, raw, radius, policy):
    """Resolve each position from its covering transitions, using raw evidence only."""
    if (not ref or len(ref) != len(raw) or type(radius) is not int or radius < 0
            or policy not in POLICIES):
        raise ValueError('Invalid scoring configuration')
    if policy == 'strict' or not radius:
        return raw
    changes = [i for i in range(1, len(ref)) if ref[i-1] != ref[i]]
    out = list(raw)
    for label, start, end in runs(ref):
        if policy == 'anchored' and label not in raw[start:end]:
            continue
        for t in range(start, end):
            boundaries = [b for b in changes if t-radius < b <= t+radius]
            if policy == 'ordered':
                boundaries = boundaries[-1:]
            if any(raw[t] in (ref[b-1], ref[b]) for b in boundaries):
                out[t] = label
    return ''.join(out)


def metrics(ref, scored):
    """Single-trace fractions. Match same-label runs greedily at IoU >= 1/2."""
    truth, found = list(runs(ref)), list(runs(scored))
    free = list(truth)
    wrong = 0
    for label, start, end in found:
        wrong += ref[start:end] != label*(end-start)
        def overlap(run):
            name, a, b = run
            common = max(0, min(b, end)-max(a, start)) if name == label else 0
            return Fraction(common, max(b,end)-min(a,start))
        if free:
            best = max(free, key=overlap)
            if overlap(best) >= Fraction(1,2):
                free.remove(best)
    return {'errors': sum(a != b for a,b in zip(ref, scored)),
            'adc': str(Fraction(wrong, len(truth))),
            'f1_at_50': str(Fraction(2*(len(truth)-len(free)), len(truth)+len(found)))}


def summarize(radius, policy):
    matrix = {w: [] for w in WIDTHS}
    controls = {name: 0 for name in ('perfect', 'alien', 'return', 'one_hit')}
    full_f1 = 0
    for family, w, q, ref, raw in traces():
        scored = score_trace(ref, raw, radius, policy)
        if family == 'missing':
            matrix[w].append(scored.count('B'))
            full_f1 += metrics(ref, scored)['f1_at_50'] == '1'
        else:
            controls[family] += scored == ref
    gaps = [abs(row[q]-row[-1-q]) for row in matrix.values() for q in range(len(row)//2)]
    lags = []
    for lag in (radius, radius+1):
        ref, raw = single_boundary(lag)
        lags.append(score_trace(ref, raw, radius, policy) == ref)
    return dict(traces=sum(map(len, matrix.values())), distinct_pairs=len(gaps),
                unequal_pairs=sum(g > 0 for g in gaps), largest_gap=max(gaps),
                exact=sum(row.count(w) for w, row in matrix.items()),
                full_f1_at_50=full_f1, control_exact=controls, exact_at_radius_and_one_beyond=lags,
                credited_by_width_then_q=matrix)


def audit():
    if hashlib.sha256(PLAN.read_bytes()).hexdigest() != PLAN_SHA:
        raise ValueError('Design digest changed')
    examples = []
    for family, w, q, ref, raw in traces():
        if w == 4 and family == 'missing' and q in (0, 4):
            examples.append(dict(width=w, q=q, scores={
                p: metrics(ref, score_trace(ref, raw, 5, p)) for p in POLICIES}))
    return dict(study='TB1', scope='Invented symbols only. No model predictions or data.',
                plan_sha256=PLAN_SHA, code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                evaluator='https://github.com/RascalGdd/LungRes80/blob/'+REVISION+'/evaluation_lungreco.py',
                evaluator_sha256=SOURCE_SHA, examples_radius_5=examples,
                results={r: {p:summarize(r,p) for p in POLICIES} for r in RADII})


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
