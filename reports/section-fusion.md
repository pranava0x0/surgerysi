# Registration error beneath a visible surface

A buried mark can move while every visible landmark and a shallow displacement sample stay fixed. In this simulator the learned overlay passed its planned shallow test, then failed on most of the same shapes when only the direction of shear at depth changed.

Open [the imaging site](../docs/index.html) locally and choose Scan overlay under the mitral or cystoscopy model. In **Shear flips**, switch between reversed and original shear, then change the reading depth. The four examples are the first four held-out shapes in order. The left profile collapses the y axis and scales x and depth independently. The camera view uses a single scale for x and y. Mint points are measured landmarks on the right. Dashes trace the fitted deformation, including extrapolation under cover. A broken estimate circle means the reader withheld the overlay. The simulator reveals the cross only for scoring. The white ticks on the error bars show the fit and target tolerances.

This is a test of registration after ideal segmentation and landmark matching. Both specialties use invented geometry, sparse voxel labels and scalar section measurements. There are no patient scans, physical tissue measurements, image intensity models or real instruments. Pixel tolerances describe this experiment alone.

## Camera fit and target error

[Original protocol](section-fusion-plan.md) · [All trials, weights and paired outcomes](section-fusion.json) · [Registration code](../research/section_fusion.py) · [Source surfaces](../research/stereo_geometry.py)

Each condition reuses the same 120 held-out geometries per model. A miss means Euclidean error over 2 pixels at the hidden mark. The table gives median / 95th percentile in pixels and total misses before rejection for a shallow section behind cover.

| Reader | Mitral ring | Cystoscopy inlet |
|---|---:|---:|
| Rigid | 8.24 / 12.12 · 120 | 10.78 / 15.37 · 120 |
| Local | 8.26 / 12.19 · 120 | 10.63 / 15.48 · 120 |
| Warp | 2.08 / 4.03 · 67 | 2.61 / 4.89 · 76 |
| Warp plus ridge | 0.42 / 1.43 · 2 | 0.51 / 1.52 · 1 |

Ridge corrected 66 ring misses and introduced one. It corrected 75 inlet misses and introduced none. Under reversed shear the same correction introduced 51 and 32 misses respectively, correcting none. The simulation generates the buried displacement with nearly the same basis used for training. This gives ridge a substantial advantage on the original law.

[Selective scores and paired inputs](section-fusion.json) give the following counts. Each cell shows misses among issued overlays / overlays issued. A zero denominator means complete abstention.

| Input | Ring, fit only | Ring, stricter | Inlet, fit only | Inlet, stricter |
|---|---:|---:|---:|---:|
| Rigid control | 0/120 | 0/120 | 0/120 | 0/120 |
| Moving surface visible | 0/120 | 0/120 | 0/120 | 0/120 |
| Patch covered | 120/120 | 0/0 | 120/120 | 0/0 |
| Perpendicular channel | 120/120 | 0/0 | 120/120 | 0/0 |
| Shallow | 2/120 | 2/120 | 1/120 | 1/120 |
| Deep | 0/120 | 0/120 | 0/120 | 0/120 |
| Shallow plane displaced | 120/120 | 120/120 | 120/120 | 120/120 |
| Lens distortion | 0/0 | 0/0 | 0/0 | 0/0 |
| Reversed shear, shallow | 110/120 | 110/120 | 116/120 | 116/120 |
| Reversed shear, deep | 0/120 | 0/120 | 0/120 | 0/120 |

The planned shallow coverage and miss criteria passed for both models. The stricter rule withheld every case with no sensitive channel behind cover. The fit check alone detected the lens perturbation, also withholding 9 accurate ring overlays and 87 accurate inlet overlays. Neither rule detected displaced shallow sections. The deep sample resolved the shear reversal at full coverage under the strong assumption that its position and sensitivity were known.

Behind cover, opposite motions gave identical observations in all 120 pairs per shape, including with the perpendicular channel. Every pair of truths was more than 4 pixels apart. For shallow readings with reversed buried shear, inputs still matched in every pair, but the tolerance disks were disjoint in 60 ring and 78 inlet pairs. No single prediction can satisfy both worlds in those pairs. Deep readings differed in every pair. The pairs share noise by design. These counts describe possible ambiguity, not its frequency in anatomy.

### Reproduction and assumptions

- Take frame zero of the saddle ring or paired inlet rims with a curved wall. Center on the rim points, vary lateral scale, relief, depth and tilt, add a label 4 depth units behind the first rim point, then round to a grid of 0.25 scene units. Training, calibration and test use 128, 80 and 120 distinct consecutive seeds starting at 871000, 872000 and 873000 for the ring. Add 10000 for inlets. Test lateral scale spans 1.12–1.26 versus 0.86–1.08 earlier. These are transformed templates, not independent anatomical specimens.
- Let b = max(0, 1 − r²/R²)² at lateral distance r from the first point, with R = 12 or 7 respectively. Displace by b times signed amplitude a along (1, 0, 0.35). Magnitude is uniform from 2 to 5 except in the rigid control. Add ±(0.085 a |a| + 0.035 a) to the target amplitude only. Cover removes all surface points with b positive.
- Project at focal length 180 pixels, roll up to 0.26 radians and translate up to 6 pixels per axis. The lens stress multiplies projected coordinates by 1 + 0.10 times squared distance from the origin divided by 2500. Add independent Gaussian noise of SD 0.32 pixels per visible coordinate. A registered section measures x displacement at R/3 with SD 0.18 scene units. Deep sensitivity multiplies the entire target amplitude there. The cross channel sees y only. Slip moves the actual reading out of support while leaving nominal sensitivity unchanged.
- Fit in-plane rotation and translation by least squares. Local adds the residual mean of the four closest projected visible points weighted by 1/(1 + squared distance). Rigid alignment preserves distances, so local orders points by their distances before alignment, rounded to ten decimal places, and breaks ties by label order. Warp additionally fits a single amplitude from noise-weighted camera and section residuals with up to six Gauss–Newton steps. Deep cases use effective target-layer amplitude under cover. The inferred curve there need not match the hidden surface.
- Fit two coefficients per shape on visible and shallow training cases only. Regress target residual on the projected amplitude derivative times a and a |a| using fitted a and ridge penalty 0.1. Bypass for deep samples. No condition label enters the predictor. Fit RMS uses visible 2D distances and must be at most 1 pixel. For stricter output also require a sensitive measurement and radius at most 2 pixels. Propagate inverse normal matrix covariance through the corrected target Jacobian. Multiply the square root of its trace by the calibration 90th percentile of error divided by predicted scale across visible and shallow cases. This describes noise under assumed geometry. It cannot bound unknown shear or plane error.

## Two measurements at target depth

[Follow-up plan](section-spacing-plan.md) · [Readings and errors](section-spacing.json) · [Sampling and inversion code](../research/section_spacing.py)

The exploratory follow-up keeps the camera covered over the patch and reverses shear. It uses 100 fresh wider geometries per shape starting at 874000 and 884000. Each simulated instrument gets two noisy readings. Repeat samples at +R/3 twice. Pair samples at ±R/3. Both locations slip by the same signed distance, with direction alternating by seed. Noise draws are shared between placements.

| Slip of 0.35 R | Ring misses / issued | Inlet misses / issued | Accurate but withheld, ring / inlet |
|---|---:|---:|---:|
| Repeat | 41/100 | 48/100 | 0 / 0 |
| Pair | 0/100 | 0/100 | 0 / 0 |
| Repeat with check | 41/100 | 48/100 | 0 / 0 |
| Pair with check | 0/3 | 0/0 | 97 / 100 |
| Fit slip | 0/88 | 0/93 | 12 / 7 |

The mean divided by nominal sensitivity cancels first-order shift for symmetric samples of an even profile. At moderate slip the observed difference often exceeded three SDs of a noise difference, so the check discarded most good paired estimates. All methods issued 100 aligned overlays per model without misses.

For slip fitting let u = 1/3 and d be signed slip in radii. In the noise-free interior the square roots of absolute left and right readings are proportional to 1 − (d ∓ u)². Their difference divided by their sum gives t = 2du / (1 − u² − d²). Solve with d = t(1 − u²) / (u + √(u² + t²(1 − u²))). Require matching signs, both magnitudes above 0.36 and |d| below 0.5. Fit amplitude by least squares at those locations. All methods retain the camera fit check.

[Control outcomes](section-spacing.json) show two limitations. Shrinking the actual width to 0.6 R left 23 ring and 47 inlet misses for either mean, and 20 and 43 after fitting slip, all at full coverage. At 1.5 R slip both locations missed the patch. Both means missed every moving target. The inversion withheld all cases, including every accurate stationary control. The stationary and full-slip observations matched exactly, with disjoint tolerance disks in 57 ring and 87 inlet pairs.

Run from the repository root with Python and NumPy. The scripts regenerate the JSON and compact browser data. The JSON records the digest of each corresponding plan.

```sh
python3 research/section_fusion.py
python3 research/section_spacing.py
python3 -m unittest discover -s research -p test_section_fusion.py
```

## One overlay for either shear direction

[Exploratory plan](section-envelope-plan.md) · [Pair scores and decisions](section-envelope.json) · [Estimator](../research/section_envelope.py)

A third test freezes the original correction and allows its negative as a second hypothesis. Their midpoint is the raw warp. Their half separation is the norm of the predicted correction. Add the 91st smallest of 100 calibration values of worst-direction warp error minus half separation, floored at zero. This added 0.732 ring and 0.972 inlet pixels. Require the original gate, total radius at most 2 pixels and a reading magnitude greater than 0.54 scene units. Calibration seeds start at 875000 and 885000. Test seeds start at 876000 and 886000, with 120 fresh wider shapes each. Each pair has one input, one prediction and two scoring truths. An error beyond 2 pixels in either direction fails the pair.

| Shallow response | Reader | Ring failed / issued | Inlet failed / issued |
|---|---|---:|---:|
| Nominal | Original ridge | 106/120 | 113/120 |
| Nominal | Warp | 70/120 | 93/120 |
| Nominal | Screened midpoint | 3/29 | 1/5 |
| Zero | Screened midpoint | 0/0 | 0/0 |
| Half | Screened midpoint | 116/118 | 76/76 |

**The screen failed its planned check.** At nominal sensitivity it rejected all 55 ring and 78 inlet pairs with disjoint tolerance disks. It also rejected 24 and 23 accurate midpoints. Both accepted miss fractions exceeded 10%, and only the ring cleared the minimum of 12 issued. A fully displaced section triggered complete abstention. When sensitivity halved, motion looked smaller and the estimated interval narrowed. The reader issued 53 and 35 disjoint pairs. Bounding the direction of shear still assumes a reliable magnitude measurement.

Regenerate with `python3 research/section_envelope.py`. The saved error array gives ridge then warp, each in original then reversed order. The screened midpoint reuses warp errors. The paired test criterion differs from the single-world score above.
