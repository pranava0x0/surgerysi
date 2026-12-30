# PV5 · Reacquisition and temporary identity errors

Local design before scoring. [PV4](paired-order.md) scores the final identity after a possible frame exchange. Hold order fixed here. Label both marks in each view and test whether two timing channels yield the same wrong assignment.

## Layouts and controls

* Reserve 128 new layouts per phantom starting at seeds 23000000 for adjacent ring marks and 23010000 for paired inlets. Use offsets 1000–1004 for software checks. No model fitting or tuning. Use the first test seed per phantom for the replay. Match all conditions on the same layouts.
* Thirteen registered 80 × 56 images span camera endpoints and eleven sections, with gaps drawn from two, three and four ticks. Use two motion profiles per layout. In one the marks keep turning, in the other they reverse near the middle. The center translates and the separation oscillates. Keep the actual projected centers as pixel labels before adding a distractor.
* Either show both marks throughout or hide A alone in images 6–8 counting from one. Independently compare clear sections, a saturated glint on image 9 and nonrigid horizontal distortion across the sections. Hold image noise and true exposure times fixed across clocks. The glint must lie away from both centers. Score against the displaced targets in the distortion control.
* Add a six-tick step to recorded time from image 9 or keep it accurate. A second exposure log has independent jitter of −1, 0 or +1 tick with probabilities 0.1, 0.8 and 0.1. Test both a separate log and a log inheriting the same step. This last control preserves the jitter draws. Index pairing is correct. No absolute time or image reconstruction is required.

## Readers and outcomes

At each image with two distinct detected peaks, compare nearest pair assignment with constant angular velocity extrapolated from the two previous complete detections. Use either the recorded times, the second log or the true exposure times for extrapolation. With fewer than two prior detections or a nonpositive previous interval, fall back to nearest assignment. A singleton supplies no update or call. Only the initial A identity enters tracking. Separately retain the exposure-log call only when both timed readers agree.

Score the first image after cover, the final image, and runs with A correct at every visible evaluation image. Exclude the initialized image and hidden A from visible scoring. Report assignments to B separately from distractor calls. Count sequences that finish correctly after a visible error and distinguish a return after a wrong first assignment from a completely correct visible track. Count how often the two timed readers agree and how often their shared answer is wrong, over all visible calls and on image 9. Withheld calls cannot count as successes.

Primary contrasts use the three-image gap. For each geometry, estimate log minus recorded first-return accuracy with the step and clear sections, separately for continued and reversing motion. For continued motion, compare log minus nearest first-return accuracy without a step, separate minus shared-log accuracy with a step, and clear minus glint and clear minus distortion whole-track accuracy using the separate log. Use 2,000 paired bootstrap draws of 128 layouts per comparison for descriptive 95% intervals. No combined inference over frames or anatomy. These are synthetic stress tests without patient data or clinical thresholds.
