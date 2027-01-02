"""When a biased stereo pair can still recover relative depth."""
from hashlib import sha256

import numpy as np

import rim_visibility as r

CASES = ('clear', 'shared', 'both', 'weak', 'gradient')
RULES = ('patch', 'selected', 'margin')


def gradient(layout):
    """Spatially varying disparity bias. Resolve collisions by physical depth."""
    q, d, texture, noise, _ = layout
    source, _, _, truth = r.render(layout, 'clear')
    shift = np.rint((r.X-56)/10).astype(int).clip(-3, 3)
    targets, visible = [], []
    x, y = q
    for i, sign in enumerate((-1, 1)):
        col = r.X+sign*(d+shift)
        valid = (col >= 0) & (col < d.shape[1])
        # Equal-depth collisions go to the rightmost source pixel.
        key = d*d.shape[1]+r.X
        owner = np.zeros_like(key)
        np.maximum.at(owner, (r.Y[valid], col[valid]), key[valid])
        front = valid & (owner[r.Y, col.clip(0, d.shape[1]-1)] == key)
        view = np.full(d.shape, 91.)
        view[r.Y[front], col[front]] = texture[front]
        targets.append(np.clip(np.rint(view+noise[i+1]), 0, 248).astype(np.int16))
        visible.append(front[y, x])
    return source, targets, np.array(visible), truth


def compare(kind, estimate, usable, truth, margin):
    a = np.arange(16)
    if kind == 'ring':
        a = a+8*(a >= 8)
    b = a+(8 if kind == 'ring' else 16)
    gap = estimate[a]-estimate[b]
    call = (estimate[a] > 0) & (estimate[b] > 0) & (abs(gap) > margin)
    supported = usable[a] & usable[b]
    correct = gap*(truth[a]-truth[b]) > 0
    return dict(hit=int((call & supported & correct).sum()),
                wrong=int((call & supported & ~correct).sum()),
                unsupported=int((call & ~supported).sum()), held=int((~call).sum()),
                ties=int((truth[a] == truth[b]).sum()))


def run():
    model, cut = r.fit()
    result = dict(protocol=sha256((r.REPORT/'rim-order-plan.md').read_bytes()).hexdigest(),
                  surfaces={})
    for k, kind in enumerate(r.KINDS):
        result['surfaces'][kind] = {}
        for case in CASES:
            rows = {rule: [] for rule in RULES}
            for seed in range(814000+10000*k, 814032+10000*k):
                layout = r.scene(kind, seed)
                src, targets, visible, truth = (gradient(layout) if case == 'gradient'
                                                else r.render(layout, case))
                d, f = map(np.array, zip(*(r.match(src, v, layout[0], sign)[:2]
                                          for v, sign in zip(targets, (-1, 1)))))
                view = r.choose(d, r.score(model, f), cut)
                index = view.clip(0), np.arange(len(view))
                chosen = np.where(view >= 0, d[index], 0)
                rows['patch'].append(compare(kind, d[0], visible[0], truth, 0))
                for name, margin in [('selected', 0), ('margin', 2)]:
                    rows[name].append(compare(kind, chosen, visible[index], truth, margin))
            totals = {name: {key: sum(row[key] for row in group) for key in group[0]}
                      for name, group in rows.items()}
            result['surfaces'][kind][case] = dict(totals=totals, layouts=rows)
    return result


if __name__ == '__main__':
    (r.REPORT/'rim-order.json').write_text(r.encode(run())+'\n')
