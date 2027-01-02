"""Paired diagnostic on saved retrieval scores, without training or feature access."""
import json

import numpy as np

import trace_pair as t


def compare(result, cutoff):
    scores = np.array(result['scores'], dtype=float)
    scores = np.where(np.isfinite(scores), scores, -np.inf)
    _, _, split = t.decide(scores, None)
    eyes, call, conflict = t.decide(scores, cutoff)
    issued = call >= 0
    correct = issued & (call == result['slots'])
    supported = correct & ~((eyes >= 0) & result['bad']).any(1)
    keep = issued & ~split
    return dict(issued=int(keep.sum()), hit=int((correct & keep).sum()),
                supported=int((supported & keep).sum()), wrong=int((~correct & keep).sum()),
                removed=int((issued & split).sum()), lost=int((supported & split).sum()),
                prevented=int((issued & split & ~correct).sum()),
                original_conflicts=int(conflict.sum()), early_conflicts=int(split.sum()))


def run(report):
    return {kind: {case: {key: {level: compare(result, cut)
                                for level, cut in zip(t.LEVELS, report['models'][key]['cuts'])}
                          for key, result in models.items()}
                   for case, models in cases.items()}
            for kind, cases in report['test'].items()}


if __name__ == '__main__':
    primary = json.loads((t.REPORT/'trace-pair.json').read_text())
    (t.REPORT/'trace-order.json').write_text(t.encode(run(primary))+'\n')
