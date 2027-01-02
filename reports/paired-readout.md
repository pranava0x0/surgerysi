# Scan direction through interrupted light strips

[Interactive ring](../docs/index.html#imaging/readout) · [Inlet](../docs/index.html#imaging/readout/ports) · [Measurements and example pixels](paired-readout.json) · [Simulator and scoring code](../research/paired_readout.py)

The [previous experiment](paired-patch.md) supplied the scan direction. Here each camera can scan either way. A light cycles every five simulated ticks. Its brightness across rows carries a timing signal even when the camera clock jumps. Glare can hide enough rows to make the cycle ambiguous.

## Initial experiment

In the [original design](paired-readout-plan.md), the split mask left eight rows visible at each edge. With the nominal light rate both fitted readers got all 480 directions right in each camera and geometry, at both scan speeds combined. Bridging the gap reduced mean absolute row time error by about 0.01 ticks. Tracking differed by at most one decision. The first 16 rows alone gave identical fits. With a light running 4% fast and clocks stable, the across-gap fit got only 404 of 480 directions right on ring A. The within-strip fit got all 480 right but still missed absolute time by 0.690 ticks on average. Its interval error was only 0.064 ticks because the views shared the light drift.

Each entry gives the paired mean and a descriptive 95% interval. Split and top compare time error across minus within. Hits compare within minus across on the split mask in percentage points. Fast and slow compare within-strip time error minus interval error with stable clocks. Time units are ticks.

| Geometry | Camera | Split | Top | Hits | Fast | Slow |
|---|---|---:|---:|---:|---:|---:|
| ring | A | -0.011 [-0.012, -0.009] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.625 [0.621, 0.630] | 0.625 [0.621, 0.630] |
| ring | B | -0.011 [-0.012, -0.009] | 0.000 [0.000, 0.000] | 0.208 [0.000, 0.625] | 0.694 [0.689, 0.699] | 0.692 [0.687, 0.696] |
| inlet | A | -0.010 [-0.011, -0.008] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.628 [0.624, 0.632] | 0.629 [0.625, 0.633] |
| inlet | B | -0.009 [-0.011, -0.008] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.693 [0.689, 0.697] | 0.696 [0.692, 0.700] |

## Follow-up on new paths

After seeing the initial scores, we [specified a mask comparison](paired-readout-followup.md) on fresh paths. Each camera takes 1.6 ticks from center to edge. Both layouts retain four rows per strip, with the same point images, timestamps, light samples and delivery order. Moving each strip four rows outward increases the time from the last visible row of one strip to the first of the next from 41 × 1.6 / 27.5 ≈ 2.39 ticks to 49 × 1.6 / 27.5 ≈ 2.85 ticks. The shortest phase change switches sign beyond half a cycle (2.5 ticks). The wider gap reversed every across-gap direction estimate here. Fitting within the strips preserved direction but gave less precise times at the smaller gap.

Each row covers 480 decisions on 96 paths. Direction and hits give counts for across / within. Time compares mean absolute error across minus within in ticks. Tracking compares within minus across in percentage points.

| Geometry | Camera | Mask | Direction | Hits | Time | Tracking |
|---|---|---|---:|---:|---:|---:|
| ring | A | inner | 480 / 480 | 469 / 469 | -0.038 [-0.044, -0.033] | 0.000 [0.000, 0.000] |
| ring | A | outer | 0 / 480 | 440 / 470 | 2.426 [2.292, 2.550] | 6.250 [4.167, 8.333] |
| ring | B | inner | 480 / 480 | 470 / 469 | -0.038 [-0.043, -0.033] | -0.208 [-0.625, 0.000] |
| ring | B | outer | 0 / 480 | 448 / 470 | 2.552 [2.425, 2.674] | 4.583 [2.708, 6.875] |
| inlet | A | inner | 480 / 480 | 455 / 457 | -0.034 [-0.038, -0.031] | 0.417 [0.000, 1.042] |
| inlet | A | outer | 0 / 480 | 431 / 455 | 2.481 [2.401, 2.556] | 5.000 [2.917, 7.500] |
| inlet | B | inner | 480 / 480 | 459 / 460 | -0.036 [-0.040, -0.032] | 0.208 [0.000, 0.625] |
| inlet | B | outer | 0 / 480 | 439 / 461 | 2.465 [2.381, 2.545] | 4.583 [2.292, 7.083] |

## Controls and reproduction

- **Acquisition.** The [synthetic paths](../research/paired_view.py) represent a bending ring mark or a rotating inlet. Use 96 consecutive seeds per geometry and experiment, starting at 35100000 and 35110000 respectively, then 35200000 and 35210000. No fitting on these paths. Each camera draws an independent sign and, initially, a half-scan duration of 0.8 or 1.6 ticks. The [frame schedule](../research/paired_beacon.py) gives paired centers separated by 1.5 ticks. Simulate each point row at center plus signed duration times (row − 27.5) / 27.5. The four [light channels](paired-patch.md) integrate for 0.6 ticks around that instant with integer noise from −6 to +6. Light and motion are rendered separately. The light never enters the point detector.
- **Interventions.** Full, top, middle and split use a one-tick target clock step of random sign beginning in frame four, five or six. Other initial controls use split strips. Stable removes the step. Clear removes the competing point. Warp shifts both views horizontally by 5 sin(2π row / 56 + 0.41 time) pixels with accurate clocks or with a target step. Shared moves both clocks by slot. Fast and slow change the light rate by ±4% from time zero, alone or crossed with each step sign. The follow-up uses the nominal light and target step. All masks apply to both views including warm-up.
- **Readers.** Center keeps the reported timestamp. Fixed assumes A scans down and B up with a 1.2-tick half-scan. Subtract opposite channels and discard vectors shorter than 60. Across fits a line after taking the shortest phase increment between visible rows. Within fits a common slope with a separate intercept per run. For all three slope readers rotate vectors to the detected peak row, sum them and choose the phase cycle nearest that predicted from the reported center. True uses the exact simulated row time as a diagnostic. Correct direction counts matching slope signs only. Absolute time and signed interval errors use mean absolute differences from truth over all five decisions, including those before onset. The interval compares the target with the most recently delivered other view.
- **Tracking.** Each camera takes a turn as target. Use three warm-up pairs. Add a brighter point six pixels to one side of the peak in ambiguous target frames four through eight. The [detector](../research/paired_arrival.py) supplies candidate columns. Clear views supply their observed peak. Delivery takes two ticks from frame center plus [jitter and target delay](../research/paired_gaps.py). At delivery the [frozen tracker](../research/paired_replay.py) interpolates between available clear neighbors or forecasts from four previous slots using [stored weights](paired-arrival.json) and its own earlier choices. A hit matches the undistracted column, with ties resolved left. Even true times can miss. A correct column cannot establish mark identity or verify a clock.
- **Uncertainty.** Resample whole paths 2000 times, using sorted ranks 50 and 1950 and seeds 1717 and 1718. Cameras and conditions reuse paths within each experiment. No multiplicity adjustment. This is a synthetic aliasing test with a known nominal period and bounded offsets. Results depend on noise, mask placement and slope. No hardware or clinical performance was measured.

The [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context only. Neither supplied images or labels. The simulations measure neither stitch quality nor flow onset.

Run `python3 -B research/paired_readout.py` to verify the designs and model and rebuild the data and [site payload](../docs/paired-readout-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_readout.py` for [regression checks](../research/test_paired_readout.py).
