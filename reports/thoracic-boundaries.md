# TB1 · Can a missed phase get full credit?

AISurgery · 27 December 2026 UTC · [Cardiothoracic → Thoracic VATS](https://pranava0x0.github.io/surgerysi/#cardiothoracic) · [Design](thoracic-boundaries-plan.md) · [Numerical receipt](thoracic-boundaries-receipt.json) · [Scorer](../research/thoracic_boundaries.py) · [Tests](../research/test_thoracic_boundaries.py)

**Yes, on invented label sequences.** The five-frame boundary rule in the LungRes80 repository gave exact frame credit to 10 of 90 traces that never predicted the middle phase. Reversing the same omission changed the number of frames credited in 25 of 42 distinct mirrored pairs. Neither result estimates the frequency of such errors in surgical video.

## Thoracic evidence and scope

[Guo et al., Medical Image Analysis 114, 104237, November 2026](https://www.sciencedirect.com/science/article/pii/S1361841526003063) describe short transitions in video-assisted thoracoscopic segmentectomy. LungReco combines visual and semantic memory for online phase recognition. The [authors’ README](https://github.com/RascalGdd/LungRes80/blob/8d534c52cc5f53fa4edd426377accb2ec3b4299d/README.md#L94-L115) describes chronological prediction with a reset per video, then strict and relaxed evaluation on the same saved predictions. These stages answer different questions. A scorer can consult reference boundaries after the fact. It cannot demonstrate that the online model observed the phase.

[D038](../data/datasets.csv) lists 80 procedures, 269,806 annotated frames and a 50/15/15 split. The [dataset terms](https://github.com/RascalGdd/LungRes80/blob/8d534c52cc5f53fa4edd426377accb2ec3b4299d/README.md#L29-L33) specify academic application and CC BY-NC-ND 4.0, with additional restrictions stated there. The [repository license file](https://github.com/RascalGdd/LungRes80/blob/8d534c52cc5f53fa4edd426377accb2ec3b4299d/LICENSE) lists CC BY-NC 4.0. We kept these scopes separate. We read the publisher abstract and public repository text on 27 December 2026 UTC. No access application, video, annotation, participant data, model weights, inference or upstream code distribution. We could not establish which code revision produced the paper's tables. This audit concerns a specific public evaluator revision.

## One example

Use 12 copies of A, four of B and 12 of C. The first prediction switches to C at the start of B. The mirror stays at A until B ends. Both are exactly right outside B. Letters are abstract categories with no anatomical mapping. B is marked in the reference and absent from both predictions.

| Inside the four B positions | First trace | Mirrored trace |
|---|---|---|
| Raw prediction | C C C C | A A A A |
| Strict frame accuracy | 24/28 | 24/28 |
| Scored sequence inside B, radius 5 | B B B B | A A A A |
| Relaxed frame accuracy | 28/28 | 24/28 |
| Strict → relaxed ADC | 1/3 → 0 | 1/3 → 1/3 |
| Strict → relaxed segmental F1 at 50% overlap | 0.8 → 1 | 0.8 → 0.8 |

**Why direction matters.** The [boundary code, lines 91–111](https://github.com/RascalGdd/LungRes80/blob/8d534c52cc5f53fa4edd426377accb2ec3b4299d/evaluation_lungreco.py#L91-L111) assigns each transition's pair of labels to a window covering five positions on each side. It visits transitions in time order. An overlap retains the later pair, B and C here. Inside that overlap C earns B credit and A does not. The four reference positions fall entirely inside the overlap. Reversing both streams and exchanging A and C preserves the strict errors. It changes which wrong label the later boundary accepts.

The [metric pipeline, lines 164–181](https://github.com/RascalGdd/LungRes80/blob/8d534c52cc5f53fa4edd426377accb2ec3b4299d/evaluation_lungreco.py#L164-L181) uses this rewritten stream for several metrics. [ADC, lines 82–88](https://github.com/RascalGdd/LungRes80/blob/8d534c52cc5f53fa4edd426377accb2ec3b4299d/evaluation_lungreco.py#L82-L88), divides the number of predicted runs containing at least one wrong frame by the number of reference runs. We measured no actual distraction or editing effort. Segmental F1 matches each predicted run to an unused same-label reference run at intersection over union of at least 0.5. In the raw example both outer runs match and B is missing. After scoring the first trace all three match.

## Exhaustive test

The local design was written after inspecting the rule and anticipating a possible effect. It records a bounded falsification test without a prospective model holdout or independent timestamp. For each width w from 1 to 12, hold the two outer runs at 12 and omit B with every possible split between q copies of A and w − q copies of C. This produces 90 unique traces. The mirror uses w − q in place of q. Count each distinct pair once and omit six self-mirrors from the pair denominator only. Equal weight per trace gives longer widths more entries. These are sampled positions, with no assumption about seconds or typical phase duration.

| Rule at radius 5 | Unequal mirrors / 42 | Largest gap in B frames | All frames correct / 90 | Perfect segmental F1@50 / 90 |
|---|---:|---:|---:|---:|
| Strict | 0 | 0 | 0 | 0 |
| Repository, later window wins | 25 | 5 | 10 | 16 |
| Either window | 0 | 0 | 35 | 35 |
| Either window plus a correct raw hit in that reference run | 0 | 0 | 0 | 0 |

The last two rules are local counterfactuals. Union removes the direction effect but makes it easier to hide a miss. The hit requirement prevents credit for a wholly omitted run by construction. It still uses offline reference labels. The F1 column counts **individual traces** with perfect F1. The repository also pools segment counts across videos. We did not compute or compare its dataset-wide score.

At w = 4 and q = 2, only two of the four B positions are credited under the repository rule. The resulting B run has exactly half overlap, enough for perfect segmental F1 despite two remaining wrong frames. A perfect segment score alone cannot establish raw detection.

### Sensitivity and negative controls

| Radius per side | Repository unequal pairs / 42 | Maximum gap | Repository exact / 90 | Repository perfect F1 / 90 | Union exact / 90 |
|---|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 1 | 1 | 2 | 2 | 3 |
| 3 | 9 | 3 | 6 | 8 | 15 |
| 5 | 25 | 5 | 10 | 16 | 35 |

* All policies agree at zero tolerance. No nonoverlapping pair differed. The symmetric alternatives had zero unequal pairs at every radius. The hit rule and strict scoring had zero exact omissions throughout.
* At every radius and under every rule, all 12 perfect controls remained exact. Replacing B by an unrelated D gave zero exact traces in 12. For a single boundary, all three tolerance rules accepted a lag equal to the radius and rejected one extra frame.
* In A–B–A with only A predicted, both boundaries have the same label pair. At radius 5, the repository and union rules gave exact scores to 10 of 12 traces. A directional preference is unnecessary for full omission credit.
* Give one correct B at the left-middle position, with A before it and C after. At radius 5 the exact counts are 1/12 strict, 6/12 repository, 11/12 union and 11/12 with the hit requirement. Width one is already perfect. Excluding it, the hit rule still gives full credit on 10/11 partially observed traces, including one correct frame out of 11.

**Independent arithmetic.** For these omissions, with radius k, the credited B count under the repository rule equals
`min(q, k, max(0, w−k)) + min(w−q, k)`. The first term counts A predictions in the entry window left uncovered by the exit window. The second counts C predictions in the exit window. Union replaces the first term by `min(q,k)`. Tests check every cell, pairing, boundary, zero setting and the raw-hit control. These exact finite-grid counts have no sampling interval. They do not generalize to other score implementations or estimate a patient or procedure effect.

## What a real evaluation would need

Keep the untouched online output and reference-derived scores separate. For each true phase occurrence, report whether the raw stream ever predicted it during that run, its first correct position, duration and whether it lies inside overlapping windows. Record delayed calls, complete misses and extra predicted runs. A model can improve boundary timing without improving raw occurrence recall. Compare strict, released and symmetric scoring on identical outputs, stratified by duration and return pattern. Preserve independent raters’ boundary ranges instead of treating every short run as uncertain.

Freeze smoothing and decision thresholds on development operations. Require authorized evaluation, a versioned timebase and grouping by operation, participant and site wherever linkage permits. Test a streaming model with future frames withheld, resetting between operations. Estimate uncertainty over independent operations, never over the mirrored traces. Without those data the practical size and sign of any change in model ranking remain unknown.

## Reproducibility

Run from the canonical root with Python 3.9 or later. The first two commands are standard-library only. The browser suite requires Playwright and Chromium.

```sh
python3 -B research/thoracic_boundaries.py | cmp - reports/thoracic-boundaries-receipt.json
python3 -B -m unittest discover -s research -p 'test_thoracic_boundaries.py'
python3 -B audit/specialty_smoke.py
```

The receipt contains the full grid of credited counts by width and q in ascending order, example metrics as exact fractions, control totals and digests. The design and current analysis code are pinned separately from the upstream source.

**One-time cross-check.** Public [LungRes80 revision 8d534c5](https://github.com/RascalGdd/LungRes80/tree/8d534c52cc5f53fa4edd426377accb2ec3b4299d), credited to the LungRes80 authors. We checked the public file digests below. From the verified evaluator we used only the five reviewed functions for runs, relaxation, ADC, segment counts and F1, in memory with NumPy 2.3.5. For each radius compare all 90 omissions, 48 control traces and two single-boundary traces in both time directions, strict and relaxed. All 2,240 comparisons agreed on the scored sequence, ADC and segmental F1@50 after converting percentage to fraction. This count includes repeated controls. It does not represent independent samples. The offline commands check our implementation and frozen receipt without rerunning external code.

| Public source file | Bytes | SHA-256 |
|---|---:|---|
| evaluation_lungreco.py | 11304 | `301bc72b1d4e0457647a671242fdcb9b099a025ad000bd7a3b0cf08ca1d8bdb3` |
| README.md | 4982 | `f115892d9642487073f653c773e662cc2c706d57267d167e921c8a8c1b616a88` |
| LICENSE | 19333 | `bc8f60ee50544b2dd70b4bc90e22de503aa23b317d284046a479811f2e06f396` |
