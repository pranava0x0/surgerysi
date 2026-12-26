# PE5 · Can a local template tell when its target is missing?

AISurgery Mini · 26 December 2026 · base 94c6249. Local plan before development or evaluation. [PE4](phantom-duration.md) motivates a target-specific check. No independent timestamp or external blinding. Log plan, implementation, reader and environment digests before development and the numerical cutoff lock before evaluation.

## Paired optical simulation

* NumPy default_rng, macOS 27.2.1 arm64, Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0. Use the [PE4 environment and resource limits](../research/phantom_duration.py), streamed rasters, no frame files. Checks 730000–730003. Development 730100–730131. Evaluation 730200–730263. Check seed separation from PE4 and distinct initial-image hashes across layouts. One layout is the independent unit. No model.
* 320 × 256 grayscale lattice, each cell represents a constant 4 × 4 native block. Integer motion on this grid intentionally removes subpixel variation. At 25 Hz observe frames 0,5,…,100. Score all 20 post-start samples. The simulator computes coordinates and states independently of estimates. The reader gets only the starting center and successive pixel arrays.
* Each layout has a random textured background translating sinusoidally up to 18 cells horizontally and 14 vertically. A separate 21 × 21 random target texture has additional sinusoidal motion up to 12 cells horizontally and 8 vertically. Initial center x=183–215 and y=80–176. Background distractor center is 68 cells to its left and up to 12 cells above or below. Two distractors (unrelated texture or a mixture of 65% initial target and 35% unrelated texture) crossed with two target conditions (stable or changing). A fixed replacement texture mixes into the changing target from 0% to 75% by frame 70. Both targets get fresh uniform texture noise at each noninitial sample, mixing weight uniform 10–40%. Pair random draws across variants. No decoy motion independent of the background.
* Within each combination, open always shows the target. Cover replaces the target square with uniform gray at frames 35 through 65 inclusive. Exit adds a rightward ramp from zero at frame 30 to 180 cells at frame 65 and holds. A center outside the image is absent even if its edge remains. No return after complete departure. No reinitialization. Same initial image across arms and texture conditions. Development only uses open. Evaluation includes 768 episodes and 15,360 post-start samples per rule. Both durations from PE4 are retired in favor of one fixed observation count.

## Six readers and calibration

1. Hold the initial location.
2. Direct global shift from the first sample using the existing PE1 integer phase correlation.
3. Accumulate consecutive global shifts.
4. Guard this chain by the running maximum squared direct–chain distance, smaller is better. Any required missing estimate permanently invalidates the guard.
5. Local appearance. Freeze the initial centered 15 × 15 template. Search all fully fitting windows by zero-mean normalized cross-correlation (NCC).
6. Hybrid. Use the same NCC map but restrict candidates to a 16-cell Euclidean radius around the direct estimate. A missing direct prediction withholds the call. The radius deliberately favors bounded relative motion and may reject a still-visible departing target.

Zero-variance windows are invalid. For NCC, higher peak wins. Round scores to 10 decimals and withhold tied maxima. Recheck local and hybrid independently each sample. No clipping of predictions. For each of guarded, local and hybrid fit a single threshold on all 2,560 open development observations pooled across variants, retaining exactly 2,048 (80%). Rank by cost, then an opaque deterministic hash of layout and variant shared across arms, then ascending sample time. The tie ticket is applied by the decision layer only. No coordinate or visibility labels enter calibration. Abort if insufficient predictions. No evaluation adjustment.

## Locked outcomes

Primary comparison is hybrid versus guarded across all evaluation variants. Require all of the following on point estimates.

* At least 70% open coverage and 60% all-visible coverage, at least 32 layouts with accepted visible calls, mean accepted visible error at most 12 native px and strictly below guarded.
* For **each** absence type require false calls ≤10% of absent instants and at least 30 percentage points fewer than guarded. Also require at most 5% outside predictions among visible calls.
* Separately require a correct first call within two sampled opportunities after reopening in ≥70% of cover episodes. The first post-cover call must be within 8 native px of truth. Missing or wrong first calls fail even if later corrected. Report this gate separately. Undefined comparisons are unassessable.

Always show the two 10% ceilings by variant and pooled. Count every emitted point during absence as false, including outside predictions. Separate affected episodes. Report calls, opportunity counts, outside calls, mean accepted visible Euclidean error, correct calls within 8 px, calls within 8 px of the distractor, first return call and first correct return latency from frame 70, misses and no-return departures separately. A close call is a geometric proxy for identity. Report visible exit before departure separately. No retrospective suppression. Conditional errors compare different accepted sets.

Use 5,000 paired whole-layout bootstrap draws (NumPy default_rng seed 735501, 64 indices with replacement per draw), fixed calibration, recomputed ratios and linear 2.5/97.5 percentiles. Include leave-one-layout-out ranges for pooled decision measures and contrasts. Subgroups descriptive. Report incomplete runs without substitution. No inference about anatomy, clinical use or real cameras.
