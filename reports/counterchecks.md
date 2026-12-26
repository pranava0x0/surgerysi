# What the benchmark audits can support

The released SurgAtlas runner exposes an answer-order shortcut. An alternative test with separate video sources has the same problem. Open-H deliberately supports separate failure splits. Across all 11 Óbuda subsets, the standard test contains 37 recovery examples and zero terminal failures.

## SurgAtlas

| Release | All questions | Multiple choice | Correct answer first | Longest option baseline |
| --- | ---: | ---: | ---: | ---: |
| Expert-validated | 2,892 | 205 | 185 · 90.2% | 64.9% |
| Original generated test | 8,742 | 755 | 670 · 88.7% | 68.1% |
| Source-video-disjoint generated test | 16,884 | 1,789 | 1,544 · 86.3% | 65.8% |

The alternative test has 461 source videos. We found zero source IDs in common with the original generated test and 61 in common with the expert-validated files, counting both question formats. Here, “source-video-disjoint” names the authors’ train/test protocol. The alternative test has 233 B answers, 12 C answers and zero D answers. Its longest-option baseline counts characters and breaks ties uniformly. [Original audit](../data/choice_audit.csv) · [Author split documentation](https://huggingface.co/datasets/filbel/SurgAtlas/blob/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b/source_video_disjoint_split/README.md)

The public evaluation guide names the four original audited files. The OpenAI, Gemini and Qwen runners use the stored question, which already includes the labeled options, then append the choices again in the stored order. Changing the array alone leaves the original labeled options in the prompt. The paper reports LLM-judged scores across question formats. Its open expert count is 1,462 versus 1,464 in the pinned file. The position baseline measures answer-key accuracy on multiple-choice rows. Quantifying the effect on published scores requires archived prompts and predictions or a controlled rerun. [Evaluation guide](https://github.com/fil-mp/surgatlas/blob/2b3c5e50478cc6265df704d40ef14949d362c9b8/evaluation/README.md#L21-L51) · [OpenAI prompt](https://github.com/fil-mp/surgatlas/blob/2b3c5e50478cc6265df704d40ef14949d362c9b8/evaluation/gpt_eval.py#L77-L96) · [OpenAI choices](https://github.com/fil-mp/surgatlas/blob/2b3c5e50478cc6265df704d40ef14949d362c9b8/evaluation/gpt_eval.py#L168-L188) · [Gemini](https://github.com/fil-mp/surgatlas/blob/2b3c5e50478cc6265df704d40ef14949d362c9b8/evaluation/gemini_eval_sampling.py#L213-L235) · [Qwen](https://github.com/fil-mp/surgatlas/blob/2b3c5e50478cc6265df704d40ef14949d362c9b8/evaluation/qwen3vl_eval.py#L214-L232) · [Paper v2, Tables 3 and 6](https://arxiv.org/html/2606.25905v2#S4.SS2.SSS2)

**Decisive test.** Render the options once. Run each item in the released order and in all four rotations. Remap the key and the letter in the reference answer. Cross order with video present and text only. Score choices by answer identity and report accuracy, answer changes under rotation and the benefit from video. Resample by source video. Rotation makes a fixed-letter baseline exactly 25% by design. It preserves option lengths. For the length cue, compare the rotated set with expert-reviewed options matched in length. Stable scores and rankings across orders would reduce the practical concern about position. Archived balanced prompts would resolve whether the original published run was exposed.

Option-selection bias in video QA and text shortcuts in surgical QA have published precedent. The contribution here is the size and persistence of the shortcut in these SurgAtlas releases and its presence in the public inference path. A prior audit of the same files and runner would narrow that contribution. [Loginova et al.](https://arxiv.org/abs/2410.14248) · [SurgCheck](https://ailab-kyunghee.github.io/SurgCheck/)

## Open-H Óbuda

| Subsets | All episodes | Test perfect | Test recovery | Test failure | Separate failure |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two peg-transfer subsets | 400 | 28 | 8 | 0 | 54 |
| All 11 Óbuda subsets | 2,000 | 150 | 37 | 0 | 194 |

At revision `cd240b2eeac221a9726246d72aa076de4182c214`, every Óbuda subset places exactly its terminal failures outside the standard train, validation and test roles. We verified consecutive episode IDs and reconciled frame totals. The same coverage result held at `e29dda7cabf2a2626634c7822db27695553ae523`. The contribution guide shows how to keep failure episodes in a distinct key for downstream use and distinguishes completed recoveries from failed attempts. The coverage gap applies to failure detection evaluated only on the standard offline test. [Pinned Óbuda metadata](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/tree/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda) · [Split guidance](https://github.com/open-h/open-h-embodiment#splits) · [Recovery guidance](https://github.com/open-h/open-h-embodiment#recovery-examples)

The Óbuda peg-transfer card describes human teleoperation on a tabletop phantom. The Open-H paper reports live peg-transfer evaluation on CMR Versius. Its Table S3 names both Óbuda peg subsets in the GR00T-H training mixture without listing episode IDs. The manifest audit cannot establish GR00T-H training membership or live rollout outcomes. [Óbuda dataset card](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/blob/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda/pegtransfer_1/meta/README.md) · [Open-H report v3](https://arxiv.org/html/2604.21017v3)

**Decisive test.** Confirm how the authors intend the separate failure key to be used and whether an episode-level benchmark already uses it. For a fresh offline test, verify operator and session IDs with the authors, hold out whole sessions and adjudicate failure onset from authorized phantom footage. Include completed recoveries as controls. Report terminal-failure recall at a preset false-alert rate and report detection lead time separately. Compare with time-only and task-only controls and use equal-length prefixes that end before the outcome. For example, median perfect/failure duration is 19.3/18.9 seconds in `pegtransfer_1` and 13.0/14.2 seconds in `pegtransfer_2`. Full duration has different associations across subsets and is unavailable at the time of an early alert. Live policy recovery requires a separate closed-loop study. Surgical correction experiments and phase-labeled robotic failure datasets already exist. The contribution here is the audit of test coverage in these manifests. [SRT-H](https://pubmed.ncbi.nlm.nih.gov/40632876/) · [REBOOT](https://arxiv.org/abs/2609.22591)

## Reproduce the extensions

Run from the repository root. Python 3.9+ fetches pinned JSON annotations and episode metadata. It prints counts and saves no source IDs, question text or media.

```sh
python3 -B - <<'PY'
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from urllib.request import urlopen

from research import choice_audit as choice
from research import peg_audit as peg

assert choice.VERSION == "e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b"
disjoint = "source_video_disjoint_split/test_vqa"
pins = {
    "mis": "f4c02cb2ac2781266af0394cf594882796176e67e234a356e97e24fbdcf179e2",
    "open": "925ed88e8a5ac8935083a31d59c02b3c3bbf4c931b0e40b641e399cbd952b98d",
}
choice.SHA256.update({(disjoint, partition): digest for partition, digest in pins.items()})
with ThreadPoolExecutor() as executor:
    mis, opened = executor.map(lambda partition: choice.load(disjoint, partition), pins)
total = (mis[0] + opened[0], mis[1] + opened[1])
for label, group in (("MIS", mis), ("Open", opened), ("Pooled", total)):
    rows, items, sources, a, b, c, d, first, rotated, longest, *_ = choice.summarize(group, (0, []))
    print(label, rows, items, sources, (a, b, c, d), first, rotated, longest)

assert peg.PIN == "cd240b2eeac221a9726246d72aa076de4182c214"
tree = (
    "https://huggingface.co/api/datasets/"
    "nvidia/PhysicalAI-Robotics-Open-H-Embodiment/tree/"
    f"{peg.PIN}/Surgical/obuda"
)
with urlopen(tree, timeout=25) as response:
    tasks = [item["path"].rsplit("/", 1)[-1] for item in json.load(response)
             if item["type"] == "directory"]
with ThreadPoolExecutor() as executor:
    results = list(executor.map(lambda task: list(peg.audit(task)), tasks))
totals = Counter()
for rows in results:
    for task, role, perfect, recovery, failure, episodes in rows:
        totals["all"] += episodes
        if role == "test":
            totals.update(test=episodes, test_perfect=perfect,
                          test_recovery=recovery, test_failure=failure)
        if role == "outside":
            totals.update(separate_failure=failure)
            assert failure == episodes
        else:
            assert failure == 0
assert len(results) == 11
print(dict(totals))
PY
```
