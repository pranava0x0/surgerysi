# Tracking after a wrong choice

Sorting late camera measurements improved the number of paths that stayed correct through six frames but reduced the number that ended correctly. On the ring, sorting raised the first count from 10 to 40 and lowered the second from 75 to 40. On the inlet the counts changed from 5 to 17 and from 65 to 17. Each comparison uses the same 96 synthetic paths per geometry with a persistent reflection. The tracker chose its own starting point.

[Ring replay](../docs/index.html#imaging/feedback) · [Inlet replay](../docs/index.html#imaging/feedback/ports) · [Design before scoring](paired-feedback-plan.md) · [Sequence code](../research/paired_feedback.py) · [All scores and intervals](paired-feedback.json) · [Example choices and labels](../docs/paired-feedback-data.js) · [Tests](../research/test_paired_feedback.py)

## Identical images, different histories

[PV10](paired-arrival.md) made one choice with a clean history. We reuse its [stored weights](paired-arrival.json) without refitting. Camera B now sees a brighter copy six pixels to one side on frames four through nine. Camera A always sees a single mark. Each decision is due when B arrives. The model stores its chosen column and uses the last four delivered positions to predict the next one.

A normally arrives 1.5 ticks before B. From frame four, a two-tick delay puts A half a tick past the corresponding decision. Delivery order appends late A to the history. Capture order inserts it by trusted slot number, placing A before B within a slot. The two policies see exactly the same measurements by each deadline. Neither revises earlier decisions. Missing A removes A entirely from frame four.

Each cell below counts paths out of 96. All trackers choose the first point. The first three methods use the latest position or a velocity estimate from the last two positions. The frozen model uses four. Corrected history gives the same model the original peak after every prediction, even when it chose the copy. That diagnostic requires labels. Errors counts all wrong model choices out of 576.

| Point | A delivery | Nearest final | Stamp final | Row final | Model first | Model final | Model all six | Errors | Corrected history final |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ring | On time | 87 | 91 | 93 | 95 | 94 | 82 | 15 | 94 |
| Ring | Delivery order | 71 | 75 | 75 | 88 | 75 | 10 | 133 | 62 |
| Ring | Capture order | 60 | 29 | 28 | 88 | 40 | 40 | 210 | 85 |
| Ring | Missing A | 60 | 55 | 56 | 88 | 66 | 40 | 140 | 81 |
| Inlet | On time | 85 | 83 | 87 | 91 | 88 | 70 | 36 | 89 |
| Inlet | Delivery order | 59 | 68 | 68 | 68 | 65 | 5 | 159 | 51 |
| Inlet | Capture order | 42 | 13 | 12 | 68 | 17 | 17 | 347 | 75 |
| Inlet | Missing A | 42 | 49 | 50 | 68 | 52 | 14 | 239 | 70 |

Under capture order every path that finished correctly had stayed correct throughout. The model with corrected history ended correctly on 85 ring and 75 inlet paths. Under delivery order it ended correctly less often than the ordinary model. Correcting earlier choices can change a velocity estimate in either direction. The corrected-history result is a diagnostic comparison and cannot serve as an upper bound.

## Set the first position, then let the model choose

To isolate an initial error, store either the original peak or its copy at frame four. Keep all later images identical and predict frames five through nine. Error totals are out of 480 decisions per starting condition. Changed counts paths where at least one subsequent decision differed. Loss and gain count paths where the last decision changed from correct to wrong or from wrong to correct when starting on the copy.

| Point | A delivery | Mark errors | Copy errors | Changed | Mark final | Copy final | Loss | Gain |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ring | On time | 15 | 15 | 6 | 94 | 94 | 0 | 0 |
| Ring | Delivery order | 126 | 115 | 33 | 75 | 76 | 0 | 1 |
| Ring | Capture order | 197 | 480 | 76 | 41 | 0 | 41 | 0 |
| Ring | Missing A | 122 | 342 | 87 | 68 | 37 | 34 | 3 |
| Inlet | On time | 31 | 24 | 9 | 88 | 88 | 0 | 0 |
| Inlet | Delivery order | 150 | 124 | 40 | 65 | 67 | 0 | 2 |
| Inlet | Capture order | 236 | 479 | 72 | 24 | 0 | 24 | 0 |
| Inlet | Missing A | 195 | 295 | 83 | 52 | 38 | 21 | 7 |

For runs starting on the copy, the first six count columns below partition the 96 paths by the frame of first return to the mark. Again counts paths with a later error after that return. In delivery order every path returned at least once, but 79 ring paths and 87 inlet paths subsequently lost the mark.

| Point | A delivery | Frame 5 | Frame 6 | Frame 7 | Frame 8 | Frame 9 | Never | Again |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ring | On time | 96 | 0 | 0 | 0 | 0 | 0 | 14 |
| Ring | Delivery order | 92 | 2 | 2 | 0 | 0 | 0 | 79 |
| Ring | Capture order | 0 | 0 | 0 | 0 | 0 | 96 | 0 |
| Ring | Missing A | 1 | 27 | 6 | 13 | 7 | 42 | 17 |
| Inlet | On time | 96 | 0 | 0 | 0 | 0 | 0 | 22 |
| Inlet | Delivery order | 94 | 1 | 1 | 0 | 0 | 0 | 87 |
| Inlet | Capture order | 0 | 1 | 0 | 0 | 0 | 95 | 1 |
| Inlet | Missing A | 4 | 40 | 16 | 10 | 9 | 17 | 45 |

## Reflection, clock and motion controls

The following comparisons use late A and capture order. Alternating switches the side of the copy each frame. Clear sixth removes it only at frame six. B's recorder jump adds two ticks from frame five. The copied jump also changes the clock strip by the same amount. Distortion changes horizontal position in both cameras with row and time. Labels track the observed original peak after distortion. Stamp and model final use the tracker's own first choice. Mark final and copy final use the two supplied starts.

| Point | Condition | Stamp final | Model final | Mark final | Copy final | Never returned | Lost again |
|---|---|---:|---:|---:|---:|---:|---:|
| Ring | Persistent | 29 | 40 | 41 | 0 | 96 | 0 |
| Ring | Alternating | 81 | 76 | 76 | 81 | 0 | 61 |
| Ring | Clear sixth | 61 | 63 | 63 | 46 | 0 | 50 |
| Ring | Recorder jump | 38 | 40 | 41 | 0 | 96 | 0 |
| Ring | Copied jump | 38 | 33 | 34 | 0 | 95 | 1 |
| Ring | Distortion | 12 | 17 | 20 | 1 | 93 | 2 |
| Ring | Distortion + copied jump | 15 | 13 | 17 | 1 | 90 | 5 |
| Inlet | Persistent | 13 | 17 | 24 | 0 | 95 | 1 |
| Inlet | Alternating | 76 | 83 | 82 | 87 | 0 | 67 |
| Inlet | Clear sixth | 34 | 36 | 39 | 27 | 0 | 69 |
| Inlet | Recorder jump | 17 | 17 | 24 | 0 | 95 | 1 |
| Inlet | Copied jump | 17 | 14 | 22 | 0 | 93 | 3 |
| Inlet | Distortion | 5 | 6 | 10 | 0 | 86 | 10 |
| Inlet | Distortion + copied jump | 15 | 11 | 18 | 5 | 82 | 9 |

A clear frame forces both runs back to the mark at that decision. Earlier mistakes remain in the four-position history. After starting on the copy, 46 ring paths and 27 inlet paths ended correctly with that clear frame. In contrast, when the copy stayed on the same side, none ended correctly in either geometry.

## One stored position at a time

After seeing the sequence results, we specified a [separate intervention](paired-memory-plan.md) on 96 new paths per geometry. At B5 the late schedules have the same four positions. Delivery order ends with B4 then A4. Capture order ends with A4 then B4. Move just one stored coordinate six pixels toward the copy. The A4 change is hypothetical because A did not contain a copy. Repeat with both reflection sides for each path. The [intervention code](../research/paired_memory.py) verifies the model response against a unit displacement. [Full results](paired-memory.json) include the changes in both directions.

Shift is the mean horizontal forecast displacement toward the copy in pixels. Negative values point away. Correct, lost and gained are percentages of 192 decisions. Loss and gain compare with the unchanged history in that order.

| Point | Order | Shifted | Shift px | Correct % | Lost % | Gained % |
|---|---|---|---:|---:|---:|---:|
| Ring | Delivery order | Neither | 0.000 | 63.542 | 0.000 | 0.000 |
| Ring | Delivery order | A4 | 21.031 | 10.938 | 52.604 | 0.000 |
| Ring | Delivery order | B4 | -16.912 | 92.708 | 0.000 | 29.167 |
| Ring | Capture order | Neither | 0.000 | 86.979 | 0.000 | 0.000 |
| Ring | Capture order | A4 | -12.449 | 100.000 | 0.000 | 13.021 |
| Ring | Capture order | B4 | 14.332 | 0.000 | 86.979 | 0.000 |
| Inlet | Delivery order | Neither | 0.000 | 60.417 | 0.000 | 0.000 |
| Inlet | Delivery order | A4 | 21.031 | 5.729 | 54.688 | 0.000 |
| Inlet | Delivery order | B4 | -16.961 | 97.396 | 0.000 | 36.979 |
| Inlet | Capture order | Neither | 0.000 | 78.125 | 0.000 | 0.000 |
| Inlet | Capture order | A4 | -12.939 | 100.000 | 0.000 | 21.875 |
| Inlet | Capture order | B4 | 15.359 | 2.083 | 76.042 | 0.000 |

Shifting the final stored position pulled the forecast toward the copy. Shifting the preceding one pushed it away. For a given order the predictor combines signed displacements and bounds every time gap to 0.75–3 ticks. In delivery order an older measurement enters last, so a negative time difference becomes 0.75 ticks. This can amplify a displacement. The follow-up isolates one update and cannot explain an entire six-frame history. It gives no general reason to prefer delivery order.

## Matched effects

Each value is a paired mean difference with a descriptive 95% interval. Errors are counts per path. Final success and correct-to-wrong switches use percentage points (pp). Extra errors subtract the mark start from the copy start over five decisions. History errors subtract corrected history from ordinary tracking over six decisions. Nearest comparisons subtract nearest final success from model final success. The first 15 rows use a persistent reflection. The next three use capture order. The three clock and distortion comparisons use prompt delivery and subtract the changed condition from the persistent control. The final four rows compare perturbing the last versus the preceding stored position in the separate intervention.

| Comparison | Ring | Inlet |
|---|---:|---:|
| On time, extra errors | 0.000 [-0.042, 0.042] | -0.073 [-0.135, -0.021] |
| On time, history errors | -0.052 [-0.104, -0.010] | -0.021 [-0.052, 0.000] |
| On time, model minus nearest (pp) | 7.292 [3.125, 12.500] | 3.125 [-3.125, 10.417] |
| Delivery order, extra errors | -0.115 [-0.208, -0.021] | -0.271 [-0.375, -0.167] |
| Delivery order, history errors | -0.552 [-0.667, -0.448] | -0.729 [-0.865, -0.594] |
| Delivery order, model minus nearest (pp) | 4.167 [-4.167, 12.500] | 6.250 [-4.167, 15.625] |
| Capture order, extra errors | 2.948 [2.521, 3.344] | 2.531 [2.146, 2.896] |
| Capture order, history errors | 1.292 [0.979, 1.615] | 2.302 [1.958, 2.635] |
| Capture order, model minus nearest (pp) | -20.833 [-32.292, -9.375] | -26.042 [-36.458, -15.625] |
| Missing A, extra errors | 2.292 [1.885, 2.698] | 1.042 [0.667, 1.406] |
| Missing A, history errors | 0.583 [0.406, 0.802] | 1.000 [0.792, 1.229] |
| Missing A, model minus nearest (pp) | 6.250 [-3.125, 14.583] | 10.417 [2.083, 18.750] |
| On time minus delivery order (pp) | 19.792 [12.500, 28.125] | 23.958 [12.500, 35.417] |
| Capture minus delivery order (pp) | -36.458 [-48.958, -23.958] | -50.000 [-61.458, -38.542] |
| Capture order minus missing A (pp) | -27.083 [-38.542, -15.625] | -36.458 [-47.917, -25.000] |
| Extra errors, persistent minus alternating | 2.927 [2.458, 3.396] | 2.354 [1.958, 2.750] |
| Extra errors, persistent minus clear sixth | 1.542 [1.177, 1.906] | 1.292 [1.000, 1.594] |
| Copy final, clear sixth minus persistent (pp) | 47.917 [37.500, 58.333] | 28.125 [19.792, 37.500] |
| Model final, control minus distortion (pp) | 3.125 [-2.083, 8.333] | 1.042 [-5.208, 8.333] |
| Model final, control minus copied jump (pp) | 14.583 [7.292, 21.875] | 13.542 [5.208, 21.875] |
| Stamp final, control minus recorder jump (pp) | 14.583 [6.250, 23.958] | 10.417 [2.083, 18.750] |
| Delivery order, forecast shift (px) | 37.943 [37.931, 37.957] | 37.992 [37.970, 38.014] |
| Delivery order, correct to wrong (pp) | 52.604 [45.312, 59.896] | 54.688 [48.958, 60.417] |
| Capture order, forecast shift (px) | 26.782 [25.709, 28.008] | 28.298 [27.032, 29.586] |
| Capture order, correct to wrong (pp) | 86.979 [82.292, 91.146] | 76.042 [69.792, 81.250] |

## Reproduction and scope

* Primary seeds are 29800000–29800095 for the ring and 29810000–29810095 for the inlet. Follow-up seeds are 29900000–29900095 and 29910000–29910095. The first primary sequence of each geometry appears in the replay. The model stays fixed at the precision in the PV10 receipt. All conditions on one path share motion, noise and initial side. No exclusions.
* Use the [delivery and peak code](../research/paired_arrival.py) with the [row scan model](../research/paired_scan.py). Nine camera pairs observe a [synthetic path](../research/paired_view.py). A and B scan in opposite directions with center times 0.75 ticks before and after each slot. Slots are three ticks apart. Normal delivery follows each center by 1.45 ticks. Earlier frames have one point. B's second peak duplicates the first with one extra gray level at its center. Choose the horizontally closest peak to the forecast, resolving ties to the left.
* Resample 96 whole paths with replacement 2,000 times per geometry, keeping all comparisons paired. Use seeds 1109 and 1110 for the sequence and memory tests respectively. Report ordered draws 50 and 1,950 without correction for multiple comparisons. The primary [numerical receipt](paired-feedback.json) includes all 28 combinations per geometry. For supplied starts its first, last and all fields refer to the five predicted positions only.
* Run `python3 -B research/paired_feedback.py`, `python3 -B research/paired_memory.py` and `python3 -B -m unittest discover -s research -p test_paired_feedback.py` from the project root.

The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context. The tracker sees one moving point and an artificial reflection. These results do not measure suture identity, actual camera performance, inlet flow or clinical outcomes.
