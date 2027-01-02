"""Three registration spots, with or without a separate center support."""
from hashlib import sha256

import numpy as np

import active_view as a
import rim_visibility as r

FAULTS = ('stable', 'add', 'cancel', 'center', 'rig')
SCENES = ('shift', 'mixed', 'gradient')


def charts(field, seed, fault, sign):
    # Same noise array and dropout across registrations. At most 6 px
    # total shift, so the three reader windows cannot overlap.
    delta = 3*sign
    offset = dict(stable=0, add=delta, cancel=-delta, center=0, rig=delta)[fault]
    common = a.pattern(field, seed, offset)
    middle = a.pattern(field, seed, delta if fault in ('center', 'rig') else 0)
    split = common.copy()
    split[:, 36:57] = middle[:, 36:57]
    return common, split


def trial(layout, case, seed, matcher, weights):
    src, targets, _, visible, truth = a.capture(layout, case, seed)
    q = layout[0]
    model, cut = matcher
    d, score, features = a.first_pass(src, targets[0], q, model, cut)
    choice = a.select(features, weights)[1]
    states, _, _ = a.observe(layout, case, seed, matcher, weights)
    sign = int(np.random.default_rng(seed+700000).choice([-1, 1]))
    field = sign*(np.rint((np.arange(112)-56)/10).astype(int).clip(-3, 3)
                  if case == 'gradient' else np.full(112, 3))
    rows = {}
    for fault in FAULTS:
        results = []
        for image in charts(field, seed, fault, sign):
            if choice:
                bias = a.correction(a.read_pattern(image), q[0])
                pred = np.zeros_like(d) if bias is None else np.where(score >= cut, d-bias, 0)
                results.append(a.assess(pred, visible[0], truth))
            else:
                results.append(states[1])
        if fault == 'stable':
            assert np.array_equal(results[0], states[choice+1])
        before, after = results
        rows[fault] = dict(chart=choice,
                           common_hits=int((before == 1).sum()), split_hits=int((after == 1).sum()),
                           common_errors=int((before >= 2).sum()), split_errors=int((after >= 2).sum()),
                           corrected=int(((before >= 2) & (after == 1)).sum()),
                           suppressed=int(((before >= 2) & (after == 0)).sum()),
                           new=int(((before < 2) & (after >= 2)).sum()),
                           lost=int(((before == 1) & (after != 1)).sum()))
        for tag, out in zip(('common', 'split'), results):
            base = states[0]
            rows[fault][tag+'_corrected'] = int(((base >= 2) & (out == 1)).sum())
            rows[fault][tag+'_suppressed'] = int(((base >= 2) & (out == 0)).sum())
            rows[fault][tag+'_new'] = int(((base < 2) & (out >= 2)).sum())
            rows[fault][tag+'_unsupported'] = int((out == 3).sum())
    return rows


def run():
    matcher = r.fit()
    weights = a.fit(matcher)
    result = dict(protocol=sha256((r.REPORT/'active-anchor-plan.md').read_bytes()).hexdigest(),
                  scenes={})
    for k, kind in enumerate(r.KINDS):
        cases = {}
        for case in SCENES:
            rows = [trial(r.scene(kind, seed), case, seed, matcher, weights)
                    for seed in range(833000+k*10000, 833032+k*10000)]
            cases[case] = {fault: {key: sum(row[fault][key] for row in rows)
                                   for key in rows[0][fault]} for fault in FAULTS}
        result['scenes'][kind] = cases
    return result


if __name__ == '__main__':
    (r.REPORT/'active-anchor.json').write_text(r.encode(run())+'\n')
