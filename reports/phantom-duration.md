# PE4 · More answers on long clips, persistent false calls during absence

**AISurgery Mini · 26 December 2026 · Simulated optical phantom.** Matching the cutoff to clip length passed the prespecified long-clip test. **Visibility failed at both lengths.** The rule reported a position at least once in every episode with a shutter or a departure. No camera, media, patient, learned model or physical measurement was involved.

[Interactive comparison](../docs/index.html#models/phantom) · [Local protocol](phantom-duration-plan.md) · [Numerical receipt](phantom-duration-receipt.json) · [Streaming reader and scorer](../research/phantom_duration.py) · [Offline checks](../audit/phantom_duration_smoke.py)

## Why test duration?

In [PE3](porcine-replication.md), a rule based on the largest gap between two motion estimates had 15 chances to reject the development clip and 107 on the test clip. The target in PE4 is the center of a movable texture on a larger moving background. A whole-image shift can follow the background even after the target disappears. The simulator computes true center and visibility from its motion parameters before rendering. The reader only receives the initial coordinate and streamed image intensities.

Each layout contributes both lengths. A short episode shares the opening motion of a long episode, with a special last sample at frame 67. Cover and exit interventions follow each duration’s own clock. We used 32 development layouts (64 open episodes) and 64 new layouts (384 evaluation episodes across three conditions). The 96 starting images had distinct hashes. Seeds, textures and motion draws were separate across layouts. Paired conditions intentionally reuse a layout. Each of seven policies has 23,040 scored instants after initialization, including 384 endpoints. All planned episodes completed.

**Same trajectories, different checks.** On the same 64 complete long open traces, PE3’s inclusive 160 px² cutoff accepted 17/64 endpoints at 15 evenly spaced checks and 11/64 at all 107. The additional checks alone vetoed **6/64** (9.38%, paired 95% interval 3.13–17.19%, leave-one-out 7.94–9.52%). The tracking cadence never changed. This separates checking frequency from trajectory length within the simulator. It cannot explain the specific PE3 miss.

## Calibration and test

Both calibrated rules answered **48/64 development endpoints**. Pooling accepted all 32 short and 16 long. Matching accepted 24/32 of each. Maximum squared-gap cutoffs were 320 px² pooled, 80 short and 464 long, with deterministic tie ranks from the protocol. The short-transfer rule also applies 80 to long clips. Cutoffs use only development disagreements. The historical PE3 rule has no tie ranking.

Open results show **calls out of 64** and mean accepted error in native pixels. Different rules retain different subsets. The error among answered cases does not measure failure cost on withheld cases.

| Rule | Short calls | Short error | Long calls | Long error |
|---|---:|---:|---:|---:|
| Fixed start | 64 | 56.32 | 64 | 50.60 |
| Direct shift | 64 | 12.59 | 64 | 13.10 |
| Five-frame chain | 64 | 14.12 | 64 | 18.76 |
| PE3 | 64 | 14.12 | 11 | 9.32 |
| Short-transfer | 50 | 13.62 | 3 | 7.67 |
| Pooled | 64 | 14.12 | 34 | 14.66 |
| Duration-matched | 50 | 13.62 | 45 | 15.99 |

**Primary pass with a tradeoff.** Matching gained 11 long calls but lost 14 short ones. The extra long calls averaged 20.09 px error (descriptive). On long clips matched coverage was 70.31%, above 60%, with both compared groups above 16 calls. The gain exceeded 10 percentage points, the mean error increase stayed below 5 px, and error fell relative to the ungated chain. The fixed decision criteria use point estimates. The interval for coverage gain extends below 10 points. A single direct shift answered every endpoint at lower mean error than the matched policy at both lengths.

| Long open comparison | Estimate | Paired 95% interval | Leave one layout out |
|---|---:|---:|---:|
| Matched coverage | 70.31% | 57.81–81.25% | 69.84–71.43% |
| Matched minus pooled coverage | +17.19 pp | +9.38 to +26.56 | +15.87 to +17.46 |
| Matched minus pooled error | +1.33 px | −0.29 to +3.43 | +0.68 to +1.56 |
| Matched minus ungated chain error | −2.78 px | −4.75 to −1.11 | −3.02 to −2.46 |

## Independent visibility test

The matched policy met the intermediate visible coverage target of 60% and stayed below the 5% outside-prediction ceiling. Both absence rates greatly exceeded the 10% limits. Every emitted coordinate counts as a call, including when the target center is outside. No policy emitted an out-of-frame coordinate in this run. An in-frame answer can still be a false sighting.

| Duration | Visible intermediate calls | Calls behind shutter | Calls with center outside | Outside among visible calls |
|---|---:|---:|---:|---:|
| 68 frames | 1,497/1,586 (94.39%) | 311/320 (97.19%) | 606/654 (92.66%) | 0/1,598 |
| 528 frames | 12,498/13,400 (93.27%) | 2,156/2,240 (96.25%) | 4,146/4,584 (90.45%) | 0/12,588 |

Each absence condition affected 64/64 episodes at each duration. On long clips alone, the pooled rule made 1,911/2,240 shutter calls and 3,480/4,584 departure calls. Loosening the cutoff to gain long endpoints also allowed more false calls.

After reopening, matched reported on the first sampled visible instant in 57/64 short episodes and 58/64 long episodes. The other 7 and 6 remained silent. Mean error at the first returned call was 14.15 and 16.80 px respectively. Conditional delay was zero frames in both groups. This follows from the permanent stop rule and uninterrupted calling by surviving tracks. **A prompt answer does not demonstrate reacquisition or correct identity.**

## Limits and replay

The simulation supplies a known reference independent of tracker estimates, generated from the same latent state as the images. Random textures, sinusoidal shifts, a rectangular shutter and a moving patch simplify the scene. The departure label follows the center, even when a sliver remains visible. Full-image agreement is a weak visibility signal here. These experiments provide no evidence of clinical reliability or transfer to a physical phantom. An informative next comparison would evaluate local patch evidence against these global estimates on new layouts, with a separate false-presence budget.

The paired bootstrap resampled whole layouts 5,000 times (seed 641209) and recomputed ratios with development cutoffs fixed. All 5,000 draws and all 64 omissions were defined for each reported statistic. These intervals exclude calibration uncertainty. The receipt contains unrounded statistics, visibility intervals, per-layout sufficient statistics, calls and errors by intermediate/endpoint and state, and errors as percentages of frame diagonal. Absence rows give duration, condition, policy, eligible episodes and affected episodes. Recovery rows give duration, policy, eligible episodes, episodes with a call, mean delay and mean error. Layout rows follow ascending evaluation seed. Opportunity fields count complete, sparse accepted, full accepted and additional rejections. No rasters were saved.

The protocol and environment were logged locally before development, then the cutoff digest before evaluation. There was no independent timestamp or sandbox. The pinned run used arm64 macOS 27.2.1, Python 3.12.16, NumPy 2.3.5 and Pillow 13.0.0. The simulator checks that environment. The offline tests work without rerunning either partition.

```sh
python3 -B audit/phantom_duration_smoke.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 -B research/phantom_duration.py --simulate | shasum -a 256
```

Receipt SHA-256 is `72370b7702d912cc9397f4ff618662c6c1fff82a6aa72e88bf6901f850063f49`. The second command recomputes the full run and hashes stdout without replacing the receipt. Byte equality may depend on numerical libraries.
