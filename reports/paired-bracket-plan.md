# Fixed target times with two scanning cameras

Local protocol before scoring. [PV8](paired-scan.md) shifted the times used for scoring, which also changed the phase of the motion. Keep the target ticks and reference positions fixed here. Compare independent interpolation within each view with using the nearest observations around the target across both views.

## Matched inputs

Use 64 new synthetic paths per geometry, starting at 27500000 for a point on a changing ring and 27510000 for a rotating inlet. Reserve offsets 1000–1004 for software tests. Display offset zero. All offsets, controls and readers share each path and its random draws. No fitting, threshold search or exclusions.

* Use the [same camera](../research/paired_scan.py) with center ticks 3, 6, …, 27. Shift camera A and B respectively by (0, 0), (−0.75, −0.75), (−1.5, −1.5), (−0.75, +0.75) or (+0.75, −0.75) ticks. Hold position noise and clock-strip noise fixed by slot and camera. Score at ticks 6, 9, …, 24 in every case. Use the original [continuous coordinates](../research/paired_view.py) at those ticks as reference.
* Cross each schedule with clean opposing scans, two downward scans, simultaneous rows within each frame, a two-tick recorder jump on B starting in slot five, the jump copied into B's strip, unsaturated glare on B in slot five, the shared moving horizontal warp, and the copied jump plus glare. Outside the two direction controls use the default opposing scans. A copied jump adds two ticks to every row timestamp on B from slot five, preserving slope, quantization and noise. A recorder-only jump leaves strip bytes intact.

## Fixed readers

Use PV8 centroid detection and independent clock-strip fits. Interpolate linearly at the fixed targets with no extrapolation. Compare the following.

* Recorder, fitted frame center and fitted row each interpolate within each camera first and average the positions.
* Pooled row uses the closest fitted row time on either side across both streams. Average positions at identical times before interpolation. A point exactly at the target suffices alone.
* Checked applies one temporal consistency check within each camera before pooling. For each interior detection predict its position from the neighboring detections by linear interpolation on the fitted row times. Remove at most the largest residual per camera if strictly above eight pixels. Resolve exact ties by earlier slot. The endpoints always remain. The eight-pixel cutoff is an experimental input.

Report mean Euclidean error in pixels, count above two pixels, number of removed observations and number of injected glare peaks removed. Retain and score every target. Report error differences for separate row minus pooled and pooled minus checked in every cell. For clean opposing scans also report center minus row at each offset, its change from zero to the common half-interval shift and pooled error at common quarter shift minus each staggered order. Report recorder error increase from a jump, pooled error increase from copying the jump, and checked error increases from glare and from distortion against clean for the A-early stagger.

Use 2,000 bootstrap draws of 64 intact matched paths per geometry with seed 975 and ordered draws 50 and 1,950 for descriptive 95% intervals. Report each geometry separately. The cameras share a synthetic coordinate system and time scale. All readers can use later frames. No physical camera, patient, real flow or clinical performance is measured.
