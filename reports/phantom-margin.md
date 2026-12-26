# PE7 · Fewer mistaken locations, more missed returns

**AISurgery Mini · 26 December 2026 · Procedural simulation.** Neither a competing-match margin nor a motion consistency check passed the prespecified test. With two nearby look-alikes, Temporal more than halved the rate of calls near a substitute. It also halved visible coverage and made fewer correct calls. Mean error on the answers it kept did not improve.

[Interactive comparison](../docs/index.html#models/margin) · [Frozen plan](phantom-margin-plan.md) · [Numerical receipt](phantom-margin-receipt.json) · [Simulator and reader](../research/phantom_margin.py) · [Offline checks](../audit/phantom_margin_smoke.py)

## The primary comparison

We pooled the two **near, similar-texture** conditions with and without the background shift. The 64 independent layouts each supplied both settings. Each policy saw 5,536 visible observations, 896 shutter-hidden observations, 1,248 after departure and 128 episodes with a shutter reopening. These rows use all visible opportunities for coverage and substitute rates. Mean error uses only visible calls. A call within 8 native pixels of either substitute counts as a possible mix-up. Proximity cannot establish identity.

| Rule | Visible calls | Correct calls | Near substitutes | Accepted error | False under shutter | False after exit | Prompt return |
|---|---:|---:|---:|---:|---:|---:|---:|
| Local | 5,231 (94.5%) | 2,524 | 2,707 (48.9%) | 54.93 px | 726 (81.0%) | 1,026 (82.2%) | 56 (43.8%) |
| Hybrid | 5,472 (98.8%) | 2,117 | 3,355 (60.6%) | 73.01 px | 828 (92.4%) | 1,164 (93.3%) | 47 (36.7%) |
| Margin | 3,519 (63.6%) | 1,494 | 2,025 (36.6%) | 74.48 px | 634 (70.8%) | 901 (72.2%) | 37 (28.9%) |
| Temporal | 2,736 (49.4%) | 1,327 | 1,409 (25.5%) | 76.31 px | 558 (62.3%) | 777 (62.3%) | 30 (23.4%) |

**Relative criteria failed.** Both new rules cleared the required 5-point reduction in substitute calls and 10-point reductions in both kinds of false presence versus Hybrid. Both failed the strict accepted-error improvement, 70% coverage floor, maximum 10-point coverage loss and maximum 5-point prompt-return loss. Temporal versus Margin reduced substitute calls by 11.13 points and reduced both absence rates. Its coverage loss of 14.14 points and prompt-return loss of 5.47 points each exceeded the 5-point allowance. No method met either 10% absence ceiling or the 70% prompt-return floor on the primary population.

**What changed on the same observations?** Each pair below gives the number of events seen only under Hybrid, then only under the other rule. Shared events are excluded. A lost mistake is beneficial. A lost correct call is costly.

| Compared with Hybrid | Visible calls | Correct | Near substitutes | Shutter false | Exit false | Prompt returns |
|---|---:|---:|---:|---:|---:|---:|
| Margin | 1,989 / 36 | 632 / 9 | 1,357 / 27 | 237 / 43 | 306 / 43 | 13 / 3 |
| Temporal | 2,769 / 33 | 799 / 9 | 1,970 / 24 | 304 / 34 | 431 / 44 | 18 / 1 |

### Did it ever find the target again?

The shutter opens at frame 70. A prompt success requires the first call to be within 8 px at frame 70 or 75. A later correction counts only toward eventual recovery. Silence means no call after reopening. Misses include silence and calls that never reached the target. Delays are mean raw frames from reopening among responders (25 Hz). Departure episodes have no required return.

| Rule | Silent / 128 | First call correct | Prompt | Ever correct | Misses | First call delay | First correct delay |
|---|---:|---:|---:|---:|---:|---:|---:|
| Local | 0 | 56 | 56 | 125 | 3 | 0.16 | 6.52 |
| Hybrid | 0 | 47 | 47 | 121 | 7 | 0.00 | 7.27 |
| Margin | 0 | 48 | 37 | 108 | 20 | 3.28 | 9.77 |
| Temporal | 1 | 43 | 30 | 94 | 34 | 5.04 | 13.51 |

### Paired uncertainty

We resampled 64 whole layouts with replacement 5,000 times, using the same indices for each rule and retaining both background settings. We recomputed ratios with fixed calibration and used linear percentile bounds. All primary statistics had 5,000 defined draws and 64 defined omissions. The frozen decisions use unrounded point estimates. Differences in rates are percentage points. Different policies accept different subsets, so paired resampling does not imply a common set of answered samples.

| Contrast | Measure | Difference | 95% interval | Leave one layout out |
| --- | --- | ---: | ---: | ---: |
| Margin minus Hybrid | Near substitutes | −24.02 | −25.78 to −22.26 | −24.28 to −23.71 |
| Margin minus Hybrid | Coverage | −35.28 | −37.35 to −33.07 | −35.63 to −35.00 |
| Margin minus Hybrid | Error (px) | +1.47 | −1.36 to +4.21 | +1.16 to +1.96 |
| Margin minus Hybrid | Shutter false | −21.65 | −25.33 to −18.19 | −22.11 to −20.98 |
| Margin minus Hybrid | Exit false | −21.07 | −24.12 to −18.22 | −21.63 to −20.57 |
| Margin minus Hybrid | Prompt return | −7.81 | −14.06 to −2.34 | −8.73 to −7.14 |
| Margin minus Hybrid | Ever correct | −10.16 | −16.41 to −5.47 | −10.32 to −8.73 |
| Temporal minus Hybrid | Near substitutes | −35.15 | −37.11 to −33.25 | −35.45 to −34.86 |
| Temporal minus Hybrid | Coverage | −49.42 | −51.64 to −47.14 | −49.85 to −49.06 |
| Temporal minus Hybrid | Error (px) | +3.30 | −0.29 to +6.91 | +2.69 to +3.92 |
| Temporal minus Hybrid | Shutter false | −30.13 | −33.37 to −26.79 | −30.61 to −29.71 |
| Temporal minus Hybrid | Exit false | −31.01 | −34.75 to −27.36 | −31.51 to −30.46 |
| Temporal minus Hybrid | Prompt return | −13.28 | −21.09 to −6.25 | −14.29 to −11.90 |
| Temporal minus Hybrid | Ever correct | −21.09 | −28.91 to −14.06 | −21.43 to −19.84 |
| Temporal minus Margin | Near substitutes | −11.13 | −13.00 to −9.31 | −11.38 to −10.86 |
| Temporal minus Margin | Coverage | −14.14 | −16.59 to −11.71 | −14.44 to −13.78 |
| Temporal minus Margin | Error (px) | +1.83 | −2.23 to +5.89 | +1.19 to +2.71 |
| Temporal minus Margin | Shutter false | −8.48 | −12.50 to −4.13 | −9.07 to −7.94 |
| Temporal minus Margin | Exit false | −9.94 | −13.55 to −6.33 | −10.50 to −9.43 |
| Temporal minus Margin | Prompt return | −5.47 | −11.72 to +0.78 | −6.35 to −4.76 |
| Temporal minus Margin | Ever correct | −10.94 | −18.75 to −3.12 | −11.90 to −9.52 |

## What the controls reveal

**A relative advantage can be misleading.** In the far, aligned look-alike condition Hybrid made no false calls behind the shutter. Margin made 96/448 and Temporal 255/448. Neither substitute center ever entered the hybrid disk there. Even a weak response can stand out from weaker neighbors. A persistent wrong location can also move consistently. These rules have separate cutoffs, so the results cannot isolate one mechanism. In the near, shifted distinct-texture control, Margin made 30/448 shutter calls while Temporal made 181/448. The cost of a new rule depends on both appearance and motion.

**Near does not guarantee both competitors were searchable.** In the near look-alike condition without a background shift, both substitute centers were inside the measured disk on 2,051/3,840 samples, one on 1,059 and neither on 730. The corresponding distinct counts were 2,052, 1,059 and 729. With the background shifted, both near centers were inside on all 3,840 samples per texture. All far centers stayed outside. The search disk covers candidate centers. It can still include partial textures. All samples stayed in the analysis.

### Full condition ledger

Each row has 2,768 visible opportunities including 656 visible exit instants, 448 shutter-hidden instants and 624 out-of-field instants. Each absence column gives false calls followed by affected episodes out of 64 in parentheses. Correct and substitute counts are among visible calls. Error is mean native pixel distance on visible calls. A dash denotes no accepted observations. Every raw candidate was available. All withheld calls were cutoff decisions. No emitted point fell outside the field.

| Appearance / distance / field | Policy | Visible calls | Withheld visible | Error px | Correct | Substitute | Shutter (episodes) | Exit (episodes) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Similar / far / aligned | local | 2637 | 131 | 112.95 | 1203 | 1434 | 369 (64) | 526 (64) |
| Similar / far / aligned | hybrid | 2263 | 505 | 1.45 | 2263 | 0 | 0 (0) | 0 (0) |
| Similar / far / aligned | margin | 2554 | 214 | 8.01 | 2496 | 0 | 96 (46) | 145 (29) |
| Similar / far / aligned | temporal | 2669 | 99 | 20.24 | 2496 | 0 | 255 (64) | 374 (63) |
| Similar / near / aligned | local | 2614 | 154 | 55.26 | 1259 | 1355 | 363 (64) | 508 (64) |
| Similar / near / aligned | hybrid | 2718 | 50 | 64.40 | 1287 | 1431 | 387 (64) | 546 (64) |
| Similar / near / aligned | margin | 1787 | 981 | 67.78 | 943 | 844 | 338 (64) | 473 (64) |
| Similar / near / aligned | temporal | 1446 | 1322 | 67.42 | 871 | 575 | 296 (64) | 417 (64) |
| Similar / far / shifted | local | 2611 | 157 | 107.42 | 1268 | 1343 | 368 (64) | 519 (64) |
| Similar / far / shifted | hybrid | 1510 | 1258 | 1.45 | 1510 | 0 | 0 (0) | 0 (0) |
| Similar / far / shifted | margin | 1965 | 803 | 17.71 | 1719 | 0 | 88 (29) | 145 (29) |
| Similar / far / shifted | temporal | 2218 | 550 | 37.54 | 1719 | 0 | 260 (62) | 379 (64) |
| Similar / near / shifted | local | 2617 | 151 | 54.61 | 1265 | 1352 | 363 (64) | 518 (64) |
| Similar / near / shifted | hybrid | 2754 | 14 | 81.50 | 830 | 1924 | 441 (64) | 618 (64) |
| Similar / near / shifted | margin | 1732 | 1036 | 81.39 | 551 | 1181 | 296 (64) | 428 (64) |
| Similar / near / shifted | temporal | 1290 | 1478 | 86.27 | 456 | 834 | 262 (64) | 360 (64) |
| Distinct / far / aligned | local | 1898 | 870 | 1.27 | 1898 | 0 | 0 (0) | 0 (0) |
| Distinct / far / aligned | hybrid | 2263 | 505 | 1.45 | 2263 | 0 | 0 (0) | 0 (0) |
| Distinct / far / aligned | margin | 2554 | 214 | 8.01 | 2496 | 0 | 96 (46) | 145 (29) |
| Distinct / far / aligned | temporal | 2669 | 99 | 20.24 | 2496 | 0 | 255 (64) | 374 (63) |
| Distinct / near / aligned | local | 1900 | 868 | 1.27 | 1900 | 0 | 0 (0) | 0 (0) |
| Distinct / near / aligned | hybrid | 2263 | 505 | 1.45 | 2263 | 0 | 0 (0) | 0 (0) |
| Distinct / near / aligned | margin | 2548 | 220 | 7.59 | 2496 | 3 | 102 (50) | 133 (31) |
| Distinct / near / aligned | temporal | 2648 | 120 | 18.26 | 2496 | 10 | 242 (61) | 383 (63) |
| Distinct / far / shifted | local | 1901 | 867 | 1.27 | 1901 | 0 | 0 (0) | 0 (0) |
| Distinct / far / shifted | hybrid | 1510 | 1258 | 1.45 | 1510 | 0 | 0 (0) | 0 (0) |
| Distinct / far / shifted | margin | 1965 | 803 | 17.71 | 1719 | 0 | 88 (29) | 145 (29) |
| Distinct / far / shifted | temporal | 2208 | 560 | 37.14 | 1718 | 0 | 257 (62) | 374 (63) |
| Distinct / near / shifted | local | 1901 | 867 | 1.27 | 1901 | 0 | 0 (0) | 0 (0) |
| Distinct / near / shifted | hybrid | 1510 | 1258 | 1.45 | 1510 | 0 | 0 (0) | 0 (0) |
| Distinct / near / shifted | margin | 1786 | 982 | 5.47 | 1735 | 11 | 30 (20) | 32 (15) |
| Distinct / near / shifted | temporal | 2061 | 707 | 27.95 | 1729 | 94 | 181 (57) | 293 (60) |

### All shutter returns

Each row covers 64 episodes. Conditional delays are raw frames, with the same definitions as the primary analysis.

| Appearance / distance / field | Policy | Silent | First call correct | Prompt | Ever correct | Misses | Call delay | Correct delay |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Similar / far / aligned | local | 0 | 33 | 33 | 63 | 1 | 0.23 | 5.00 |
| Similar / far / aligned | hybrid | 0 | 64 | 61 | 64 | 0 | 0.78 | 0.78 |
| Similar / far / aligned | margin | 0 | 64 | 64 | 64 | 0 | 0.00 | 0.00 |
| Similar / far / aligned | temporal | 0 | 64 | 64 | 64 | 0 | 0.00 | 0.00 |
| Similar / near / aligned | local | 0 | 28 | 28 | 62 | 2 | 0.08 | 6.37 |
| Similar / near / aligned | hybrid | 0 | 29 | 29 | 63 | 1 | 0.00 | 5.24 |
| Similar / near / aligned | margin | 0 | 34 | 26 | 62 | 2 | 2.81 | 7.50 |
| Similar / near / aligned | temporal | 0 | 26 | 20 | 58 | 6 | 4.69 | 12.24 |
| Similar / far / shifted | local | 0 | 28 | 28 | 63 | 1 | 0.16 | 6.43 |
| Similar / far / shifted | hybrid | 1 | 63 | 43 | 63 | 1 | 5.16 | 5.16 |
| Similar / far / shifted | margin | 0 | 57 | 44 | 63 | 1 | 3.28 | 4.29 |
| Similar / far / shifted | temporal | 0 | 47 | 42 | 63 | 1 | 1.80 | 4.60 |
| Similar / near / shifted | local | 0 | 28 | 28 | 63 | 1 | 0.23 | 6.67 |
| Similar / near / shifted | hybrid | 0 | 18 | 18 | 58 | 6 | 0.00 | 9.48 |
| Similar / near / shifted | margin | 0 | 14 | 11 | 46 | 18 | 3.75 | 12.83 |
| Similar / near / shifted | temporal | 1 | 17 | 10 | 36 | 28 | 5.40 | 15.56 |
| Distinct / far / aligned | local | 0 | 64 | 58 | 64 | 0 | 2.42 | 2.42 |
| Distinct / far / aligned | hybrid | 0 | 64 | 61 | 64 | 0 | 0.78 | 0.78 |
| Distinct / far / aligned | margin | 0 | 64 | 64 | 64 | 0 | 0.00 | 0.00 |
| Distinct / far / aligned | temporal | 0 | 64 | 64 | 64 | 0 | 0.00 | 0.00 |
| Distinct / near / aligned | local | 0 | 64 | 58 | 64 | 0 | 2.42 | 2.42 |
| Distinct / near / aligned | hybrid | 0 | 64 | 61 | 64 | 0 | 0.78 | 0.78 |
| Distinct / near / aligned | margin | 0 | 64 | 64 | 64 | 0 | 0.00 | 0.00 |
| Distinct / near / aligned | temporal | 0 | 64 | 64 | 64 | 0 | 0.00 | 0.00 |
| Distinct / far / shifted | local | 0 | 64 | 56 | 64 | 0 | 2.97 | 2.97 |
| Distinct / far / shifted | hybrid | 1 | 63 | 43 | 63 | 1 | 5.16 | 5.16 |
| Distinct / far / shifted | margin | 0 | 57 | 44 | 63 | 1 | 3.28 | 4.29 |
| Distinct / far / shifted | temporal | 0 | 48 | 42 | 63 | 1 | 1.95 | 4.60 |
| Distinct / near / shifted | local | 0 | 64 | 56 | 64 | 0 | 2.97 | 2.97 |
| Distinct / near / shifted | hybrid | 1 | 63 | 43 | 63 | 1 | 5.16 | 5.16 |
| Distinct / near / shifted | margin | 1 | 61 | 46 | 63 | 1 | 3.81 | 4.13 |
| Distinct / near / shifted | temporal | 0 | 51 | 45 | 63 | 1 | 2.34 | 4.52 |

## Design and interpretation

The [PE6 simulator](phantom-radius.md) supplies a shifting field and target. We added **two** separate substitutes. Each combines the initial target texture at 82% or 15% weight with its own random texture. Nominal offsets are 14.15 or 40 lattice cells left and 7.15 above or below. The nearby centers start close to the search boundary. Subcell jitter and bilinear rendering change the sampled patterns. The background either stays aligned with nominal motion or moves an additional 44 native pixels left. Only the simulator knows the latent coordinates and shutter state. The tracker gets the initial query and streamed pixels. No candidate is supplied from the reference.

* **Local** takes the best normalized correlation with the initial 15 × 15 template across complete windows. **Hybrid** takes the best within 64 native pixels of the direct phase-correlation prediction.
* **Margin** keeps the Hybrid winner and scores its lead over the strongest alternative at least 32 px away inside the same disk. **Temporal** subtracts up to 0.30 based on disagreement with the previous raw winner shifted by consecutive-frame registration. It refreshes that winner even during abstention. Neither rule reranks or changes the candidate.
* All four cutoffs ranked 5,120 open development observations and kept 4,096 each. Minimum confidences were Local 0.590118, Hybrid 0.497704, Margin 0.060029 and Temporal −0.101579. The temporal penalty allows negative confidence. Ties at the boundary numbered 4, 3, 1 and 1 respectively. The frozen hash and frame ordering resolved equality. These are separate operating points, without a shared minimum correlation requirement. Matching overall development coverage leaves subgroup and evaluation coverage free to differ.

The 32 development and 64 evaluation layouts had disjoint seeds, separate from checks and PE4–6. Initial image hashes were distinct across 384 layout, distance and appearance combinations. Background and arm variants deliberately share their starting image within each combination. Development used 256 open episodes. Evaluation completed all 1,536 episodes and 30,720 post-start samples per policy, with no replacements. The 64 layouts are the independent units. Other conditions are descriptive.

The comparison cannot establish physical tracking or clinical performance. It uses a regular sampling grid, translation, a single occluder, a directed background perturbation and fixed synthetic texture mixtures. A spatially close response is only a proxy for identity. A useful next test would separately require a minimum absolute match and a margin, with the same development coverage and fresh layouts. That would test whether weak isolated responses explain the far-control failures.

## Replay and receipt

Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0, arm64 macOS 27.2.1. The first run took 193.08 seconds, with 91,521,024 bytes peak resident memory. Only numerical results and hashes were retained. The protocol, environment and code were logged before development and the calibration lock before evaluation. This was a local freeze without an independent timestamp or external blinding.

```sh
python3 -B audit/phantom_margin_smoke.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 -B research/phantom_margin.py --simulate | cmp - reports/phantom-margin-receipt.json
```

Receipt SHA-256 `8c6574145310e97c3e8a3b1414170dd4b75a8989be8ce74dc5d83fdca65fa61d`. The second command performs a complete replay on the pinned environment. Numerical library changes may affect exact equality. Offline checks verify the reader and the receipt without running development or evaluation.

The receipt uses ambiguous for similar and biased for shifted. Geometry arrays count zero, one or two substitute centers inside the disk, then missing centers of search. Each cells row gives condition, rule, group, observations, calls, outside predictions, visible error sum, correct calls, substitute calls, raw missing estimates and affected episodes. Open, cover and exit contain visible samples only. Hidden and out contain absence. Returns rows give condition, rule, calls, summed delay, first call correct, prompt, ever correct and summed first-correct delay. Paired rows give condition, rule, event, Hybrid-only and comparison-only counts. Primary layout rows follow ascending evaluation seed. See primary_row in the simulator for the bootstrap column order.
