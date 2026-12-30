# PV3 · Locating a clock change during motion

Local design before generating results. [PV2](paired-signal.md) supplied the onset and moved the reference rail with the mark. Keep its reader and results intact. Use the [same synthetic shapes](../research/paired_view.py) with new seeds 20800000–20800095 for the ring and 20810000–20810095 for the inlets. Reserve seeds 1000 above each base for software checks. No training or tuning. Use the first trajectory of each geometry for the display.

## Timing

* Eleven exposures start at tick 4, with independent gaps of 3, 4 or 5 ticks. Draw the hidden change uniformly from indices 3 through 7, counting from zero. Add −2, 0 or +2 ticks from that exposure onward. Reuse each trajectory, its pixel noise, pulse bits and logger errors across conditions.
* A three-bit camera word per tick is read with 15% independent bit errors. Sample it on time, two ticks late from the clock onset, or two ticks late from a separately drawn onset in the same range. A late receiver reads an older word. The separate draw may coincide with the first. With no clock change the latent onset still defines the matched control.
* Pair a separate exposure record to each frame by index. Drop 20% of records independently. For retained records add −1, 0 or +1 tick with probabilities 0.15, 0.70 and 0.15. Also test a compromised logger recording the time of the received word with the same jitter and omissions.
* Fit each channel alone. Search no change and a single ±2 change at any of the five allowed indices. Exclude non-increasing corrected clocks. Minimize bit mismatches for the pulse and absolute timestamp disagreement for each logger. Keep recorded time on any tie. Count ties separately. Compare with unmodified stamps and known capture times. Exact recovery requires all eleven times correct, including onset. Report exact counts, wrong changes to accurate clocks, ties and mean absolute time error.

## Motion

Render [PV2 section pixels](../research/paired_signal.py) for each exposure. Compare clean images, row-dependent deformation shared with the rail, the same deformation with a stationary noisy rail, saturated glare and glare with the peak lowered from 255 to 240 (target peak 220). Glare occupies one exposure chosen from indices 3 through 6. Use the same location in both glare cases. Score the local rail reader with each clock and the raw brightest point with known time. Interpolate offline at integer ticks 8–31. Use mean Euclidean distance from continuous generator labels, in native pixels. Separately count estimates retained by a saturation-only filter and retained misses above two pixels with known times. No filter for ties in this diagnostic.

## Contrasts

Report descriptive paired 95% intervals for mean position error differences, resampling 96 trajectories as intact units 2,000 times per geometry. Prespecified contrasts are pulse minus independent log with a positive jump alone, receiver delay alone and simultaneous cancellation (−2 jump and two-tick delay), plus compromised minus independent log for receiver delay alone. Use clean images for these. For known capture times measure the advantage of local over raw under shared and stationary rail conditions, and the change in retained misses per trajectory from saturated to unsaturated glare. No pooled frame inference. No real clock, scanner physics, flow measurements, patient images or clinical thresholds.
