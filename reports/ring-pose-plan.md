# RP1 · Two rings, one coordinate system

AI Surgery Imaging Lab · 27 Dec 2026. Local protocol lock before training and outcomes. No external timestamp. All measurements are synthetic. A valve rim inspires the circular coordinate only.

## Question

When a second sensor reads two abstract rings in unknown order, does fitting a shared cross-sensor representation recover the **entire** correspondence (assignment, direction and exact offset) on unseen shapes and offsets? Does it add value over a known mixing model? Test these separately. No EE2 weights, sensor patterns or rasters.

## Data and split

One independent parent supplies two objects, each with two angular signals mixed into eight radial bins at 40 angles. Use distinct fixed dense sensor patterns, independent nuisance variation and noise. Each reader receives the same four observed strips, with no pose or object IDs. Use a common echo transformation x → d x + s modulo 40, d in {+1,−1}. Randomize direction, permutation and offset independently of object generation. Search both assignments and both directions at every integer offset from −8 to +8 for all splits. The search defines 68 hypotheses.

Use unique parent seeds starting at 9931000 (768 train), 9932000 (192 calibration), 9933000 (320 test) and 9934000 (8 practice). Derive poses from separate seeds. Check base arrays across partitions. Train and calibrate on smooth circular bumps with s in −4…4. Alternate triangular ridges and flat arcs on test and practice. Test signs are random and absolute offsets uniform on {5,6,7,8}. No outcome-based replacements.

## Policies

Learn two 8 × 4 linear feature maps from pixels by joint 68-way softmax loss on the mean of two normalized correlations. Angular centering, inverse temperature 24, Adam step 0.015, 16 epochs, batch 32, seed 9935000. No tuning. Compare frozen random maps, raw bins without alignment training, a simple inner versus outer radial contrast, and the simulator's known two-signal least-squares inverse with ordinary correlation or normalized cross-power phase correlation. Also use a learned-reader control that uses only the first reference ring for scoring. Evaluate a blank input. The inverse readers know the mixing patterns but receive no clean signals. Same poses searched even on nulls.

Rank by min(top score, 3 × gap to runner-up). Withhold ties within 1e−9. Freeze a 20th percentile cutoff separately per reader on calibration only. Report calls, exact errors among calls, forced exact and individual components. On ordinary test only compare top 256/320 by confidence per reader (stable parent order at the boundary, exclude ties between hypotheses). This is descriptive matched coverage, never a deployed cutoff. Pair whole parents and bootstrap 4,000 times stratified by family, seed 9936000, for the fixed-cutoff difference in correct calls per parent against the known inverse correlation and radial contrast. Intervals condition on a single fit.

## Failure tests and gates

Require ≥70% coverage and ≤10% joint error among calls on ordinary test. Require ≥10 percentage points less exact error than radial contrast at 256 answers. Claim an advantage over the known inverse correlation only if the paired 95% lower bound exceeds zero and matched error is lower. Report all failures.

Replay test parents separately with (a) echo records replaced by their common average, (b) exact reflected second objects in both sensors before transformation, (c) same-sign offsets of 12…15 outside search, (d) unrelated echo objects drawn from fresh seeds starting 9937000. Require zero calls for each exact ambiguity and ≤5% calls separately on out-of-range and unrelated pairs. No valid in-range joint answer exists on (c,d). Test rejection independently of ordinary accuracy. A symmetry tie is different from a noisy failure to find a pose.
