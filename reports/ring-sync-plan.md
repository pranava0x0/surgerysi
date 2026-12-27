# RP3 · Can a moving rim witness a timing error?

AI Surgery · 27 Dec 2026. Local pre-outcome protocol. Original abstract arrays only. No external timestamp. No changes to RP1 or RP2.

## Unit and disjointness

One parent is a six-tick movie of two nonhuman geometric rings measured by two synthetic sensors. Two interior fields vary periodically at different angular locations. A moving annular form motivates the geometry. One permutation, orientation and integer offset must explain both rings at all six times, with simultaneous measurements required. Scores get the observed arrays and nominal sensor equations only. Use all six ticks per method.

Use separate source seed blocks 14100000 (256 fit), 14200000 (160 calibration), 14300000 (240 test), per independent group. Within each block use offsets 0, 10000, 20000, 30000 for valid, outside, one replaced ring, unrelated. Add 5000 for independent donor scenes and 1000000 for pose streams. Verify source separation. Fit and calibrate on a mixture of smooth bumps and ridges. Test on flat arcs and raised-cosine caps. Calibration includes the near-boundary cases. Valid and donor groups have magnitude 7 or 8. Outside magnitude 9 or 10. Sign, orientation and assignment independent of shape. Report 8 and 9 separately.

Timing negative pairs each ordinary movie with a cyclic echo delay of +1 or −1. This is a fifth condition but not a fifth independent source group. It keeps exactly the same frames per sensor. Positive control circularly shifts both streams together. In a separate impossibility control repeat the first frame of each stream six times, then shift one stream. Require pixel identity. Any positive call there is also a false call on its timing twin. These controls are outside the gates.

Freeze models and calibration on original sensors before evaluating. Replay the same test scenes, nuisance and noise with a new fixed sensor mixing pattern. Supply updated response equations, then stale equations on identical bytes. Never pool these renditions. No operating point selection from test.

## Readers

Use RP2 nuisance-aware least squares and a full 160-pose search, only 68 admissible. Compare an order-blind reader using temporal mean strips, a simultaneous six-frame reader using the mean of same-tick correlations, and a consistency rule additionally checking temporally centered residuals at the proposed pose against the five nonzero cyclic lags. Analytical confidence uses the weaker ring and four times the lead over all spatial rivals. The consistency rule also limits confidence by the weaker motion correlation and twice the synchronous lead. Withhold admissible ties ≤1e−9. No corrective time shift allowed.

Fit one small logistic readout on same-tick pose features plus residual agreement and lag separation. Target is one only on exact valid proposals. Standardize using fit rows only. Use equal total loss weight on valid and pooled negatives, full-batch gradient descent, 600 steps, step 0.12 and ridge 0.002 excluding bias. Include a shuffled-target and weight control (seed 14500000). All readers use a strict cutoff above the maximum of the valid calibration 10th percentile and each invalid group's 97.5th percentile, separately by method. No evaluation retuning.

## Decisions

Require ≥75% valid coverage, ≤5% exact pose error among calls on valid inputs and ≤5% calls separately on outside, partial, unrelated and delayed movies. Apply gates jointly per method and sensor. Primary hypothesis is that the analytical consistency reader passes on base and updated sensors and gains ≥20 percentage points of correct valid calls per parent over the order-blind reader on both, with a positive lower 95% paired interval. Report stale separately. Compare the logistic head against analytical consistency without promoting the winner. Report complete counts, misses, score summaries, temporal and static controls, and paired differences on valid correct calls and delay false calls. Resample whole parents within the two test shape families 4,000 times, seed 14510000. No clinical or physical transfer inference.
