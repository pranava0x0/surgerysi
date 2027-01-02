# Assigning a switch time to the wrong mark

[Ring experiment](../docs/index.html#imaging/attribution) · [Inlet experiment](../docs/index.html#imaging/attribution/ports) · [Design before scoring](paired-attribution-plan.md) · [Code](../research/paired_attribution.py) · [Scores and examples](paired-attribution.json)

With the target off and only the brighter copy active, the frozen ridge tracker produced a false target interval on 33 of 96 ring paths and 29 of 96 inlet paths. On 7 and 8 paths respectively the estimated midpoint was within half a tick of the copy switch. Other false estimates can arise from combining samples from both marks. When both sources were off, every reader withheld every estimate.

With both sources active, the ridge tracker followed the target for every ambiguous image on 56 ring paths and 49 inlet paths. The nearest-column baseline did so on 40 and 33 paths. Ridge placed 69 ring midpoints and 65 inlet midpoints within half a tick of the target versus 60 and 58 with the baseline. The paired interval for the inlet difference includes zero.

A shared clock jump on the ring increased the number of correct ridge choices from 907 to 920 of 1152 while reducing target midpoint hits from 69 to 42 of 96. A correct position does not establish an accurate time.

## Tracking and timing

Each condition uses 96 paths with 12 ambiguous images per path. Correct counts target choices and used counts retained optical samples among those 1152 images. All other counts are out of 96. Perfect requires all 12 choices correct. Issued counts estimated intervals, inside counts intervals covering the target switch and hit counts midpoints within 0.5 ticks of it. False counts issued intervals for an inactive target. Copy hit uses the same tolerance for an active copy. A missing switch cannot earn a hit. A withheld interval earns neither a hit nor a false call.

| Geometry | Test | Reader | Correct | Used | Perfect | Issued | Inside | Hit | False | Copy hit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ring | both | bright | 0 | 1152 | 0 | 87 | 6 | 2 | 0 | 63 |
| ring | both | nearest | 826 | 1152 | 40 | 96 | 76 | 60 | 0 | 17 |
| ring | both | ridge | 907 | 1152 | 56 | 96 | 86 | 69 | 0 | 8 |
| ring | both | select | 907 | 1044 | 56 | 96 | 88 | 67 | 0 | 8 |
| ring | both | known | 1152 | 1152 | 96 | 96 | 96 | 77 | 0 | 0 |
| ring | target | ridge | 907 | 1152 | 56 | 61 | 56 | 46 | 0 | 0 |
| ring | copy | bright | 0 | 1152 | 0 | 89 | 0 | 0 | 89 | 67 |
| ring | copy | nearest | 826 | 1152 | 40 | 31 | 0 | 0 | 31 | 3 |
| ring | copy | ridge | 907 | 1152 | 56 | 33 | 0 | 0 | 33 | 7 |
| ring | copy | select | 907 | 1044 | 56 | 31 | 0 | 0 | 31 | 8 |
| ring | copy | known | 1152 | 1152 | 96 | 0 | 0 | 0 | 0 | 0 |
| ring | off | ridge | 907 | 1152 | 56 | 0 | 0 | 0 | 0 | 0 |
| ring | warp | ridge | 802 | 1152 | 27 | 92 | 81 | 61 | 0 | 9 |
| ring | warp_copy | ridge | 802 | 1152 | 27 | 37 | 0 | 0 | 37 | 6 |
| ring | step | ridge | 858 | 1152 | 36 | 84 | 71 | 57 | 0 | 5 |
| ring | shared | ridge | 920 | 1152 | 56 | 91 | 53 | 42 | 0 | 2 |
| ring | glare | ridge | 907 | 576 | 56 | 96 | 96 | 32 | 0 | 6 |
| ring | half | ridge | 907 | 1152 | 56 | 57 | 56 | 46 | 0 | 1 |
| inlet | both | bright | 0 | 1152 | 0 | 93 | 9 | 4 | 0 | 65 |
| inlet | both | nearest | 808 | 1152 | 33 | 88 | 72 | 58 | 0 | 9 |
| inlet | both | ridge | 899 | 1152 | 49 | 92 | 82 | 65 | 0 | 8 |
| inlet | both | select | 899 | 1038 | 49 | 92 | 83 | 64 | 0 | 7 |
| inlet | both | known | 1152 | 1152 | 96 | 96 | 96 | 81 | 0 | 0 |
| inlet | target | ridge | 899 | 1152 | 49 | 55 | 50 | 42 | 0 | 0 |
| inlet | copy | bright | 0 | 1152 | 0 | 93 | 0 | 0 | 93 | 65 |
| inlet | copy | nearest | 808 | 1152 | 33 | 41 | 0 | 0 | 41 | 9 |
| inlet | copy | ridge | 899 | 1152 | 49 | 29 | 0 | 0 | 29 | 8 |
| inlet | copy | select | 899 | 1038 | 49 | 30 | 0 | 0 | 30 | 7 |
| inlet | copy | known | 1152 | 1152 | 96 | 0 | 0 | 0 | 0 | 0 |
| inlet | off | ridge | 899 | 1152 | 49 | 0 | 0 | 0 | 0 | 0 |
| inlet | warp | ridge | 752 | 1152 | 20 | 86 | 63 | 53 | 0 | 14 |
| inlet | warp_copy | ridge | 752 | 1152 | 20 | 24 | 0 | 0 | 24 | 4 |
| inlet | step | ridge | 782 | 1152 | 21 | 64 | 43 | 34 | 0 | 6 |
| inlet | shared | ridge | 889 | 1152 | 47 | 85 | 28 | 22 | 0 | 3 |
| inlet | glare | ridge | 899 | 576 | 49 | 96 | 93 | 16 | 0 | 8 |
| inlet | half | ridge | 899 | 1152 | 49 | 50 | 50 | 42 | 0 | 0 |

Dropping optical samples from close decisions changed false calls from 33 to 31 for the ring and from 29 to 30 for the inlet. Removing a contradictory sample can make a previously empty interval feasible. This rule leaves tracking history unchanged. The [complete table](paired-attribution.json) includes all five readers in all ten conditions.

## Paired differences

First minus second in percentage points across all paths. Positive differences in false calls mean more errors. Brackets are descriptive 95% intervals from 2000 matched whole-path resamples with seed 2424 and sorted ranks 50 and 1950. No multiplicity adjustment.

| Geometry | Endpoint | First | Second | Difference |
|---|---|---|---|---:|
| ring | hit | both ridge | both nearest | 9.375 [3.125, 16.667] |
| ring | hit | both select | both ridge | -2.083 [-7.292, 3.125] |
| ring | false | copy ridge | copy nearest | 2.083 [-8.333, 12.500] |
| ring | false | copy select | copy ridge | -2.083 [-5.208, 0.000] |
| ring | hit | warp ridge | both ridge | -8.333 [-15.625, -1.042] |
| ring | hit | step ridge | both ridge | -12.500 [-20.833, -5.208] |
| ring | hit | shared ridge | both ridge | -28.125 [-39.583, -17.708] |
| ring | hit | glare ridge | both ridge | -38.542 [-51.042, -26.042] |
| ring | hit | half ridge | both ridge | -23.958 [-33.333, -15.625] |
| inlet | hit | both ridge | both nearest | 7.292 [-2.083, 15.625] |
| inlet | hit | both select | both ridge | -1.042 [-6.250, 3.125] |
| inlet | false | copy ridge | copy nearest | -12.500 [-22.917, -2.083] |
| inlet | false | copy select | copy ridge | 1.042 [-3.125, 6.250] |
| inlet | hit | warp ridge | both ridge | -12.500 [-21.875, -3.125] |
| inlet | hit | step ridge | both ridge | -32.292 [-42.708, -22.917] |
| inlet | hit | shared ridge | both ridge | -44.792 [-55.208, -34.375] |
| inlet | hit | glare ridge | both ridge | -51.042 [-62.500, -39.583] |
| inlet | hit | half ridge | both ridge | -23.958 [-32.292, -15.625] |

## Methods and limits

- **Images.** Each geometry uses 96 new [motion paths](../research/paired_readout.py) with irregular centers and [calibrated row offsets](../research/paired_dual.py). Two cameras each record nine images. After three clear slots, the [peak detector](../research/paired_arrival.py) receives an image with a brighter copy six columns to the left or right on the same row. The side stays fixed per path. The tracking image is independent of optical activation.
- **Selection.** Bright takes the highest peak. Nearest uses the last chosen column. Ridge applies the [frozen weights](paired-arrival.json) to the previous four choices and row times, using the [forecast code](../research/paired_feedback.py). The closest candidate wins with leftmost tie breaking. Select keeps the same history but drops optical readings when the two distances to the prediction differ by less than two pixels. Known uses the original column as a diagnostic. All tracking decisions use capture order without future frames.
- **Timing.** The [source generator and interval reader](../research/paired_onset.py) integrate 0.8-tick exposures with bounded pixel noise and timestamp jitter. The copy command is 2.5 ticks earlier or later. Each probe sees just its selected source. Ring illumination is immediate. Inlet signals have the same transit rate at both sources and two distances per source. Intersect arrival constraints over the full sequence retrospectively, allowing a delay per distance unit of 0 to 1.5 ticks. The resulting interval assumes a single source. Its existence cannot verify source identity.
- **Controls.** Both, target, copy and off vary which sources switch on. Warp and warp_copy add sideways distortion to both-active and copy-only paths. Step shifts camera B by one signed tick from slot five. Shared shifts both clocks. Glare hides optical readings for slots four through six without removing the tracking images. Half halves the copy response. The last four tests have both sources active. The [fixed design](paired-attribution-plan.md) lists the random streams and contrasts.
- **Examples.** The page follows the first path with a wrong ridge choice in the both-active test, keeping the path fixed across controls. Selection uses the outcome for illustration only. All paths enter scoring. The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder simulator thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context. The copy is a controlled image competitor. It does not model a second anatomical structure. The results describe synthetic measurements without patient or clinical inference.

Run `python3 -B research/paired_attribution.py` to regenerate the scores and [browser data](../docs/paired-attribution-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_attribution.py` for the [checks](../research/test_paired_attribution.py).
