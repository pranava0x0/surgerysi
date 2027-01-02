# Choosing a stereo side from one obstructed image

Open [Model workbench](../docs/index.html#imaging/workbench/phantom) under **View choice → Stereo side**. The first image contains a black strip. A nearby object and a mark on the sensor produce identical source pixels. Only the next image reveals which one moved. The rule has already spent its one extra view by then.

[Plan before scoring](phantom-side-plan.md) · [Renderer and policies](../research/phantom_side.py) · [Per-point outcomes](phantom-side.json) · [Mask and replay tests](../research/test_phantom_side.py)

## Equal view and reporting budgets

Each policy receives the source and one target. The primary comparison keeps 16 of the eligible rim points in each of 48 synthetic layouts per shape. Each cell counts supported estimates within one pixel of the simulated disparity, out of 768. Patch and Active use the same side. Patch keeps a seeded random subset. Fixed, Random and Active use the same reliability ranking. Random chooses the side by a separate coin toss.

| Synthetic scene | Obstruction or error | Patch | Fixed | Random | Active | Active vs fixed, wins / ties / losses by layout |
|---|---|---:|---:|---:|---:|---:|
| Mitral ring | Moving strip | 626 | 722 | 722 | 743 | 12 / 33 / 3 |
| Cystoscopy inlets | Moving strip | 721 | 746 | 737 | 756 | 8 / 38 / 2 |
| Mitral ring | Sensor mark | 532 | 736 | 730 | 729 | 3 / 37 / 8 |
| Cystoscopy inlets | Sensor mark | 520 | 741 | 741 | 746 | 8 / 35 / 5 |
| Mitral ring | Calibration shift | 1 | 0 | 0 | 0 | 0 / 48 / 0 |
| Cystoscopy inlets | Calibration shift | 3 | 1 | 2 | 0 | 0 / 47 / 1 |

**Most of the gain came from selecting points.** With the moving strip, screening added 117 ring hits and 35 inlet hits on the active side. Changing sides from fixed to active added 21 and 10 with screening held constant. At eight retained points per layout the ring comparison reversed, with 373 active hits versus 376 fixed out of 384. With a sensor mark and every eligible point retained, active lost to fixed on both shapes (876 versus 912 ring hits and 816 versus 929 inlet hits).

### Where the active estimates failed

The denominator includes all 768 retained calls, even when the target is hidden. The source strip excluded 289 of 1,536 ring queries and 335 of 1,536 inlet queries, leaving 1,247 and 1,201 eligible. The primary screen therefore reports 61.6% and 63.9% of eligible points respectively. Coverage matches within each shape. Depth error below is mean absolute error in invented units on **visible calls only**.

| Scene | Condition | Visible misses | Occluded | Outside crop | Visible depth error |
|---|---|---:|---:|---:|---:|
| Ring | Moving strip | 0 | 23 | 2 | 1.4900 |
| Inlets | Moving strip | 1 | 11 | 0 | 1.7896 |
| Ring | Sensor mark | 0 | 27 | 12 | 2.0392 |
| Inlets | Sensor mark | 2 | 13 | 7 | 2.5134 |
| Ring | Calibration shift | 740 | 25 | 3 | 19.6590 |
| Inlets | Calibration shift | 749 | 12 | 7 | 17.7037 |

A low patch cost and a good return match can survive a calibration error. Under the shift, the visible calls all missed for the screened active rule. Matched coverage forces answers even when abstaining on the whole layout would be preferable. No confidence threshold was trained or adjusted.

## Construction and scoring

- Use the [existing rim renderer](../research/rim_visibility.py) on fresh seeds 946000–946047 for rings and 947000–947047 for inlets. The reference raster is 112 by 68 with 32 queries. Texture and noise repeat across conditions. Gray levels are clipped to 1–248. Zero marks an 11-column strip, centered 10–31 pixels either side of column 56, or padding outside the target crop. The active rule assumes a perfectly detectable strip and given source queries.
- Project each pixel at column x into x + s d, where s is −1 or +1 and d is integer physical disparity in pixels. The nearest surface wins collisions. A foreground strip moves by s × 24. The sensor mark stays put. In the calibration stress test, project the surface at x + s (d + 3) and keep the moving strip. Score against d throughout. The synthetic depth is 960 / d. No physical calibration matrices, CT maps or structured-light images enter this experiment.
- Fixed always chooses −1. Random uses a seeded fair coin. Active counts eligible centers projected into columns 19–92 away from the predicted strip, assuming d = 10 and strip disparity 24. Choose the larger count, breaking ties toward −1. Both possible targets are rendered for paired offline scoring after fixing the choices. Each policy reads only its chosen target.
- Search disparities 3–18 by mean absolute difference on 5 by 5 patches. Restrict candidate centers to 19–92 so every patch fits columns 17–94. Rank by best cost minus half the runner-up gap capped at 30, lower first. A lone candidate has zero gap. Add 1000 if the matched center is black or reverse search differs by more than one pixel. Use query order for tied ranks. Keep the best 8, 16 or all eligible queries. Patch uses a uniform permutation of the eligible set at the same count. The export also includes fixed and random sides with uniform thinning.
- A covered source center is invalid for every rule. Classify the projected target center outside 19–92 as outside overlap first. Inside the crop, count a nearer surface or strip as occlusion. A visible call more than one disparity pixel off is a miss. In the display, white source points were retained and gray ones withheld. Target symbols sit at true projected positions for the first layout. The score table pools all layouts. Each layout supplies correlated points, repeated conditions and shared potential views. There is a single random-policy realization per layout. These comparisons describe the generator only.

## External evidence boundary

The earlier [SERV-CT transcription](rim-visibility-ct.csv) comes from Edwards et al., [tables 2 and 3](https://discovery.ucl.ac.uk/id/eprint/10141456/1/1-s2.0-S1361841521003479-main.pdf#page=13), [Medical Image Analysis](https://doi.org/10.1016/j.media.2021.102302), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Including occlusions raised the published fraction of errors over three pixels in 11 of 13 settings for the first experiment and all 13 for the second. Those are published model comparisons with different masks and a different tolerance. No SERV-CT images or C3VDv2 meshes were used.

A separate static test requires the [SERV-CT dataset](https://doi.org/10.5522/04/26352199.v1) and [original evaluation conventions](https://github.com/surgical-vision/servcttk). Verify file sizes, licensing, projection matrices P1 and P2, reprojection Q and numeric scaling before use. Freeze thresholds on the first specimen. On the second, evaluate CT and structured light separately on common valid pixels at equal coverage. Preserve invalid, outside-overlap and occlusion flags. Both surfaces have alignment uncertainty and share the specimen. Static pairs cannot establish timing or the value of a future camera action. Neither the simulated shapes nor the porcine reference comparisons support clinical use.

## Reproduce

Run sequentially from the repository root with Python and NumPy. No training, video or network access is required.

```sh
python3 research/phantom_side.py
python3 -m unittest discover -s research -p test_phantom_side.py
```
