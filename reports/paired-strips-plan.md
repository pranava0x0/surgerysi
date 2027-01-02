# PV22 design before scoring

[PV21](paired-reset.md) saw the same delay alarm during an optical clock jump and a real change in scan speed. Hold glare area constant. Test whether the residual around the fitted line can distinguish a discontinuity from a change in slope, then challenge that interpretation with a continuous clock adjustment.

## Paired controls

Use 64 fresh synthetic paths per geometry starting at 40100000 for the ring and 40110000 for the inlet. Reuse [PV21](../research/paired_reset.py) frame and sign draws, row times, exposure duration, pixel noise, independent camera and witness timestamps, jittered arrivals, warm-up and frozen tracking. Target each camera separately. Reuse the same paths and noise within comparisons. No fitting or threshold selection on these paths.

Both timing lights expose the same eight rows per frame during warm-up and scoring. Compare edges (0–3 and 52–55), center and edges (0–1, 26–29 and 54–55), and distributed pairs (0–1, 18–19, 36–37 and 54–55). Hide all other light readings. The mark image is unchanged by glare.

Test stable clocks, a persistent signed one-tick light jump, a quarter-tick jump, twice the scan speed alone, twice the speed with a one-tick jump, nonrigid sideways motion with a one-tick jump, and a continuous light adjustment. Faster scans start at the designated slot in both views. For continuous adjustment, accumulate the same signed one-tick offset linearly from 0.6 ticks before to 0.6 after the designated instant. Integrate the light over each row exposure, splitting at both boundaries. The continuous case has no discontinuity. No camera or witness faults.

## Decision and scoring

Use the [two-period reader](../research/paired_dual.py). For each visible row compute the five-tick phase time minus the fitted time, wrapped to the nearest cycle. Call a jump if root mean square residual exceeds 0.080 ticks, no jump below 0.045, otherwise abstain. Compare to the PV21 delay alarm as a binary jump call. For timing, use the PV21 warm-up fallback on a jump call and the current median reader otherwise, including on abstention. Also score Current, PV21 Guard and true row time. Apply each rule independently to every frame before tracking. Neither the designated frame nor the condition is supplied to the rules.

At the designated frame report calls, abstentions, incorrect calls and coverage out of 64, mean absolute row-time error over all paths and correct columns over all 320 decisions. Show the first path's short-cycle residuals. Primary contrasts per geometry and camera are center-and-edges minus edges in jump calls for a full jump, quarter jump and continuous adjustment, and Guard minus residual policy time error for a full jump, faster scan and combined case under center-and-edges visibility. Resample whole paired paths 2000 times with seed 2222 and sorted ranks 50 and 1950. Intervals are descriptive. Do not pool camera roles or infer physical hardware or clinical performance.
