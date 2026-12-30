# Clock jumps, glare and spatial distortion during camera cover

In these synthetic replays a separate timing signal usually recovered a two-tick jump in either direction. But a delayed signal also made an accurate clock look wrong. With no jump, a two-tick delay left the clock correct in just **1 of 80 trajectories per phantom**. The only correct decisions were ties where the reader kept the original stamps.

[Replay](../docs/index.html#imaging/signal) · [Design before generation](paired-signal-plan.md) · [Reader and scorer](../research/paired_signal.py) · [All 72 conditions](paired-signal.json) · [Browser inputs](../docs/paired-signal-data.js) · [Independent reconstruction tests](../research/test_paired_signal.py)

## Timing with the images held fixed

For each geometry, the same 80 trajectories appear in every row. Each contributes eight hidden positions. A jump is the amount added to the section clock after cover. The pulse reader subtracts its estimate. Ties count as zero estimated jump and are included in these means. The two error columns use the same brightest-pixel observations. Only the time assigned to each exposure changes.

| Phantom | Jump in ticks | Pulse | Correct clocks | Ties | Recorded error, px | Pulse error, px |
|---|---:|---|---:|---:|---:|---:|
| Ring | −2 | On time | 77/80 | 2 | 3.42 | 1.17 |
| Ring | 0 | On time | 80/80 | 2 | 1.01 | 1.01 |
| Ring | +2 | On time | 76/80 | 2 | 3.21 | 1.22 |
| Ring | +2 | First two only | 62/80 | 10 | 3.21 | 1.56 |
| Ring | 0 | Delayed | 1/80 | 1 | 1.01 | 3.37 |
| Inlets | −2 | On time | 77/80 | 3 | 4.96 | 1.59 |
| Inlets | 0 | On time | 79/80 | 1 | 1.45 | 1.49 |
| Inlets | +2 | On time | 77/80 | 0 | 4.73 | 1.67 |
| Inlets | +2 | First two only | 64/80 | 12 | 4.73 | 2.17 |
| Inlets | 0 | Delayed | 1/80 | 1 | 1.45 | 4.93 |

All these rows use the clean image condition. Holding the last camera position fixed yielded 8.37 px on the ring and 10.94 px on the inlets. That baseline cannot react to hidden motion. The difference from [PV1](paired-view.md) is that the auxiliary signal continues under cover and the sequence used for each jump direction is identical. The sampling cadence, image noise and queries changed too, so the studies do not measure a head-to-head improvement.

## Spatial correction and glare

Here the section clock is accurate and the pulse arrives on time. A median correction subtracts one horizontal shift from the detected point. A local correction interpolates two nearby rail shifts at its height. The reference uses true capture times with the same local correction and noisy pixels. A bright distractor can therefore spoil even the reference estimate.

| Phantom | Section condition | Pulse only, px | Median, px | Local, px | Reference, px | Kept / 640 | Pulse misses on kept ticks | Local misses on kept ticks |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ring | Clean | 1.01 | 1.03 | 1.08 | 1.08 | 624 | 35 | 45 |
| Ring | Deformation | 3.29 | 3.63 | 1.17 | 1.17 | 624 | 500 | 63 |
| Ring | Glare | 9.24 | 9.25 | 9.28 | 9.28 | 223 | 8 | 8 |
| Ring | Both | 10.14 | 10.30 | 9.27 | 9.27 | 223 | 175 | 18 |
| Inlets | Clean | 1.49 | 1.52 | 1.55 | 1.52 | 632 | 158 | 167 |
| Inlets | Deformation | 3.36 | 3.67 | 1.68 | 1.64 | 632 | 487 | 201 |
| Inlets | Glare | 8.80 | 8.80 | 8.84 | 8.91 | 253 | 52 | 58 |
| Inlets | Both | 9.69 | 9.89 | 9.06 | 9.12 | 253 | 196 | 73 |

Error means include all queries. The last three columns describe a separate diagnostic. It withholds a location on a tied clock vote or a saturated frame with positive interpolation weight. A miss exceeds two native pixels. Under glare, suppressing an affected exposure can remove several interpolated positions. On clean frames local correction added noise. The apparent benefit under deformation depends on the rail bending exactly like the target. The clock vote never reads image intensities, so its accuracy is invariant to these image changes by design.

## Paired contrasts

Differences below use unrounded parent means, in pixels. The brackets give descriptive 95% intervals. Positive timing and spatial values favor the additional correction. Positive glare values mean more error.

| Contrast with on-time pulse | Ring | Inlets |
|---|---:|---:|
| Recorded minus pulse, clean, −2 jump | 2.25 [1.99, 2.52] | 3.37 [3.13, 3.60] |
| Recorded minus pulse, clean, +2 jump | 1.99 [1.70, 2.26] | 3.06 [2.72, 3.35] |
| Median minus local, deformation only, no jump | 2.46 [2.25, 2.67] | 1.99 [1.76, 2.23] |
| Local with glare minus clean, no jump | 8.20 [7.25, 9.09] | 7.29 [6.44, 8.13] |
| Additional glare effect under deformation, no jump | −0.11 [−0.32, 0.10] | 0.09 [−0.13, 0.31] |

For the interaction, subtract the clean-to-glare difference from the deformation-to-both difference. Both intervals include zero. Each interval uses order statistics 50 and 1,950 from 2,000 bootstrap draws of 80 whole trajectories with replacement, preserving matched conditions within parents. These intervals describe generator variability only. No multiple-comparison inference or clinical tolerance is intended.

## Acquisition and reader

The [PV1 shape function](../research/paired_view.py) defines continuous target coordinates. We reused no PV1 test seeds. There is no training or tuning here. Each geometry has a separate block of fresh seeds. Each parent crosses three jumps, three pulse conditions, two glare states and two spatial states. The replay uses the first seed per geometry. No human or animal images enter the experiment.

* The 80 × 56 camera grid shows the last visible target at tick 7. One section arrives at tick 4 and the next at 9 or 10, followed by four more at random intervals of three or four ticks. The latter five stamps share a constant jump. Interpolation uses bracketing exposures offline at camera ticks 10–17, including later samples. Even the most extreme shift combination preserves order and full support.
* A camera-side logger samples an independent random three-bit word each tick. At each post-cover exposure the section receives that word with independent bit flips of probability 0.15. The delayed version reads the word from two ticks earlier. The partial version drops the last three words. All versions reuse the same flips. We sum bit disagreements against the reference for shifts −2, 0 and +2. The lowest total wins. A receiver delay and a timestamp jump can produce the same bit alignment. The reader knows which five samples to correct and ignores acquisition cadence as evidence.
* A Gaussian displacement with standard deviation 0.55 px per axis precedes pixel rounding of the main mark. Glare adds a saturated spot of radius three pixels at an independent location in one of the second or third post-cover frames. It always exceeds the target peak. This is a stress case, not an estimate of the frequency or appearance of glare in a procedure.
* In the deformation condition, a point at height y shifts horizontally by 5 sin(2πy/56 + phase + 0.23t) pixels. Five rail marks at rows 4, 16, 28, 40 and 52 share this field. Each rail coordinate receives independent Gaussian displacement with standard deviation 0.55 px clipped to ±1 px before rounding. The reader clamps outside the outer rows. It has no access to phase or true displacement. The current deformation changes coordinates of mark centers, not optical scattering or the shape of individual spots.

## Procedure-specific limits and next controls

**Mitral annuloplasty.** [Sharan et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and the [AdaptOR labels](https://adaptor2021.github.io/datasetinfo/) motivate the distinction between detection near a point and identifying the same stitch across frames. [AP1](annular-points.md) tests neighboring marks. This ring follows a single mark. A next phantom test should hide one of two independently labeled neighboring marks while moving the rail separately from the ring.

**Cystoscopy during prolapse repair.** The [two-inlet phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) and [proceedings abstract](https://espace2.etsmtl.ca/id/eprint/32022/1/200%20-%20Development%20of%20a%20bladder%20flow%20simu.pdf) describe controlled flow. This test labels inlet position. The synchronization signal carries no flow information. A separate bench comparison would need distinct times for pump command, measured flow and visible onset, and no-flow controls like those in [BE2](pulse-evidence.md).

**Radiology and video alignment.** Both streams here share a known plane. A next timing control should vary signal latency independently of the image clock, with a separate exposure log and unknown jump onset. A second spatial test should perturb section angle independently of in-plane distortion. These experiments do not model scanner physics or establish performance on anatomy.

## Reproduction

Run `python3 -B research/paired_signal.py` with Python 3.12 for the [receipt](paired-signal.json) and [browser replay](../docs/paired-signal-data.js). The plan hash is a local consistency check, with no independent timestamp. Run `python3 -B -m unittest discover -s research -p test_paired_signal.py` for exact reproduction plus independent decoding of the two browser examples. No downloads or third-party packages are needed for these commands.
