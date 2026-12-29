# Location error during a six-tick camera gap

Fitting a constant clock offset helped when the section clock was three ticks early or late. It increased mean error when the stamps were already accurate. After a clock jump the learned confidence rule kept many wrong locations. The experiment measures reconstruction on simple generated marks in a known plane. It gives no estimate of performance on surgical images.

[Replay](../docs/index.html#imaging/paired) · [Local plan and clock correction](paired-view-plan.md) · [Generator and scorer](../research/paired_view.py) · [Results and model weights](paired-view.json) · [Independent replay checks](../research/test_paired_view.py)

## Two procedure-specific questions

**Mitral annuloplasty.** In the [operative and simulator study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [AdaptOR label descriptions](https://adaptor2021.github.io/datasetinfo/), a point detector must distinguish neighboring marks. [Our earlier test](annular-points.md) examined spatial scoring. Here one ring landmark moves with an oval that changes shape. The camera loses the mark for a fixed interval. A second stream measures the same plane less frequently. The evaluation asks where this single marked point moved. It omits stitch identity, depth, viewpoint calibration and deformation across planes. No restricted study footage was used.

**Cystoscopy during prolapse repair.** The [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) describes a two-inlet platform. In a paired recording one would need separate times for the inlet command, measured flow and first visible pulse. Our [pulse study](pulse-evidence.md) tested visible events. Here one mark moves as the port pair rotates and translates. This measures the error in locating a port while the camera is covered. It provides no evidence of flow, patency or injury.

**Radiology and video registration.** The section is a slower, mirrored grayscale view of the same planar coordinates with stronger background noise, independent localization jitter and intermittent brighter clutter. This approximates a sampling problem in comparing a section series with video. It omits scanner physics, through-plane motion and spatial calibration error. The tracker finds the brightest pixel and reverses the known mirror transform. Both streams use synthetic 80 × 56 rasters. The optical reference has eight visible frames and six blank frames. The section has 15 exposures spaced two ticks apart. Ticks and pixels have no physical scale.

## Held-out motion

Per geometry there are 32 training, 24 calibration and 64 test sequences. Seeds, all ticks and all perturbations of a parent stay in one partition. Donors use separate seeds. Only accurate and fixed-offset sequences contribute to fitting or threshold selection. Shared motion equations limit generalization. The first test parent in each group supplies the replay. Its section clock starts three ticks behind the camera in the offset and jump conditions.

For each integer offset from −3 to +3, interpolate detected section coordinates at each visible camera tick plus that offset. Minimize median distance to the corresponding camera mark, breaking ties by smaller absolute offset then lower signed offset. Freeze this adjustment during the gap. The recorded-time baseline uses zero offset. The known-time comparison uses the original exposure ticks, with the same image noise and clutter. The linear baseline uses the last three tick intervals of visible camera motion. All interpolation is offline and can use later section exposures. Even the last visible comparison can use a section after cover begins.

Mean Euclidean distance to the unrounded generator coordinate, in pixels. Each main row covers 64 sequences with six queries apiece. Gain is recorded minus fitted error, computed before rounding. Positive values favor clock fitting. Intervals use order statistics 50 and 1,950 of 2,000 paired bootstrap means over whole sequences. They describe simulation sampling only, conditional on this generator and model.

| Phantom | Stamps | Hold | Linear | Recorded | Fitted | Known time | Gain (95% interval) |
|---|---|---:|---:|---:|---:|---:|---:|
| ring | Accurate | 5.17 | 7.25 | 3.48 | 3.77 | 3.48 | -0.29 (-0.55, -0.08) |
| ring | Fixed offset | 5.17 | 7.25 | 7.40 | 4.09 | 3.48 | 3.31 (2.38, 4.19) |
| ring | Clock jump | 5.17 | 7.25 | 6.32 | 5.27 | 3.48 | 1.05 (0.29, 1.86) |
| ring | Wrong sequence | 5.17 | 7.25 | 17.76 | 18.78 | 17.97 | -1.02 (-1.77, -0.30) |
| ring | −3 then −1 | 5.21 | 7.49 | 4.69 | 4.27 | 3.36 | 0.42 (-0.63, 1.58) |
| ring | +3 then +5 | 5.13 | 7.01 | 7.94 | 6.27 | 3.59 | 1.67 (0.51, 2.71) |
| ports | Accurate | 8.03 | 12.01 | 4.14 | 4.60 | 4.14 | -0.46 (-0.99, -0.06) |
| ports | Fixed offset | 8.03 | 12.01 | 9.32 | 4.68 | 4.14 | 4.65 (3.80, 5.53) |
| ports | Clock jump | 8.03 | 12.01 | 8.31 | 7.07 | 4.14 | 1.24 (0.30, 2.08) |
| ports | Wrong sequence | 8.03 | 12.01 | 12.48 | 12.12 | 11.61 | 0.36 (-0.36, 1.06) |
| ports | −3 then −1 | 8.33 | 12.32 | 6.42 | 7.31 | 4.97 | -0.90 (-1.94, 0.09) |
| ports | +3 then +5 | 7.74 | 11.69 | 10.21 | 6.83 | 3.30 | 3.38 (2.19, 4.32) |

The last two rows per phantom split the jump condition into groups of 32. At tick 8 a positive jump of two ticks narrows the initial negative offset or widens a positive one. The signs use different sequences. The split cannot isolate sign from sequence mix. The wrong-sequence control compares a different layout with the original target coordinates, so even a chance proximity cannot validate the pairing.

## Confidence after a timing change

A logistic model scores whether the fitted estimate falls within two pixels, a simulation tolerance. Predictors in stored order are median alignment residual, gap to the next best candidate, local section speed, weaker peak intensity of the bracketing frames and elapsed ticks under cover. The bracketing pair includes the preceding sample at an exact stamp. Standardize on training data and fit with 200 full-batch steps of size 0.5, adding 0.01 times each non-intercept weight to the mean gradient. The first stored weight is the intercept.

The comparison rule ranks by negative median residual. Each cutoff is the score at zero-based index one quarter of the ascending pooled calibration list, accepting ties. Coverage therefore differs. Counts below show wrong among accepted, out of 384 possible calls per row. The Brier score averages squared probability error across all calls before selection. Smaller values mean less error.

| Phantom | Stamps | Residual wrong / accepted | Learned wrong / accepted | Brier |
|---|---|---:|---:|---:|
| ring | Accurate | 69 / 318 | 31 / 289 | 0.110 |
| ring | Fixed offset | 61 / 300 | 29 / 286 | 0.098 |
| ring | Clock jump | 217 / 294 | 214 / 305 | 0.431 |
| ring | Wrong sequence | 0 / 0 | 6 / 6 | 0.017 |
| ports | Accurate | 60 / 276 | 33 / 275 | 0.106 |
| ports | Fixed offset | 60 / 276 | 33 / 275 | 0.108 |
| ports | Clock jump | 197 / 222 | 262 / 294 | 0.498 |
| ports | Wrong sequence | 0 / 0 | 14 / 14 | 0.042 |

The learned rule accepted 294 inlet locations after a jump and 262 were outside tolerance. The residual rule withheld every donor. The learned rule accepted six ring and fourteen inlet donor estimates, all wrong. The small donor Brier scores reflect many low probabilities. They obscure failures among the accepted locations. A useful next control would reserve an independent exposure signal during cover and randomize jump direction within each parent.

## Archived text controls

[Scene score margins](screening/model-scores.csv) · [Original scoring method](screening/models.md) · [Local model versions](screening/local.md) · [SurgAtlas source](https://huggingface.co/datasets/filbel/SurgAtlas/tree/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b)

This separate calculation uses existing aggregate scores for the text-only Gemma and Nemotron runs. Neither model received phantom images. No new inference was performed. For n items, let Q count those correct in all four answer orders with the question and C count those correct in all orders with choices alone. The number in Q but outside C ranges from max(0, Q − C) to min(Q, n − C) using only these margins. Counts are the unique integers consistent with the rounded all-correct rates. These are feasible set sizes given two margins, with no claim that the full item data realize both extremes. They are not confidence intervals or evidence of visual reasoning. The gynecology questions do not establish a urogynecology result.

| Release, specialty and model | n | Q | C | Possible Q only |
|---|---:|---:|---:|---:|
| disjoint heart Nemotron-3-Nano-4B | 78 | 37 | 31 | 6–37 |
| disjoint heart Gemma-4-E4B | 78 | 29 | 22 | 7–29 |
| disjoint gyn Nemotron-3-Nano-4B | 33 | 19 | 12 | 7–19 |
| disjoint gyn Gemma-4-E4B | 33 | 11 | 6 | 5–11 |
| expert heart Nemotron-3-Nano-4B | 14 | 3 | 3 | 0–3 |
| expert heart Gemma-4-E4B | 14 | 4 | 1 | 3–4 |
| expert gyn Nemotron-3-Nano-4B | 1 | 0 | 0 | 0–0 |
| expert gyn Gemma-4-E4B | 1 | 0 | 1 | 0–0 |

## Reproduction

From the repository root, run `python3 -B research/paired_view.py` with Python 3.12 to regenerate the [receipt](paired-view.json) and [replay](../docs/paired-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_view.py` to check the split, baselines, bounds, browser pixels and complete replay. The [mask-grid study](mask-grid.md) uses separate nonhuman labels and does not validate these simulated movements.
