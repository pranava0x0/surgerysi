# IC1 · Can timing marks catch an old slice?

AI Surgery · 27 Dec 2026 ET · [Timing lab](https://pranava0x0.github.io/surgerysi/#imaging) · [Local plan](imaging-clock-plan.md) · [Numerical receipt](imaging-clock-receipt.json) · [Runner](../research/imaging-clock.cjs)

**Two signals helped under ordinary jitter and hurt under stress.** With 128 fresh simulated solids, adding an eleven-tick signal to a seven-tick one increased successful paired decisions from 93 to 110. With more jitter and missing marks the same change reduced success from 36 to 22. A periodic signal can repeat at precisely the wrong moment.

## The missing measurement

In the [imaging pilot](imaging.md) the image gate accepted all 96 synchronized estimates and all 96 depth reversals. Every reversed estimate missed by more than two cells. A matched synchronized twin of each reversal had identical pixels and the opposite true depth. A better image score alone cannot resolve these twins.

IC1 keeps the registration frozen and introduces a time measurement independent of the pose estimator. Its two simulated indicators repeat every seven and eleven ticks. Both exposures read the same time origin, with separate readout errors. Require each available comparison used by the rule to agree within 0.75 tick around its dial. A missing required mark means no call. This rejects a fit without moving it. A pair succeeds **only** when the reader accepts the synchronized fit within two cells and withholds the opposite-depth fit. Withholding both earns zero.

## Observed decisions in the simulation

Each row has 128 valid fits and 128 stale fits, matched by parent. Every accepted valid fit was correct. Every accepted stale fit was wrong. Counts in the error columns use all 128 stale opportunities. Conditional error on nonempty accepted stale subsets was **100%**, including 2/2 for the dual gate in each regime.

| Check | Valid kept | Stale errors | Both decisions right | Stress valid kept | Stress stale errors | Stress both right |
|---|---:|---:|---:|---:|---:|---:|
| Image gate | 128 | 128 | 0 | 128 | 128 | 0 |
| Seven ticks | 121 | 28 | 93 | 52 | 27 | 36 |
| Both signals | 112 | 2 | 110 | 22 | 2 | 22 |
| Both stamped on receipt | 112 | 112 | 0 | 22 | 22 | 0 |
| Withhold everything | 0 | 0 | 0 | 0 | 0 | 0 |

* **Ordinary passed.** Uniform lags from 3 to 36 ticks, uniform readout error within ±0.35 tick and 5% erasure probability per signal pair. Dual retained 87.5% of valid fits, admitted 1.56% of stale fits and gained 13.28 percentage points over a single signal. Required values were ≥80%, ≤5% and ≥5 points respectively. The change gained 24 pairs and lost seven. Net +17 pairs, paired bootstrap interval +7 to +28.
* **Stress failed.** Same parents, lags and underlying noise draws, with readout error within ±1.2 ticks and 20% erasure. Dual withheld 106 correct fits and 126 stale fits. It gained five pairs and lost 19. Net −14 pairs, interval −24 to −5. Jitter and missingness changed together. Intervals use 4,000 resamples of paired parents, ranks 100 and 3,900. These describe variation over the generated cases only.

### Negative controls

| Exact delay, nominal jitter without missing marks | Seven-tick stale errors / 128 | Dual stale errors / 128 |
|---|---:|---:|
| 7 ticks | 128 | 0 |
| 11 ticks | 0 | 0 |
| 21 ticks | 128 | 25 |
| 77 ticks | 128 | 128 |
| No delay, deliberate sign error | 128 | 128 |

At 21 ticks the second indicator is one tick short of its second revolution. Jitter sometimes pushes the difference inside tolerance. At 77 ticks both repeat exactly. Receipt-time marks always refer to the same instant even when the images do not. Correct exposure timing also cannot detect a simultaneous coordinate sign error. A common time origin is a strong assumption. No real clock, acquisition protocol or physical accuracy was tested.

## Reproduction boundary

The plan was hashed locally before this run, without an external timestamp. IC1 uses seeds 91001–91128 from the pilot generator. [The shared module](../docs/imaging-witness.js) reflects the three template planes and the reference face horizontally and removes an off-center patch **in sample space**. These held-out template variants are not an independently validated 3D object family. The runner uses a separate deterministic draw stream per parent for time, errors and erasures. Both twins share noise and missingness. The same parents recur across all controls. No IC1 training or cutoff fitting occurred.

For each stale side observation the reference depth sign reverses by construction, independent of delay. The synchronized twin uses the opposite true pose. Exact equality is checked on the raw projection and section buffers before the image-only fit is reused. The receipt hashes one copy per pair in ascending seed order. Native bytes here were little-endian Float64. All coordinates are grid units. No estimate of trajectory, clinical performance, treatment benefit or hardware reliability follows.

The [interactive timing page](../docs/index.html#imaging) uses a separate illustration, seed 93001, with zero jitter. All positive delays inject the same depth reversal. The dial slider changes the timing readings, while the observed images stay fixed. The two other diagrams are illustrative equations, separate from both scored studies. Heart mode varies the radius with a fixed reference. Pelvic mode selects among 15 synthetic ellipses with a minimum at the eighth plane. Neither reproduces anatomy or study imagery.

## Replay

Node 24.21.0, arm64, little-endian. From the checkout root run the following. The first command checks the original pilot, exhibit, ledger references, timing controls and full IC1 replay. The last requires local Python Playwright and Chromium.

```sh
node research/imaging-replay.cjs
node research/imaging-clock.cjs | cmp - reports/imaging-clock-receipt.json
python3 audit/imaging_smoke.py
```

The [replay adapter](../research/imaging-replay.cjs) maps the original filenames in memory and verifies outputs instead of writing them. Run it as the entry point. The unchanged [original runner](../research/imaging-run.cjs) and [builder](../research/imaging-build.cjs) depend on those aliases. The [generator](../docs/imaging-phantom.js), [plan](imaging-plan.md), [432 measurements](imaging-poses.csv), [pilot receipt](imaging-pilot.json), [exhibit template](../research/imaging-exhibit.html), [standalone exhibit](../docs/depth.html) and [static illustration](../docs/depth.svg) retain their reviewed bytes. Other Node versions can change the environment fields or compression bytes. The CSV contains 48 calibration rows and four conditions on each of 96 test parents. Columns a and b are Euclidean errors, gap is horizontal disagreement and margin is separation from a competing section fit.

The imported [59 readings](imaging-sources.jsonl) contain bibliographic metadata, reading limits and text fingerprints. IM46 and S009 share a URL. They are not additive study counts. The imported review was adapted for navigation, scope and follow-up. Its original SHA-256 was `9128bd24f11a689c503ca9e001f827108a1b71ff0e0e3602387fa34faa472933`. This integration checked the original 13-file inventory, stable links and the public text descriptions for [IM39](https://pmc.ncbi.nlm.nih.gov/articles/PMC4644157/) and [IM43](https://pmc.ncbi.nlm.nih.gov/articles/PMC9828486/). It did not repeat all upstream readings or confirm model rights. Nothing here distributes third-party images, model weights, original publications or patient files.

**Next comparison.** Hold the clock design fixed, separate jitter from missingness and sample nonperiodic delay patterns. Test whether an independent nonrepeating exposure index can reduce the 77-tick failure. Keep the simultaneous sign error as a control that timing alone cannot solve.
