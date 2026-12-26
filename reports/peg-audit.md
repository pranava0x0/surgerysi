# Can the standard test measure missed robot failures?

**No. The standard test contains 150 clean finishes and 37 recoveries. All 194 failures have a separate label outside the usual train, validation and test groups.** This covers 2,000 recordings across 11 Óbuda subsets in Open-H. The data can support a different test if we deliberately include failures.

[Results by task](../data/peg_audit.csv) · [Reproduction script](../research/peg_audit.py) · [Public source files](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/tree/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda)

| Group | Clean finish | Recovery | Failure | Total |
|---|---:|---:|---:|---:|
| Training | 1,180 | 257 | 0 | 1,437 |
| Validation | 148 | 34 | 0 | 182 |
| Test | 150 | 37 | 0 | 187 |
| Outside all three | 0 | 0 | 194 | 194 |

The [Open-H contribution guide](https://github.com/open-h/open-h-embodiment#splits) describes separate failure groups. A system learning from successful demonstrations has a reason to use this arrangement. A system intended to detect failure needs examples of failures. Even a silent alarm would have no false alarms and no opportunities to catch a failure on the 187 test episodes. Its sensitivity would be undefined.

## A practical test

Start with the [first tabletop peg collection](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/blob/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda/pegtransfer_1/meta/README.md). Operators move a small peg on a practice board. The data include 145 clean finishes, 30 recoveries and 41 failures. On the [published ranges](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/blob/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda/pegtransfer_1/meta/info.json), episode number 175 or above identifies all 41 failures exactly. An alarm could appear perfect by reading a filename.

- Before training, replace episode numbers with random identifiers. Keep path, duration, future frames and outcome out of every input. Verify operator and session grouping before reserving a test set.
- Score an offline replay at equal elapsed times. Compare a timer with recent gripper motion. Agree on observable event times before scoring lead time. Until then, the labels support only outcome classification.
- At the same false alarms per hour of clean attempts, count failed attempts caught early and successful retries interrupted. If extra detections require more interruptions, quantify the cost before backing a more complicated model.
- Repeat on the second peg collection after checking for shared operators. Report separate counts. The 54 failures across those collections cannot support fine-grained claims by operator.

## How to check

Run `python3 -B research/peg_audit.py` from the repository root with Python 3.9 or later. It fetches only episode manifests and summary metadata at the pinned revision. Ranges include the start and exclude the end. It checks every episode number and total frame count, disjointness within each group of labels, and complete outcome coverage. The CSV records the intersections. No images, trajectories or patient files were used.

Derived counts from Óbuda University contributors to [Open-H-Embodiment](https://arxiv.org/abs/2604.21017), revision `cd240b2eeac221a9726246d72aa076de4182c214`. Clean finish corresponds to the dataset label `perfect`. These counts do not estimate real-world failure rates. The paper’s live peg experiment used a different platform. See the [independent cross-check](counterchecks.md) and [proposed replay design](research-agenda.md).
