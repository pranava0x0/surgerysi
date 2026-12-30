# Identifying a moving mark when one camera arrives late

A fitted motion model chose the original mark on both sides of a simulated reflection in **87 of 96 ring paths** when camera A arrived on time and **69** when it was late. For the rotating inlet the corresponding counts were **86 and 59**. On late inlet paths the simpler nearest-point rule scored 62. The fitted model had no consistent advantage across the two geometries and delivery schedules.

[Ring replay](../docs/index.html#imaging/arrival) · [Inlet replay](../docs/index.html#imaging/arrival/ports) · [Design before scoring](paired-arrival-plan.md) · [Training and evaluation](../research/paired_arrival.py) · [Weights, counts and intervals](paired-arrival.json) · [Example pixels and decisions](../docs/paired-arrival-data.js) · [Tests](../research/test_paired_arrival.py)

## What the tracker could see

[The earlier glare check](paired-bracket.md) used neighboring frames on both sides of the test image. Here each immediate reader decides when B arrives. A usually delivers its corresponding image 1.5 ticks earlier. An extra two ticks in transit puts that image half a tick beyond the cutoff. The B image stays identical. Look-ahead uses A’s corresponding image and the next one even when they arrive later. It is an offline comparison.

Each row counts successful paths out of 96. The same path runs twice with a copy on the left and on the right in separate trials. Both choices must be correct. One peak is a single-trial software control. These are decisions about one image after a clean history. The readers do not feed their choices back into the next frame.

| Point | A delivery | Condition | Brightest | Nearest | Stamp speed | Row speed | Fitted | Shuffled | Look-ahead |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ring | On time | One peak | 96 | 96 | 96 | 96 | 96 | 96 | 96 |
| Ring | On time | Brighter | 0 | 71 | 82 | 87 | 87 | 69 | 95 |
| Ring | On time | Equal | 0 | 71 | 82 | 87 | 87 | 69 | 95 |
| Ring | On time | Wide | 0 | 84 | 91 | 94 | 92 | 85 | 96 |
| Ring | On time | Stamp jump | 0 | 71 | 66 | 87 | 87 | 69 | 95 |
| Ring | On time | Strip jump | 0 | 71 | 66 | 71 | 88 | 71 | 95 |
| Ring | On time | Distortion | 0 | 69 | 73 | 81 | 85 | 65 | 91 |
| Ring | On time | Jump + distortion | 0 | 69 | 50 | 56 | 80 | 68 | 91 |
| Ring | Late | One peak | 96 | 96 | 96 | 96 | 96 | 96 | 96 |
| Ring | Late | Brighter | 0 | 51 | 53 | 56 | 69 | 50 | 95 |
| Ring | Late | Equal | 0 | 51 | 53 | 56 | 69 | 50 | 95 |
| Ring | Late | Wide | 0 | 68 | 68 | 78 | 82 | 69 | 96 |
| Ring | Late | Stamp jump | 0 | 51 | 53 | 56 | 69 | 50 | 95 |
| Ring | Late | Strip jump | 0 | 51 | 53 | 55 | 69 | 50 | 95 |
| Ring | Late | Distortion | 0 | 40 | 34 | 41 | 48 | 41 | 91 |
| Ring | Late | Jump + distortion | 0 | 40 | 34 | 40 | 48 | 41 | 91 |
| Inlet | On time | One peak | 96 | 96 | 96 | 96 | 96 | 96 | 96 |
| Inlet | On time | Brighter | 0 | 77 | 72 | 80 | 86 | 76 | 86 |
| Inlet | On time | Equal | 0 | 77 | 72 | 80 | 86 | 76 | 86 |
| Inlet | On time | Wide | 0 | 88 | 84 | 92 | 93 | 86 | 96 |
| Inlet | On time | Stamp jump | 0 | 77 | 51 | 80 | 86 | 76 | 86 |
| Inlet | On time | Strip jump | 0 | 77 | 51 | 57 | 77 | 79 | 86 |
| Inlet | On time | Distortion | 0 | 68 | 47 | 65 | 67 | 67 | 76 |
| Inlet | On time | Jump + distortion | 0 | 68 | 33 | 43 | 57 | 68 | 76 |
| Inlet | Late | One peak | 96 | 96 | 96 | 96 | 96 | 96 | 96 |
| Inlet | Late | Brighter | 0 | 62 | 52 | 48 | 59 | 57 | 86 |
| Inlet | Late | Equal | 0 | 62 | 52 | 48 | 59 | 57 | 86 |
| Inlet | Late | Wide | 0 | 75 | 71 | 73 | 80 | 75 | 96 |
| Inlet | Late | Stamp jump | 0 | 62 | 52 | 48 | 59 | 57 | 86 |
| Inlet | Late | Strip jump | 0 | 62 | 52 | 47 | 57 | 57 | 86 |
| Inlet | Late | Distortion | 0 | 43 | 30 | 28 | 37 | 40 | 76 |
| Inlet | Late | Jump + distortion | 0 | 43 | 30 | 27 | 39 | 39 | 76 |

The Brighter condition puts a copy six pixels away and raises its peak by one gray level. Equal leaves the peaks tied. Wide moves the brighter copy ten pixels away. Stamp jump adds two ticks to B’s recorder at the decision. Strip jump copies this error into the clock strip as well. Distortion shifts both cameras’ images horizontally with row and time. Jump + distortion combines the copied jump with that distortion. All timing and distortion conditions use the brighter six-pixel copy.

Brightest always chooses the injected brighter peak. On equal peaks it always picks the left one, so it gets 96 individual choices right out of 192 but never both on one path. The [numerical receipt](paired-arrival.json) gives three integers per method in order of successful paths, individual correct choices and tied decisions. Forecast ties also resolve to the left. Each other reader uses a common forecast across the two placements and must choose correctly on at least one side.

## Horizontal reversals

For scoring only, compare the horizontal changes in the continuous path 1.5 ticks before and after B’s true frame center. Opposite signs define a reversal. This label describes one coordinate around one frame. The readers never see it. The following counts use only the brighter six-pixel copy with accurate clocks. Subgroup sizes are small.

| Point | A delivery | Horizontal change | Paths | Brightest | Nearest | Stamp speed | Row speed | Fitted | Shuffled | Look-ahead |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ring | On time | Reversal | 24 | 0 | 23 | 22 | 21 | 24 | 22 | 24 |
| Ring | On time | Other | 72 | 0 | 48 | 60 | 66 | 63 | 47 | 71 |
| Ring | Late | Reversal | 24 | 0 | 16 | 17 | 15 | 23 | 16 | 24 |
| Ring | Late | Other | 72 | 0 | 35 | 36 | 41 | 46 | 34 | 71 |
| Inlet | On time | Reversal | 28 | 0 | 26 | 25 | 22 | 27 | 26 | 27 |
| Inlet | On time | Other | 68 | 0 | 51 | 47 | 58 | 59 | 50 | 59 |
| Inlet | Late | Reversal | 28 | 0 | 23 | 19 | 20 | 18 | 21 | 27 |
| Inlet | Late | Other | 68 | 0 | 39 | 33 | 28 | 41 | 36 | 59 |

On late inlet paths with a reversal, nearest kept both choices correct on 23 of 28 paths and the fitted model did so on 18. On the remaining 68 paths those counts were 39 and 41. On late ring reversals the fitted model scored 23 of 24 and nearest scored 16. The two motions differ in speed, range and shape. These counts cannot isolate a single cause.

## Matched differences

Differences are in percentage points of path success. Each interval resamples 96 intact paths with replacement 2,000 times within a geometry, with seed 1108 and sorted draws 50 and 1,950. The two copy placements and both delivery schedules stay together. The intervals describe variation under the generator and have no adjustment for multiple comparisons.

Use the brighter six-pixel copy unless specified. The final four rows subtract the changed condition from the accurate, undistorted control with A on time. Thus a positive value there means fewer correct paths under the change.

| Difference | Ring [95% interval] | Inlet [95% interval] |
|---|---:|---:|
| On time, fitted minus nearest | 16.67 [9.38, 25.00] | 9.38 [2.08, 17.71] |
| On time, fitted minus row speed | 0.00 [-5.21, 6.25] | 6.25 [0.00, 13.54] |
| On time, fitted minus shuffled | 18.75 [11.46, 27.08] | 10.42 [4.17, 17.71] |
| On time, look-ahead minus fitted | 8.33 [3.12, 14.58] | 0.00 [-8.33, 8.33] |
| Late, fitted minus nearest | 18.75 [10.42, 27.08] | -3.12 [-12.50, 6.25] |
| Late, fitted minus row speed | 13.54 [2.08, 23.96] | 11.46 [1.04, 21.88] |
| Late, fitted minus shuffled | 19.79 [11.46, 28.12] | 2.08 [-8.33, 12.50] |
| Late, look-ahead minus fitted | 27.08 [17.71, 35.42] | 28.12 [17.71, 39.58] |
| Fitted on time minus late, six pixels | 18.75 [10.42, 28.12] | 28.12 [17.71, 39.58] |
| Fitted on time minus late, ten pixels | 10.42 [3.12, 18.75] | 13.54 [7.29, 20.83] |
| Stamp speed, control minus stamp jump | 16.67 [7.29, 26.04] | 21.88 [12.50, 32.29] |
| Row speed, control minus strip jump | 16.67 [7.29, 25.00] | 23.96 [15.62, 33.33] |
| Fitted, control minus strip jump | -1.04 [-4.17, 2.08] | 9.38 [4.17, 15.62] |
| Fitted, control minus distortion | 2.08 [-4.17, 8.33] | 19.79 [10.42, 29.17] |

Clock accuracy and delivery are distinct. A recorder-only jump leaves the fitted row times unchanged. Copying that jump into the strip reduced the on-time inlet model count from 86 to 77. The ring count changed from 87 to 88. Gap clipping can mask changes in the timing input, especially when A arrives late.

## Reproduction

* The [camera generator](../research/paired_scan.py) uses [continuous motion paths](../research/paired_view.py) and nine paired slots centered on ticks 3 through 27 in steps of three. A scans down and B scans up. Their centers are 0.75 ticks before and after each slot. Each frame takes 1.2 ticks from center to final row and another 0.25 ticks for delivery before any extra delay. Choose B’s test frame uniformly from frames four through seven with a separate random stream.
* For ring and inlet use respective seed bases 28700000 and 28710000. Fit on offsets 0–63 and evaluate on 1000–1095. Retain all conditions for each path. The displayed path has offset 1000. Training uses clean images at all four slots and both delivery schedules for 1,024 examples from 128 distinct paths. No evaluation paths enter fitting or model selection.
* Copy the image into a field padded by 12 columns on each side. Add a translated copy by pixelwise maximum for the reflection conditions. The copy stays on the same row. Take the strongest peak and the strongest other local maximum on that row at least four columns away. The reference is the original observed peak before duplication, including any distortion. The test assumes one visible mark in the earlier frames. It does not estimate the undistorted location or recognize real reflections.
* Keep the last four detections delivered before B. Nearest uses the latest column. Velocity readers project the latest horizontal displacement using either recorder timestamps or times fitted to the clock strip at each peak row. Bound all time gaps to 0.75–3 ticks. For every forecast choose the closest candidate column. The offline reference averages the two A columns without using the clock strip.
* The ridge model predicts displacement from the last column. Scale each of the last three signed horizontal increments by the ratio of the upcoming fitted row gap to that increment’s own fitted gap. Append these same three features multiplied by the upcoming gap. Fit centered least squares with a penalty of 10 times the squared weight norm and an unpenalized intercept. Stored coefficients start with the intercept, followed by the scaled increments from oldest to newest and then the three products. Shuffled uses a permutation of training displacements with seed 1107. Neither reader gets candidate intensities as motion features.
* Run `python3 -B research/paired_arrival.py` followed by `python3 -B -m unittest discover -s research -p test_paired_arrival.py` from the project root.

The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) give task context. These are synthetic registered cameras and an artificial duplicate. The evaluation covers neither actual suture identity nor inlet flow, physical camera reliability or clinical outcomes.
