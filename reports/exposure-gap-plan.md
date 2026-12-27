# RP4 · One missing instant

AI Surgery Imaging Lab · 27 Dec 2026. Local lock before generation and outcomes. Original nonhuman arrays only. No external timestamp. No retraining, threshold search or changes to prior receipts.

## What is observable?

One decision requires the exact shared RP3 spatial pose, six distinct increasing exposures per stream and the same capture instant in each paired slot. Common gaps are allowed. Acceptable pose offsets have magnitude ≤8. Work in discrete half-ticks. An independent simulated source ledger stamps each frame at capture on a common counter before selection, transport and padding. The witness gets only the two lists, never a condition, pose, nominal schedule or validity label. Require equal, complete, strictly increasing lists. Explicitly assume unique faithful capture IDs for the ideal witness. It establishes timing and distinctness under these assumptions alone. It cannot detect unrelated content with authentic contemporaneous stamps or establish geometry.

Use six slots from a longer source movie. In whole-tick units the synchronized reference is 0,1,2,4,5,6. Replacing echo 2 by 3 is an ordered one-slot slip. Also test replacement by 2.5, echo padding with a copy of 1, both streams padded with 1, and an echo skipping tick 2 then continuing at 3,4,5 without wrap. Swap one echo rim for an independent donor at the correct times as a spatial negative. Use a contiguous synchronized positive control. Test a coarse integer-tick counter, a missing echo stamp at slot three, and overwritten arrival numbers separately. Compare fail-closed missingness with falling back to the learned policy for that slot's movie.

Predeclare exact ambiguity by construction. Replay constant sensor-specific pixels for all instants and compare synchronized vs slipped schedules. The pixels cannot distinguish them. With missing third stamp or receipt numbering the full observations of those twins coincide. With coarse stamps the half-tick twin also coincides. A complete fine counter distinguishes all these timing failures. In moving scenes distinct pixels permit a statistical test, not certain timing recovery. Do not equate low signal with proven impossibility.

## Movies and scores

Use a calibration block of 144 parents at seed 15100000 onward and untouched test block of 288 at 15200000. Add 10000 for donor seeds and 1000000 for independent pose streams. All paired challenges of a parent stay together. Balance two abstract motion regimes by three independently crossed amplitudes per ring (0, 0.25, 0.85). Irregular oscillation with varying rate and a localized excursion followed by a pause motivate the two settings. No anatomical or physical fidelity assumed. Use RP3 nominal sensors, smooth and ridge spatial profiles for calibration and arcs and caps for test. Preserve per-exposure noise even in zero-amplitude cases. Reserve separate practice seed 15300000.

Compare the frozen RP3 logistic timing score and analytical consistency rule with a new local analytical check. Use RP3's shared-pose proposal. Compute within each ring the maximum per-tick RMS disagreement between the two reconstructed signal fields at that proposal. Score by the negative worst discrepancy across rings and ticks. Compare fine witness plus spatial-only confidence (RP3 paired score), fine witness plus logistic, and coarse, missing and arrival variants plus spatial confidence. Include the timing witness alone as a diagnostic. Ties of spatial hypotheses within 1e−9 withhold.

Freeze the valid calibration 25th percentile per image score, accept strictly above it subject to metadata. Run the original RP3 learned and consistency cutoffs separately. For a second descriptive comparison at exactly 75% valid coverage, rank synchronized test parents by each score, break score ties by source order, and apply the same boundary to all their negatives. If insufficient eligible, report incomplete without filling. Never use that diagnostic to amend the prospective rules.

## Targets

On moving-generator test movies require ≥65% synchronized coverage, ≤5% errors among valid calls, and ≤5% calls separately for each timing negative and for the donor. Primary hypothesis is that the prospectively calibrated learned policy with fine witness passes all gates and improves correct acceptance plus rejection of the ordered whole-tick slip by ≥20 percentage points over learned alone with a positive lower 95% paired bound. A parent succeeds only when it gets both decisions right. Also report valid misses, equal-budget negative calls, strata by motion regime and amplitude, and limits under metadata loss. Resample parents within all 18 cells, 4000 paired draws, seed 15400000. Keep the constant-pixel control and donor task distinct from the timing claim.

## Pre-generation clarification

The original nonwrap example above would give only five slots or duplicate the slip if extended to 6. Before data generation, replace that case with loss of tick 4 in the echo and a continuing tail 0,1,2,5,6,7. This makes the three displaced slots distinct from one isolated substitution. The six-slot contract and all gates are unchanged. Initial text SHA-256 e22370b6d2b7de7c83506ca3aaba23b9bbc85c4fc6930d09789dbf7411f7ee8c.
