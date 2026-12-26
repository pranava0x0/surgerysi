# Which markers disappear?

**MF1 · Mac Mini · 26 December 2026 · base f4b5f5c**

When a fifth of the reference markers disappeared from the same side, the outer ring incurred **7.24 pixels more additional alignment error** than the inner ring. Moving the loss to the rear gave almost the same result, **7.11 px**. Removing the same number from opposite sides reduced the difference to **0.004 px**. The spatial pattern of loss mattered more here than whether it was at the front or back.

This is a controlled test of a deterministic reader given anonymous marker coordinates. It does not measure image perception, clinical performance or a model's ability to follow video. No patient material or model requests entered the experiment.

[Local plan](motion-factorial-plan.md) · [All 960 aggregate cells](motion-factorial-cells.csv) · [Generator, broker and scorer](../research/motion_factorial.py) · [Reader](../research/factorial_reader.py) · [Tests and separate calculation](../research/test_motion_factorial.py)

## What changed since MS1

In [MS1](motion-subset.md) the contracting and translating fields had different starting sizes and shapes. Reference dots were always visible. In MF1 each parent starts with the same five targets and **both** ten-point reference rings across every condition. Switching readers selects a different ring in the same observation. The rings have the same angular positions and radii 0.55 and 1.50 times the target ellipse. Each motion can be toggled independently.

The motivation comes from [Stenmark et al., introduction](https://link.springer.com/content/pdf/10.1007/s11701-026-03775-x.pdf#page=1) on cardiac-cycle deformation and occlusion, and [AutoLaparo, Task 2](https://autolaparo.github.io/) on directional scope travel, zoom and static views in hysterectomy. See the [prior source review](motion-subset.md) for reading scope. No clinical rates, amplitudes or annotations were inferred. Either specialty can contain multiple motions. No candidate from the separate real-video review is included. Rights, privacy and independent labels would each need affirmative verification before any transfer.

### Why reference radius might matter

Suppose ten markers have mean position c. Losing positions p and q shifts the measured center by (2c − p − q)/8. For opposite markers symmetric about c, this is zero. For neighbors on one edge, both omissions pull the estimate away from that edge. Moving the ring outward magnifies this displacement. That arithmetic motivates the hypothesis. It does not predict exactly what will happen to one-to-one assignment, identity errors or forced motion answers under deformation.

## Design and denominator

* Two development seeds (412901–412902) and twelve evaluation seeds (927401–927412) have nonoverlapping amplitude ranges. The [plan](motion-factorial-plan.md) specifies the draws, equations, masks, thresholds and decision rule. The original session reports recording local hashes before evaluation. They identify contents only. Lock timing and the absence of later tuning are not independently verified. There was no external registration. The simulator geometry and MS1 findings were already known. The reader is purpose-built for this family.
* Each parent crosses 16 combinations of contraction C, asymmetric deformation D, translation T and zoom Z with four signed rates. This gives 768 parent × motion × rate combinations. All start and finish at the same **set** of positions within parent. A target can finish in a different slot.
* At tick 6, target loss is absent, uniform over all five single omissions, or the single leading target. Both rings lose zero, the two leading, the two trailing, or two opposite markers. Rank both rings by the outer coordinates to enforce a shared angular mask. With T off, the parent heading still defines the projection axis. No pixel-level occluder or natural dropout process is simulated.
* The primary comparison keeps target loss fixed at the leading target and changes reference loss only. The complete design has 9,216 balanced condition instances before reader and schedule comparisons. Enumerating the five uniform omissions gives 21,504 concrete variants including deliberate repeats. Each omission weighs 1/5 within its uniform condition. Every parent gets equal weight. **Twelve parents** determine the uncertainty calculation.
* The broker checks that identical panels produce the planned rate collisions. It deduplicates observations by tick and coordinates within parent, shuffles them, then sends the start and visible coordinate sets to the separate reader. The reader receives three sorted channels and a tick. There are no trial IDs, physical identities, factor flags, loss indices or labels in the request. The reader knows the base ellipse, possible rates and channel roles. It independently measures each frame against its start. The broker verifies a frame digest and reply schema before combining frames and applying labels.

## Primary result

At tick 6, predict all five positions using the **true rate** and a translation estimated from each visible ring. For each method, minimize total squared distance over every one-to-one assignment of visible targets into the five predicted slots. With one missing, leave exactly one predicted slot unmatched. Divide by visible count and take the square root. This oracle-assisted measure tests alignment under a known motion. No nearest prediction can be reused.

For each parent take outer RMS minus inner RMS, then subtract the corresponding gap with reference markers intact. Average over the four signed rates and 16 motion settings. RMS itself is nonnegative. A positive contrast means outer-ring alignment deteriorated more.

| Reference loss with one leading target missing | Inner RMS px | Outer RMS px | Gap px | Change in gap px |
|---|---:|---:|---:|---:|
| None | 5.014 | 5.016 | 0.002 | 0 |
| Leading pair | 7.159 | 14.398 | 7.239 | **7.237** |
| Trailing pair | 7.270 | 14.379 | 7.110 | 7.108 |
| Opposite pair | 4.996 | 5.001 | 0.005 | 0.004 |

The difference of differences was **7.2373 px** with a descriptive parent bootstrap interval of **6.7161 to 7.7907**. All 12 contrasts were positive, ranging from 6.0547 to 8.9576 px. Omitting one parent at a time gave 7.0809 to 7.3448 px. This met the local rule of a mean above 1 px, at least ten positive parents and a positive lower bootstrap limit. The 5,000 resamples vary only the twelve synthetic parents. They do not capture other simulators, clinical variability or alternative measurement rules.

A separate dynamic-programming assignment check shares the generator but reconstructs projection, masks and costs separately. It reproduced the mean and interval to six decimal places. The first check ranked each ring independently and gave 7.238742 px. Integer rounding can change the membership of a leading pair. Applying the planned shared outer ordering in the check resolved the discrepancy. The frozen reader, scorer and original results were unchanged.

## Controls and failure analysis

All remaining comparisons are exploratory. Values below are mean assignment RMS in pixels, balanced across all 16 motion settings. Fixed uses no translation. Targets, inner and outer use shifts in their visible centroids since tick zero. Symmetry uses the outer-ring pair-midpoint control. All methods leave scale and deformation uncorrected.

| Targets lost | References lost | Fixed | Targets | Inner | Outer | Symmetry |
|---|---|---:|---:|---:|---:|---:|
| None | None | 13.64 | 5.03 | 5.04 | 5.04 | 16.70 |
| None | Leading | 13.64 | 5.03 | 7.30 | 14.53 | 21.54 |
| None | Trailing | 13.64 | 5.03 | 7.26 | 14.38 | 20.97 |
| None | Opposite | 13.64 | 5.03 | 5.04 | 5.09 | 19.61 |
| Uniform | None | 13.52 | 10.91 | 5.02 | 5.03 | 15.60 |
| Uniform | Leading | 13.52 | 10.91 | 7.27 | 14.51 | 19.96 |
| Uniform | Trailing | 13.52 | 10.91 | 7.23 | 14.35 | 19.45 |
| Uniform | Opposite | 13.52 | 10.91 | 5.03 | 5.08 | 18.22 |
| Leading | None | 13.50 | 10.67 | 5.01 | 5.02 | 15.75 |
| Leading | Leading | 13.50 | 10.67 | 7.16 | 14.40 | 20.08 |
| Leading | Trailing | 13.50 | 10.67 | 7.27 | 14.38 | 19.59 |
| Leading | Opposite | 13.50 | 10.67 | 5.00 | 5.00 | 18.46 |

**Reference advantage reversed for the outer ring only.** With a missing leading target, the intact outer ring beat target recentering by 5.66 px. Under simultaneous leading loss it was worse by 3.73 px. The inner ring still improved on targets by 3.51 px. Similar outer-minus-inner differences with no target loss show that simultaneous loss of a target was not necessary for the radius effect.

**Motion controls.** With all nuisance factors off and intact detections, fixed RMS was 0.325 px, a quantization floor. With leading loss on both channels, fixed RMS was 5.02 px when translation was off and 21.97 px when on. The outer-minus-inner contrast barely changed with translation. Contraction and zoom can offset one another. Those estimates average over the prespecified amplitude ranges.

| Motion switched on | Mean change in primary contrast, px | Range across parents, px |
|---|---:|---:|
| Contraction | −1.116 | −2.063 to +0.104 |
| Asymmetric deformation | −0.260 | −1.492 to +0.830 |
| Translation | +0.016 | −0.109 to +0.096 |
| Zoom | +0.583 | +0.098 to +1.206 |

**Symmetry failed under deformation.** With simultaneous leading loss and D off, averaging the densest 1.5 px cluster of outer-ring pair midpoints gave 4.36 px versus 14.20 px for the outer centroid. With D on, symmetry gave **35.81 px** versus 14.60 px. A post-run diagnostic counted cluster support once per parent and motion cell. With D off all 96 had three supporting midpoints. With D on, 60 of 96 had only one and 36 had two. With one, the lexicographic tie rule picks an extreme midpoint. This is a failure of this particular fixed-radius estimator. No replacement threshold was selected.

## Motion answers and identity

The reader minimizes mean squared assignment error across panels at each signed rate. Exact score ties flag abstention. A forced answer still uses the lowest tied signed rate. Two opposite paths at one speed must both be correct for pair credit. At tick 6 the broker compares assigned identities with their physical starting identities. A visible target assigned a hidden identity counts as wrong. Two visible targets exchanging identities count as one reciprocal swap. Longer cycles and isolated mismatches contribute to wrong-identity rates only.

The four uneven ticks (0, 6, 8, 12) permit 100% forced and pair accuracy. Five regular ticks (0, 3, 6, 9, 12) leave the fast opposite paths identical, capping those scores at 75% and 50%. Endpoints alone gave 25% forced, zero pairs and 100% ties throughout. These are within-parent deterministic bounds. The reader can also tie distinct inputs. Independent uniform guesses average 25% forced and 6.25% paired.

With **no loss** all five methods reached the respective four- and five-view ceilings. Four views had no ties or identity errors. Five views had 50% ties and 25% identity errors. Neither schedule produced reciprocal swaps. Below, **both leading masks are active**. Each row averages 768 paths, 384 opposite pairs and four visible targets per path. Only the twelve parents vary independently by design.

| Correction | Views | Forced % | Both % | Ties % | Wrong identities % | Reciprocal swaps per 100 paths |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 4 | 52.08 | 52.08 | 0 | 47.92 | 0 |
| Targets | 4 | 100 | 100 | 0 | 0 | 0 |
| Inner | 4 | 100 | 100 | 0 | 0 | 0 |
| Outer | 4 | 81.77 | 81.77 | 0 | 18.23 | 0 |
| Symmetry | 4 | 86.20 | 86.20 | 0 | 17.12 | 0 |
| Fixed | 5 | 68.23 | 45.31 | 53.39 | 30.76 | 2.08 |
| Targets | 5 | 75 | 50 | 50 | 25 | 0 |
| Inner | 5 | 75 | 50 | 50 | 25 | 0 |
| Outer | 5 | 75 | 50 | 50 | 25 | 0 |
| Symmetry | 5 | 70.18 | 47.14 | 50.78 | 32.03 | 1.95 |

The four-view outer reader scored 96.04% under uniform single-target loss with leading reference loss, versus 81.77% when the leading target disappeared. Uniform averaging includes the leading omission. This gap concerns dependence between missing targets and missing landmarks. Zero reciprocal swaps did not imply intact identities.

**Known-rate check.** In the same leading condition the outer method had zero assignment identity errors with the correct rate supplied, versus 18.23% using the four-view answer. Symmetry gave 8.33% and 17.12% respectively. The archive's `linked` field separately rotates each visible target's own initial angle at the true rate and measures RMS to that same identity. With leading co-loss it gave 14.39 px for outer and 21.59 px for symmetry. Assignment templates canonicalize whole-slot rotations for exact aliases. Initial coordinates are rounded, so the two template sets can differ slightly even with correct identities. Their RMS difference is not a pure identity penalty.

### Independent review and numerical sensitivity

The separate review reproduced the primary effect and interval. Its independent implementation differed in 105 of 15,360 numeric CSV entries. Exact floating-point equality makes the five-view tie count sensitive to summation. The [post-run audit](../research/specialty_checks.py) changes only how the per-panel losses are added for this comparison. With simultaneous leading loss and 768 paths, the original fixed reader tied on 410 (53.39%) versus 420 (54.69%) using `math.fsum`. Symmetry tied on 390 (50.78%) versus 406 (52.86%). Forced hits stayed at 524 and 539 respectively. These are decoder ties, distinct from theoretical collisions.

For a future version, compute each mean squared panel error using `math.fsum` divided by panel count. Treat scores within **1e−9 squared pixels** of the minimum as tied, abstain on multiple candidates and force the smallest tied rate. The [regression](../research/test_specialty_checks.py) exercises both sides of the tolerance. This post-review rule leaves the original exact-tie decoder, plan, table and scores unchanged.

**Hidden identity assigned.** With one detection missing, check whether the unmatched predicted slot equals the actual missing identity. With four views and simultaneous leading loss, the outer reader left the wrong slot unmatched on **140/768** paths despite zero reciprocal swaps. It did so on **0/768** with the true rate supplied. This is a path-level error, separate from the fraction of visible markers mislabeled.

## Replay and scope

Run from the checkout root. Python 3.9.6 on the Mini used the existing MS1 macOS sandbox helper and its Pillow dependency. No third-party inference or data access. The normal path probes permitted startup and child-specific file denial, then uses a fresh network-denied, checkout-denied reader per parent. Failure stops that path. The explicit in-process option tests arithmetic only. It does not check process isolation.

~~~sh
python3 -B research/motion_factorial.py dev
python3 -B research/motion_factorial.py eval
python3 -B research/motion_factorial.py eval --in-process --cells | cmp - reports/motion-factorial-cells.csv
python3 -B -m unittest discover -s research -p 'test*.py'
python3 -B research/verify.py
python3 -B audit/validate_ecosystem.py
~~~

The original Mini session reported 10,776 distinct tick/frame observations across 12 sandboxed batches with no missing or rejected results. The independent reviewer could not start the macOS sandbox. Subprocess isolation was not independently verified. The explicit in-process replay gave the same aggregate CSV digest as the sandbox run. Each row averages parents and four rates within C/D/T/Z, loss and correction. `rms` and `linked` are pixels. `oracle_wrong` is the visible mismatch fraction at the true rate. Schedule suffixes `hit`, `pair`, `tie` and `wrong` are fractions. `swaps` is a count per path. The 16-cell sequence of primary contrasts in binary CDTZ order from 0000 to 1111 is 8.256, 7.490, 8.286, 7.526, 7.966, 7.436, 7.935, 7.466, 5.888, 7.794, 5.912, 7.786, 5.640, 7.367, 5.684 and 7.366 px.

| SHA-256 scope | Digest |
|---|---|
| Plan | `e6ed8a65b8e05b48889a1cf4b1679f2545eece220e86c358d6cced077d85096c` |
| Generator and broker | `fa8ebf9d8eb3b29bba359d39f186fa1b922063cf891bf347344d8d4a6612e21e` |
| Reader | `7e3eaefe94f367e5910c9678a74e4638dae58848bcac8ba6e461a5936a9dc306` |
| Evaluation starts and frame banks in seed order | `28e5cc426f6e5c616aba2551e76ecc1ab4f7384c85018a6c96e0e12e07502d7f` |
| Aggregate CSV | `2f87a3fbb14c27d085c3150acfee7ef5b5e2372f7a1609a908b833760bc02ed2` |

**Review checkpoint.** At the initial MF1 checkpoint, all 63 research tests passed, including 13 MF1 tests. Three post-run checks cover the complete table, the alternative assignment calculation and midpoint support. Phase C and ecosystem checks passed. The read-only candidate scan covered 228 paths, 29 frozen snapshot files and 434 local links with zero sensitive-pattern flags. No historical receipts were refreshed. VH1, MS1 and the guide are unchanged.

**Next practical test.** On fresh geometry, compare an estimator that declines a center when too few independent midpoint pairs agree against a fixed centroid at matched coverage. Vary field deformation and hide neighboring versus opposite references at equal counts. Freeze the support rule on development only. Before considering real video, require explicit rights and privacy review, stable parent-operation links, persistent target identities, timestamped visibility and independent reference labels. Phase or camera-direction labels alone cannot score identity swaps.
