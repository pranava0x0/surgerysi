# Tracking between staggered exposures

The timing reversal in [the earlier scan test](paired-scan.md) persisted when the target ticks and motion labels stayed fixed. With opposing scans centered on the target, using the frame center time gave smaller mean errors than estimating time at the detected row in each camera. Moving both cameras half an interval earlier reversed that comparison in both geometries.

[Ring replay](../docs/index.html#imaging/bracket) · [Inlet replay](../docs/index.html#imaging/bracket/ports) · [Design before scoring](paired-bracket-plan.md) · [Tracking code](../research/paired_bracket.py) · [All scores and intervals](paired-bracket.json) · [Replay observations](../docs/paired-bracket-data.js) · [Tests](../research/test_paired_bracket.py)

## Fixed target times

Each geometry uses 64 new synthetic paths. The five schedules reuse those paths, their noise draws and their seven reference positions. The interval between successive frames of one camera is three ticks. A first means the frame centers are 0.75 ticks early for A and 0.75 ticks late for B. B first swaps those offsets. The two common shifts move both cameras earlier by 0.75 or 1.5 ticks.

Mean position errors below are Euclidean distances in pixels. Center and Row interpolate separately in each stream before averaging. Pooled combines all detections on one timeline before interpolation. Checked applies a motion check before pooling. A positive Row minus Pooled difference favors pooling.

| Point | Schedule | Center | Row | Pooled | Checked | Row minus Pooled [95% interval] |
|---|---|---:|---:|---:|---:|---:|
| Ring | On target | 0.148 | 0.301 | 0.144 | 0.161 | 0.158 [0.133, 0.184] |
| Ring | Both ¼ early | 0.617 | 0.531 | 0.343 | 0.355 | 0.188 [0.163, 0.215] |
| Ring | Both ½ early | 0.803 | 0.713 | 0.498 | 0.498 | 0.215 [0.189, 0.241] |
| Ring | A first | 0.604 | 0.532 | 0.302 | 0.311 | 0.230 [0.197, 0.265] |
| Ring | B first | 0.606 | 0.522 | 0.293 | 0.305 | 0.229 [0.198, 0.262] |
| Inlet | On target | 0.194 | 0.542 | 0.181 | 0.294 | 0.361 [0.310, 0.414] |
| Inlet | Both ¼ early | 1.199 | 1.071 | 0.606 | 0.804 | 0.465 [0.402, 0.532] |
| Inlet | Both ½ early | 1.594 | 1.470 | 0.996 | 1.121 | 0.474 [0.413, 0.539] |
| Inlet | A first | 1.175 | 1.078 | 0.549 | 0.737 | 0.528 [0.468, 0.589] |
| Inlet | B first | 1.158 | 1.025 | 0.502 | 0.646 | 0.523 [0.463, 0.585] |

With A first, pooling reduced mean inlet error from 1.078 to 0.549 pixels. The check increased that error to 0.737 pixels and discarded 44 clean observations. The comparison with synchronous captures depends on the schedule. Both cameras centered on the target gave smaller pooled errors than either staggered schedule. Comparing staggered cameras with a common quarter-interval shift gave smaller, less consistent differences.

## A timing error in one camera

These rows keep A first. Except for the first two controls, A scans down and B scans up. The recorder jump adds two ticks to B from frame five. In the copied jump condition the clock strip also gains two ticks. The glare spot appears in B’s fifth frame. Distortion moves both images horizontally by a smooth function of row and time. The reference position stays undistorted.

| Point | Condition | Recorder | Row | Pooled | Checked | Drops | Pooled minus Checked [95% interval] |
|---|---|---:|---:|---:|---:|---:|---:|
| Ring | Downward | 0.825 | 0.518 | 0.208 | 0.210 | 1 | -0.003 [-0.008, 0.000] |
| Ring | All rows at once | 0.563 | 0.562 | 0.228 | 0.238 | 2 | -0.010 [-0.031, 0.000] |
| Ring | Recorder jump | 1.238 | 0.532 | 0.302 | 0.311 | 2 | -0.009 [-0.027, 0.000] |
| Ring | Copied jump | 1.238 | 1.168 | 1.247 | 1.256 | 2 | -0.009 [-0.027, 0.000] |
| Ring | Glare | 3.380 | 3.332 | 3.196 | 0.344 | 65 | 2.852 [2.740, 2.975] |
| Ring | Distortion | 2.785 | 2.842 | 3.005 | 2.985 | 14 | 0.020 [0.007, 0.036] |
| Ring | Copied jump + glare | 4.769 | 4.634 | 4.438 | 1.003 | 65 | 3.435 [2.887, 3.996] |
| Inlet | Downward | 1.309 | 1.034 | 0.357 | 0.566 | 45 | -0.209 [-0.285, -0.136] |
| Inlet | All rows at once | 1.099 | 1.099 | 0.430 | 0.582 | 38 | -0.152 [-0.211, -0.095] |
| Inlet | Recorder jump | 2.177 | 1.078 | 0.549 | 0.737 | 44 | -0.188 [-0.274, -0.110] |
| Inlet | Copied jump | 2.177 | 2.077 | 2.109 | 2.284 | 45 | -0.175 [-0.284, -0.076] |
| Inlet | Glare | 3.936 | 3.838 | 3.540 | 0.745 | 86 | 2.795 [2.649, 2.926] |
| Inlet | Distortion | 2.853 | 2.905 | 2.998 | 3.010 | 84 | -0.012 [-0.074, 0.045] |
| Inlet | Copied jump + glare | 5.715 | 5.584 | 5.787 | 1.858 | 86 | 3.929 [3.371, 4.443] |

The recorder jump leaves fitted times unchanged when the strip has an independent clock. Copying the jump into the strip increases pooled error. A correct strip also cannot undo spatial distortion. In the original glare control, the check discarded all 64 glare detections per geometry with A first. The distractor sat on the opposite side of the image from A’s peak. Its distance made this a limited test.

## Nearby glare

After seeing the distant-glare results, we specified a [separate test](paired-near-plan.md) with 64 fresh paths per geometry. It keeps A first and moves the injected peak toward the image center by a specified distance from B’s clean peak on the same row. The [generator](../research/paired_near.py) preserves all other images and strip bytes. [Results](paired-near.json) include changes from the clean condition. The rule and its eight-pixel threshold stayed fixed.

Fifth counts paths where the check dropped B’s fifth observation. Other counts all additional observations dropped across both cameras. In the clean control every removal discards a real detection. Gain is Pooled minus Checked error in pixels. The last column subtracts the gain on the matched clean paths.

| Point | Gap | Fifth /64 | Other | Pooled | Checked | Gain [95% interval] | Change [95% interval] |
|---|---|---:|---:|---:|---:|---:|---:|
| Ring | Clean | 0 | 3 | 0.282 | 0.289 | -0.007 [-0.016, 0.000] | 0.000 [0.000, 0.000] |
| Ring | 4 px | 3 | 5 | 0.524 | 0.532 | -0.007 [-0.018, 0.003] | 0.000 [-0.008, 0.008] |
| Ring | 8 px | 31 | 10 | 0.834 | 0.613 | 0.221 [0.157, 0.288] | 0.229 [0.167, 0.295] |
| Ring | 12 px | 56 | 10 | 1.123 | 0.445 | 0.678 [0.601, 0.750] | 0.685 [0.609, 0.754] |
| Inlet | Clean | 4 | 39 | 0.493 | 0.703 | -0.210 [-0.310, -0.118] | 0.000 [0.000, 0.000] |
| Inlet | 4 px | 9 | 38 | 0.691 | 0.902 | -0.211 [-0.310, -0.119] | -0.001 [-0.054, 0.058] |
| Inlet | 8 px | 35 | 34 | 0.986 | 0.925 | 0.061 [-0.055, 0.169] | 0.271 [0.172, 0.375] |
| Inlet | 12 px | 55 | 29 | 1.267 | 0.787 | 0.480 [0.356, 0.599] | 0.690 [0.586, 0.790] |

At four pixels the check discarded the glare detection in 3 of 64 ring paths and 9 of 64 inlet paths. For the inlet, mean error increased from 0.691 to 0.902 pixels after the check. At twelve pixels it fell from 1.267 to 0.787 pixels. The rule tests departure from the straight line through neighboring detections. A turning path can depart from that line without glare.

## Matched comparisons

Each entry is a difference in mean position error in pixels with a descriptive 95% interval. The change from on target to half early is the latter Center minus Row difference less the former. The two stagger comparisons subtract pooled error for the indicated order from pooled error when both cameras are a quarter interval early. The last four comparisons use A first.

| Comparison | Ring | Inlet |
|---|---:|---:|
| Center minus Row, On target | -0.153 [-0.178, -0.130] | -0.348 [-0.397, -0.301] |
| Center minus Row, Both ¼ early | 0.086 [0.069, 0.104] | 0.127 [0.106, 0.150] |
| Center minus Row, Both ½ early | 0.090 [0.073, 0.109] | 0.125 [0.105, 0.146] |
| Center minus Row, A first | 0.073 [0.032, 0.117] | 0.097 [0.062, 0.136] |
| Center minus Row, B first | 0.085 [0.043, 0.130] | 0.133 [0.083, 0.188] |
| Change from on target to half early | 0.243 [0.204, 0.285] | 0.472 [0.408, 0.538] |
| Common quarter minus A first | 0.041 [-0.009, 0.091] | 0.057 [-0.013, 0.124] |
| Common quarter minus B first | 0.051 [-0.004, 0.103] | 0.105 [0.056, 0.151] |
| Recorder jump minus clean, Recorder | 0.633 [0.591, 0.673] | 1.002 [0.934, 1.071] |
| Copied jump minus recorder jump, Pooled | 0.945 [0.794, 1.086] | 1.560 [1.387, 1.749] |
| Glare minus clean, Checked | 0.033 [0.022, 0.043] | 0.009 [-0.052, 0.062] |
| Distortion minus clean, Checked | 2.674 [2.562, 2.785] | 2.273 [2.117, 2.432] |

## Methods and scope

* Use seeds 27500000–27500063 for the ring and 27510000–27510063 for the inlet. For nearby glare use 27600000–27600063 and 27610000–27610063. No fitting or threshold selection uses these paths. The replays show the first primary path per geometry.
* Generate a registered pair of 80 × 56 images per slot using the [scanning camera](../research/paired_scan.py). The nine base center ticks run from 3 to 27 in steps of three. Shift actual acquisition and row-clock samples by each camera offset. Draw position and clock noise by the original slot. Row time spans 1.2 ticks on each side of center except when all rows arrive together. Score at ticks 6 through 24 in steps of three against [continuous motion labels](../research/paired_view.py).
* Compute the intensity centroid within two pixels of the brightest pixel in each direction. Fit a line to the 56 clock values. Recorder uses the center stamp supplied by the camera, Center uses the fitted midpoint and Row uses the fitted time at the centroid’s row. Pooled and Checked use the nearest fitted row times on either side of the target across both views. All methods interpolate linearly, averaging positions at identical times first. The check drops at most one interior detection per camera when the largest error against interpolation from its immediate neighbors exceeds eight pixels. The earlier slot wins ties.
* Each primary cell contains 448 target positions from 64 paths. Count errors over two pixels separately in the numerical results. All paths contribute. Resample intact paths with replacement 2,000 times per geometry, keeping conditions paired. Use seed 975 for the initial study and 976 for nearby glare. Take ordered draws 50 and 1,950. Intervals are descriptive without adjustment for multiple comparisons. Tables round to three decimal places.
* Run `python3 -B research/paired_bracket.py`, `python3 -B research/paired_near.py` and `python3 -B -m unittest discover -s research -p test_paired_bracket.py` from the project root.

The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) motivate the two contexts. The simulations track one point in registered coordinates and require later frames. They do not measure a physical camera, suture identity, inlet flow or clinical outcomes.
