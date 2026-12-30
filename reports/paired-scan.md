# Row timing and motion between exposures

Two synthetic sensors viewed a moving point from the same angle. With opposite scan directions, estimating the position at each frame center worked better when both sensors used the center time. Halfway between frames the preference reversed. The effect persisted when we supplied the exact sample times.

[Ring replay](../docs/index.html#imaging/scan) · [Inlet replay](../docs/index.html#imaging/scan/ports) · [Initial design](paired-scan-plan.md) · [Generator and readers](../research/paired_scan.py) · [Full scores](paired-scan.json) · [Pixels and labels](../docs/paired-scan-data.js) · [Tests](../research/test_paired_scan.py)

## A separate test between frames

The initial experiment scored positions at frame centers. After seeing those results, we specified a [follow-up](paired-phase-plan.md) and ran [a second interpolation implementation](../research/paired_phase.py) on 64 fresh trajectories per geometry. We kept the same detections for both scoring grids. Each grid contains seven targets, either at center ticks 6 through 24 spaced three ticks apart or shifted forward by 1.5 ticks. [Follow-up results](paired-phase.json) include both timing sources and paired differences.

With opposing scans on the ring, using fitted row times increased error from 0.148 to 0.310 pixels at frame centers and reduced it from 0.829 to 0.743 halfway between frames. The inlet showed the same reversal. With both sensors scanning downward, row timing reduced mean error on both grids.

Each pair of columns gives mean Euclidean error in pixels using a center timestamp (C) or a timestamp at the detected row (R). Change is the midpoint difference C − R minus the frame-center difference C − R. Positive values mean the comparison moved toward the row estimate. Exact times are diagnostic inputs computed from the simulated readout schedule at the detected positions.

| Geometry | Scan | Timing | At center C | At center R | Halfway C | Halfway R | Change [95% interval] |
|---|---|---|---:|---:|---:|---:|---:|
| Ring | Opposite | Fitted | 0.148 | 0.310 | 0.829 | 0.743 | 0.248 [0.206, 0.291] |
| Ring | Opposite | Exact | 0.143 | 0.307 | 0.829 | 0.744 | 0.249 [0.207, 0.293] |
| Ring | Downward | Fitted | 0.594 | 0.326 | 0.976 | 0.746 | -0.038 [-0.059, -0.016] |
| Ring | Downward | Exact | 0.595 | 0.324 | 0.975 | 0.745 | -0.040 [-0.062, -0.019] |
| Ring | Simultaneous | Fitted | 0.124 | 0.124 | 0.788 | 0.788 | 0.000 [-0.001, 0.001] |
| Ring | Simultaneous | Exact | 0.123 | 0.123 | 0.788 | 0.788 | 0.000 [0.000, 0.000] |
| Inlet | Opposite | Fitted | 0.188 | 0.530 | 1.540 | 1.432 | 0.450 [0.391, 0.508] |
| Inlet | Opposite | Exact | 0.182 | 0.527 | 1.540 | 1.432 | 0.452 [0.393, 0.511] |
| Inlet | Downward | Fitted | 0.731 | 0.575 | 1.599 | 1.433 | 0.011 [-0.028, 0.053] |
| Inlet | Downward | Exact | 0.732 | 0.573 | 1.599 | 1.434 | 0.006 [-0.033, 0.047] |
| Inlet | Simultaneous | Fitted | 0.127 | 0.128 | 1.495 | 1.496 | 0.001 [0.000, 0.002] |
| Inlet | Simultaneous | Exact | 0.125 | 0.125 | 1.495 | 1.495 | 0.000 [0.000, 0.000] |

Near the center time, averaging opposite sweeps can cancel part of the displacement. Applying a separate time to each detection can require mixing in a more distant frame. Halfway between frames both methods already interpolate. These are possible explanations. The time shift also changes the phase of motion, and the centroid pools pixels from several rows. Even exact timing at the centroid does not recover a simultaneous image.

## Initial experiment at frame centers

Each geometry uses 96 independent paths. Every condition reuses those paths and their position noise. First uses recorded times from the first view. Pair averages both estimates using recorded times. Center uses a fitted center time for each image. Row uses its fitted time at the measured vertical coordinate. Check replaces a saturated second detection and its row time with the first before interpolation.

The five method columns report mean position error in pixels. Misses count Row errors above two pixels among 672 positions per row. Time is the mean absolute difference in ticks between the fitted and actual times at the detected rows across all nine frames of both views. Timing can be accurate even when the tracker picks the wrong object.

| Geometry | Scan | First | Pair | Center | Row | Check | Misses | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ring | Opposite | 0.579 | 0.145 | 0.148 | 0.300 | 0.300 | 0 | 0.012 |
| Ring | Simultaneous | 0.179 | 0.129 | 0.130 | 0.130 | 0.130 | 0 | 0.012 |
| Ring | Downward | 0.579 | 0.561 | 0.561 | 0.313 | 0.313 | 0 | 0.012 |
| Ring | Reversed | 0.590 | 0.147 | 0.150 | 0.298 | 0.298 | 0 | 0.012 |
| Ring | Jump | 2.056 | 1.833 | 0.148 | 0.300 | 0.300 | 0 | 0.012 |
| Ring | Late stamp | 2.056 | 1.833 | 1.833 | 1.833 | 1.833 | 269 | 1.250 |
| Ring | Glare | 0.579 | 3.197 | 3.193 | 3.298 | 3.298 | 137 | 0.012 |
| Ring | Saturated | 0.579 | 3.197 | 3.193 | 3.298 | 0.311 | 137 | 0.012 |
| Ring | Glare + jump | 2.056 | 5.081 | 3.193 | 3.298 | 3.298 | 137 | 0.012 |
| Ring | Distortion | 3.209 | 3.118 | 3.110 | 2.956 | 2.956 | 480 | 0.012 |
| Ring | Distortion + jump | 3.790 | 3.674 | 3.110 | 2.956 | 2.956 | 480 | 0.012 |
| Inlet | Opposite | 0.855 | 0.194 | 0.200 | 0.538 | 0.538 | 14 | 0.012 |
| Inlet | Simultaneous | 0.177 | 0.127 | 0.129 | 0.130 | 0.130 | 0 | 0.012 |
| Inlet | Downward | 0.855 | 0.839 | 0.837 | 0.590 | 0.590 | 17 | 0.012 |
| Inlet | Reversed | 0.835 | 0.197 | 0.202 | 0.537 | 0.537 | 16 | 0.012 |
| Inlet | Jump | 3.026 | 2.778 | 0.200 | 0.538 | 0.538 | 14 | 0.012 |
| Inlet | Late stamp | 3.026 | 2.778 | 2.781 | 2.782 | 2.782 | 333 | 1.246 |
| Inlet | Glare | 0.855 | 3.231 | 3.228 | 3.484 | 3.484 | 159 | 0.012 |
| Inlet | Saturated | 0.855 | 3.231 | 3.228 | 3.484 | 0.556 | 159 | 0.012 |
| Inlet | Glare + jump | 3.026 | 5.610 | 3.228 | 3.484 | 3.484 | 159 | 0.012 |
| Inlet | Distortion | 3.327 | 3.149 | 3.141 | 3.029 | 3.029 | 497 | 0.012 |
| Inlet | Distortion + jump | 4.491 | 4.416 | 3.141 | 3.029 | 3.029 | 497 | 0.012 |

A two-tick jump in both recorders leaves the exposed clock strips intact. Adding the strips after capture makes them inherit the jump. In the glare test, the brighter spot shares the first view’s peak row. The saturation check helps only when that spot reaches 255. With a peak of 240 the check accepts it. Distortion changes both measured images while the target remains the original undistorted position. Neither fitting a clock nor checking saturation corrects the shared warp.

## Matched differences at frame centers

Values are differences in mean error, in pixels, in the order shown. Except where stated, the sensors scan in opposite directions. Each interval uses 2,000 bootstrap resamples of complete matched trajectories within a geometry. We report sorted draws 50 and 1,950 using seed 863 for the initial test and 864 for the follow-up. Values round to three decimal places. These are descriptive intervals for the synthetic paths, without adjustment for multiple comparisons.

| Comparison | Ring | Inlet |
|---|---:|---:|
| Pair downward minus opposite | 0.417 [0.370, 0.466] | 0.645 [0.592, 0.701] |
| First minus pair | 0.434 [0.388, 0.484] | 0.661 [0.608, 0.717] |
| Center minus row, opposite | -0.152 [-0.171, -0.134] | -0.338 [-0.379, -0.300] |
| Center minus row, downward | 0.248 [0.215, 0.285] | 0.248 [0.210, 0.284] |
| Center minus row, simultaneous | 0.000 [-0.001, 0.000] | 0.000 [-0.001, 0.000] |
| Center minus row, reversed | -0.148 [-0.167, -0.129] | -0.335 [-0.376, -0.297] |
| Pair minus row, jump | 1.533 [1.430, 1.635] | 2.241 [2.146, 2.345] |
| Row with late stamp minus exposed strip, jump | 1.533 [1.431, 1.636] | 2.244 [2.149, 2.349] |
| Row with glare minus clean | 2.998 [2.892, 3.102] | 2.946 [2.852, 3.044] |
| Row with distortion minus clean | 2.655 [2.605, 2.708] | 2.492 [2.383, 2.589] |
| Row minus check, glare | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Row minus check, saturated | 2.988 [2.881, 3.093] | 2.927 [2.833, 3.026] |

## Acquisition and reproduction

* The [continuous motion paths](../research/paired_view.py) supply the first point of a changing ring and the first inlet of a rotating pair. Only that point is rendered. Use seeds 26300000–26300095 and 26310000–26310095 for the initial study and 26400000–26400063 and 26410000–26410063 for the follow-up. The replays use the first initial path per geometry. No parameters were fitted to the evaluation paths.
* Each 80 × 56 image has center time t from 3 through 27 in steps of three ticks. Row y samples the path at t + d × (y − 27.5) / 27.5. Opposite uses d of +1.2 and −1.2 ticks. Reversed swaps these signs. Downward uses +1.2 twice. Simultaneous uses zero twice. The spot has a Gaussian profile with standard deviation 1.3 pixels and peak 210. Add a fixed horizontal and vertical shift for each image, independently uniform within ±0.2 pixels.
* The clock strip stores eight times each row time rounded to an integer, plus uniform integer error of −1, 0 or +1. Fit a line by least squares to all 56 values divided by eight. At tick 15 and later the jump adds two ticks to both recorder times. The late stamp uses the changed recorder time for every row plus the same noise.
* Glare adds a radius-one spot to the second view at tick 15 at column 72 or 7, on the side opposite the first peak. Distortion adds 5 sin(2πy / 56 + 0.41 × row time) pixels horizontally. The combined conditions also include the recorder jump.
* Detect the brightest pixel and compute an intensity-weighted centroid in the surrounding five by five window. Linearly interpolate each coordinate within each view before averaging. All targets require an offline sequence and a common time scale. Every trajectory contributes. No reader sees the motion labels.
* Run `python3 -B research/paired_scan.py`, then `python3 -B research/paired_phase.py`, then `python3 -B -m unittest discover -s research -p test_paired_scan.py` from the project root.

The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder flow simulator thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) provide task context. These trajectories are synthetic. They do not model a specific sensor, measured suture movement, flow onset, anatomy or clinical outcomes.
