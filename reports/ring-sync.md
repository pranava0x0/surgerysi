# RP3 · Can a moving rim reveal a delay?

AI Surgery Imaging Lab · 27 Dec 2026 · [Open Rings](https://pranava0x0.github.io/surgerysi/#imaging/rings) · [Local protocol](ring-sync-plan.md) · [Results and fitted coefficients](ring-sync-receipt.json)

**The primary hypothesis failed.** The analytical timing rule answered 239 of 240 valid movies correctly and refused every one-tick delay with the original sensors. But it accepted 13 of 240 pairs with one unrelated ring. The limit was 12. With the new sensors and correct equations it accepted 16 such pairs.

The prespecified secondary logistic reader met all the numerical gates in both correctly described conditions. With stale sensor equations, it withheld all 240 valid movies. This experiment isolates synchronization in original geometric data. It provides no evidence of clinical performance or real sensor reliability.

## Same frames, different timing

[RP2](ring-reject.md) tested single views. Here each independent parent supplies two rings observed by two sensors for six ticks. A circular rim undergoing periodic change motivates the abstraction. Two interior fields vary sinusoidally across the rim. The ring support and sensor pose stay fixed. Each sensor has a separate static background and independent frame noise. No anatomy, patient footage or external dataset enters the generator.

A valid answer must recover the ring assignment, orientation and integer sector offset exactly. The two streams must be synchronous. A one-tick advance or delay of the whole echo stream makes an answer invalid, even if the spatial pose remains clear. The shift is cyclic, so every input frame still occurs exactly once.

The mean reader sees the same average strips before and after that shift. If it answers a synchronized pair, it must answer its delayed twin too. This makes the timing question testable without changing the amount of signal, noise or media.

## Prospective design

| Partition | Parents per independent group | Independent parents | Spatial profiles |
|---|---:|---:|---|
| Fit | 256 | 1,024 | Smooth bumps, ridges |
| Calibration | 160 | 640 | Smooth bumps, ridges |
| Test | 240 | 960 | Flat arcs, raised-cosine caps |

Each partition has four disjoint parent groups. Valid pairs use offset magnitude 7 or 8. Outside pairs use 9 or 10, one or two sectors beyond the allowed range. Partial pairs replace one echo ring with an independent donor. Unrelated pairs replace both. The donor groups use valid offset magnitudes. All four groups have independent pose streams. The fifth condition, delay, reuses valid parents. Whole-parent analysis keeps those twins together.

The source check found 3,936 unique original movies including donor sources. Each test movie was replayed with a different fixed permutation of the radial responses for each sensor. Updated and stale analyses received byte-identical remixed inputs. Only the supplied response equations changed. Neither the paired renditions nor the controls add independent test parents.

The [protocol](ring-sync-plan.md) was hashed locally before fitting. Timing has no external attestation. Only the practice export was added after evaluation. The numerical receipt was compared before and after that addition and only the script digest changed. No threshold or weight was retuned.

## Readers and thresholds

All readers receive the same six ticks and nominal sensor descriptions. Least squares removes the two known background directions and estimates two field channels at each of 40 sectors. The spatial search scores 160 assignments, directions and offsets. Only 68 poses within ±8 sectors are eligible. Tied admissible peaks within 10⁻⁹ withhold. Spatial confidence is the smaller of the weaker ring's correlation and four times the best pose's lead over any spatial competitor.

* **Frame mean** averages each sensor's six frames before spatial comparison.
* **Paired frames** averages per-tick correlations for each spatial pose. This uses simultaneous pairs but has no explicit rival timing.
* **Analytical timing** reuses that pose, subtracts each ring's temporal mean and compares the residual movies over all six cyclic lags. Confidence is limited by spatial confidence, the weaker ring's synchronous motion correlation and twice the synchronous lead over the best nonzero lag. Alternative lags can block an answer. They never repair timing.
* **Learned timing** uses a logistic regression with nine features and one intercept. It sees spatial scores, cross-ring and temporal agreement, and rival peaks. The target is an exact valid proposal. It gets no pose label, clock, sensor family or validity flag at inference. Fit-only standardization and full-batch weighted cross entropy give valid and pooled invalid groups equal total weight. A control permutes training targets and weights together.

Each method answers strictly above its own maximum of the valid calibration 10th percentile and the four invalid calibration 97.5th percentiles. For the mean and paired readers, delayed samples set the cutoff. Partial replacements set the analytical timing cutoff (0.10437). Valid movies set the logistic cutoff (0.94083). These scores are not interchangeable probabilities.

The simultaneous gates were ≥75% valid coverage, ≤5% errors among answered valid movies, and ≤5% calls in **each** invalid group. The primary rule also needed at least 20 percentage points more correct valid calls than frame averaging, with positive lower paired bounds on original and updated sensors. Stale equations were a separate stress test.

## Original sensor results

Each column covers 240 opportunities. Wrong counts exclude abstentions. Each of the last four columns counts invalid answers.

| Reader | Valid calls | Wrong | Withheld | Outside | Partial | Unrelated | Delay |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frame mean | 119 | 0 | 121 | 0 | 0 | 0 | 119 |
| Paired frames | 125 | 0 | 115 | 0 | 0 | 0 | 118 |
| Analytical timing | 239 | 0 | 1 | 0 | 13 | 2 | 0 |
| Learned timing | 235 | 0 | 5 | 0 | 0 | 0 | 0 |
| Shuffled targets | 0 | 0 | 240 | 42 | 0 | 2 | 0 |

All 240 valid spatial proposals were already correct before thresholding. The difference here is selective rejection. At magnitude 8, learned timing answered 111/113 and analytical timing 112/113. Both refused all 131 outside cases at magnitude 9. The logistic score median fell from 0.986 on valid movies to 0.061 on delayed twins.

A stricter paired endpoint requires a correct answer on the synchronized movie **and** a refusal on its delayed twin. Frame mean achieved 0/240, paired frames 7/240, analytical timing 239/240 and learned timing 235/240. A simultaneous average by itself was insufficient.

## Sensor transfer

| Equations and reader | Valid calls | Wrong | Withheld | Outside | Partial | Unrelated | Delay |
|---|---:|---:|---:|---:|---:|---:|---:|
| Updated · frame mean | 121 | 0 | 119 | 0 | 0 | 0 | 121 |
| Updated · paired frames | 152 | 0 | 88 | 0 | 0 | 0 | 123 |
| Updated · analytical timing | 240 | 0 | 0 | 0 | 16 | 2 | 0 |
| Updated · learned timing | 240 | 0 | 0 | 0 | 0 | 0 | 0 |
| Stale · analytical timing | 83 | 2 | 157 | 1 | 1 | 0 | 0 |
| Stale · learned timing | 0 | 0 | 240 | 0 | 0 | 0 | 0 |

With stale equations 197/240 paired proposals were correct before rejection. The learned reader discarded them all, so selective error is undefined. Its valid-group Brier score for exact proposals rose from 0.00054 on original sensors to 0.63139 with stale equations. The updated condition gives readers the correct response equations. It does not demonstrate automatic sensor adaptation.

The analytical reader gained 50.00 percentage points in correct valid calls over frame mean on original sensors (95% interval 48.33–51.67) and 49.58 on updated sensors (48.75–50.00). Its partial-pair failures still invalidate the joint hypothesis. Learned minus analytical correct calls were −1.67 points on original sensors (−3.75 to 0.00) and zero on updated sensors. Intervals resample 120 parents per family 4,000 times, conditional on this fit. The secondary result warrants independent replication. Zero observed errors give no guarantee on new movies.

## What the controls rule out

* Circularly shifting both streams together changed no accept/reject decision for any reader. The blind reader gave exactly equal confidence on every valid and delayed twin.
* Repeating the first exposure six times made the delayed and aligned movies byte-identical. On original sensors, mean and paired readers called 103 and 130 of these, respectively. Every call also accepted its delayed copy. Both timing readers withheld all 240. With no variation, correct timing is unidentifiable from these pixels.
* This generator has a clean, regular cycle, fixed geometry, fixed background and no partial sampling. The cyclic mismatch is a constructed negative. Distinguishing one-tick errors here cannot establish timing recovery on irregular motion, low activity or unsynchronized real acquisition.

The next useful falsification would vary the amount of independent motion in each rim and introduce noncyclic missing exposures. Reserve new motion laws and compare motion-based refusal with an independent exposure index, keeping the no-motion ambiguity separate.

## Reproduce

[Experiment](../research/ring_sync.py) · [Tests](../research/test_ring_sync.py) · [Browser check](../audit/ring_sync_smoke.py). Python 3.12.16 and NumPy 2.3.5. The first CPU evaluation took 3.81 seconds elapsed and about 81 MiB peak resident memory. Floating-point libraries can affect byte replay.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 research/ring_sync.py | cmp - reports/ring-sync-receipt.json
python3 research/ring_sync.py --demo | cmp - docs/sync-data.js
python3 -m unittest discover -s research -p 'test_ring*.py'
python3 audit/ring_sync_smoke.py
```

The offline browser check requires Playwright and Chromium. In Rings, open **Can a moving rim reveal a delay?** The display uses one separate practice movie (seed 14400000). It shows one reconstructed field of the first rim in common spatial coordinates. Frame numbers are display annotations. The recorded decisions use both rings and the transformed echo input. The interactive visual does not perform new inference.
