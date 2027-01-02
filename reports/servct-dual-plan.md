# AI Surgery · Prospective SERV-CT stereo comparison

Local protocol v1. Frozen before any image access or pixel scoring. The [published aggregate results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8961000/) were already available. Their separate retrospective analysis cannot count as a test of this protocol.

## Split and measurement

Use the [versioned release](https://doi.org/10.5522/04/26352199.v1) and [toolkit layout](https://github.com/surgical-vision/servcttk#dataset-format). Require all 16 pairs and core files. No fitting on individual test frames. One ex vivo abdominal specimen per split.

* Development, 001–008. Freeze a single cutoff at the pooled median minimum patch cost on these images alone. Report CT results separately.
* Holdout, 009–016. Run unchanged on the second specimen, with CT and Creaform evaluated on the very same points. No substitution, tuning or exclusion of poor views. All comparisons are descriptive within a specimen.
* On each 720 × 576 rectified pair take left pixels x = 160…540, y = 16…556 in steps of 20. Use all 560 centers, including weak texture. Integer left-to-right disparity 1…144 px, minimum sum of absolute grayscale differences on 5 × 5 patches, ties to smaller displacement. Reverse match from the winning right pixel. Accept only if the cost is at most the frozen cutoff and the round trip misses by at most 1 px. Do not remove out-of-search-range references.
* Use the [left mask colors](https://github.com/surgical-vision/servcttk/blob/main/servcttk/iotools.py) in RGB. Count blue (no surface), yellow (outside overlap), red or green (occluded), and remaining (visible) separately, before and after selection. Evaluate only common visible points. Preserve mask disagreements. Reject malformed encodings or nonpositive visible disparity or depth.
* Decode 16-bit disparity and depth by dividing by 256 (pixels and axial mm). Reproject visible (x, y, disparity, 1) through Q. Stop on invalid homogeneous coordinates, nonpositive Z, P1/P2 reprojection residual over 0.1 px in either axis against (x,y) and (x−disparity,y), or median absolute Z discrepancy with DepthL over 1 mm on any view/reference. Stop for missing files, no support or unknown calibration format. These are input checks, not accuracy tolerances.

## Equal coverage and endpoints

For each view record full-grid acceptance, common visible coverage and accepted unsupported counts. Report the ungated matcher, screened matcher and expected performance of random retention of the same number of common visible points **within each reference-gap bin** (≤3, >3 to 6, >6 px). Use the exact expectation, weighting each bin mean by its retained count. Use one bin for development. Reference labels enter only the evaluation. A zero-retention bin contributes no weight and remains visible in counts. This control separates selection within bins from simply avoiding disputed regions. Residual differences within a bin remain possible.

For prediction d and disparities c and r, report MAE and fraction with absolute error strictly above 3 px against each reference. Split paired MAE into |c−r|/2 and distance from d to the closed interval between c and r. Count both passing, CT alone passing, Creaform alone passing and neither passing. A gap over 6 px makes simultaneous passage impossible. The interval is descriptive. Shared bias can move both endpoints away from the physical surface.

## Decision fixed in advance

Fail the screen if **any** held-out view has fewer than 100 common visible points, fewer than 50 retained common visible points or less than 25% common visible coverage. Zero retention is a failure. Also require all of the following.

* Equal-view mean excess distance is strictly lower than matched random retention, with a strict decrease on at least 6 of 8 views.
* Equal-view bad3 falls strictly for each reference and neither reference MAE rises.
* The equal-view fraction of accepted points lacking common visibility does not exceed that of the full grid.

Report the failed conditions. Do not interpret the views as independent specimens or infer timing, the value of another view, specialty transfer or clinical performance.
