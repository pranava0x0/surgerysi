# PE6 · A nearby look-alike defeated the 64-pixel search rule

**AISurgery Mini · 26 December 2026 · Procedural simulation.** Both prespecified stress hypotheses were supported. The hybrid passed all robustness criteria only when the look-alike was far away and background motion was aligned. With a nearby substitute and aligned background, the tracker often reported a location precisely when the target was absent.

[Interactive comparison](../docs/index.html#models/radius) · [Frozen design](phantom-radius-plan.md) · [Numerical receipt](phantom-radius-receipt.json) · [Streaming simulator](../research/phantom_radius.py) · [Offline checks](../audit/phantom_radius_smoke.py)

## What changed

[PE5](phantom-appearance.md) kept the look-alike at least 272 px from the hybrid search center. PE6 moved it to nominal offsets of 60 or 160 px. We also shifted the background independently, by up to 44 px toward the look-alike. Both patches kept the same appearance and followed the same underlying trajectories across background conditions. Fractional shifts changed how the textures fell on the sampling grid. The four conditions share every layout. The reader saw only the starting point and intensities. The simulator separately computed true continuous coordinates and visibility.

**Both manipulations worked.** The look-alike center fell inside the measured 64 px radius on 3,840/3,840 near samples and 0/3,840 far samples at each setting, meeting the 95% requirements. After the ramp, the mean direct estimate’s distance from nominal field motion rose from 1.53 to about 44.00 px. The increase was 42.47 px at both distances, above the 32 px minimum. The target center was inside the radius on 2,496/2,769 visible samples with the aligned background and only 1,668/2,769 with the shift. These counts include the still-visible part of the departure.

## Hybrid results

| Look-alike | Background | Visible calls / 2,769 | Mean error on calls | Calls near substitute / visible calls | Behind shutter / 448 | After exit / 623 | Prompt return / 64 |
|---|---|---:|---:|---:|---:|---:|---:|
| Far | Aligned | 2,160 | 1.39 px | 0/2,160 | 0 | 0 | 63 |
| Near | Aligned | 2,592 | 52.08 px | 1,066/2,592 | 330 | 467 | 46 |
| Far | Shifted | 1,399 | 1.40 px | 0/1,399 | 0 | 0 | 41 |
| Near | Shifted | 2,409 | 69.13 px | 1,450/2,409 | 334 | 470 | 19 |

**Proximity hypothesis.** With aligned background the near condition increased false calls by 73.66 percentage points under the shutter and 74.96 points after exit. Both exceeded the prespecified 20 points. All 330 shutter calls and 467 exit calls fell within 8 px of the substitute, above the 80% criterion. Every near shutter and departure episode had at least one false call. A nearby location is a geometric proxy for possible identity confusion. The reader emits coordinates without identities.

**Registration hypothesis.** With the substitute near, shifting only the background increased open-condition calls near the substitute from 449 to 649 and decreased correct calls from 779 to 483, each out of 1,280 open instants. Both changes cleared the 10-point thresholds. Using all instants includes abstentions. The two changes need not cancel because the hybrid also withheld more calls, 148 versus 52.

**Robustness.** The four cells had identical requirements. At least 70% visible coverage, at most 12 px mean accepted error, at most 5% of visible calls near the substitute, at most 10% false presence for each absence type and at least 70% prompt correct returns. With the far substitute and shifted background, the small conditional error hides low coverage (50.52%) and a prompt-return rate of 64.06%. Both near cells failed the error, substitute and absence limits. The near shifted cell also failed prompt return. Neither the global guard nor full-field local matching passed all criteria in any cell.

## Whole-layout uncertainty

We resampled 64 whole layouts with replacement 5,000 times. All arms and conditions stayed paired and thresholds stayed fixed. The contrasts below use recomputed count ratios and linear percentile bounds. All 5,000 draws and 64 leave-one-out estimates were defined for each contrast. The frozen decisions use unrounded point estimates.

| Hybrid contrast, percentage points | Estimate | 95% interval | Leave one layout out |
|---|---:|---:|---:|
| Near minus far, aligned, shutter false calls | +73.66 | +69.42 to +77.90 | +73.24 to +74.60 |
| Near minus far, aligned, exit false calls | +74.96 | +71.82 to +78.33 | +74.55 to +75.53 |
| Shifted minus aligned, near, open substitute calls | +15.63 | +12.11 to +19.22 | +15.16 to +16.19 |
| Shifted minus aligned, near, open correct calls | −23.13 | −26.56 to −20.00 | −23.65 to −22.54 |

The receipt includes per-policy and per-condition uncertainty. If no false call occurred, the fraction of those calls near a substitute is undefined. Zero variation in these layouts gives no bound on untested settings.

## Calibration and full accounting

We froze the simulator and readers before development, then locked thresholds before evaluation. These are local content and sequencing checks with no external timestamp or independent blinding. All 32 development and 64 evaluation layouts were disjoint from each other and PE4/5 by seed. We checked unique starting-image hashes across the 192 layout/distance pairs. The background intervention and arms intentionally share starts. Development comprised 128 open episodes. All 768 evaluation episodes completed, with 15,360 scored observations per policy after initialization. No policy had missing raw predictions or out-of-frame outputs.

The [unchanged PE5 readers](../research/phantom_appearance.py) include fixed, first-to-current and chained shifts, the guarded chain, a full-field normalized cross-correlation template search and the hybrid search around direct registration. Each selective policy accepted 2,048 of 2,560 open development samples. The guarded threshold was 16 px² maximum squared disagreement. **1,243 samples tied** at that value. Global guard coverage therefore depends substantially on the predeclared hash order and time tie-break. The local and hybrid minimum correlations were 0.6058846028 and 0.5216908310 with two ties each. The 80% calibration sets a call budget, without estimating correctness.

### All observations by condition

Each row covers 2,769 visible observations, including 657 before departure. Correct and substitute columns count accepted points within 8 native pixels of the corresponding center. Error is mean distance to the true center among accepted visible calls, which can differ between policies. Shutter and exit columns count false calls out of 448 and 623 instants respectively. Parentheses give affected episodes out of 64 per absence type. Exit episodes are scored separately and never require return.

| Distance / background | Policy | Visible calls | Error px | Correct | Substitute | Pre-exit calls | Shutter (episodes) | Exit (episodes) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| far / aligned | fixed | 2769 | 68.50 | 40 | 0 | 657 | 448 (64) | 623 (64) |
| far / aligned | direct | 2769 | 45.74 | 246 | 0 | 657 | 448 (64) | 623 (64) |
| far / aligned | chain | 2769 | 45.89 | 254 | 0 | 657 | 448 (64) | 623 (64) |
| far / aligned | guarded | 2006 | 45.43 | 180 | 0 | 570 | 312 (55) | 309 (41) |
| far / aligned | local | 2262 | 72.04 | 1439 | 823 | 517 | 226 (63) | 319 (64) |
| far / aligned | hybrid | 2160 | 1.39 | 2160 | 0 | 331 | 0 (0) | 0 (0) |
| near / aligned | fixed | 2769 | 68.50 | 40 | 0 | 657 | 448 (64) | 623 (64) |
| near / aligned | direct | 2769 | 45.75 | 246 | 0 | 657 | 448 (64) | 623 (64) |
| near / aligned | chain | 2769 | 45.93 | 253 | 0 | 657 | 448 (64) | 623 (64) |
| near / aligned | guarded | 2056 | 44.73 | 186 | 0 | 567 | 315 (54) | 335 (42) |
| near / aligned | local | 2272 | 36.57 | 1448 | 824 | 520 | 228 (62) | 321 (64) |
| near / aligned | hybrid | 2592 | 52.08 | 1526 | 1066 | 565 | 330 (64) | 467 (64) |
| far / shifted | fixed | 2769 | 68.50 | 40 | 0 | 657 | 448 (64) | 623 (64) |
| far / shifted | direct | 2769 | 81.33 | 0 | 0 | 657 | 448 (64) | 623 (64) |
| far / shifted | chain | 2769 | 81.52 | 0 | 0 | 657 | 448 (64) | 623 (64) |
| far / shifted | guarded | 2005 | 78.50 | 0 | 0 | 553 | 304 (52) | 325 (41) |
| far / shifted | local | 2235 | 72.88 | 1408 | 827 | 520 | 222 (63) | 305 (63) |
| far / shifted | hybrid | 1399 | 1.40 | 1399 | 0 | 223 | 0 (0) | 0 (0) |
| near / shifted | fixed | 2769 | 68.50 | 40 | 0 | 657 | 448 (64) | 623 (64) |
| near / shifted | direct | 2769 | 81.33 | 0 | 0 | 657 | 448 (64) | 623 (64) |
| near / shifted | chain | 2769 | 81.50 | 0 | 8 | 657 | 448 (64) | 623 (64) |
| near / shifted | guarded | 2012 | 78.02 | 0 | 0 | 547 | 303 (52) | 332 (40) |
| near / shifted | local | 2266 | 36.95 | 1423 | 843 | 527 | 236 (63) | 320 (63) |
| near / shifted | hybrid | 2409 | 69.13 | 959 | 1450 | 541 | 334 (64) | 470 (64) |

### Return after the shutter

Each condition has 64 reopening episodes per policy. Prompt means the first reported location was within 8 px at frame 70 or 75. A late correction cannot erase an incorrect first call. Never correct includes silence. Mean delays are conditional on an answer or a correct answer respectively, in raw frames from frame 70 at 25 Hz. A dash denotes no responders.

| Distance / background | Policy | No call | First call correct | Prompt | Never correct | First call delay | First correct delay |
|---|---|---:|---:|---:|---:|---:|---:|
| far / aligned | fixed | 0 | 3 | 3 | 55 | 0.00 | 7.78 |
| far / aligned | direct | 0 | 7 | 7 | 30 | 0.00 | 12.21 |
| far / aligned | chain | 0 | 5 | 5 | 32 | 0.00 | 13.91 |
| far / aligned | guarded | 28 | 3 | 3 | 53 | 0.00 | 10.00 |
| far / aligned | local | 0 | 45 | 45 | 2 | 0.78 | 3.55 |
| far / aligned | hybrid | 0 | 64 | 63 | 0 | 0.78 | 0.78 |
| near / aligned | fixed | 0 | 3 | 3 | 55 | 0.00 | 7.78 |
| near / aligned | direct | 0 | 7 | 7 | 30 | 0.00 | 12.21 |
| near / aligned | chain | 0 | 5 | 5 | 32 | 0.00 | 13.91 |
| near / aligned | guarded | 25 | 3 | 3 | 51 | 0.00 | 11.15 |
| near / aligned | local | 0 | 48 | 48 | 0 | 0.62 | 3.67 |
| near / aligned | hybrid | 0 | 46 | 46 | 0 | 0.16 | 2.97 |
| far / shifted | fixed | 0 | 3 | 3 | 55 | 0.00 | 7.78 |
| far / shifted | direct | 0 | 0 | 0 | 64 | 0.00 | — |
| far / shifted | chain | 0 | 0 | 0 | 64 | 0.00 | — |
| far / shifted | guarded | 29 | 0 | 0 | 64 | 0.00 | — |
| far / shifted | local | 0 | 46 | 46 | 1 | 0.70 | 2.30 |
| far / shifted | hybrid | 0 | 64 | 41 | 0 | 6.95 | 6.95 |
| near / shifted | fixed | 0 | 3 | 3 | 55 | 0.00 | 7.78 |
| near / shifted | direct | 0 | 0 | 0 | 64 | 0.00 | — |
| near / shifted | chain | 0 | 0 | 0 | 64 | 0.00 | — |
| near / shifted | guarded | 28 | 0 | 0 | 64 | 0.00 | — |
| near / shifted | local | 0 | 40 | 40 | 0 | 0.62 | 3.98 |
| near / shifted | hybrid | 0 | 20 | 19 | 3 | 1.48 | 10.08 |

## Limits and replay

The displacement deliberately points toward the substitute. The experiment does not estimate performance under randomly oriented registration failures. A similar patch, one direction of exit, an opaque shutter and a small synthetic texture vocabulary limit interpretation. Bilinear sampling avoids perfect grid alignment, but the background and the edges of each 13 × 13 patch also enter the 15 × 15 template. Changing the background can change appearance scores as well as the estimated search center. The local rule provides a comparison without a spatial restriction. Differences between rules also include different cutoffs. No real camera, human media, physical validation, learned model or clinical inference.

The original streamed run took 89.42 seconds and peaked at 91,013,120 resident bytes. No rasters were saved. See the [plan](phantom-radius-plan.md) for pinned libraries and run limits. The second command recomputes the entire receipt and compares stdout without overwriting it.

```sh
python3 -B audit/phantom_radius_smoke.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 -B research/phantom_radius.py --simulate | cmp - reports/phantom-radius-receipt.json
```

Receipt SHA-256 `37a9b81a77de0bd8f4b557b10edbf8ac6e89dc23722b97ccae02aac67b57afb5`. Numerical library changes may affect byte equality. Receipt keys use biased for shifted. Each cells row gives condition, policy, group, observations, calls, outside calls, visible error sum, target hits, substitute hits, missing raw estimates and affected absence episodes. Open, cover and exit rows contain visible observations. Hidden and out rows contain absence. Return rows give condition, policy, calls, summed first delay, first correct calls, prompt successes, episodes ever correct and summed first-correct delay. Layouts follow ascending seed order. Per-policy sufficient statistics follow the reader’s row_for function. The geometry entries compare the direct prediction with the nominal field, independently of the moving target.
