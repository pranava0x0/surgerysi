# Matching a mark across opposing views

A cached image can show the other mark when visibility switches. In the synthetic ring test, pairing that image with the current view preserved the correct identity in **206 of 288 runs**. Checking for mismatched rows or saturation raised the count to **251**. The check also discarded useful images. With a late view of the correct mark, it reduced the count from **287 to 267**.

[Ring replay](../docs/index.html#imaging/angle) · [Inlet replay](../docs/index.html#imaging/angle/ports) · [Design before scoring](paired-angle-plan.md) · [Generator and readers](../research/paired_angle.py) · [Numerical results](paired-angle.json) · [Replay pixels and labels](../docs/paired-angle-data.js) · [Verification](../research/test_paired_angle.py)

## Reversal timing

Each row counts correct assignments of mark A at return on 96 fresh layouts. Each layout runs three times with the same camera noise and different reversal times. The cameras are synchronized here. When rotation reversed during cover, the endpoint baseline was already correct in 95 cases in each geometry. The larger differences occurred when rotation continued throughout the gap.

| Geometry | Reversal | Nearest | One view | Pair | Checked |
|---|---|---:|---:|---:|---:|
| Ring | Before cover | 31 | 76 | 95 | 95 |
| Ring | During cover | 95 | 83 | 96 | 96 |
| Ring | After return | 32 | 81 | 96 | 96 |
| Inlets | Before cover | 34 | 96 | 96 | 96 |
| Inlets | During cover | 95 | 94 | 96 | 96 |
| Inlets | After return | 35 | 94 | 96 | 96 |

Nearest assigns A to the first return point in column then row order when both assignments have equal cost. In the aligned runs this resolved one tie correctly in each of three rows (ring before cover, ring after return and inlets after return). Reversing the tie rule lowers each of those baseline counts by one. Neither during-cover row had a tie. The [endpoint check](../research/test_paired_angle.py) also covers the distorted layouts.

## Timing, image content and the initial label

Each row pools the three timings for 288 runs from 96 independent layouts. Errors are mean Euclidean distances in frontal pixels over all three partial exposures. Identity counts use the complete return image. A fallback discards the second view at one exposure. At most one exposure per run triggers the check. Corrections and losses count changes in identity relative to using both views unconditionally. [Full results](paired-angle.json) include switch-only errors, individual timings and all baseline counts.

| Geometry | Condition | One view px | Pair px | Checked px | Pair correct | Checked correct | Fallbacks | Corrections | Losses |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ring | Aligned views | 3.86 | 0.30 | 0.30 | 287 | 287 | 0 | 0 | 0 |
| Ring | Parallel views | 0.12 | 0.15 | 0.15 | 286 | 286 | 0 | 0 | 0 |
| Ring | Late same mark | 3.86 | 0.74 | 0.89 | 287 | 267 | 84 | 0 | 20 |
| Ring | Late neighbor | 3.86 | 2.38 | 1.64 | 206 | 251 | 238 | 55 | 10 |
| Ring | Clock jump | 3.86 | 0.30 | 0.30 | 284 | 284 | 0 | 0 | 0 |
| Ring | Glare | 3.86 | 6.71 | 1.51 | 205 | 248 | 288 | 67 | 24 |
| Ring | Distortion | 3.84 | 0.32 | 0.32 | 189 | 189 | 0 | 0 | 0 |
| Ring | Wrong label | 3.86 | 0.30 | 0.30 | 1 | 1 | 0 | 0 | 0 |
| Ring | Late neighbor + jump | 3.86 | 2.38 | 1.64 | 201 | 248 | 238 | 60 | 13 |
| Inlets | Aligned views | 3.81 | 0.30 | 0.30 | 288 | 288 | 0 | 0 | 0 |
| Inlets | Parallel views | 0.18 | 0.15 | 0.15 | 288 | 288 | 0 | 0 | 0 |
| Inlets | Late same mark | 3.81 | 1.17 | 1.28 | 288 | 287 | 162 | 0 | 1 |
| Inlets | Late neighbor | 3.81 | 4.20 | 1.65 | 185 | 283 | 272 | 99 | 1 |
| Inlets | Clock jump | 3.81 | 0.30 | 0.30 | 288 | 288 | 0 | 0 | 0 |
| Inlets | Glare | 3.81 | 7.11 | 1.47 | 201 | 287 | 288 | 86 | 0 |
| Inlets | Distortion | 3.79 | 0.31 | 0.31 | 267 | 267 | 0 | 0 | 0 |
| Inlets | Wrong label | 3.81 | 0.30 | 0.30 | 0 | 0 | 0 | 0 | 0 |
| Inlets | Late neighbor + jump | 3.81 | 4.20 | 1.65 | 190 | 285 | 272 | 95 | 0 |

The six-tick recorder step changes interpolation times while leaving the measured positions intact. Reusing the previous image changes the point being measured. The combined condition applies both changes. The late same-mark control requires knowing which point will be visible next and rendering its otherwise hidden earlier position. It isolates elapsed time from the change of identity.

Shared distortion leaves mean paired error close to the aligned value because the target coordinates also include that distortion. The moving midpoint can still depart from the straight path assumed by the reader. Reversing the supplied label leaves all positions unchanged and almost completely reverses the identity decisions. Image agreement alone cannot establish the initial identity.

## Paired differences

Identity differences use percentage points (pp). Error differences use pixels (px). Each entry gives the mean and a descriptive 95% interval. For each comparison, average matched differences within each layout over the three timings unless a timing is specified. Resample the 96 layouts with replacement 2,000 times per geometry using seed 733 and take ordered draws 50 and 1,950. These intervals describe variation under this generator. A zero-width interval can occur when every layout gives the same difference.

| Difference | Ring | Inlets |
|---|---:|---:|
| Aligned pair minus nearest before cover, pp | 66.67 [57.29, 76.04] | 64.58 [54.17, 73.96] |
| Aligned pair minus nearest during cover, pp | 1.04 [0.00, 3.12] | 1.04 [0.00, 3.12] |
| Aligned pair minus nearest after return, pp | 66.67 [57.29, 76.04] | 63.54 [53.12, 72.92] |
| Aligned pair minus one view, pp | 16.32 [11.81, 21.18] | 1.39 [0.00, 3.47] |
| Aligned one-view error minus pair error, px | 3.56 [3.28, 3.83] | 3.51 [3.23, 3.78] |
| Pair aligned minus late neighbor, pp | 28.12 [21.88, 34.38] | 35.76 [29.17, 42.71] |
| Pair late same mark minus late neighbor, pp | 28.12 [21.88, 34.38] | 35.76 [29.17, 42.71] |
| Pair aligned minus clock jump, pp | 1.04 [-0.35, 2.78] | 0.00 [0.00, 0.00] |
| Late neighbor checked minus pair, pp | 15.62 [10.42, 20.83] | 34.03 [27.43, 40.62] |
| Late neighbor pair error minus checked error, px | 0.74 [0.60, 0.89] | 2.55 [2.32, 2.77] |
| Pair correct label minus wrong label, pp | 99.31 [97.92, 100.00] | 100.00 [100.00, 100.00] |

## Reproduction and limits

Run `python3 -B research/paired_angle.py` from the project root to regenerate the results and browser data. Run `python3 -B -m unittest discover -s research -p test_paired_angle.py` to compare both with a fresh run. The tests also reconstruct the replay decisions directly from saved pixels.

* Use seeds 25200000–25200095 for the ring and 25210000–25210095 for the inlets. No training or fitting uses these layouts. Each replay shows the first layout. The [previous timing analysis](paired-partial.md) motivated a balanced comparison here.
* Take six consecutive exposures from the [motion generator](../research/paired_recovery.py). The second complete frontal image supplies the anchor. Three partial exposures follow, with one change of visible mark, then a complete frontal return. Reverse one exposure before the anchor, at a uniformly chosen partial exposure or one exposure after return.
* Use the jittered frontal pixel centers as reference coordinates. At exposure tick t, add common depth 4 sin(phase + 0.16t) and opposite offsets with shared magnitude drawn uniformly from 3 to 8 pixel units. For angle θ, project to column 39.5 + (x − 39.5) cos θ + z sin θ. Add independent uniform horizontal noise from −0.6 to 0.6 pixels and round. Preserve the row. Use +35° and −35°, or two 0° views for the parallel control. The latter removes depth displacement and cannot estimate depth.
* For a delayed view, replace only the second image at the switch and retain the current slot timestamp. The clock jump adds six ticks from the middle partial exposure onward. Glare adds a saturated peak to the second image at the switch. Distortion shifts horizontal coordinates by a sinusoid of row and time before projection. The wrong-label control supplies B at the anchor.
* Nearest minimizes total squared endpoint displacement over the two assignments. One view divides the first peak's centered column by the cosine and assumes zero depth. Pair averages the centered columns before division and averages the rows. Checked uses one view if the second peak saturates or the rows differ by more than two pixels. The [axis reader](../research/paired_partial.py) interpolates the midpoint from anchor to return using recorded times. It orients each estimated axis toward the preceding one and uses the final direction to assign identity. Every run receives a decision. This retrospective reader requires the return image. The top-view crossing in the replay illustrates depth and does not enter the decision.

The ring represents nearby marks in a mitral view. The [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [point labels](https://adaptor2021.github.io/datasetinfo/) give context for that task. The wider pair represents inlet positions in a cystoscopy model, motivated by the [bladder flow simulator thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/). All pixels and timing here are synthetic. Neither geometry reproduces measured anatomy, camera calibration, suture motion or fluid flow. These counts cannot establish device or clinical performance.
