# Tracking after a hidden reversal

Two trackers can agree because they share an incorrect motion assumption. When the marks reversed during cover, the recorder and the separate exposure log agreed on the returning ring mark 85 times. **71 of those 85 agreements were wrong.** For the two inlets, 62 of 70 agreements were wrong. These rows use clear sections and a six-tick step on the recorder alone.

[Replay](../docs/index.html#imaging/recovery) · [Local design before scoring](paired-recovery-plan.md) · [Simulator and readers](../research/paired_recovery.py) · [Full results](paired-recovery.json) · [Display pixels and tracks](../docs/paired-recovery-data.js) · [Independent replay tests](../research/test_paired_recovery.py)

## Identity at the first view after cover

Each row uses the same 128 layouts within a geometry. Mark A is hidden in frames 6–8 except in the visible control. Frame 9 is the first opportunity to reacquire it after cover. Each tracker column counts correct calls at that frame. The last column gives wrong shared calls divided by all agreements. Disagreements receive no call in the agreement rule.

| Geometry | Condition | Nearest | Recorder | Log | True time | Wrong / agreed |
|---|---|---:|---:|---:|---:|---:|
| Ring | Continued turn | 42 | 112 | 115 | 128 | 4 / 107 |
| Ring | No clock jump | 42 | 128 | 115 | 128 | 0 / 115 |
| Ring | Both clocks jump | 42 | 112 | 101 | 128 | 9 / 103 |
| Ring | A stays visible | 128 | 124 | 125 | 128 | 0 / 121 |
| Ring | Hidden reversal | 128 | 16 | 55 | 55 | 71 / 85 |
| Ring | Glare | 44 | 37 | 35 | 37 | 67 / 94 |
| Ring | Distortion | 54 | 71 | 96 | 98 | 20 / 79 |
| Inlets | Continued turn | 55 | 120 | 124 | 128 | 0 / 116 |
| Inlets | No clock jump | 55 | 128 | 124 | 128 | 0 / 124 |
| Inlets | Both clocks jump | 55 | 120 | 109 | 128 | 5 / 111 |
| Inlets | A stays visible | 128 | 128 | 128 | 128 | 0 / 128 |
| Inlets | Hidden reversal | 128 | 10 | 64 | 59 | 62 / 70 |
| Inlets | Glare | 33 | 39 | 43 | 43 | 55 / 81 |
| Inlets | Distortion | 53 | 83 | 103 | 110 | 16 / 90 |

The reference row uses continued rotation, three hidden frames, clear sections and a recorder-only jump. Each other row changes one factor. The separate log retains its jitter in the no-jump condition. When both clocks jump, the log also inherits the recorder's step. The columns use the same two-point detector and differ in how they assign the detections.

The nearest rule had 128 correct calls in each hidden reversal row. This is a consequence of the matched paths. Reversing near the middle of the gap puts the returning pair near its previous orientation. Continuing through the gap can instead leave the opposite point closer. Even the tracker given exact exposure times projects the old rotation through the reversal. These examples cannot establish which motion is more frequent in real imaging.

## What a correct final frame conceals

These rows use the separate jittered log and a recorder-only jump. “All visible” requires correct identity at every visible frame after initialization. “Earlier error” counts runs with at least one wrong visible call followed by a correct finish. “Wrong at 9” is the subset of those runs that were wrong at reappearance. A return to A does not imply the reader recognized its earlier error.

| Geometry | Condition | Final /128 | All visible /128 | Earlier error | Wrong at 9 | B calls | Glare calls |
|---|---|---:|---:|---:|---:|---:|---:|
| Ring | Continued turn | 115 | 114 | 1 | 0 | 69 | 0 |
| Ring | Hidden reversal | 57 | 55 | 2 | 2 | 356 | 0 |
| Ring | Glare | 94 | 24 | 70 | 67 | 150 | 67 |
| Ring | Distortion | 96 | 89 | 7 | 1 | 177 | 0 |
| Inlets | Continued turn | 124 | 124 | 0 | 0 | 20 | 0 |
| Inlets | Hidden reversal | 69 | 64 | 5 | 5 | 297 | 0 |
| Inlets | Glare | 100 | 32 | 68 | 64 | 129 | 67 |
| Inlets | Distortion | 102 | 98 | 4 | 1 | 133 | 0 |

The last two columns count frame-level errors among 1,152 visible calls per row. These calls are clustered within layouts. Glare is present for one frame only. It displaced a true peak, and a wrong association could persist after the spot disappeared. Under glare the log finished on A in 94 ring and 100 inlet sequences. Only 24 and 32 respectively had correct identity throughout the visible frames. Separate calls to mark B and the glint are recorded in the [receipt](paired-recovery.json), including the visible and shared-clock controls.

## Paired differences

Values are percentage points. The first four rows compare correct identity at frame 9 on clear sections. The last two compare all-visible success with the separate log. Each contrast uses the gap. Motion continues and the recorder jumps unless the row specifies otherwise. Brackets give descriptive 95% intervals from 2,000 paired resamples of 128 whole layouts, taking sorted entries 50 and 1,950 counting from one.

| Difference | Ring | Inlets |
|---|---:|---:|
| Log minus recorder | 2.34 [−4.69, 9.38] | 3.12 [−1.56, 8.59] |
| Log minus recorder, reversal | 30.47 [21.88, 39.06] | 42.19 [33.59, 50.78] |
| Log minus nearest, no jump | 57.03 [47.66, 65.62] | 53.91 [45.31, 62.50] |
| Separate log minus shared log | 10.94 [4.69, 17.19] | 11.72 [6.25, 17.97] |
| Clear minus glare | 70.31 [62.50, 78.12] | 71.88 [63.28, 80.47] |
| Clear minus distortion | 19.53 [11.72, 28.12] | 20.31 [13.28, 28.12] |

Both intervals for log minus recorder during continued rotation include zero. Under reversal the log improves on the jumped recorder but remains behind nearest matching. A shared step removes part of the advantage of a separate log. The intervals describe variability within the generator. There is no pooled frame inference or adjustment for multiple comparisons.

## Images, timestamps and readers

[PV4](paired-order.md) used paired motions with identical endpoints and a trained frame-order selector. Here the images stay in order, both targets have projected pixel labels and no model is trained. Each geometry starts from a new seed block specified in the design. The first layout in each block supplies the display. The experiment uses no patient images, real instruments, clinical tolerances or physiological measurements.

* **Motion.** Thirteen views share an 80 × 56 pixel plane. A simulated camera supplies the endpoints and the intermediate eleven frames are registered sections. Exposure intervals are independently drawn from two, three and four ticks. The pair rotates at 0.095–0.19 radians per tick in either direction. The reversal occurs at exposure 7, counting from one. The center translates and the projected radius oscillates around a value drawn from 5.5–7 pixels for ring marks and 11–14 for inlets. Per-axis uniform jitter up to 0.6 pixel precedes rounding. The labels are the rendered centers.
* **Pixels.** The [spot renderer](../research/paired_view.py) draws both centers at intensity 210. During cover only B remains. A glint of intensity 255 enters at frame 9 away from the true marks. The separate distortion control displaces each section point horizontally by up to five pixels as a sinusoidal function of row and time. Labels move with the marks. There is no beam, depth or tissue model. The tracker selects the two brightest peaks after suppressing a two-pixel radius around the first. A singleton supplies no update.
* **Timing.** The recorder step adds six ticks beginning at frame 9. The secondary log adds independent errors of −1, 0 and +1 tick with probabilities 0.1, 0.8 and 0.1. Shared and separate logs reuse the same errors. The step is intentionally aligned with reappearance. Earlier and later jumps, wrong pairing and delayed reference words would require different controls. [PV3](paired-log.md) addresses a separate timing problem.
* **Assignment.** The first camera image identifies A. Nearest matches the current pair to the last assigned pair by minimum summed squared distance. Timed readers take the signed angle between the last two complete B-to-A vectors, divide by elapsed time and extrapolate to the current reading. They choose the orientation closest to that prediction. With insufficient history or a nonpositive prior interval they use nearest matching. Only previous assignments and current peaks enter each decision. The agreement rule filters outputs after both readers update their own histories. A withheld call breaks all-visible success and cannot count as a wrong point.
* **Counting.** The nine visible evaluation frames with cover exclude the initialized frame and three hidden frames. The visible control has twelve evaluation frames. Timing readers can agree on a wrong point because both use the same detector and constant-rate model. The agreement subset is selected, so a conditional error fraction must be read alongside its denominator.

## Procedure-specific limits

**Mitral annuloplasty.** The [point detection study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [AdaptOR label description](https://adaptor2021.github.io/datasetinfo/) motivate the neighboring-mark geometry. [AP1](annular-points.md) measured separation in single images. The current test adds intermittent errors and does not reproduce operative stitch motion. A subsequent test could vary which neighbor disappears and score two partially visible peaks against fully missing points.

**Cystoscopy during prolapse repair.** The [two-inlet phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supplies context for retaining inlet identity. The simulation has no pump commands or flow labels. [BE1](bilateral-events.md) separately tests event attribution. A next experiment could vary the turn time independently of a labeled optical event and include runs with no event.

## Reproduce

With Python 3.12 run `python3 -B research/paired_recovery.py`, then `python3 -B -m unittest discover -s research -p test_paired_recovery.py`. The plan hash provides a local consistency check without independent timestamping. The browser data stores nonzero pixels as offset and intensity pairs. The replay tests reconstruct both displayed examples from those pixels, the initial assignment and time readings. No downloads are required.
