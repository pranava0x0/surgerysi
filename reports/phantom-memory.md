# PM1 · Can a tracker notice an invisible turn?

AI Surgery · 27 Dec 2026 ET · [Try the rim](https://pranava0x0.github.io/surgerysi/#memory) · [Try the ports](https://pranava0x0.github.io/surgerysi/#memory/ports) · [Plan](phantom-memory-plan.md) · [Scores](phantom-memory-receipt.json) · [Training code](../research/phantom_memory.py) · [Tests](../research/test_phantom_memory.py)

**Both hypotheses failed.** Training on the same motion under opposite lamps bought no additional forced hits on the main test. When the mount tilted and a glare spot appeared, the paired model declined all 1,024 decisions. A two-frame geometry rule got 976 right. All measurements below are on original synthetic bead images.

Try **Hidden U-turn**. The correct answer changes. The observation and every model score stay fixed. This is the central limit of using a simulation to label identity. A renderer can know more than its camera can see.

## What changed since PR29

The [earlier image readers](vision-eval.md) failed to answer both orders of paired movements. [Language](language-eval.md), [clock](gyn-eval.md) and [robot](robot-eval.md) controls show why prediction from context needs its own baseline. [VH1](visual-evidence.md), [MF1](motion-factorial.md) and [LR2](landmark-calibration.md) separate observable differences, identity errors and abstention. [Real-camera endpoint replication](porcine-replication.md) reversed a previous motion result. [PE7](phantom-margin.md) traded errors for missed returns. [BT1](bronchoscopy-transfer.md) and [CM1](cardiac-motion-cues.md) expose selection and aggregation limits. These are design inputs. No earlier scores were pooled or historical studies rerun for PM1.

* **Cardiothoracic.** [AP1](annular-points.md) asked whether nearby rim points separate. [MT1](mitral-transfer.md) tested how the score changes the comparison. Here, even perfect separation after a gap can leave a mark's identity undecidable.
* **Urogynecology.** [BE1](bilateral-events.md) exposed side assignment errors during hidden turns. [BE2](pulse-evidence.md) found motion could imitate a flash. Here the first right and final upper flashes are given. Ask whether they share an origin, conditional on knowing the two event locations. No event detection or inference about organ function.
* The two interfaces relabel **one binary task**. The tracked right-hand bead ending above means the same port, below means different. A blank interval separates the second and final views. The gold rings, disk and connecting line are explanatory overlays. Only the white marks and lamp strip feed the measurements. No procedure, patient scene, physics validation or controller.

## Training and locked test

A local SHA lock preceded fitting and scoring. There is no external timestamp. Seeds separate 512 fitting, 128 calibration and 256 test layouts. Both travel directions cross both lamp settings. The stress variant reuses the 256 test parents. All **4,608** ordered raster triples including lamp pixels were unique across this inventory. The biased arm deliberately repeats selected examples. File hashes cannot certify independence of a shared generator.

On each 64 × 64 view measure the central second moments of bright pixels below the lamp strip. Normalize the pair (xx − yy, 2xy) by xx + yy. Stack three pairs and the final lamp bit. The two temporal heads each have **109 trainable parameters** including biases, a 12-unit tanh layer and a binary output. They learn from scratch with the same initialization. The 61-parameter endpoint ablation gets only the final pair and lamp. Geometry takes the sign of the cross product of the first two moment vectors, with no lamp or final view.

Biased training repeats the correlated examples twice, reversing the correlation in 26/512 layouts. Paired training sees all four combinations. Each arm has 2,048 presentations per update for 120 full-batch Adam updates. The comparison changes unique training examples as well as lamp balance. No pretraining, adapter or reward learning occurred. A separate calibration set sets each learned cutoff at the 20th percentile of absolute logits. The paired guard additionally requires stable calls under relighting and reversed calls under swapped earlier frames, all above cutoff. These scores measure separation from the decision boundary. They are not calibrated probabilities of correctness.

### Ordinary mounts, lamp opposed to direction

| Reader | Forced correct / 512 | Wrong / answered | Withheld | Brier, all |
|---|---:|---:|---:|---:|
| Biased | 512 | 0 / 342 | 170 | 0.004803 |
| Paired | 512 | 0 / 420 | 92 | 0.000065 |
| Paired + guard | 512 | 0 / 420 | 92 | 0.000065 |
| Final only | 252 | 218 / 426 | 86 | 0.250137 |
| Geometry | 512 | 0 / 512 | 0 | — |

Paired minus biased forced accuracy **0 pp**, paired layout bootstrap 95% interval **[0, 0]** in 4,000 resamples. Both always succeeded. A degenerate interval says nothing about new distributions or training seeds. The required 15 pp gain and strictly positive lower bound failed. Paired answered 82.0% with zero accepted errors, meeting the separate coverage and error conditions. Its 78 additional answers are descriptive. The biased model answered 506/512 aligned versus 342/512 opposed despite identical forced accuracy. On all 1,024 balanced ordinary presentations the final view alone scored exactly 512, as opposite truths share that image at each lamp setting.

### Same test parents, steep tilt plus glare

| Reader | Forced correct / 1,024 | Wrong / answered | Withheld | All four forced correct / 256 |
|---|---:|---:|---:|---:|
| Biased | 451 | 41 / 47 | 977 | 0 |
| Paired | 428 | undefined, 0 answered | 1,024 | 93 |
| Paired + guard | 428 | undefined, 0 answered | 1,024 | 93 |
| Final only | 512 | 512 / 1,024 | 0 | 0 |
| Geometry | 976 | 48 / 1,024 | 0 | 244 |

The paired transfer gate failed on coverage. The biased reader flipped on 329/512 lamp swaps, versus 0/512 for paired. Yet paired reversed its forced answer on 456/512 order swaps while getting fewer than half the individual decisions right. **Consistent change can point the wrong way.** Tilt and glare changed together. No single cause is identified. The guard uses paired scores for forced metrics. It adds no benefit on either balanced test.

### What certainty cannot recover

For every ordinary film also assign the opposite physically stipulated completion, reversing during full cover. This control duplicates observations with complementary keys. It does not measure the frequency or feasibility of such motion outside the renderer. Each reader is forced right on exactly 1,024/2,048. The paired guard answers 1,680 and misses 840. Any nonempty pixel-only selection has 50% accuracy on these balanced twins.

The test supports an even narrower temporal claim than it first appears. In clean geometry the final axis fixes the mount up to a quarter-turn transform. Comparing just one earlier axis with that mount can reveal direction. The last-only failure cannot establish a need for both earlier views, persistent memory or tracking through the gap. There is no missing endpoint, free search, anatomical variation or independent measurement. The lab's dial is an illustrative new layout, outside the locked score. The stress test is simulation to simulation.

## Reproduce

Python 3.12.16, NumPy 2.3.5, arm64 Mini. From the repository root run these read-only checks. Use the same environment for exact byte comparison. Other math libraries can change low-order digits.

```sh
python3 research/phantom_memory.py | cmp - reports/phantom-memory-receipt.json
python3 research/phantom_memory.py --weights | cmp - docs/phantom-weights.js
python3 -m unittest discover -s research -p test_phantom_memory.py
python3 research/phantom_probe.py
python3 audit/specialty_smoke.py
```

The first command took 0.45 s elapsed and 55,689,216 bytes maximum RSS in one local replay. No saved frames. The [lab](../docs/phantom.js) reads the exported weights offline. Across 23 dial settings × glare × lamp × order, 552 browser logits agreed with NumPy within 1.8 × 10⁻¹⁴. The [probe](../research/phantom_probe.py) passes only prompt and optional grayscale sheet to a callback. Its default constant UNSURE stub exercises eight **training** examples in each of five formats. Packet SHA-256 `64cf8c14e78502c6b13d0beac5c81a7af965b13db7a5a62b380de695cf85bae5`. No model inference in that check. The callback is an interface, with no process isolation.

[Simulator choices, model sources and next test](phantom-platforms.md)
