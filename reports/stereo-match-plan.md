# Stream matching and camera calibration protocol

Freeze these rules before scoring. The earlier [timing study](stereo-delay.md) already inspected B_1, so this is a new analysis of a reused holdout. Only the simulated paths are fresh. No parameter selection on the new results.

## Robot motion

Use the earlier CRCD feature file. Fit the existing ridge on the first five A_1 windows. Calibrate on the remaining five. For each candidate pair compute Pearson correlation on joint indices 19–48 and 49–78 against the corresponding image indices plus lag minus imposed shift. Search integer lags −8 to +8. Maximize the lower of the two correlations at one common lag. Accept only above the higher empirical 95th percentile of the best scores on the 20 ordered off-diagonal calibration pairs at native timing. With 20 scores this is the maximum. Reject missing or constant inputs. Compare against always accepting the peak full-window correlation of summed joint motion, zero lag, and always withholding.

In B_1 test all 100 ordered pairs at shifts −4, −2, 0, +2, +4 frames. Positive means later images. Native acceptance is a correspondence test using original row grouping. Goal at least 5/10 true and at most 4/90 wrong pairs accepted. Separately require at least 20/40 true nonzero changes within one frame with both native and shifted estimates accepted and at most 18/360 shifted mismatches accepted. Count abstentions as missed recoveries. Report accuracy among issued pairs too. The shifts reuse windows. Physical latency has no label here.

## Two explanations for one target trace

Use the original mitral ring and cystoscopy inlet projections with local bend. Use 64 paths per surface from seeds 73100000 and 73200000 respectively. Crop to frames 8–119 and compare indices 8–103 within the crop at candidate lags −6 through +6. Alternate true offsets +4 and −4. Generate independent Gaussian noise of 0.18 px per observation. Compare a delayed right view to a synchronous view whose vertical translation exactly follows the difference between delayed and current target position. Reuse identical target observations for this pair. Add an independent fixed scene mark visible to both cameras. Subtract its measured row difference before fitting. Compare with raw minimum RMS, ungated correlation and zero lag. Include simultaneous lag and camera drift with a step, glare masking a middle interval, a different motion path, stillness and a periodic ambiguity. Use no clock or frame metadata for fitting.

Issue a corrected estimate only with at least 48 common target samples, best RMS at most 0.8 px and gap to second best at least 0.15 px. For each surface require at least 56/64 exact lags separately for delay, mimic and combined drift, and at most 3/64 issued estimates each for mismatched, stationary and periodic controls. Missing reference must withhold. Report glare separately. These are engineering criteria for invented trajectories.
