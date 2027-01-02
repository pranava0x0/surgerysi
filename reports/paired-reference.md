# Distinguishing a second crossing from an inverted tag

[Ring view](../docs/index.html#imaging/reference) · [Inlet view](../docs/index.html#imaging/reference/ports) · [Fixed design](paired-reference-plan.md) · [Simulation](../research/paired_reference.py) · [Scores and readings](paired-reference.json)

Two marks can exchange sides between exposures. Both cameras reversing their tag readings can produce exactly the same positions and moving-tag counts. A separate fixed tag gives the reader a way to tell those cases apart, provided its own signal is reliable.

With a shared inversion at slot eight, the current moving tags alone identified the target on 1 of 80 ring paths and 0 of 80 inlet paths. Using the fixed reference raised those counts to 71 and 66. During a real second exchange the same correction reduced correct choices from 76 to 71 on the ring and from 75 to 66 on the inlet. When only the reference failed, correction left just 4 and 8 correct choices.

## Choices and timing

Each row covers 80 synthetic paths. Assigned, correct and wrong count decisions at slot eight, the first slot after the second exchange or fault. Issued, hit and false count results through slot nine. Issued counts active-target intervals. A hit requires an interval midpoint within 0.5 ticks of the true switch. False counts intervals in a separate run with only the neighbor active. Skipped choices and missing estimates stay in the denominator. A reader may still issue a timing interval from earlier observations when it skips the current slot.

| Geometry | Test | Reader | Assigned | Correct | Wrong | Issued | Hit | False |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ring | exchange | running | 78 | 5 | 73 | 59 | 44 | 39 |
| ring | exchange | current | 77 | 76 | 1 | 80 | 70 | 1 |
| ring | exchange | corrected | 75 | 71 | 4 | 75 | 60 | 2 |
| ring | exchange | unanimous | 49 | 49 | 0 | 72 | 44 | 1 |
| ring | exchange | known | 80 | 80 | 0 | 80 | 74 | 0 |
| ring | invert | running | 78 | 73 | 5 | 79 | 70 | 21 |
| ring | invert | current | 77 | 1 | 76 | 59 | 43 | 60 |
| ring | invert | corrected | 75 | 71 | 4 | 75 | 60 | 2 |
| ring | invert | unanimous | 49 | 49 | 0 | 72 | 44 | 1 |
| ring | invert | known | 80 | 80 | 0 | 80 | 74 | 0 |
| ring | steady | current | 77 | 76 | 1 | 80 | 70 | 1 |
| ring | steady | corrected | 75 | 71 | 4 | 75 | 60 | 2 |
| ring | both | current | 77 | 1 | 76 | 59 | 43 | 60 |
| ring | both | corrected | 75 | 71 | 4 | 75 | 60 | 2 |
| ring | clock | current | 77 | 76 | 1 | 75 | 59 | 1 |
| ring | clock | corrected | 75 | 71 | 4 | 71 | 48 | 2 |
| ring | warp | current | 77 | 76 | 1 | 80 | 70 | 1 |
| ring | warp | corrected | 75 | 71 | 4 | 75 | 60 | 2 |
| ring | glare | current | 77 | 1 | 76 | 59 | 43 | 60 |
| ring | glare | corrected | 0 | 0 | 0 | 76 | 54 | 3 |
| ring | fault | current | 77 | 76 | 1 | 80 | 70 | 1 |
| ring | fault | corrected | 75 | 4 | 71 | 60 | 38 | 57 |
| inlet | exchange | running | 76 | 6 | 70 | 49 | 20 | 31 |
| inlet | exchange | current | 75 | 75 | 0 | 78 | 64 | 0 |
| inlet | exchange | corrected | 74 | 66 | 8 | 72 | 55 | 2 |
| inlet | exchange | unanimous | 55 | 55 | 0 | 67 | 48 | 0 |
| inlet | exchange | known | 80 | 80 | 0 | 80 | 66 | 0 |
| inlet | invert | running | 76 | 70 | 6 | 67 | 53 | 25 |
| inlet | invert | current | 75 | 0 | 75 | 47 | 19 | 61 |
| inlet | invert | corrected | 74 | 66 | 8 | 72 | 55 | 2 |
| inlet | invert | unanimous | 55 | 55 | 0 | 67 | 48 | 0 |
| inlet | invert | known | 80 | 80 | 0 | 80 | 66 | 0 |
| inlet | steady | current | 75 | 75 | 0 | 78 | 64 | 0 |
| inlet | steady | corrected | 74 | 66 | 8 | 72 | 55 | 2 |
| inlet | both | current | 75 | 0 | 75 | 47 | 19 | 61 |
| inlet | both | corrected | 74 | 66 | 8 | 72 | 55 | 2 |
| inlet | clock | current | 75 | 75 | 0 | 67 | 33 | 0 |
| inlet | clock | corrected | 74 | 66 | 8 | 66 | 32 | 2 |
| inlet | warp | current | 75 | 75 | 0 | 78 | 64 | 0 |
| inlet | warp | corrected | 74 | 66 | 8 | 72 | 55 | 3 |
| inlet | glare | current | 75 | 0 | 75 | 47 | 19 | 61 |
| inlet | glare | corrected | 0 | 0 | 0 | 74 | 45 | 2 |
| inlet | fault | current | 75 | 75 | 0 | 78 | 64 | 0 |
| inlet | fault | corrected | 74 | 8 | 66 | 49 | 20 | 60 |

The corrected reader gave identical identity scores for exchange and inversion. Complementing the moving bits and reversing the fixed reference cancel exactly under the paired error draws. This symmetry is built into the simulator. Requiring both cameras to agree under inversion reduced false calls from two to one on the ring and from two to zero on the inlet, while timing hits fell from 60 to 44 and from 55 to 48.

Adding a shared one-tick clock jump to a second exchange preserved the corrected identity choices but reduced final timing hits to 48 for the ring and 32 for the inlet. The [complete scores](paired-reference.json) include all readers at slots seven, eight and nine.

## Paired differences

First minus second in percentage points across matched layouts. Positive differences for false calls mean more errors. Brackets show descriptive 95% intervals from 2000 paired whole-layout draws with seed 2626 and sorted ranks 50 and 1950. No adjustment for multiple comparisons.

| Geometry | Slot | Outcome | First | Second | Difference |
|---|---:|---|---|---|---:|
| ring | 8 | correct | exchange/corrected | exchange/current | -6.25 [-11.25, -1.25] |
| ring | 9 | hit | exchange/corrected | exchange/current | -12.50 [-20.00, -5.00] |
| ring | 9 | false | exchange/corrected | exchange/current | 1.25 [0.00, 3.75] |
| ring | 8 | correct | invert/corrected | invert/current | 87.50 [78.75, 95.00] |
| ring | 9 | hit | invert/corrected | invert/current | 21.25 [8.75, 33.75] |
| ring | 9 | false | invert/corrected | invert/current | -72.50 [-82.50, -61.25] |
| ring | 8 | correct | fault/corrected | fault/current | -90.00 [-96.25, -81.25] |
| ring | 8 | correct | exchange/current | exchange/running | 88.75 [81.25, 95.00] |
| ring | 9 | hit | invert/unanimous | invert/corrected | -20.00 [-31.25, -8.75] |
| ring | 9 | false | invert/unanimous | invert/corrected | -1.25 [-6.25, 2.50] |
| ring | 9 | hit | clock/corrected | exchange/corrected | -15.00 [-23.75, -7.50] |
| inlet | 8 | correct | exchange/corrected | exchange/current | -11.25 [-18.75, -5.00] |
| inlet | 9 | hit | exchange/corrected | exchange/current | -11.25 [-20.00, -3.75] |
| inlet | 9 | false | exchange/corrected | exchange/current | 2.50 [0.00, 6.25] |
| inlet | 8 | correct | invert/corrected | invert/current | 82.50 [73.75, 90.00] |
| inlet | 9 | hit | invert/corrected | invert/current | 45.00 [31.25, 57.50] |
| inlet | 9 | false | invert/corrected | invert/current | -73.75 [-82.50, -63.75] |
| inlet | 8 | correct | fault/corrected | fault/current | -83.75 [-91.25, -76.25] |
| inlet | 8 | correct | exchange/current | exchange/running | 86.25 [78.75, 93.75] |
| inlet | 9 | hit | invert/unanimous | invert/corrected | -8.75 [-18.75, 1.25] |
| inlet | 9 | false | invert/unanimous | invert/corrected | -2.50 [-6.25, 0.00] |
| inlet | 9 | hit | clock/corrected | exchange/corrected | -28.75 [-41.25, -16.25] |

## What the reader sees

- **Motion.** Use 80 new layouts per geometry from the [moving point renderer](../research/paired_readout.py). The two detected marks bracket a common midpoint. After the [hidden fifth slot](paired-crossing.md) the target has changed sides. Each mark lies four, two, two and four columns from the midpoint over slots six through nine. The second exchange occurs between slots seven and eight. We assume resolved detections and both camera packets available at each deadline.
- **Tags.** The target emits 111, the neighbor 000 and a fixed reference 111. Moving tag bits flip independently with probability 0.22 and reference bits with probability 0.15. Both camera decoders reversing all bits is a shared inversion. A reference-only fault flips just the reference bits. Neither signal carries the activation time.
- **Tests.** Steady keeps the side order after the first gap. Exchange changes it again. Invert reverses all tag readings. Both combines exchange and inversion. Clock adds a shared timestamp step to exchange. Warp uses a nonrigid sideways displacement throughout an exchange path. Glare hides only the reference in slot eight during inversion. Fault corrupts just the reference with steady order. The [design](paired-reference-plan.md) records all seeds and matched draws.
- **Decisions.** Each camera votes with its left minus right count of ones. Running sums all votes since slot six. Current uses this slot only. Corrected reverses a vote when fewer than two fixed bits are one and ignores a missing reference. Unanimous requires both corrected votes to have the same nonzero sign. Ties produce no assignment. Known uses true identity. Each reader freezes the choice for both cameras at the end of that slot.
- **Timing.** The [interval reader](../research/paired_onset.py) uses the selected samples up to the deadline, including the original anchored readings. It recomputes time bounds while leaving earlier identities fixed. Ring illumination is immediate. The inlet has two modeled tracer distances. The neighbor switches 2.5 ticks before or after the target. The [row delays](../research/paired_dual.py) are assumed known. No estimate uses a later slot.
- **Scope.** The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder simulator thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) give context only. Tags, camera errors and switches are simulated. No measured hardware, anatomical tracking or clinical outcomes enter the experiment.

Run `python3 -B research/paired_reference.py` for the scores and [site data](../docs/paired-reference-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_reference.py` for the [checks](../research/test_paired_reference.py).
