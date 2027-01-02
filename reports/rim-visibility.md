# Depth and visibility around partially hidden rims

[Mitral ring](../docs/index.html#imaging/visibility) · [Cystoscopy inlets](../docs/index.html#imaging/visibility/ports) · [Frozen design](rim-visibility-plan.md) · [Results by layout](rim-visibility.json)

An opposite view helped reconstruct a rim when an obstruction covered one side. Both views could still match the texture **around** a hidden point. Giving both cameras the same disparity bias produced almost complete coverage with zero supported hits. The simulated geometry lets us separate a wrong depth from a point that had no usable match.

These static scenes test reconstruction software. The mitral example samples the height variation around a synthetic annuloplasty rim. The cystoscopy example compares matching locations on two synthetic inlet rims. Neither geometry represents measured anatomy or provides clinical guidance.

## What the recorded data establish

We reused final center errors from [two porcine clips](porcine-drift-receipt.json) and [one further clip](porcine-replication-receipt.json). A single search disk around a direct estimate contained the final mask center in 1, 1 and 2 clips at radii 64, 128 and 192 native pixels. Dividing each radius by √3 and placing disks at the initial, direct and chained estimates contained it in 1, 2 and 3 clips respectively. The area budget counts overlaps twice and includes off-frame area. This retrospective calculation measures search coverage only. The endpoints were visible, a mask center can fall between marks and the three clips cannot establish a retrieval rate. [Extraction and limits](porcine-drift.md) · [Replication](porcine-replication.md) · [Errors and membership](rim-visibility.json)

Original data from Schmidt and Karaoglu, [STIRC2024 v1.0.0](https://zenodo.org/records/14803158), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See Schmidt et al., [Point Tracking in Surgery](https://arxiv.org/abs/2503.24306) and Schmidt, Mohareri, DiMaio and Salcudean, [Surgical Tattoos in Infrared](https://doi.org/10.1109/TMI.2024.3372828). Only derived distances were reused.

Separately, we transcribed the mean bad3 percentages with and without occlusions from Edwards et al., [SERV-CT, tables 2 and 3](https://discovery.ucl.ac.uk/id/eprint/10141456/1/1-s2.0-S1361841521003479-main.pdf#page=13), [Medical Image Analysis 76](https://doi.org/10.1016/j.media.2021.102302), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Including occlusions increased the reported percentage of disparity errors over three pixels for 11/13 configurations in the first CT experiment and 13/13 in the second. Median paired changes were +2.70 and +2.82 percentage points. [Extracted means](rim-visibility-ct.csv) omit dispersion and other metrics. The rows share images and model families. This comparison changes the pixels scored. It does not estimate the error on hidden pixels alone.

Neither source trained or tested the models below. No raw surgical stereo pairs were available for this experiment. The simulated error tolerance and depth units have no conversion to the CT benchmark.

## Reconstruction and abstention

[Generator and fitting code](../research/rim_visibility.py) · [First held-out layouts and match costs](../docs/rim-visibility-data.js)

A textured 112 × 68 surface supplies a central source image and two rectified targets. Larger disparity wins projection collisions. Unfilled pixels get a constant background before noise. At a query the projected center must win its ray and avoid the opaque band or clipped highlight. Weak texture retains visibility. Glare is an imposed saturated ellipse. The calibration controls shift apparent disparity by +3 px in one or both views while retaining the true surface. They model a registration error only.

Patch matching minimizes mean absolute difference on 5 × 5 neighborhoods at integer disparities 3 through 18 px. Return matching requires the reverse search to land within one pixel. A standardized logistic model uses best cost, gap to runner-up, reverse error, source contrast and clipped target fraction. Its target is visibility **and** disparity within one pixel. The score ranks candidate matches. It has no probability calibration guarantee.

Fit uses 16 layouts per shape under clear, single band, glare and weak texture in the first view (4,096 queries). Eight further layouts per shape set a pooled 30th percentile threshold on 2,048 scores. Two views use the higher passing score unless both pass and differ by more than one pixel. The model sees neither visibility labels nor the injected shift at evaluation. The opposite image uses the same source and texture, so its errors can be correlated.

Each row below has 32 fresh layouts × 32 points. Conditions reuse layouts. Points within a layout and repeated conditions are dependent. A hit needs a visible selected center and disparity within one pixel. A miss has a visible center and larger error. An unsupported call has an invisible selected center, even if the other target was usable. All remaining queries were withheld. Depth is 960 divided by disparity in arbitrary units. Median and 90th percentile absolute errors include only visible calls. The no-call reference always withholds all 1,024 and has undefined error.

| Shape | Condition | Patch hits | Return hits | Learned hits | Two-view hits | Miss | Unsupported | Held | Median / p90 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ring | Clear | 1007 | 1006 | 1007 | 1003 | 0 | 20 | 1 | 0.0 / 8.727 |
| ring | One band | 672 | 670 | 671 | 797 | 0 | 24 | 203 | 0.0 / 10.667 |
| ring | Glare | 611 | 609 | 608 | 999 | 0 | 15 | 10 | 0.0 / 8.727 |
| ring | Low texture | 286 | 145 | 179 | 214 | 293 | 10 | 507 | 13.333 / 42.667 |
| ring | Two bands | 672 | 670 | 671 | 659 | 9 | 41 | 315 | 0.0 / 10.667 |
| ring | One bias | 1 | 0 | 0 | 1 | 0 | 0 | 1023 | 0.0 / 0.0 |
| ring | Shared bias | 1 | 0 | 0 | 0 | 1003 | 20 | 1 | 18.701 / 26.667 |
| ports | Clear | 1001 | 1000 | 1000 | 988 | 0 | 33 | 3 | 0.0 / 8.727 |
| ports | One band | 515 | 512 | 512 | 796 | 0 | 18 | 210 | 0.0 / 8.727 |
| ports | Glare | 493 | 493 | 492 | 974 | 0 | 43 | 7 | 0.0 / 8.727 |
| ports | Low texture | 262 | 137 | 159 | 220 | 274 | 15 | 515 | 13.427 / 33.939 |
| ports | Two bands | 515 | 512 | 512 | 520 | 2 | 107 | 395 | 0.0 / 8.727 |
| ports | One bias | 1 | 1 | 1 | 1 | 1 | 0 | 1022 | 10.559 / 13.189 |
| ports | Shared bias | 1 | 1 | 1 | 0 | 988 | 31 | 5 | 18.701 / 22.154 |

Both single-band results exceeded the 75% hit target. Both double-band tests failed the limit of 5% calls on points hidden from **both** targets (30/296 ring, 83/454 inlets). The one-sided shift met the error budget almost entirely through abstention. The shared shift failed it in both shapes. Weak texture also exposed a tradeoff. The two-view rule made fewer supported hits than the raw patch baseline on both shapes.

## Training on a disappearing center

[Follow-up plan](rim-center-plan.md) · [Code](../research/rim_center.py) · [Counts and thresholds](rim-center.json)

We added the absolute center pixel residual and tested a second training loss. For the same query, we formed 854 pairs where a clear hit became a failure under cover or glare. The added mean logistic ranking loss favors the clear match over the failed match. The feature-only comparator isolates the effect of the loss. All models used the original fitting and calibration sets, then 32 new layouts per shape. A closer opaque line at disparity 16 px crossed the views.

| Unsupported calls / 1,024 | Original | Center feature | Center + ranking | Hidden in both targets |
|---|---:|---:|---:|---:|
| Ring, 3 px | 17 | 16 | 17 | 0 |
| Ring, 9 px | 19 | 20 | 19 | 12 |
| Inlets, 3 px | 32 | 28 | 30 | 0 |
| Inlets, 9 px | 39 | 36 | 36 | 15 |

Ranking retained clear-scene hits but failed the planned improvement over both alternatives. The narrowest line never hid the same query in both views. Its double-hidden call rate is undefined. A future loss could separately predict whether the center is visible and how precisely its neighbors constrain disparity. Testing that would require explicit examples of hidden centers with matching surroundings and a held-out obstruction family.

## Relative depth when the absolute estimate fails

[Pairing plan](rim-order-plan.md) · [Comparison code](../research/rim_order.py) · [All controls and ties](rim-order.json)

Uniform additive disparity bias cancels when subtracting two estimates. A disparity gap above two pixels fixes the sign if both centers are supported and each apparent disparity is within one pixel of its projection. The selector cannot guarantee those conditions. On 32 further layouts per shape we compared 16 disjoint pairs each, a quarter turn apart on the ring or at corresponding angles across the two inlets. Ties in estimated disparity are withheld. Strict orders on true ties count as wrong when supported.

| Shape and bias | First patch | Two selected views without margin | Two selected views with margin |
|---|---:|---:|---:|
| Ring, uniform | 439 / 461 | 438 / 458 | 252 / 255 |
| Inlets, uniform | 349 / 420 | 349 / 420 | 3 / 3 |
| Ring, varying | 230 / 460 | 244 / 443 | 204 / 306 |
| Inlets, varying | 179 / 512 | 201 / 507 | 201 / 354 |

Each cell shows supported correct orders / calls out of 512 pairs. The uniform-bias margin rule met the planned yield and error limits only on the ring. The simpler ring baseline already met both, with many more hits. Inlets had 102 true ties and the margin rule skipped 509 pairs. When bias varied by column from −3 to +3 px, the margin rule still issued 75 wrong and 27 unsupported ring calls, and 105 wrong and 48 unsupported inlet calls. Relative order needs a spatially stable calibration assumption. The interactive pair display illustrates the rule on the original layouts, separate from this follow-up.

## Reproduce offline

From the repository root with Python and NumPy, run the following commands. The first three regenerate the numerical reports and display data. The tests recompute the saved outputs in memory.

```sh
python3 research/rim_visibility.py
python3 research/rim_center.py
python3 research/rim_order.py
python3 -m unittest discover -s research -p test_rim_visibility.py
```
