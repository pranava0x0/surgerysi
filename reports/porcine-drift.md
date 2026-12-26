# Does accumulating short shifts improve an endpoint?

**PE2 · AISurgery Mini · 26 December 2026 · Nonhuman, real camera.** On the single reserved clip, a chain of short global shifts missed the final foreground center by **81.32 px**. One long shift missed by **371.50 px**. Swapping pairs of interior samples increased the chain error to **915.69 px**, despite identical endpoints. The prespecified comparison passed for this clip. The remaining error and sensitivity to sample order matter as much as the direction of the result.

[Interactive comparison](../docs/index.html#models/drift) · [Local plan](porcine-drift-plan.md) · [Estimates and hashes](porcine-drift-receipt.json) · [Reader](../research/porcine_drift.py) · [Decoder](../research/porcine_drift_frames.swift) · [Offline controls](../audit/porcine_drift_smoke.py)

## What the camera and labels measure

[Schmidt and Karaoglu, STIRC2024 v1.0.0](https://zenodo.org/records/14803158#rights), 4 February 2025, lists a single ZIP under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The requested citations are [Schmidt et al., Point Tracking in Surgery — The 2024 Surgical Tattoos in Infrared Challenge, v1](https://arxiv.org/abs/2503.24306) and [Schmidt, Mohareri, DiMaio and Salcudean, Surgical Tattoos in Infrared, IEEE TMI 2024](https://doi.org/10.1109/TMI.2024.3372828). We derived numerical estimates and scores. No source or reconstructed imagery is distributed.

[Challenge paper §§I-A, II and III-A](https://arxiv.org/html/2503.24306v1#S2) describes 496 points over 60 sequences, with porcine in vivo sessions 03, 04, 07, 08 and 11. We excluded all mixed ex vivo sessions. The left white-light endoscopic view supplies the motion signal. Separate infrared-derived binary masks before and after the action provide the query and reference. The authors thresholded the infrared signal, cleaned the regions, checked start and end correspondence and manually removed noisy masks. The paper evaluates unoccluded endpoints. Its point metric differs from our distance to the center of **all** nonzero pixels, weighted by area. That center can lie between marks. Changing shape or visible area can shift it without corresponding translation. Individual markers can exchange places with no center change. A gap between infrared and white-light capture can also affect the comparison.

These data were withheld from the original STIR release. [PE1](porcine-endpoint.md) used STIRC2025. None of the six selected 2024 members matched any of the nine earlier SHA-256 digests. Session number 03 occurs in both selections. Different bytes do not rule out related acquisitions or repeated animals. We borrowed the existing [PE1 phase correlation](../research/porcine_endpoint.py) and knew its earlier results.

## Selection and separation

The smallest compressed left videos per eligible session were 3,207,366 bytes (03), 17,640,747 (04), 27,098,901 (07), 33,904,637 (08) and 28,256,946 (11). Taking the smallest per session under the combined 21 MB video budget selected two clips. This favors small files. No other views or sequences from either session entered another split.

| Role | Session / sequence | White-light filename interval (ms) | Frames | Samples |
|---|---|---|---:|---:|
| Development | 03 / 00 | 417960–420680 | 68 | 15 |
| Test | 04 / 07 | 1053360–1067880 | 363 | 74 |

Both clips used identical untuned rules. The local plan preceded member retrieval. We read both start masks and both videos, then logged the prediction digest at 20,972,081 range bytes. Only then did we fetch either end mask. The digest was `816eca0cf479268bca3ef07f2f5499c4023724ab9697f6030831d28e39389a9c`. This is a local sequencing check. There was no independent timestamp, sandboxed scorer or secret test set. The two endpoints are now exposed.

## Endpoint error in pixels and percent of frame diagonal

| Rule | Development 03 | Test 04 |
|---|---:|---:|
| Fixed start | 12.52 · 0.764% | 241.69 · 14.744% |
| First to last | 12.52 · 0.764% | 371.50 · 22.664% |
| Chain every five frames plus final | 12.42 · 0.758% | 81.32 · 4.961% |
| Interior pair swaps, order control | 14.45 · 0.882% | 915.69 · 55.862% |

All rules returned coordinates for 1/1 test and 1/1 development clips. Both references were nonempty. Zero abstentions, failed decodes or integrity failures. Flat frames or a tied correlation maximum would withhold the affected estimate. A unique peak alone gives no calibrated confidence. The development advantage was just 0.10 px despite shifts quantized in steps of four pixels. No precision or robustness inference follows.

## Accumulated movement and disagreement

Signed offsets in native pixels use positive x to the right and positive y down. Travel sums the lengths of successive estimated shifts. Gap is the distance between the direct and chained offsets at the same sample. The order control exchanges adjacent interior pairs, changing both direction and step length. Its sensitivity cannot isolate the cause of an error.

| Session | Direct offset | Chain offset | Travel | Final gap | Largest gap (first frame attaining it) | Swapped offset | Change from chain |
|---|---|---|---:|---:|---:|---|---:|
| 03 | (0, 0) | (−8, 0) | 8.00 | 8.00 | 12.65 (45) | (+8, −4) | 16.49 |
| 04 | (−92, +120) | (+60, −288) | 539.05 | 435.39 | 582.68 (300) | (−644, +416) | 995.61 |

The test estimates point in opposite vertical directions. At frame 300 we can measure disagreement only. No intermediate truth tells us when either estimate drifted. A translating tool, local deformation, scale change or periodic texture could dominate a whole-image peak. No camera pose, visibility, absence, identity or first return was scored. One test session offers no useful population interval. Frames are dependent. No fitted model, patient, specialty performance or clinical inference.

For a future independently labeled phantom, keep endpoint positions fixed and vary the length of the occlusion and the motion during it. Record each marker’s identity, visibility and true position per frame from a separate reference. Compare false presence per absent episode, accepted wrong identities, correct return latency and misses at a fixed deadline. Keep no-return episodes separate. Freeze spacing and confidence rules on separate physical layouts. Heart deformation and pelvic camera or modality changes would still require their own validation.

## Access and replay

The archive is `STIRChallenge_2024.zip`, 1,415,700,810 bytes. Record MD5 `77b4ba88ce7c16cf713f672df96c9b94` matched the HTTP ETag. We did not compute a whole-file digest. Exact 206 ranges returned 122,030 scouting bytes (footer and directory) plus 20,973,845 run bytes including a second directory read, **21,095,875 archive bytes total**. The reader checks the pinned directory SHA-256, member names, sizes and CRCs. Only two videos and four masks were read. The decoder requires a single video track and checks dimensions, presentation order and selected metadata keys. The nonhuman determination comes from the paper and exact session paths. There was no separate exhaustive pixel privacy audit. Temporary video files were deleted. No uploads, raw infrared images, right-camera views or retained media.

Local run used Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0, Apple Swift 6.4 and AVFoundation on arm64. Video decoding can differ by platform. Offline checks cover sampling, direction, flat inputs, missing links, center collisions, endpoint access order, release and budget guards, file digests and score geometry. These checks cannot independently verify the masks.

```sh
python3 -B audit/porcine_drift_smoke.py
```

An authorized fresh macOS reproduction with its own transfer allowance would use `python3 -B research/porcine_drift.py --fetch-porcine-2024`. It writes JSON to stdout and a pre-score digest to stderr. It does not update the archived receipt. No repeat transfer was used for verification.
