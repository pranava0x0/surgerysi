# Tracking after an incorrect first choice

Local protocol before generation. [PV10](paired-arrival.md) supplied clean history at every decision. Keep its [published local coefficients](paired-arrival.json) fixed at their stored precision. Feed each choice back for six consecutive decisions. Separate the effect of one incorrect memory entry from the difficulty of the images that follow.

## Matched paths and clocks

Use 96 new paths for each geometry, from 29800000 for a moving ring point and 29810000 for an inlet. Reserve offsets 1000–1004 for software checks. Display the first evaluation path. Use the same [two simulated cameras](../research/paired_arrival.py) and the same labels as PV10. The reference is the observed peak before duplication, including any spatial warp. No fitting or selection.

A always shows one point. Both cameras show one point for the first three slots. Decide at delivery of each B image from frame four through nine. The primary condition puts a brighter copy six pixels to the side in each decision image. Draw the initial side by a fair coin per path and hold it fixed. Match this sign across conditions. Also test a copy alternating sides with each frame, one clear B frame at frame six, a two-tick gain in B's recorder from frame five, the same gain also copied to its strip, shared row-dependent horizontal distortion, and distortion with the copied gain. These changes are separate unless stated. Neither clock error changes delivery.

* Prompt uses nominal delivery. Each frame arrives 1.45 ticks after its center. A arrives 1.5 ticks before the corresponding B.
* Late delays every A from slot four by two ticks. Store measurements in delivery order. Each late A misses the current decision but can affect subsequent ones.
* Reordered uses the same delayed frames and cutoff. Sort already delivered measurements by acquisition slot and then camera A before B before taking the latest four. This assumes trusted slot identifiers. Never revise an earlier decision.
* Missing withholds all A frames from slot four.

## Readers and scores

Use the last four available positions and their recorded stamps and fitted row times. Compare nearest position, constant velocity on stamps, constant velocity on row times and the frozen PV10 forecast. Choose the closest peak horizontally, resolving ties to the left. Store each selected B position. An oracle-history diagnostic uses the frozen model but stores the original position after each prediction. In two more runs seed the frozen model's memory on frame four with the original or the duplicate, then store its own choices. Both seeded runs see identical subsequent packets. Score seeded runs only on frames five through nine. Do not count a supplied choice as a prediction.

For ordinary readers count paths with the first choice correct, the final choice correct and all six correct, plus total wrong choices. For the seeded pair count errors on the next five frames, paths with at least one differing decision, paths still differing at the last frame and the direction of final changes. Report how often the wrong-start run first returns to the original at each subsequent frame or never does, plus returns followed by a later error. A first return need not last. No exclusions or withholding.

Report these paired differences with 2,000 bootstrap draws of 96 intact paths within geometry, seed 1109, ordered draws 50 and 1,950 for descriptive 95% intervals.

* For each schedule with a persistent copy, compare wrong-start minus correct-start mean subsequent errors, natural frozen minus oracle-history mean errors, and frozen minus nearest final success.
* With a persistent copy compare prompt minus late, reordered minus late and reordered minus missing final success for the frozen model.
* For reordered delivery compare the effect of a wrong start under persistent versus alternating copies and versus one clear frame. Also compare wrong-start final success with one clear frame minus persistent.
* Under prompt delivery compare frozen final success before versus after distortion and the copied gain separately. Compare stamp velocity before versus after the recorder gain.

These are controlled synthetic association tests. They do not measure physical delivery, fluid events, anatomy or clinical performance.
