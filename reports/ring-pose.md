# RP1 · Can one rotation explain both rings?

AI Surgery Imaging Lab · 27 Dec 2026 · [Interactive rings](https://pranava0x0.github.io/surgerysi/#imaging/rings) · [Local protocol](ring-pose-plan.md) · [Numerical receipt](ring-pose-receipt.json)

A shared transformation solved the ordinary matching problem on new synthetic shapes. The harder problem was deciding whether a match even existed. The learned reader gave **315 correct answers and five abstentions** on 320 in-range pairs. It also accepted **146 of 320 unrelated pairs**. A high score relative to the other possible poses gave little protection against missing alternatives.

## What changed

In [EE2](internal-echo.md) each candidate could choose its own direction and the reader could not model displacement. RP1 uses a new sensor model, new arrays and two references. A valve rim inspires the closed coordinate. All measurements are original synthetic patterns without anatomy or medical imaging physics.

Each parent contains two rings. Each ring has two independent angular signals. The two sensors apply different fixed 2 × 8 mixing matrices at each of 40 sectors. They add independent smooth background fields, pixel noise, clipping and quantization. A reader gets the resulting four 40 × 8 strips. No label or true transformation enters inference. The second sensor may interchange the rings. It maps sector x to (d x + s) modulo 40 on **both** rings. One answer has to recover the swap bit, direction d and integer offset s exactly. There is no partial credit.

| Partition | Pairs | Geometry | Absolute true offset |
|---|---:|---|---|
| Fit | 768 | Smooth bumps | 0–4 |
| Calibration | 192 | Smooth bumps | 0–4 |
| Test | 320 | 160 ridges and 160 flat arcs | 5–8 |
| Interactive practice | 8 | Ridges and arcs | 5–8 initially |
| Unrelated donors | 320 | Family matched to test | Test transform applied |

Object seeds and transformation seeds are separate. Direction, swap and shift are drawn independently of signal generation. The five partitions contain 6,432 distinct base strips by SHA-256, including unused donor references. The search always covers 68 possibilities (two permutations × two directions × 17 offsets). Test offsets occur as competing **negatives** in training but never as training targets. Exact cyclic motion and the sensor equations are shared across partitions. This is a test of shape and offset transfer within one generator. EE2 used a different observation budget, so its scores cannot measure the improvement here.

## What was learned

The model fits two 8 × 4 projections, **64 parameters** in total, from complete pose labels. It centers each radial bin over angles, projects each sector into four channels, then normalizes each ring to unit length. Each pose gets the mean cosine score over the two proposed matches. The training loss uses a 68-way softmax with inverse temperature 24. Adam ran 16 epochs of 24 updates each. Mean batch loss fell from 3.918 to 0.600. Evaluation uses weights rounded to nine decimals.

The model learns the cross-sensor features. The circular search and shared-motion constraint are supplied. The known inverse uses the pseudoinverse of each noiseless mixing matrix. It does not know the nuisance fields. Phase correlation uses the same inverse, normalizes each cross-spectrum by magnitude, drops DC and averages the two channels. A radial baseline subtracts the outer four bins from the inner four. First-only uses the learned features with just one reference contributing to the score. The other readers use both references. The blank control sets all scores equal.

Each reader ranks its 68 scores. Evidence is the smaller of the top score and three times its margin over the next best. A margin ≤ 10⁻⁹ always withholds. Each cutoff is the 20th percentile of that reader's calibration evidence. No nulls entered calibration. The additional top-256 comparison ranks ordinary test confidence alone, breaking boundary ties by parent order. This retrospective coverage match cannot set a prospective threshold.

## Ordinary test

All rows have 320 independent parent opportunities. Errors count incomplete or wrong poses among calls. Forced results take the first maximum, including the arbitrary default on blank input.

| Reader | Calls | Wrong / calls | Forced exact | Errors at 256 calls |
|---|---:|---:|---:|---:|
| Learned | 315 | 0 / 315 | 319 | 0 |
| Known inverse | 315 | 5 / 315 | 312 | 0 |
| Inverse + phase | 303 | 28 / 303 | 281 | 10 |
| First reference only | 311 | 4 / 311 | 311 | 0 |
| Radial contrast | 260 | 244 / 260 | 18 | 240 |
| Raw bins | 258 | 255 / 258 | 3 | 253 |
| Random maps | 251 | 251 / 251 | 0 | 256 |
| Blank | 0 | Undefined | 6 | Unavailable |

The learned reader answered 155/160 ridge pairs and 160/160 arc pairs. Its only forced error missed the offset. Ordinary coverage of 98.44% and zero observed selective error passed the 70% and 10% gates. At 80% matched coverage it beat radial contrast by 93.75 percentage points of error, exceeding the required ten. The random maps often correlated in the wrong direction. They are one random draw, not a uniform guess distribution.

**Superiority to the known inverse was unproven.** At frozen cutoffs, learned minus inverse correct calls per parent was +1.56 percentage points (paired 95% interval 0.00 to +3.44). Against radial contrast it was +93.44 points (+90.63 to +95.94). The intervals resample 160 whole parents per family 4,000 times, conditional on this fit. The inverse interval includes zero and matched errors tied. First-only also tied at 256 calls. This result does not establish that a second reference is essential.

## Rejection failed

Each column reuses all 320 test parents under a separate intervention. Entries count **calls**. The first two interventions make the full answer ambiguous. The last two leave no valid answer in the search.

| Reader | Averaged echoes | Reflected twins | Outside ±8 | Unrelated echoes |
|---|---:|---:|---:|---:|
| Learned | 0 | 0 | 180 | 146 |
| Known inverse | 0 | 0 | 211 | 201 |
| Inverse + phase | 0 | 0 | 230 | 222 |
| First reference only | 0 | 2 | 265 | 237 |
| Radial contrast | 0 | 0 | 257 | 264 |
| Raw bins | 0 | 0 | 253 | 249 |
| Random maps | 0 | 0 | 232 | 243 |
| Blank | 0 | 0 | 0 | 0 |

Averaging both echoes removes the assignment. Reflecting object 1 into object 2 in each sensor makes swapping and reversing direction observationally equivalent at the true shift. This symmetry is engineered. A first-reference-only score can peak elsewhere because it drops the other constraint. Zero calls imply undefined selective error.

Offsets of magnitude 12–15 can still produce a unique local winner. An unrelated echo pair can as well. The learned reader's false-call rates were **56.25% and 45.63%**, both far over 5%. The cutoffs separate close rivals better than they detect missing matches. A useful next test would fit a separate no-match alternative with independent donor and out-of-range development pairs, then lock it before testing new sensor matrices and near-boundary shifts. Require acceptable coverage as well as rejection.

## Replay and limits

The plan was hashed locally before training. Timing is self-reported. No post-test selection or threshold adjustment. [Trainer](../research/ring_pose.py) · [Tests](../research/test_ring_pose.py) · [Browser inference](../docs/ring.js) · [Browser check](../audit/ring_pose_smoke.py).

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 research/ring_pose.py | cmp - reports/ring-pose-receipt.json
python3 research/ring_pose.py --demo | cmp - docs/ring-weights.js
python3 -m unittest discover -s research -p test_ring_pose.py
python3 audit/ring_pose_smoke.py "$(command -v python3)"
```

Recorded with Python 3.12.16 and NumPy 2.3.5. Initial fit, controls and export took 2.86 seconds elapsed with about 303 MiB peak resident memory. Numerical libraries can affect hashes. Browser testing requires local Chromium and Playwright. Pass a separate NumPy Python as its argument if needed.

The browser runs inference on eight practice parents. Pair 7 opens to illustrate a phase error. The unrelated toggle uses another same-family practice pair and the outside preset uses ±13. Neither supplies evaluation results. The analytical reader's exported inverse is rounded to 12 decimals. The test receipt uses full precision. There are no patient data, foundation weights, real sensor captures or clinical claims.
