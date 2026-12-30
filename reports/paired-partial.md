# Following a pair when only one point is visible

When the visible mark switched during cover, the reader that assumed a fixed identity chose the wrong point in every clean test sequence. Using the direction of the pair instead gave **125/128 correct ring assignments and 128/128 correct inlet assignments** under randomly timed reversals with a separate log. The method uses the complete return image to estimate the center of the pair. It cannot infer the missing point in real time.

[Interactive test](../docs/index.html#imaging/partial) · [Design before scoring](paired-partial-plan.md) · [Generation and tracking](../research/paired_partial.py) · [Numerical receipt](paired-partial.json) · [Display pixels and labels](../docs/paired-partial-data.js) · [Independent checks](../research/test_paired_partial.py)

## Which information helps at return?

Each row uses the same 128 layouts per geometry. All rows below include a recorder step whose onset varies independently of motion and cover. A reversal can occur before, during or after the partial views. The single mark can be A or B initially. The switch changes which one remains visible partway through the gap.

| Geometry | Motion | Image | Visible mark | Nearest | Turn, recorder | Turn, log | Fixed identity | Axis, recorder | Axis, log |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Ring | Continued | Clear | Fixed | 49 | 122 | 122 | 128 | 126 | 127 |
| Ring | Continued | Clear | Switch | 49 | 122 | 122 | 0 | 123 | 124 |
| Ring | Continued | Glare | Switch | 49 | 122 | 122 | 0 | 107 | 106 |
| Ring | Continued | Distortion | Switch | 53 | 97 | 100 | 14 | 75 | 78 |
| Ring | Reversal | Clear | Fixed | 100 | 58 | 68 | 128 | 126 | 126 |
| Ring | Reversal | Clear | Switch | 100 | 58 | 68 | 0 | 123 | 125 |
| Ring | Reversal | Glare | Switch | 100 | 58 | 68 | 0 | 98 | 98 |
| Ring | Reversal | Distortion | Switch | 97 | 62 | 71 | 14 | 89 | 94 |
| Inlets | Continued | Clear | Fixed | 56 | 121 | 121 | 128 | 128 | 128 |
| Inlets | Continued | Clear | Switch | 56 | 121 | 121 | 0 | 128 | 128 |
| Inlets | Continued | Glare | Switch | 56 | 121 | 121 | 0 | 89 | 90 |
| Inlets | Continued | Distortion | Switch | 51 | 92 | 105 | 1 | 125 | 126 |
| Inlets | Reversal | Clear | Fixed | 96 | 66 | 73 | 128 | 128 | 128 |
| Inlets | Reversal | Clear | Switch | 96 | 66 | 73 | 0 | 128 | 128 |
| Inlets | Reversal | Glare | Switch | 96 | 66 | 73 | 0 | 104 | 105 |
| Inlets | Reversal | Distortion | Switch | 96 | 74 | 79 | 1 | 124 | 124 |

The fixed-identity assumption worked in all clean sequences where the same mark stayed visible. That exact symmetry is a feature of these motions and separations. Nearest and Turn ignore the partial views, so their calls stay unchanged when the visible mark switches. Axis uses all three partial views. The isolated glint replaces its middle detection. With distorted ring marks during reversals, Nearest got 97 right and Axis with the log got 94. There is no single best reader across these conditions.

## Equal coverage and shared cases

These rows use the reversal condition, switching visibility and a recorder step. For each separate ranking we retained the 96 highest margins out of 128. The two methods can select different cases. “Shared” counts the intersection. The final two columns count wins on that intersection, excluding agreements. The [receipt](paired-partial.json) also includes retention at 64, every other reader and boundary ties.

| Geometry | Image | Axis, log /96 | Turn, log /96 | Shared | Only Axis correct | Only Turn correct |
|---|---|---:|---:|---:|---:|---:|
| Ring | Clear | 96 | 49 | 68 | 32 | 0 |
| Ring | Glare | 82 | 49 | 68 | 23 | 6 |
| Ring | Distortion | 73 | 48 | 69 | 23 | 12 |
| Inlets | Clear | 96 | 58 | 75 | 27 | 0 |
| Inlets | Glare | 83 | 58 | 71 | 25 | 5 |
| Inlets | Distortion | 96 | 61 | 73 | 28 | 0 |

Axis with log correctly assigned all 96 retained cases in each clean geometry. This is a retrospective ranking diagnostic. The decision margin measures preference between two choices and has no probability calibration. The score on the intersection describes another selected subset. Both the full-set results and retained counts matter.

## Paired contrasts on all layouts

Differences are in percentage points. The first five rows use randomized reversals and a recorder step. The last two use continued rotation. All use switching visibility and clear images unless a row explicitly changes them. For each contrast the bracketed limits are sorted draws 50 and 1,950 of 2,000 paired bootstrap resamples of 128 layouts, counting from one. These descriptive 95% intervals reflect this generator only.

| Difference in correct returns | Ring | Inlets |
|---|---:|---:|
| Axis with log minus fixed identity | 97.66 [94.53, 100.00] | 100.00 [100.00, 100.00] |
| Axis with log minus Turn with log | 44.53 [36.72, 53.12] | 42.97 [34.38, 50.78] |
| Axis with log, fixed visibility minus switching | 0.78 [−1.56, 3.91] | 0.00 [0.00, 0.00] |
| Axis with log, clear minus glare | 21.09 [13.28, 28.12] | 17.97 [11.72, 25.00] |
| Axis with log, clear minus distortion | 24.22 [15.62, 32.03] | 3.12 [0.78, 6.25] |
| Turn, accurate recorder minus stepped | 4.69 [1.56, 8.59] | 5.47 [1.56, 9.38] |
| Axis, accurate recorder minus stepped | 1.56 [0.00, 3.91] | 0.00 [0.00, 0.00] |

## Exploratory check on reversal timing

This split was added after inspecting the primary results. It leaves the original contrasts unchanged. The table uses clear sections, a switch and a recorder step. The first group includes reversals at or before the last full view preceding cover. The last group includes reversals at or after return. Only the middle group reverses at one of the three partial exposures.

| Geometry | Reversal | Layouts | Nearest | Turn, log | Axis, log |
|---|---|---:|---:|---:|---:|
| Ring | By last full view | 30 | 14 | 9 | 29 |
| Ring | During partial views | 78 | 77 | 39 | 76 |
| Ring | From return onward | 20 | 9 | 20 | 20 |
| Inlets | By last full view | 28 | 12 | 14 | 28 |
| Inlets | During partial views | 74 | 73 | 36 | 74 |
| Inlets | From return onward | 26 | 11 | 23 | 26 |

For reversals during partial visibility, Nearest and Axis with log differed by just one correct call in each geometry, in opposite directions. The large full-set difference from Nearest also includes layouts in which reversal happens outside the gap. When both marks reappear near their earlier orientation, the nearest-point assumption can work well. The group sizes and outcomes do not establish equivalence.

## Acquisition and assignment

* [PV5](paired-recovery.md) supplied the [motion generator](../research/paired_recovery.py). Its default reversal remains at exposure 7. Here the three partial frames start at exposure 5, 6 or 7, reversal is drawn from exposures 5–9 and the six-tick step from exposures 4–10. Exposures are numbered from one. These draws are independent. The first demo in each geometry shows the six exposures used for the decision. The reversal or step can fall outside that window. The second clock adds independent jitter of −1, 0 or +1 tick with probabilities 0.1, 0.8 and 0.1.
* The two marks follow a turning axis with a translating midpoint and varying separation. Both complete views preceding cover and the complete return are shared across visibility conditions. At each partial exposure, only one mark is rendered. A switch follows either the first or second partial exposure. The [spot renderer](../research/paired_view.py) draws centers at intensity 210. In the glare condition an extra peak of 255 appears away from the marks in the second partial view. Distortion instead shifts centers horizontally by a row- and time-dependent sinusoid of amplitude five pixels. Score against the rendered centers.
* The reader knows the view type, correct frame order and the identity of A in the last full view before cover. Complete views supply the two brightest separated peaks. Partial views supply their brightest point. No hidden label, motion class, change time or visible identity is provided to the reader. The cross in the display is an evaluation overlay.
* **Nearest** chooses the return orientation closest to the anchored pair. **Turn** aligns the preceding pair by proximity and extrapolates its angular rate, falling back to Nearest for a nonpositive initial interval. **Fixed identity** matches the first partial observation to the closest anchored mark and the last partial observation to the closest returning mark, assuming these describe one identity.
* **Axis** linearly interpolates the midpoint of the pair using the anchored and returning views. At each partial observation it considers the displacement from this estimated midpoint and its negative. It propagates the direction closest to the preceding oriented vector, starting from B toward A. The final assignment chooses the return orientation closest to this direction. Midpoint estimation depends on the clock and on motion between the two full views. A large rotation between exposures or a point near the estimated center can make this orientation unreliable.
* Rank by the weakest absolute cosine across direction choices. Fixed identity instead uses the smaller absolute difference in squared distances divided by their sum at its two choices. Zero denominators give zero margin. Ties in orientation prefer the first candidate. Ranking uses margins rounded to ten decimal places and a fixed shuffled priority shared across methods, independent of outcomes. The browser flags ties at a retention boundary. No learning, test-set fitting or new downloads were involved.

## Procedure-specific limits

**Mitral annuloplasty.** The [suture detection paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [AdaptOR label description](https://adaptor2021.github.io/datasetinfo/) give context for nearby points. The ring geometry tests exchanges of visible identity with a known initial label. A subsequent test should remove the known anchor or vary independent motion of the marks. No operative data or measured stitch motion was used.

**Cystoscopy during prolapse repair.** The [two-inlet phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) motivates the wider spacing. Tracking one visible inlet does not establish flow or identify a jet. [BE1](bilateral-events.md) treats event attribution separately. These simulations make no claim about imaging devices or patient outcomes.

## Reproduction

Run `python3 -B research/paired_partial.py` and `python3 -B -m unittest discover -s research -p test_paired_partial.py` with Python 3.12. The design digest provides local consistency without external timestamping. The tests reconstruct the displayed assignments from the stored peak pixels and clocks and verify the matching controls. The two seed blocks are distinct from the earlier paired experiments.
