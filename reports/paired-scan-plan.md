# Row timing in two views of a moving mark

Local design before scoring. [Opposing angles](paired-angle.md) varied the viewing direction. Here two registered views have identical geometry. Test whether reversing the second sensor's row order reduces error when both recorder timestamps agree. Compare correction from an independent clock visible along the image edge.

## Design

Use 96 fresh synthetic trajectories per geometry from seeds 26300000 (mitral ring point) and 26310000 (inlet), offsets 0–95. Keep offsets 1000–1004 for tests. Display offset zero. No training, exclusions, tuning or patient data. Use the continuous first mark from the [motion model](../research/paired_view.py), without context points. Render two 80 by 56 fields at nine nominal center times 3, 6, …, 27 ticks. Each row y sees a Gaussian spot of width 1.3 pixels at time t + d × (y − 27.5) / 27.5. Use d = +1.2 ticks for the first view and −1.2 for the second. Hold independent per-view and per-frame uniform position errors within ±0.2 pixels constant across rows and conditions. Draw a separate clock strip with one byte per row, rounded eight times the actual row time plus independent integer noise uniform from −1 through +1.

Compare the opposing scans with simultaneous rows (d = 0), two downward scans and reversed order (first upward). On opposing scans test the following separately, reusing the same paths and noise.

* Add two ticks to both recorder clocks from the fifth frame. Separately test a post-processing strip using recorder time instead of capture time under this jump.
* Add a brighter unsaturated spot to the second view of the fifth frame on the same row as the other observed peak. Repeat with a saturated spot at that location. Test unsaturated glare together with the recorder jump.
* Apply a time- and row-dependent horizontal warp to both sensors with amplitude five pixels. Keep the clean motion path as the desired coordinates. Repeat with the recorder jump.

## Estimators and scoring

Take a weighted centroid within two pixels in each direction of the brightest pixel. Interpolate each view linearly in time, then average positions. Compare the first view alone on recorded stamps, both on recorded stamps, a pair using the clock strip's fitted center time only, and a pair using the fitted time at each centroid row. Fit a line per strip by least squares. As a diagnostic discard the second view at any saturated detection by substituting the first observation and its fitted row time before interpolation. No estimator sees true motion, readout direction, jump or glare labels.

Score mean Euclidean error in pixels at the seven interior center times per trajectory. Count errors over two pixels as a descriptive cutoff. Also measure mean absolute fitted row time error against the known sample time of the detected row over both sensors and all frames. Compare mean paired position error differences using 2,000 paired bootstrap draws of whole trajectories per geometry with 95% descriptive intervals. Use these planned contrasts.

* Recorded pair with same direction minus opposing. Recorded first minus pair on opposing scans.
* Center minus row on opposite, same-direction, simultaneous and reversed scans.
* Recorded pair minus row under the jump. Post-processed minus exposed strip under the jump, using the row reader.
* Row error increase over opposing scans for glare and warp separately. Row minus saturation check for each glare level.

This is an offline interpolation test with a known common time scale. It cannot measure performance on actual sensors, anatomy, fluid events or procedures.
