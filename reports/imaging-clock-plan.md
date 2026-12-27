# IC1 · When two clocks agree on a stale view

AI Surgery · 27 Dec 2026 ET. Local plan before evaluation, without external registration. Preserve the imaging pilot unmodified. No fitting, threshold selection or exclusions. Simulate two physical exposure time marks separately from the object and image noise. No real timestamps, imaging hardware, records or actions.

## Counterfactual test

Use 128 new parent solids, seeds 91001 through 91128. Reverse the pilot's fluted templates horizontally and remove a small off-center rectangular region from the templates before observation. Retain the pilot's frozen margin, horizontal check and two-cell error tolerance. Fit from image arrays and templates alone. For each parent compare the synchronized observation at the opposite depth with the original-depth case carrying an opposite-depth side section. Assert byte-identical images and same estimate. Matching time means both observations from the same state. For a stale sample the two states are deliberately separated by twice the absolute depth, regardless of the time gap. This is an injected inconsistency, not motion physics. Geometry is independent of the selected lag.

Record a second channel with two circular indicators, periods 7 and 11 ticks. Each exposure reads a shared time origin modulo each period, with independent uniform readout error within ±0.35 tick per indicator and exposure. Each required pair must agree within 0.75 tick (circular distance). Missing required marks force abstention. Compare image gate only, image plus period 7, image plus both, and always abstain. Compare a deliberately useless pair of arrival stamps, both derived from the same receipt time. Never infer the true lag, correct a pose, or inspect keys in the decision rule.

## Frozen conditions

For each parent use the same matched image twins throughout. Randomness from a separate seeded stream per parent. Ordinary synchronized versus stale lag uniform continuous 3–36 ticks, 5% independent erasure per channel pair, same availability and noise in the twins. Stress separately with ±1.2 tick readout error and 20% pair erasure at those lags. Also sweep exact stale offsets 7, 11, 21 and 77 with nominal jitter and no erasures. Include common-mode failure by stamping both exposures on receipt, plus a simultaneous depth-sign error with no timing discrepancy. The 77-tick repeat is known analytically. Do not pool any stress with ordinary.

## Decision

A parent succeeds only if its synchronized pose is accepted within two cells and the stale pose is withheld. Require dual timing on ordinary data to retain ≥80% correct synchronized acceptances, accept ≤5% stale errors and gain ≥5 percentage points in joint success over the seven-tick gate. Report these same gates separately on stress. Report all counts, abstentions, wrong among accepted, pairs gained and lost, and a 4,000-resample paired parent bootstrap interval for joint improvement (seed 927043). All are properties of this constructed distribution. Withholding everything is not success.
