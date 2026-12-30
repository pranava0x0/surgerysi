# Two light cycles and shared clock drift

[Ring experiment](../docs/index.html#imaging/dual) · [Inlet experiment](../docs/index.html#imaging/dual/ports) · [Design before scoring](paired-dual-plan.md) · [Full scores](paired-dual.json) · [Simulator and readers](../research/paired_dual.py)

Glare can hide more than half of a short light cycle. In [the single-light test](paired-readout.md) that made the scan appear to reverse. Here a second light takes twice as long to repeat. The tracker uses it to estimate how much of the short cycle the camera missed.

On ring camera A with a clock jump and a wide gap, combining the lights reduced mean absolute timing error from 1.084 to 0.007 ticks compared with bridging the gap on the short cycle alone. The long cycle alone already gave 0.014 ticks and the same number of correct columns as the two together. Motion still mattered. Adding horizontal distortion reduced two-light hits from 472 to 451 for ring A and from 464 to 443 for inlet B.

**Agreement missed shared drift.** When both lights ran 4% fast, the quarter-tick check accepted every reading. On ring A, 384 of 480 accepted times missed by more than half a tick, yet the tracker found the correct column 471 times. Mean absolute time error was 0.691 ticks and interval error was only 0.063. On inlet B, 440 accepted times missed by more than half a tick and 465 columns were correct. Both views shared the timing error.

## Wide gap with a target clock step

Each cell gives mean absolute row time error in simulated ticks / correct columns out of 480. The short and long columns both take the shortest phase change across the gap. Within uses only adjacent rows of the short signal. Dual uses both light periods. Each camera assignment reuses the same 96 paths within its geometry.

| Geometry | Camera | Center | Short | Within | Long | Dual |
|---|---|---:|---:|---:|---:|---:|
| ring | A | 0.822 / 457 | 1.084 / 459 | 0.044 / 471 | 0.014 / 472 | 0.007 / 472 |
| ring | B | 0.885 / 447 | 1.298 / 452 | 0.044 / 466 | 0.014 / 465 | 0.007 / 465 |
| inlet | A | 0.894 / 448 | 1.338 / 449 | 0.043 / 469 | 0.014 / 469 | 0.007 / 469 |
| inlet | B | 0.878 / 447 | 1.436 / 437 | 0.042 / 465 | 0.013 / 464 | 0.007 / 464 |

The first two comparisons give differences in absolute time error in ticks. The last compares tracking accuracy in percentage points. Brackets show paired descriptive 95% intervals.

| Geometry | Camera | Short minus dual | Long minus dual | Dual minus short tracking |
|---|---|---:|---:|---:|
| ring | A | 1.077 [0.858, 1.312] | 0.007 [0.006, 0.008] | 2.708 [1.250, 4.375] |
| ring | B | 1.291 [1.048, 1.529] | 0.007 [0.006, 0.008] | 2.708 [1.042, 4.583] |
| inlet | A | 1.331 [1.079, 1.585] | 0.007 [0.006, 0.008] | 4.167 [2.083, 6.250] |
| inlet | B | 1.429 [1.175, 1.675] | 0.006 [0.005, 0.007] | 5.625 [3.333, 8.125] |

## Cost of falling back to the camera clock

The check rejects a two-light estimate if it differs from the long reading by more than a quarter tick or if that reading is missing. It then uses the reported center timestamp. With just the long light running fast on ring A, the check rejected every target reading and mean absolute error rose from 0.007 to 0.822 ticks. When the long light disappeared for two frames, the unchecked reader used the short within-strip fit on those frames. The check used the camera clock instead. Both policies always issued a position.

Each entry is the checked minus unchecked mean absolute time error in ticks, including all fallbacks. A positive value means checking increased error. Shared drift produced no difference because both readers accepted the same times.

| Geometry | Camera | Short fast | Long fast | Both fast | Long missing |
|---|---|---:|---:|---:|---:|
| ring | A | 0.131 [0.070, 0.194] | 0.815 [0.753, 0.879] | 0.000 [0.000, 0.000] | 0.319 [0.290, 0.350] |
| ring | B | 0.137 [0.071, 0.208] | 0.878 [0.811, 0.947] | 0.000 [0.000, 0.000] | 0.342 [0.311, 0.373] |
| inlet | A | 0.205 [0.163, 0.250] | 0.887 [0.845, 0.931] | 0.000 [0.000, 0.000] | 0.357 [0.335, 0.379] |
| inlet | B | 0.130 [0.089, 0.172] | 0.871 [0.831, 0.914] | 0.000 [0.000, 0.000] | 0.347 [0.327, 0.368] |

## Methods and controls

- **Images.** Use [synthetic ring and inlet paths](../research/paired_view.py) with consecutive seeds beginning at 36100000 and 36110000, disjoint from the prior test. Sample an independent sign and center-to-edge duration from 1.2 to 1.65 ticks per camera per path. Use [irregular capture](../research/paired_beacon.py) and the [rolling row simulator](../research/paired_readout.py). Each light has four complementary channels integrating for 0.6 ticks, independently perturbed by integer noise from −6 to +6. Co-exposed rows share timing. Nominal periods are five and ten ticks.
- **Factors.** Cross inner versus outer strips, stable versus stepped target timestamp, and unchanged versus distorted motion. The strips retain rows 4–7 and 48–51 or 0–3 and 52–55 respectively. Saturate all other rows on both lights. The [one-tick jump](../research/paired_replay.py) begins in frame four, five or six with random sign. Distortion shifts both tracking images sideways by 5 sin(2π row / 56 + 0.41 time) pixels. On the outer stepped condition without distortion, change either light or both to 4% fast from time zero, slow the short light by 4%, omit the long signal at frames five and seven on both cameras, or remove the competing point. These controls change one condition at a time.
- **Readers.** Reject opposite-channel differences with vector magnitude below 60. Fit the long phase slope across rows using shortest increments. Predict the short phase change from this slope and choose the nearest five-tick branch for each increment. Fit a line through the resulting short phases, align each vector to the observed mark row and choose the cycle nearest the long reading there. This depends on the long signal resolving the gap and a limited clock offset. No independent absolute time reference enters the readers. The long reader falls back to center when absent. Two agreement checks use thresholds of 0.25 and 0.50 ticks. Report accepted-only statistics separately, leaving the mean undefined when none qualify.
- **Tracking.** The [peak detector](../research/paired_arrival.py) supplies a column and a brighter competitor six pixels away for ambiguous frames. Use three warm-up pairs. At delivery the [switch tracker](../research/paired_gaps.py) interpolates available clear neighbors or forecasts from four previous slots using [frozen weights](paired-arrival.json) and its own earlier calls. No fitting. Score frames four through eight including pre-jump decisions. Time is absolute error at the target row. Interval is absolute error of the signed difference to the last delivered other view. Hits match the undistracted column. True time is a scoring diagnostic.
- **Uncertainty.** Use 2000 paired resamples of 96 whole paths with seed 1818 and sorted ranks 50 and 1950. No multiplicity adjustment. Results depend on the selected periods, noise, offset range, gap geometry and motion. The long reading also chooses the short cycle, so their agreement is not an independent validation.

The [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) give context only. These synthetic tests do not measure stitch quality, flow onset, hardware performance or clinical outcomes.

Run `python3 -B research/paired_dual.py` to check the design and model hashes and regenerate the scores and [browser data](../docs/paired-dual-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_dual.py` for [replay and control checks](../research/test_paired_dual.py).
