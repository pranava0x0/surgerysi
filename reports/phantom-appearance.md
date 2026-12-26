# PE5 · A restricted search avoided the look-alike but missed changed targets

**AISurgery Mini · 26 December 2026 · Simulated optical phantom.** The hybrid passed the prespecified localization and false-presence test. It **failed prompt return**, answering correctly within two samples in 130/256 episodes (50.78%, target ≥70%). Stable texture accounted for 128/128 successes. With texture change, only 2/128 succeeded.

[Interactive comparison](../docs/index.html#models/appearance) · [Frozen design](phantom-appearance-plan.md) · [Numerical receipt](phantom-appearance-receipt.json) · [Streaming simulator](../research/phantom_appearance.py) · [Offline controls](../audit/phantom_appearance_smoke.py)

## What the reader could see

[PE4](phantom-duration.md) showed that global motion can remain consistent when a patch disappears. PE5 asks whether the starting patch itself supplies enough evidence. The tracker sees a starting coordinate and grayscale intensities. A separate simulator calculation gives the true center, distractor location and visibility at each sample. Coordinates are in native pixels. The image lattice is 320 × 256, representing constant 4 × 4 blocks in a 1280 × 1024 field. Integer shifts, a frozen template and absence of rotation or scale change make exact matches possible.

A moving square has its own motion in addition to background translation. Each layout pairs unrelated and look-alike distractors with stable and changing targets. The look-alike mixes 65% of the initial target with unrelated texture. The changing target reaches 75% replacement by frame 70. All four conditions share each layout’s motion and noise draws. A gray shutter hides the patch at frames 35–65. A separate exit intervention moves it beyond the right boundary. A center outside the field counts as absent even when an edge remains.

**Complete run.** The 32 development layouts supplied 128 open episodes. Another 64 layouts supplied 768 evaluation episodes, four texture combinations by three interventions per layout. Each policy scored 15,360 post-start samples at five-frame intervals. The 192 initial backgrounds with their respective distractors had distinct starting-image hashes across layout/distractor pairs. PE4, checks, development and evaluation used disjoint seed ranges. Paired variants are repeated observations of the same layout.

## Calibration and a crucial limitation

All three selective rules answered exactly 2,048/2,560 open development samples. Guarded uses the maximum squared distance between the chained and direct phase-correlation shifts. Local searches all complete windows for the frozen 15 × 15 template by normalized cross-correlation. Hybrid searches within 16 lattice cells of the direct prediction. Development cutoffs were 0 px² for guarded, 0.8340203337 minimum correlation for local and 0.4165670778 for hybrid. The locked rank resolves equality using a layout/variant hash then sample time. This calibrates availability on the specified development mix. It gives no probability of correctness.

**Every global disagreement score was zero.** A post-run diagnostic replay reproduced the development and evaluation trace digests. Direct registration exactly followed the background on every test sample and the chain agreed. Guarded decisions therefore came entirely from the tie order. Its apparent selectivity gives no evidence that global confidence detected visibility.

**Geometry favored the hybrid.** In the replay, target centers in open and shutter episodes stayed within 54.41 native pixels of the direct estimate. The search radius was 64 px. The distractor stayed at least 272 px away. Hence the restricted search could never select its center. The zero accepted error and zero false calls are specific to these textures, motion limits and grid. Search restriction and different calibrated thresholds change together.

## Calls while visible

| Rule | Open / 5,120 | All visible / 11,048 | Mean error on calls | Within 8 px of target | Near distractor | Before exit / 2,600 |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 5,120 | 11,048 | 80.01 px | 88 | 0 | 2,600 |
| Direct | 5,120 | 11,048 | 50.78 px | 316 | 0 | 2,600 |
| Chain | 5,120 | 11,048 | 50.78 px | 316 | 0 | 2,600 |
| Guarded | 4,080 | 8,803 | 50.60 px | 259 | 0 | 2,071 |
| Local | 4,096 | 9,067 | 90.37 px | 6,440 | 2,627 | 2,212 |
| Hybrid | 4,038 | 8,022 | 0.00 px | 8,022 | 0 | 1,544 |

The hybrid answered 78.87% of open and 72.61% of all visible samples across 64/64 layouts. These met the 70%, 60% and 32-layout floors. Conditional mean error met the 12 px ceiling and was lower than guarded. All rules had zero missing raw estimates and zero out-of-frame predictions, including 0/8,022 hybrid visible calls against a 5% limit. Withholding a prediction still has a cost. Before exit the hybrid withheld 1,056 visible samples as the target moved away from the background estimate. Conditional errors compare different accepted sets.

## False calls during absence

Each ceiling was 10% of absent observations. Affected episodes had at least one call, regardless of whether the coordinate was inside the field. The 256 departure episodes had no required return.

| Rule | Behind shutter / 1,792 | Episodes / 256 | Center outside / 2,520 | Episodes / 256 |
|---|---:|---:|---:|---:|
| Fixed, direct, chain (each) | 1,792 | 256 | 2,520 | 256 |
| Guarded | 1,428 | 204 | 2,009 | 204 |
| Local | 896 | 128 | 1,260 | 128 |
| Hybrid | 0 | 0 | 0 | 0 |

Hybrid cleared both limits and both required 30-point reductions versus guarded. Local failed both pooled limits. Every local false call was within 8 px of the distractor. Proximity is a geometric proxy for identity.

**Breakdown by paired condition.** Entries give shutter / departure false calls, with denominators 448 / 630 per row. Fixed, direct and chain each made 448 / 630 calls in every row. Only zero-count pairs in this table pass both 10% ceilings.

| Target and distractor | Guarded | Local | Hybrid | Local prompt / 64 | Hybrid prompt / 64 |
|---|---:|---:|---:|---:|---:|
| Stable, unrelated | 329 / 463 | 0 / 0 | 0 / 0 | 64 | 64 |
| Stable, look-alike | 364 / 510 | 448 / 630 | 0 / 0 | 57 | 64 |
| Changing, unrelated | 378 / 531 | 0 / 0 | 0 / 0 | 0 | 1 |
| Changing, look-alike | 357 / 505 | 448 / 630 | 0 / 0 | 0 | 1 |

## After the shutter opened

Recovery starts at frame 70. A prompt success requires the **first** call to be within 8 native pixels at frame 70 or 75. A later correction cannot erase a wrong first call. Delays below are mean raw frames among responders, with 25 frames per second. Counts are out of 256 shutter episodes.

| Rule | No call | First call correct | Prompt | Never correct | First call delay | First correct delay |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 0 | 0 | 0 | 232 | 0 | 15.00 |
| Direct | 0 | 4 | 4 | 188 | 0 | 18.82 |
| Chain | 0 | 4 | 4 | 188 | 0 | 18.82 |
| Guarded | 52 | 4 | 4 | 202 | 0 | 18.52 |
| Local | 64 | 121 | 121 | 128 | 0 | 0.35 |
| Hybrid | 124 | 132 | 130 | 124 | 0.30 | 0.30 |

The hybrid's low conditional delay excludes 124 silent episodes. All were changing targets. Two additional correct calls arrived late.

## Paired uncertainty

We resampled 64 whole layouts with replacement 5,000 times, holding development cutoffs fixed. Each ratio uses the resampled counts. All intervals use linear percentile bounds. The tests use unrounded point estimates. Percentage-point differences subtract the comparator from hybrid.

| Measure | Estimate | 95% interval | Leave one layout out |
|---|---:|---:|---:|
| Hybrid visible coverage | 72.61% | 72.19–73.06% | 72.47–72.66% |
| Hybrid minus guarded coverage | −7.07 pp | −11.83 to −2.02 | −7.93 to −6.71 |
| Hybrid minus guarded error | −50.60 px | −52.01 to −49.17 | −50.80 to −50.36 |
| Hybrid minus guarded shutter calls | −79.69 pp | −84.38 to −74.61 | −80.56 to −79.37 |
| Hybrid minus guarded departure calls | −79.72 pp | −84.48 to −74.68 | −80.61 to −79.36 |
| Hybrid prompt return | 50.78% | 50.00–52.34% | 50.00–50.79% |
| Hybrid minus local prompt return | +3.52 pp | +1.56 to +5.86 | +2.78 to +3.97 |

The design fixes equal numbers of easy and hard conditions in every layout. Zero-width intervals in the receipt reflect identical observed outcomes across resamples. They cannot bound risk in new acquisition settings. The study gives no evidence of real camera, anatomical, clinical or learned-model performance. A distinct next test would move a look-alike inside the radius and independently vary background registration error while keeping target texture fixed.

## Reproduction and receipt

The plan, implementation and environment were logged before development. The calibration digest preceded evaluation. This was a local procedural freeze without independent timestamping or sandboxing. The reader retained a rolling image pair, initial image and template in memory. Only numerical summaries and hashes were saved. The first run took 88.36 seconds with a peak resident set of 90,652,672 bytes. No external media, camera or network access was used.

Use the [pinned environment](phantom-appearance-plan.md). Tests need NumPy and Pillow. The second command runs the complete simulation and hashes stdout without changing the receipt.

```sh
python3 -B audit/phantom_appearance_smoke.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 -B research/phantom_appearance.py --simulate | shasum -a 256
```

Receipt SHA-256 `235987a5353acff57eee89eecc0ab3ad1490284b5295fff35e4016367762018b`. Numerical libraries can affect byte equality. The diagnostic replay checked the prediction trace and cutoff hashes independently of the output formatting, using the same implementation.

* Each cells row gives variant, rule, group, observations, calls, outside predictions, visible error sum, correct visible calls, calls near distractor, missing raw estimates and affected absence episodes. Open, cover and exit groups contain their visible instants only. Hidden and out are separate.
* Each returns row gives variant, rule, first calls, summed first delay, correct first calls, prompt successes, episodes ever correct and summed first-correct delay. There are 64 episodes per variant.
* Layout rows follow evaluation seed order. For each rule they record open observations and calls, visible observations, calls, outside calls and error sum, hidden observations and calls, outside-target observations and calls, then prompt successes. These support the paired bootstrap without regenerating images.
