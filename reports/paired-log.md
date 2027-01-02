# Exposure logs under clock changes, delayed pulses and motion

When the recorded time moved back two ticks and the pulse was two ticks late from the same exposure, both pointed to the same wrong time. The pulse reader recovered **0 of 96 complete clocks in each phantom**. A noisy, incomplete exposure log on a separate time base recovered 60 ring sequences and 48 inlet sequences. A log tied to the delayed word recovered none.

[Interactive replay](../docs/index.html#imaging/log) · [Design before generation](paired-log-plan.md) · [Generator and readers](../research/paired_log.py) · [Numerical results](paired-log.json) · [Browser inputs](../docs/paired-log-data.js) · [Tests](../research/test_paired_log.py)

## Clock recovery

Each geometry has 96 fresh synthetic trajectories. All conditions reuse the same 96 within a geometry. An exact clock gets all eleven timestamps right. Ties keep recorded time, so ties can count as exact when there was no jump. The entries below show exact counts followed by ties in parentheses. The three error columns give mean position error in pixels on clean images. The [full table](paired-log.json) also gives mean absolute timing errors in ticks, the shared-delay log and all image conditions.

| Phantom | Clock jump | Pulse delay onset | Pulse | Separate log | Shared-delay log | Recorded px | Pulse px | Separate log px |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Ring | −2 | None | 58 (24) | 60 (36) | 60 (36) | 2.14 | 1.50 | 1.70 |
| Ring | 0 | None | 96 (5) | 96 (1) | 96 (1) | 1.28 | 1.28 | 1.28 |
| Ring | +2 | None | 51 (32) | 54 (42) | 54 (42) | 1.89 | 1.51 | 1.60 |
| Ring | −2 | Matched | 0 (6) | 60 (36) | 0 (1) | 2.14 | 2.15 | 1.70 |
| Ring | 0 | Matched | 26 (26) | 96 (1) | 42 (42) | 1.28 | 1.92 | 1.28 |
| Ring | +2 | Matched | 11 (39) | 54 (42) | 59 (37) | 1.89 | 1.89 | 1.60 |
| Ring | −2 | Independent draw | 4 (9) | 60 (36) | 1 (14) | 2.14 | 2.11 | 1.70 |
| Ring | 0 | Independent draw | 33 (33) | 96 (1) | 37 (37) | 1.28 | 1.79 | 1.28 |
| Ring | +2 | Independent draw | 25 (37) | 54 (42) | 30 (39) | 1.89 | 1.78 | 1.60 |
| Inlets | −2 | None | 44 (37) | 48 (48) | 48 (48) | 3.57 | 2.82 | 2.81 |
| Inlets | 0 | None | 95 (7) | 96 (1) | 96 (1) | 2.10 | 2.12 | 2.10 |
| Inlets | +2 | None | 49 (35) | 56 (40) | 56 (40) | 3.21 | 2.50 | 2.57 |
| Inlets | −2 | Matched | 0 (7) | 48 (48) | 0 (0) | 3.57 | 3.57 | 2.81 |
| Inlets | 0 | Matched | 35 (35) | 96 (1) | 40 (40) | 2.10 | 3.00 | 2.10 |
| Inlets | +2 | Matched | 9 (37) | 56 (40) | 61 (35) | 3.21 | 3.29 | 2.57 |
| Inlets | −2 | Independent draw | 6 (14) | 48 (48) | 2 (10) | 3.57 | 3.51 | 2.81 |
| Inlets | 0 | Independent draw | 32 (32) | 96 (1) | 43 (43) | 2.10 | 2.98 | 2.10 |
| Inlets | +2 | Independent draw | 12 (39) | 56 (40) | 40 (38) | 3.21 | 3.15 | 2.57 |

On accurate clocks with the matched delay, the pulse introduced errors in 70 ring sequences and 61 inlet sequences. All remaining correct pulse decisions in those rows came from ties. The separate log preserved all accurate clocks. The record of the received word introduced 54 and 56 wrong changes respectively. Without a delay, both log readers see identical observations.

Exact clock recovery and mean position error can rank the readers differently. With only a +2 jump, the separate log had more complete recoveries in both geometries. Its mean position error was slightly higher. Both paired intervals for that error difference include zero. An onset error can affect just one exposure, whereas falling back to the original clock leaves every later exposure shifted.

## Motion with known capture times

Each row uses the same 2,304 query positions per phantom. Both error means include every query. Raw uses the brightest pixel. Local subtracts a horizontal offset interpolated from nearby rail marks. A separate saturation filter withholds a position if any exposure carrying positive interpolation weight reaches 255. A retained miss exceeds two native pixels.

| Phantom | Section image | Raw px | Local px | Retained | Retained misses |
|---|---|---:|---:|---:|---:|
| Ring | Clean | 1.21 | 1.28 | 2304 | 375 |
| Ring | Both bend | 3.33 | 1.36 | 2304 | 442 |
| Ring | Only target bends | 3.33 | 3.35 | 2304 | 1777 |
| Ring | Glare at 255 | 4.39 | 4.46 | 1646 | 252 |
| Ring | Glare at 240 | 4.39 | 4.46 | 2304 | 879 |
| Inlets | Clean | 2.06 | 2.10 | 2304 | 982 |
| Inlets | Both bend | 3.65 | 2.17 | 2304 | 1022 |
| Inlets | Only target bends | 3.65 | 3.65 | 2304 | 1883 |
| Inlets | Glare at 255 | 4.88 | 4.92 | 1634 | 659 |
| Inlets | Glare at 240 | 4.88 | 4.92 | 2304 | 1306 |

Changing only the rail left the uncorrected image positions unchanged. Local correction helped when the rail bent with the target. With a stationary rail the differences were near zero. The glare peak stayed above the target peak of 220 in both versions. Dimming glare changed which estimates were retained while leaving the location errors unchanged. The increase in retained misses measures a change in coverage and cannot be interpreted as worse localization on the same retained ticks.

## Paired contrasts

Brackets give descriptive 95% intervals over trajectories. Timing rows use clean images. Positive values in the first four rows favor the independent log. The next two use actual exposure times and positive values favor rail correction. The last row gives a difference in counts per trajectory.

| Difference | Ring | Inlets |
|---|---:|---:|
| Pulse minus log, +2 jump alone (px) | −0.10 [−0.21, 0.01] | −0.08 [−0.27, 0.11] |
| Pulse minus log, matched delay alone (px) | 0.64 [0.51, 0.78] | 0.89 [0.71, 1.09] |
| Pulse minus log, −2 jump with matched delay (px) | 0.45 [0.34, 0.57] | 0.76 [0.57, 0.97] |
| Shared-delay log minus log, matched delay alone (px) | 0.42 [0.30, 0.54] | 0.84 [0.65, 1.05] |
| Raw minus local, both bend (px) | 1.97 [1.86, 2.08] | 1.48 [1.34, 1.62] |
| Raw minus local, stationary rail (px) | −0.02 [−0.06, 0.02] | 0.00 [−0.03, 0.03] |
| Retained misses at 240 minus 255 | 6.53 [6.23, 6.82] | 6.74 [6.48, 6.99] |

## Design and limits

[PV2](paired-signal.md) supplied the change onset to the reader. Here the onset is hidden. [RP4](exposure-gap.md) tested exposure identity. Here the log can lose timestamps or record a time one tick early or late. The pairing of each log entry to its section is assumed correct. This favors the independent log and leaves frame swaps untested.

* Capture starts at tick 4 with successive gaps drawn uniformly from 3, 4 or 5 ticks. The change begins at a uniformly drawn fourth through eighth exposure. The matched delay starts at that index even for a zero jump. A separate onset draw can coincide. The pulse word consists of three random bits per tick, independently flipped with probability 0.15 on reception. A delayed receiver sees the word from two ticks earlier.
* The independent log samples the exposure tick. The shared-delay control samples the timestamp of the word instead. Both omit the same 20% in expectation and use identical jitter draws of −1, 0 and +1 with probabilities 0.15, 0.70 and 0.15. Each reader compares no change with a single ±2 step at each allowed index. It discards non-increasing clocks. The pulse minimizes differing bits and each log minimizes total absolute discrepancy over available entries. No positions enter this fit.
* [PV1 trajectories](../research/paired_view.py) supply the continuous labels. [PV2 rendering](../research/paired_signal.py) supplies noisy 80 × 56 sections, a separate five-dot rail and a sinusoidal horizontal displacement of amplitude five pixels. A stationary rail keeps its localization noise. Glare occurs at one randomly selected fourth through seventh exposure. The two intensities share a center. Glare and deformation are tested separately. Position estimates use offline linear interpolation at ticks 8 through 31, including later samples. The display uses the first seed in each block and rescales its vertical axis to fit both curves.
* For each contrast, resample 96 paired trajectory differences with replacement 2,000 times and take sorted entries 50 and 1,950 counting from one. The intervals describe variability under these generators. No model was fitted to the evaluation set. There are no patient images, physical measurements, clinical thresholds or real scanner timing estimates.

## Procedure-specific interpretation

**Mitral annuloplasty.** The [suture detection paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [AdaptOR label description](https://adaptor2021.github.io/datasetinfo/) motivate evaluating individual points. Here a single mark follows a simulated ring. The stationary rail condition tests the assumption that a reference moves with the mark. A subsequent experiment should score identity swaps between two separately labeled neighbors during occlusion.

**Cystoscopy during prolapse repair.** The [two-inlet phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) provides the bench context. This replay tracks the brighter inlet, without simulating flow. Exposure, pump command and visible onset need distinct labels. [BE2](pulse-evidence.md) provides a separate optical pulse control.

**Radiology and camera alignment.** Both views have a common coordinate plane by construction. The exposure log does not detect a wrong plane, a wrong frame identifier or motion through a slice. Independently perturbing plane angle and log pairing would test those remaining assumptions.

## Reproduce

Run `python3 -B research/paired_log.py` with Python 3.12, then `python3 -B -m unittest discover -s research -p test_paired_log.py`. The plan hash checks local consistency without an external timestamp. The tests reconstruct the displayed clock fits and interpolated positions from stored observations. No downloads are required.
