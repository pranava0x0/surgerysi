# Stereo depth after a camera delay

[Mitral ring](https://pranava0x0.github.io/surgerysi/#imaging/stereo) · [Bladder inlets](https://pranava0x0.github.io/surgerysi/#imaging/stereo/ports) · [Design and follow-ups](stereo-delay-plan.md) · [Simulation](../research/stereo_geometry.py) · [Results and first paths](stereo-geometry.json)

A delayed right image changes the apparent separation of the two views of a moving point. A depth calculation can interpret that motion as a change in distance. In a second test on recorded robot motion, a timing score often looked good even after the joint and image windows were deliberately mismatched.

## Depth in the synthetic scenes

The ring represents a mark on a saddle-shaped mitral repair ring. The bladder view represents the rim of one of two inlets during a simulated cystoscopy inspection. The [mitral phantom study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder simulator thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) give procedural context. All dimensions, trajectories and faults here are invented. No anatomy was measured. No patient images, surgical recommendations or clinical endpoints enter either study.

Each geometry has 64 held-out paths, paired across conditions. Numbers below are median absolute depth errors in arbitrary scene units over frames with a depth estimate. The last column counts paths where the search found the exact four-frame delay with a fitted boundary within three frames of the injected onset. An accurate depth estimate can occur with a wrong lag.

| Surface and condition | Same frame | One lag | Fixed split | Find jump | Known times | Jump recovered |
|---|---:|---:|---:|---:|---:|---:|
| Ring, steady | 0.56 | 0.78 | 0.85 | 0.56 | 0.56 | 0 false steps |
| Ring, jump at 64 | 1.76 | 7.40 | 0.88 | 0.68 | 0.56 | 38/64 |
| Ring, jump at 88 | 0.98 | 5.18 | 1.73 | 0.66 | 0.56 | 37/64 |
| Ring, glare | 1.17 | 4.55 | 0.81 | 0.66 | 0.57 | 38/64 |
| Ring, local bend | 1.73 | 11.37 | 0.56 | 0.56 | 0.56 | 60/64 |
| Inlet, steady | 0.56 | 0.71 | 0.72 | 0.56 | 0.56 | 0 false steps |
| Inlet, jump at 64 | 1.63 | 6.79 | 0.72 | 0.60 | 0.55 | 49/64 |
| Inlet, jump at 88 | 0.96 | 5.00 | 1.11 | 0.60 | 0.55 | 45/64 |
| Inlet, glare | 1.12 | 3.78 | 0.69 | 0.60 | 0.54 | 43/64 |
| Inlet, local bend | 1.92 | 18.07 | 0.54 | 0.54 | 0.54 | 64/64 |

The moving tests above use 5,120 estimates per cell except under glare. There the fixed split uses 2,560 and the others use 4,352. Its lower coverage excludes the entire delayed half. Under a late jump the search reduced median absolute error relative to same-frame pairing on 56 ring and 61 inlet paths, using common frames within each path. Under noise-free stillness the motion readers all abstained. Direct and known-time depth were exact despite the time mismatch.

### What the readers observe

- Each seed generates a different oscillation and phase over 128 frames. Both views observe the horizontal position of a known mark with independent Gaussian noise of standard deviation 0.18 pixels. A rectified projection uses focal length 180 pixels and baseline 12 scene units. Depth equals 2160 divided by positive left minus right disparity. This assumes correct detection and correspondence. The browser draws the first path obliquely and moves its estimated marker along the depth axis. The lower traces show depth for frames 12–115 and clip at the plot edges.
- The right record repeats four frames beginning at index 64 or 88, then stays delayed. Glare removes right observations 85–96. Local bending displaces adjacent vertices with distance-dependent weights. Glare and bend each accompany the midpoint jump. These are coordinate tests, with no pixel-level glare detector.
- One lag maximizes velocity correlation over shifts −6 to +6 using left indices 12–51 and 76–115. Fixed split fits those intervals separately. Both require half the indices and valid observations at every candidate lag. The score uses the same two interior intervals for depth. Known times selects the earliest corresponding capture.
- Find jump assumes an initially aligned pair and at most one positive delay. It searches boundaries 24–103 and shifts 1–6, minimizing summed absolute horizontal velocity mismatch with a four-pixel cost for adding a step. A candidate shifts the right velocity starting at the difference ending on the boundary. All candidates use the same valid velocity indices. At least 50 must remain and each side needs 12. Repeated frames allow several equivalent seams. The search chooses the smallest shift then earliest boundary on exact ties. It uses future observations and cannot date a physical clock fault uniquely.
- The [pilot scores](stereo-geometry.json) use separate seeds. The fixed split worsened median error for the late jump in both pilot scenes. We added the search after that observation and evaluated all readers on the fresh seeds listed in the [design](stereo-delay-plan.md). Variation across paths describes this generator only.

### One pixel of vertical camera error

[Follow-up design](stereo-delay-plan.md) · [Projection and fitting code](../research/stereo_geometry.py) · [Per-path changes and errors](stereo-geometry.json)

In this camera model the same mark should occupy the same image row in both views. We ran the step search on vertical position starting at frame 1 in place of horizontal velocity, with independent noise of 0.18 pixels per eye. The table uses 64 new paths per surface. Steady counts false jumps. Other rows count recovery of the exact delay within three frames of onset. The last two columns add one pixel to every observed right row. The final column subtracts the median right-minus-left difference over the first 20 frames.

| Surface and test | Horizontal velocity | Vertical position | Vertical +1 px | After correction |
|---|---:|---:|---:|---:|
| Ring, steady | 0 | 0 | 25 | 0 |
| Ring, jump at 88 | 34 | 43 | 18 | 44 |
| Ring, glare | 30 | 45 | 3 | 47 |
| Ring, local bend | 59 | 44 | 16 | 48 |
| Inlet, steady | 0 | 0 | 28 | 0 |
| Inlet, jump at 88 | 44 | 46 | 10 | 48 |
| Inlet, glare | 44 | 50 | 2 | 49 |
| Inlet, local bend | 62 | 49 | 7 | 50 |

Vertical position recovered more late jumps and fewer jumps during local bending than horizontal velocity. A static row offset alone caused false jumps. The correction assumes initially aligned frames and a constant offset. Subtracting the initial median cancels the added constant by construction. With and without that offset the corrected fits were identical. During glare, median absolute depth error changed from 1.03 to 0.59 scene units for the ring and from 0.91 to 0.56 for the inlet after correction. All readers issued 4,352 estimates during glare and 5,120 otherwise. The recorded robot clips supply no evidence about this calibration test.

## Robot motion and the wrong-window control

[Dataset at the tested revision](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data) · [Original paper](https://arxiv.org/html/2412.12238v1) · [Extraction](../research/crcd_motion.py) · [Readers](../research/stereo_delay.py) · [Range hashes, estimates and counts](stereo-delay.json)

UIC Surgical Innovation and Training Lab, Oh et al., Comprehensive Robotic Cholecystectomy Dataset (CRCD), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted two short stereo excerpts and joint records into motion differences and imposed artificial timing changes. This ex vivo porcine gallbladder task supplies no mitral or bladder recordings. The released rows share a time base. We have no independent capture clock and cannot infer physical latency.

| Reader | Paired change within one frame /40 | Wrong joint window /360 | Raw estimate near added shift /40 | Paired mean absolute change error |
|---|---:|---:|---:|---:|
| No change | 0 | 0 | 0 | 3.00 |
| Lagged correlation | 28 | 215 | 5 | 2.33 |
| Peak pairs and median clock | 13 | 108 | 4 | 3.50 |
| Ridge and correlation | 29 | 217 | 11 | 1.25 |

The ridge fit recovered only one more change than simple correlation. One wrong-window rotation also scored 29/40 and another scored 30/40. Translating a chance peak can reproduce the imposed change. The score alone cannot confirm that the streams correspond. Native ridge estimates ranged from −8 to +6 frames, including boundary solutions. The raw column compares a shifted estimate with the injection alone, an assumption of zero native lag. It is a sensitivity check. Neither column establishes native accuracy.

### Extraction and scoring

- We requested 191,488,156 payload bytes in 22 ranges for the scored inputs. First shard, rows 1000–1999 of [A_1](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data/A_1) for fitting and [B_1](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data/B_1) for testing. Each has ten disjoint consecutive 100-frame groups. The median of the ten window median row spacings was 18.3334 ms in A and 16.6993 ms in B. We score in frame indices. No resampling or assumption of an exact 60 Hz clock.
- Each group yields 99 differences. Convert each eye to grayscale, box resize to 160 by 90, take mean absolute pixel change and average the two eyes. Take absolute first differences of six measured joint coordinates on each arm. The simple sum mixes coordinate scales. Ridge standardizes the 12 predictors on A, fits 990 differences with an unpenalized intercept and penalty 20, then freezes all parameters. There is no frame-level train/test split.
- Positive shift means image later. Slice the original series with five samples of margin on each side. For each imposed shift, use the central 60 joint indices and identical support across image lags −8 through +8. Pearson correlation compares image change with either the joint sum or ridge prediction. Peak pairs the maxima of image and summed joint change within each of four bins, then evaluates the existing [median slope and intercept](../research/paired_anchor.py) at the center. The peak extraction is new. The original clock study used independently delivered events.
- Compare each shifted estimate minus its own native estimate with −4, −2, +2 or +4. Zero is a reused baseline, excluded from the 40 trials. All methods issued all estimates and rejected the ten missing-image, ten frozen-image and ten frozen-joint controls each. Near-stationary windows remain eligible. The exploratory mismatch repeats every nonzero cyclic reassignment of the ten B joint windows. These are repeated measurements from one evaluation recording. No independent-trial significance test or claim of transfer to another recording is justified.

### Identifying the matching motion

For each unshifted B image window we ranked all ten B joint windows by peak correlation over the same lag range. Each query could pick any candidate, including a window already selected. We counted a tie at the lowest tied rank. The matching window ranked first for 4 of 10 ridge predictions and 2 of 10 joint sums. This measures correspondence on one short excerpt. The ten adjacent windows cannot establish performance on other sessions. The [score matrices](stereo-delay.json) use image queries as rows and joint candidates as columns in acquisition order. See [identify](../research/stereo_delay.py) for the frozen comparison.

## Reproduction

Use Python 3.12 with NumPy 2.2.6. The optional online extraction also uses PyArrow 20.0.0, Pillow 12.2.0 and curl with HTTPS range support. Give the extractor an unused scratch filename outside the checkout. Only the first command accesses the dataset. The last two commands can run directly from the committed scores.

```sh
python3 research/crcd_motion.py "$FEATURE_FILE"
python3 research/stereo_delay.py "$FEATURE_FILE"
python3 research/stereo_geometry.py
python3 -m unittest discover -s research -p test_stereo_delay.py
```
