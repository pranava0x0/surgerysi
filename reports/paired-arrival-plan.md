# Matching a mark at frame delivery

Local design before scoring. [PV9](paired-bracket.md) could use future frames to reject a point. Here the immediate decision is which peak in B belongs to the moving mark when B arrives. Give the reader clean earlier observations and one ambiguous frame. Evaluate a single decision per path under matched conditions. No recursive tracking, physical apparatus, patient data or procedural use.

## Paths and delivery

* Reuse the [scanning camera](../research/paired_scan.py) and [continuous paths](../research/paired_view.py). A and B have opposing scans and center offsets of −0.75 and +0.75 ticks. Start with seeds 28700000 for the ring and 28710000 for the inlet. Within each block take offsets 0–63 for fitting and 1000–1095 for evaluation. Reserve 2000–2004 for software checks. Show the first evaluation path of each geometry. Keep all variants of a path together.
* Choose a B slot uniformly from frames four through seven using a separate random stream. Each frame is available 1.45 ticks after its true center (1.2 ticks to finish scanning plus 0.25 for delivery). Delay the paired A frame by two extra ticks in the late condition. This puts it half a tick beyond B's deadline. Keep all pixels and clock readings unchanged. Filter previous frames by physical delivery before fitting or predicting. Use the four most recently delivered prior detections in arrival order. No immediate reader gets the hidden motion, actual center times or later packets.
* Use maximum intensity within each previous image to locate the point, with first raster occurrence for ties. In the decision image place a horizontally translated copy of the entire field at either −6 or +6 pixels using a padded canvas and pixelwise maximum. Force the copy's peak to one level above the original to identify a brighter reflection, keeping both unsaturated. Detect the two brightest peaks separated horizontally by at least four pixels. Match to the clean observed peak, including distortion when present. No continuous position inference. Use both directions for all ambiguous cases and require both correct for path success. Count individual matches and ties too.
* Test a clean single peak, the brighter copy, equal brightness, a wider brighter copy at ±10 pixels, a recorder-only jump of +2 ticks at the decision frame, the same jump copied to its clock strip, shared row-dependent distortion and distortion plus the copied jump. Use the six-pixel brighter copy in all timing and distortion tests. Evaluate each with both delivery schedules. The clean condition supplies one candidate.

## Readers

Compare brightest, nearest to the last delivered position, constant horizontal velocity on recorder times, constant horizontal velocity on estimated row times, a learned row-time forecast and a shuffled-label control. Include a separate offline reference at the midpoint between the current and next A peaks. Use closest horizontal coordinate for every forecast. Resolve equal distances and intensities to the left. Use the fitted clock-strip time at the peak row. For velocity, bound each time gap to [0.75, 3] ticks.

Fit one shared linear ridge model to horizontal displacement from the last delivered position on clean training paths, at all four slots and both delivery schedules. Use the three most recent signed horizontal increments, each multiplied by the ratio of the upcoming row-time gap to its own row-time gap. Apply the same gap bounds. Include three additional features multiplying those scaled increments by the upcoming gap in ticks. Center features and outcomes on training means, use a fixed penalty of 10 on the sum of squared errors and leave the intercept unpenalized. Shuffle training outcomes with seed 1107 for a negative control. No model selection or fitting on evaluation paths.

## Reporting

Report both-side successes by condition and geometry. For the six-pixel brighter copy, split by horizontal reversal using the sign of the product of the true changes in x in the 1.5 ticks before and after the true B center. Negative means reversal. Use this label only for scoring. Report paired differences in percentage points with descriptive 95% intervals using 2,000 whole-path bootstrap draws per geometry, seed 1108, ordered draws 50 and 1,950.

* On the six-pixel brighter copy compare learned minus nearest, row velocity and shuffled, and offline minus learned for both schedules.
* Compare learned on-time minus late, separately at six and ten pixels.
* For on-time delivery compare recorder velocity before versus after a recorder jump, row velocity before versus after a copied jump, and learned before versus after a copied jump or distortion separately.
