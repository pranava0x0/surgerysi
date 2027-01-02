"""Matched worlds where the calibration frame can also be identical."""
from hashlib import sha256

import numpy as np

import active_view as a
import rim_visibility as r

MOUNTS = ('common', 'ends', 'single')
CASES = ('shift', 'twin', 'rig', 'gradient')


def median_bias(reading, x):
    if reading is None or np.diff(np.sort(reading)).min() > 1:
        return None
    return np.full_like(x, int(np.rint(np.median(reading))))


def isolate(clean, displaced, mount, index):
    if mount == 'common':
        return displaced
    result = clean.copy()
    indices = (0, 2) if mount == 'ends' else (index,)
    for i in indices:
        col = a.MARKS[i]
        result[:, col-20:col+1] = displaced[:, col-20:col+1]
    return result


def trial(layout, seed, matcher, weights):
    # 'rig' uses the same true depth change as 'twin' with every mount slipping.
    q = layout[0]
    shift, twin, gradient = (a.capture(layout, c, seed) for c in ('shift', 'twin', 'gradient'))
    sign = int(twin[4][0]-shift[4][0])
    moved = a.pattern(np.zeros(112, int), seed, sign)
    assert abs(sign) == 3 and np.all(twin[4]-shift[4] == sign)
    assert all(np.array_equal(shift[i], twin[i]) for i in (0, 1, 3))
    assert np.array_equal(shift[2], moved)
    outcomes = {}
    for case, scene in zip(CASES, (shift, twin, twin, gradient)):
        src, targets, chart, visible, truth = scene
        model, cut = matcher
        d, score, features = a.first_pass(src, targets[0], q, model, cut)
        use_chart = a.select(features, weights)[1]
        states, choices, info = a.observe(layout, 'twin' if case == 'rig' else case,
                                          seed, matcher, weights)
        assert use_chart == choices[4]
        for mount in MOUNTS:
            image = chart
            if case == 'twin':
                image = isolate(chart, moved, mount, seed % 3)
            elif case == 'rig':
                image = moved
            for rule, correct in [('line', a.correction), ('median', median_bias)]:
                if use_chart:
                    bias = correct(a.read_pattern(image), q[0])
                    pred = np.zeros_like(d) if bias is None else np.where(score >= cut, (d-bias).clip(0), 0)
                    out = a.assess(pred, visible[0], truth)
                else:
                    pred, out = info['estimates'][1], states[1]
                key = (case, mount, rule)
                if case == 'shift' and mount == 'common' and rule == 'line':
                    original = pred
                if case == 'twin' and mount == 'common' and rule == 'line':
                    assert np.array_equal(pred, original)
                outcomes[key] = out, use_chart

    rows = {}
    for (case, mount, rule), (out, choice) in outcomes.items():
        base = outcomes[case, 'common', 'line'][0]
        partner, partner_choice = outcomes['shift', mount, rule]
        if case in ('twin', 'rig'):
            assert choice == partner_choice
        paired = (partner == 1) & (out == 1)
        if case == 'rig' or (case == 'twin' and mount == 'common'):
            assert not paired.any()
            assert np.array_equal(partner == 0, out == 0)
        rows[case, mount, rule] = dict(
            charts=choice, hits=int((out == 1).sum()), misses=int((out == 2).sum()),
            unsupported=int((out == 3).sum()), held=int((out == 0).sum()),
            corrected=int(((base >= 2) & (out == 1)).sum()),
            suppressed=int(((base >= 2) & (out == 0)).sum()),
            new=int(((base < 2) & (out >= 2)).sum()),
            lost=int(((base == 1) & (out != 1)).sum()))
        if case in ('twin', 'rig'):
            rows[case, mount, rule]['both_hit'] = int(paired.sum())
    return rows


def run():
    matcher = r.fit()
    weights = a.fit(matcher)
    result = dict(protocol=sha256((r.REPORT/'active-twins-plan.md').read_bytes()).hexdigest(),
                  scenes={})
    for k, kind in enumerate(r.KINDS):
        start = 834000+10000*k
        trials = [trial(r.scene(kind, seed), seed, matcher, weights)
                  for seed in range(start, start+32)]
        cases = result['scenes'][kind] = {}
        for key, row in trials[0].items():
            case, mount, rule = key
            cases.setdefault(case, {}).setdefault(mount, {})[rule] = {
                f: sum(t[key][f] for t in trials) for f in row}
    return result


if __name__ == '__main__':
    (r.REPORT/'active-twins.json').write_text(r.encode(run())+'\n')
