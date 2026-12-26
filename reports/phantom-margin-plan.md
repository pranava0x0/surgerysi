# PE7 · Can a second match and a motion check prevent false calls?

AISurgery Mini · 26 December 2026 · base 0575bbd. Local plan before development or evaluation. Log the protocol, implementation, imported readers and environment before development and freeze all cutoffs before evaluation. No independent timestamp, secret test or process isolation. [PE6](phantom-radius.md) motivates this test. No prior scores or layouts enter calibration.

## Paired simulation

Use the [PE6 generator](../research/phantom_radius.py) for fractional target motion, field motion, background, 13 × 13 target, availability and initial query. One lattice cell is four native pixels. Preserve its event timing, three arms and intensity interpolation. Replace the single distractor with two. Relative to nominal field motion, their initial offsets in cells are (−14.15, ±7.15) near or (−40, ±7.15) far. Each axis adds independent sinusoidal jitter up to 0.10 cells, zero at initialization. Patches have disjoint support. Blend each substitute from the starting texture and a separate random texture, with 82% target weight in the ambiguous condition and 15% in the distinct control. Draw textures and jitter rates from an independent substream of each layout. These factors cross near/far and aligned/biased background (PE6 ramp to 44 native px left). Keep target texture stable. Measure actual inclusion of both centers within the direct estimate’s disk. This is a diagnostic, no exclusions.

NumPy default_rng seeds 750000–750003 checks, 750100–750131 development, 750200–750263 evaluation. Verify seed disjointness including PE4–6, unique starting-image digests across layouts and intentional reuse within each layout. Share noise draws, motion and texture sources within a layout. Each seed gives eight conditions. Development uses 256 open episodes. Evaluation uses 64 layouts × 8 conditions × 3 arms = 1,536 episodes. At 25 Hz sample 0,5,…,100. Exclude initialization, giving 30,720 evaluation instants per rule. Shutter covers frames 35–65 inclusive. Exit adds 180 cells rightward over frames 30–65, then holds. A center beyond the field is absent even with a partial edge. No return required after exit. Truth comes from latent state before rendering.

## Pixel-only candidate contract

Input is the start center and a stream of grayscale images. Score complete windows using the unchanged [PE5](../research/phantom_appearance.py) initial 15 × 15 normalized cross-correlation template, rounding to ten decimals. Ignore flat windows. Direct phase correlation estimates the search center. Candidate coordinates remain on the lattice. Never clip outputs.

* Local reports the best full-field window. Hybrid reports the best within the inclusive 64 px disk about the direct estimate. Confidence is the winning correlation for each. Withhold a missing or nonunique maximum.
* Margin proposes the same hybrid point. Its confidence is the winning correlation minus the largest valid correlation in that disk at least 32 native pixels from the winner. This suppression prevents a neighboring pixel from serving as the competitor. Allow ties for second. Withhold if the competitor is unavailable.
* Temporal also proposes that point. Subtract 0.30 × min(1, residual / 64 px) from margin. Residual is the Euclidean distance to the preceding **raw** hybrid winner translated by phase correlation of the previous and current images. Use the start at t=0. Withhold on a missing previous winner, missing shift or missing margin. Always refresh the raw winner independently of acceptance. No truth, future frame, shutter signal, intervention label or seed enters candidate generation. A persistent wrong match may be consistent.

Independently rank each rule’s confidence descending, then ascending SHA-256 of ASCII pe7/{seed}/{condition}, then ascending frame. Use this tie rule only in the decision layer, shared across arms. One pooled open cutoff per rule, accepting exactly 4,096/5,120 development instants each. Missing candidates cannot be accepted. Stop if infeasible. No evaluation matching or adjustments.

## Falsification and reporting

Primary population is **near, ambiguous**, pooling both background settings equally by design. Report all eight conditions, including far and distinct controls, without selection. For both margin and temporal versus hybrid, require all of the following for useful protection on the primary population.

1. Reduce visible calls within 8 px of either substitute by ≥5 percentage points per **visible opportunity**, and reduce accepted mean visible error strictly.
2. Reduce false presence by ≥10 points separately behind the shutter and after exit. Each emitted coordinate while absent counts as false.
3. Retain ≥70% visible coverage with a drop ≤10 points from hybrid. Prompt correct returns may drop by at most 5 points from hybrid.

Separately, temporal adds value over margin only if substitute calls per visible opportunity drop ≥3 points, neither absence rate increases, and prompt return and visible coverage each lose ≤5 points. Apply separate absolute ceilings of ≤10% for each absence type and a ≥70% prompt return floor per rule. Use unrounded point estimates. Undefined comparisons cannot pass.

Report visible calls, accepted error, out-of-frame predictions, substitute and correct locations, raw missing and cutoff abstentions, affected absence episodes, first call, first correct return, silence and misses. Recovery starts at frame 70. A prompt success requires the **first** emitted point to be within 8 native pixels of target at 70 or 75. A later correct point counts toward eventual recovery only. Record conditional delays in raw frames. Locations are identity proxies. Count losses and gains relative to hybrid on the same opportunities. Use 5,000 paired whole-layout bootstrap draws with replacement (default_rng 756701, 64 indices per draw), fixed cutoffs, recomputed ratios, linear 2.5/97.5 percentiles and leave-one-layout-out ranges for primary measures and contrasts. Other cells descriptive.

Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0 on macOS 27.2.1 arm64. Single-process streaming with [PE4](../research/phantom_duration.py) thread and resource limits. Abort on pressure, integrity failure or 30 minutes. No replacement, retained images, camera, downloads, model or clinical inference.
