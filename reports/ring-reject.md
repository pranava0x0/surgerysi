# RP2 · What does saying “unknown” cost?

AI Surgery Imaging Lab · 27 Dec 2026 · [Rings results](https://pranava0x0.github.io/surgerysi/#imaging/rings) · [Frozen plan](ring-reject-plan.md) · [Full receipt](ring-reject-receipt.json)

**No reader met all the requirements.** With the original sensor equations, the learned rejection head answered 164 of 320 valid pairs (51.25%). Two answers were wrong. It rejected all unrelated and half-matched pairs, and accepted five offsets beyond the allowed range. The analytical rule recovered 121 more correct valid answers but let 55 half-matches through.

These are original synthetic measurements of abstract rims. The experiment tests correspondence, rejection and the dependence on supplied sensor information. It contains no patient images or physical sensor measurements.

## What changed from RP1

[RP1](ring-pose.md) searched 68 allowed permutations, directions and offsets. Its gap between the two best scores could be large even when no allowed answer was correct. RP2 retains the same answer space and the same four observed strips per parent. It scores 92 additional **forbidden** possibilities to find evidence against the proposed answer.

For each sector, least squares estimates two signal coefficients and two nuisance coefficients from eight radial measurements. This requires the nominal sensor mixing equations and known background directions. The reader discards the nuisance coefficients, centers each ring over angle and normalizes its energy. Mean correlation across two proposed ring matches selects the best allowed pose. The RP2 policies share this proposal. Any tie within 10⁻⁹ withholds.

The learned head maps ten features through 12 tanh units and a sigmoid (145 parameters). Inputs include the two rings' agreement, the strongest forbidden peak, the rival assignment and how much each ring loses by accepting the common pose. The [implementation](../research/ring_reject.py) lists the exact feature order. Training rewards **a correct, in-range proposal**. Even on a valid pair, an incorrectly proposed pose gets target zero. There is no alternative-pose correction stage.

The network trained for 30 epochs with Adam, batch 64 and step 0.01. Ordinary examples have the same total weight as the three pooled negative groups. Standardization uses training data only. The same initialization and a separate fit with shuffled target-weight pairs control for training. The robust rule takes the smaller of the weaker ring's correlation and four times the lead over all rivals. The local rule ignores forbidden rivals. The margin rule uses the RP1 formula on reconstructed signals. RP1 itself uses its original weights and cutoff on these **fresh** inputs, without access to the sensor description.

## Splitting and decisions

| Partition | Per group | Total decisions | Shapes | Outside offset magnitude |
|---|---:|---:|---|---|
| Fit | 512 | 2,048 | Smooth bumps | 12–18 |
| Calibration | 192 | 768 | Smooth bumps | 12–18 |
| Test per sensor | 320 | 1,280 | 160 ridges and 160 arcs per group | 9–10 |

The four groups use disjoint parents. Ordinary uses the same pair in both sensors. Unrelated replaces both echoes with a fresh donor's pair. Partial replaces one randomly selected echo. Outside preserves identity but places the true offset beyond ±8. A valid output must give the exact permutation, direction and offset for **both** rings. Preserving one correct rim is insufficient.

Base, donor and pose streams are separate. Hash checks found 24,576 unique original strips including unused donor views. The four sensor conditions reuse the same underlying test parents and noise, so they are paired comparisons. Reflected twins and averaged echoes are additional replays of ordinary parents. Their joint answers are ambiguous by construction.

Each new rule requires a score strictly above the maximum of four calibration quantiles, the ordinary 20th percentile and each negative group's 95th percentile. This design can sacrifice coverage. For Learned, ordinary set the cutoff at 0.65218. Negative quantiles ranged from 0.01091 to 0.03802. Calibration already showed a problem. The network answered 153/192 ordinary pairs with 22 errors (14.38%), though it refused every negative. The locked rule stayed unchanged. For Robust, partial negatives set the cutoff at 0.13889. Comparing policies includes differences in their cutoffs.

The gates require ≥70% ordinary coverage, ≤5% error among ordinary calls, ≤5% calls in **each** invalid group, and zero calls on both exact ambiguities. Passing transfer requires passing all four sensor conditions. Test outcomes were never used to set the frozen thresholds. The hash records a local plan without independent timing attestation.

## Original sensor test

Each count column covers 320 opportunities. Misses include both wrong answers and withheld valid pairs. False calls in each negative group must be ≤16.

| Reader | Valid calls | Wrong | Withheld | Misses | Unrelated | Partial | Outside |
|---|---:|---:|---:|---:|---:|---:|---:|
| Learned | 164 | 2 | 156 | 158 | 0 | 0 | 5 |
| Robust | 283 | 0 | 37 | 37 | 28 | 55 | 1 |
| Local only | 244 | 0 | 76 | 76 | 5 | 11 | 252 |
| Margin | 201 | 0 | 119 | 119 | 4 | 61 | 254 |
| Untrained | 0 | 0 | 320 | 320 | 0 | 0 | 0 |
| Shuffled | 3 | 1 | 317 | 318 | 0 | 1 | 1 |
| Archived RP1 | 318 | 0 | 2 | 2 | 158 | 228 | 289 |

The shared analytical proposal was exact on 313/320 ordinary pairs before rejection. Learned withheld **151 correct proposals**. Its error among answers was 2/164 (1.22%). Zero calls make selective error undefined. All policies withheld on both exact ambiguities across all sensors.

Learned minus Robust in correct ordinary calls per parent was −37.81 percentage points (95% paired interval −42.81 to −32.81). For false calls the differences were −8.75 points unrelated (−11.88 to −5.94), −17.19 partial (−21.25 to −13.13) and +1.25 outside (−0.31 to +2.81). Intervals use 4,000 whole-parent resamples within shape family and condition on one fit. These estimates do not establish transfer to other generators.

## Sensor changes and confidence

The gain condition changes individual band responses without updating the inverse. The new sensor permutes the signal patterns differently in each sensor while preserving the nuisance directions. Updated and stale use byte-identical remixed inputs with different supplied equations. The [receipt](ring-reject-receipt.json) includes all four corresponding observation hashes for each condition.

| Learned | Forced exact | Calls | Wrong | Misses | Unrelated | Partial | Outside | Ordinary Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 313 | 164 | 2 | 158 | 0 | 0 | 5 | 0.30172 |
| Gain drift | 273 | 4 | 0 | 316 | 0 | 0 | 0 | 0.73218 |
| New, updated | 320 | 202 | 0 | 118 | 0 | 2 | 8 | 0.21881 |
| New, stale | 0 | 0 | 0 | 320 | 0 | 0 | 0 | 0.00004 |

Gain drift left 273 recoverable proposals, yet Learned accepted only four. Stale equations destroyed the proposals themselves. Restoring the right equations recovered 320/320 before rejection. This is conditional on supplying the correct sensor model. It does not demonstrate automatic sensor adaptation.

Brier scores compare the raw sigmoid output with the exact-valid-proposal indicator before thresholding. The ordinary mean score moved from 0.821 in calibration to 0.586 on original test, 0.074 under gain drift, 0.699 updated and 0.002 stale. The near-zero stale Brier score reflects correctly predicting universal proposal failure. There were no correct outputs. On original test the ordinary Brier scores for untrained and shuffled heads were 0.6413 and 0.4623. Full per-group scores, medians and paired intervals accompany the receipt.

## What matching coverage reveals

Rank ordinary test pairs by score and take the top 256 non-tied proposals. Apply that last selected score inclusively to each independent negative group. **This is retrospective.** It uses knowledge of which test pairs are valid. It cannot replace a calibration-only decision rule.

| Original sensors at 80% | Wrong / 256 | Unrelated / 320 | Partial / 320 | Outside / 320 |
|---|---:|---:|---:|---:|
| Learned | 7 | 0 | 1 | 132 |
| Robust | 0 | 9 | 14 | 0 |
| RP1 | 0 | 16 | 80 | 248 |

At equal ordinary coverage the analytical rule separated near-boundary offsets much better. Its retrospective counts would satisfy the numerical limits, but its frozen cutoff failed. A useful next test would prospectively calibrate on independently generated near-boundary offsets and mixed shape families, then hold out a different response matrix. Compare the simple analytical rule first. Keep proposal errors separate from rejection errors.

## Replay

Python 3.12.16 and NumPy 2.3.5 on the Mini. The first full CPU run took 1.63 seconds with about 222 MiB peak resident memory. Adding the chart export changed only the script digest in the receipt. [Fitted parameters](ring-reject-weights.js) · [Regression tests](../research/test_ring_reject.py) · [Offline chart check](../audit/ring_reject_smoke.py).

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 research/ring_reject.py | cmp - reports/ring-reject-receipt.json
python3 research/ring_reject.py --weights | cmp - reports/ring-reject-weights.js
python3 research/ring_reject.py --chart | cmp - docs/reject-data.js
python3 -m unittest discover -s research -p 'test_ring*.py'
python3 audit/ring_reject_smoke.py
```

The browser check requires Playwright and local Chromium. The new chart in Rings reads recorded aggregate outcomes. The interactive rim renderer above it still runs the original RP1 readers. No foundation model, patient data or physical equipment was used.
