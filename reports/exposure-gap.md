# RP4 · Can matching timestamps be wrong?

AI Surgery Imaging Lab · 27 Dec 2026 · [Open Rings](https://pranava0x0.github.io/surgerysi/#imaging/rings) · [Plan and amendment](exposure-gap-plan.md) · [Numerical receipt](exposure-gap-receipt.json)

**The primary hypothesis failed.** A fine exposure counter plus the frozen learned reader correctly accepted 252 of 288 valid movies, withheld 36 and rejected every timing fault. It also accepted 29 of 288 movies containing an unrelated rim. The maximum was 14. The counter can establish capture correspondence under the simulator assumptions. It cannot establish what was captured.

The most revealing comparison used the same parent twice. The reader had to accept the synchronized movie with the exact pose and refuse a one-slot slip. Learned alone succeeded on 14/288 parents. Adding fine capture IDs raised this to 252/288, a gain of **82.64 percentage points** (paired 95% interval 78.82–86.11). The separate content gate prevented a pass.

## Which failures are visible?

[RP3](ring-sync.md) tested whole-cycle shifts. This study changes a single sample, drops exposures without wraparound and separates capture metadata from arrival order. A simulated common counter gives each exposure a unique half-tick index within a stream. The ledger exists before selection or padding. A copied frame carries the original index. The witness gets only two lists and requires complete, pairwise equal, strictly increasing indices. It knows neither the expected schedule nor the spatial truth.

| Challenge | Echo ticks | Reference ticks | Interpretation |
|---|---|---|---|
| Valid shared gap | 0 1 2 4 5 6 | 0 1 2 4 5 6 | Missing tick 3 in both streams is allowed |
| One-slot slip | 0 1 3 4 5 6 | Same as valid | Third slot differs, order preserved |
| Half tick | 0 1 2.5 4 5 6 | Same as valid | Rounding down erases the difference |
| Echo padding | 0 1 1 4 5 6 | Same as valid | Reused exposure |
| Both padded | 0 1 1 4 5 6 | 0 1 1 4 5 6 | Equal lists fail strict increase |
| Lost exposure | 0 1 2 5 6 7 | Same as valid | Three displaced slots |
| Donor | Same as valid | Same as valid | One independently generated rim at the correct times |
| Contiguous control | 0 1 2 3 4 5 | 0 1 2 3 4 5 | Valid without gaps |

**Impossible by construction.** In a separate constant-pixel replay each sensor repeats its own first image. The valid, one-slot and half-tick movies have identical pixel bytes. With a missing third echo stamp or arrival indices, the complete observations also coincide. With rounded stamps, the half-tick and valid twins coincide. No deterministic reader can answer one and reject its identical twin. The learned image policy accepted the same 227/288 movies in all three constant-pixel conditions. The fine witness separated their timing because the source counters differed.

**Statistical evidence only.** The main generator adds fresh noise at every actual exposure, including at zero motion. A low-amplitude mismatch may be difficult even when arrays differ. With both amplitudes zero, exchanging one independent noisy sample for another distinct instant leaves the image distribution unchanged. Padding is different because a repeated sample can reproduce its noise. No claim of synchronized time follows merely from good image agreement.

## Independent design

The [generator](../research/exposure_gap.py) uses original abstract annular patterns and the nominal RP3 mixing equations. Irregular variation around a rim and a localized excursion followed by a pause are motivated by different motion questions in cardiac and pelvic imaging. These are signal models without anatomical or patient measurements. No real footage or external data was needed.

* Calibration used 144 whole parents with smooth and ridge profiles. Test used 288 new whole parents with arcs and raised-cosine caps. A separate donor accompanied each. Hash checks covered 864 distinct source movies. Separate parent, donor and pose streams are pinned in the script. Practice uses another seed.
* Two motion regimes cross amplitudes 0, 0.25 and 0.85 independently on the two rings. Each of the 18 cells has eight calibration and 16 test parents. Every challenge reuses the same parent's clock, noise, assignment, direction and offset magnitude 7 or 8. Challenges are paired interventions, never extra independent parents.
* The frozen RP3 logistic model and analytical consistency policy both score the same spatial proposal using the same six paired slots. The analytical reader checks rival timing and spatial fits. The new local check takes the worst reconstructed field RMS disagreement over all rings and slots, after applying the proposed pose. The spatial reader uses the RP3 paired correlation margin alone. The witness can veto a proposed answer but cannot repair it.
* No model was refit. The prospective cutoffs were the valid calibration 25th percentiles, strict greater-than. Negative outcomes did not set them. The archived RP3 cutoffs were replayed separately. The local protocol was hashed before generation, with no independent timestamp. Its pre-generation amendment resolved an ambiguous five-slot example by using a lost tick 4 and continuing through 7. Adding the display export changed only the script digest in the receipt.

## Prospective results

The planned gates required at least 65% valid coverage, at most 5% errors among valid answers, and at most 5% calls on **each** timing fault and the donor. The primary learned-plus-fine reader also had to improve the paired slip endpoint by at least 20 points with a positive lower interval bound. We resampled entire parents within each cell 4,000 times, conditional on one frozen fit.

Each column below counts answers out of 288. Every accepted valid pose was correct. Negative columns count false calls. No prospective policy met all gates.

| Policy | Valid | Slip | Half | Pad | Both | Lost | Donor |
|---|---:|---:|---:|---:|---:|---:|---:|
| Learned | 252 | 245 | 250 | 235 | 244 | 227 | 29 |
| Analytical timing | 230 | 221 | 223 | 220 | 217 | 197 | 130 |
| Local RMS | 223 | 108 | 154 | 122 | 229 | 112 | 0 |
| Spatial | 264 | 266 | 265 | 266 | 262 | 266 | 27 |
| Fine + learned | 252 | 0 | 0 | 0 | 0 | 0 | 29 |
| Fine + spatial | 264 | 0 | 0 | 0 | 0 | 0 | 27 |
| Rounded + spatial | 264 | 0 | 265 | 0 | 0 | 0 | 27 |
| Missing + spatial | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Missing + learned fallback | 252 | 245 | 250 | 235 | 244 | 0 | 29 |
| Arrival + spatial | 264 | 266 | 265 | 266 | 262 | 266 | 27 |

The witness alone accepted every valid and donor movie and no timing faults. Its perfect timing separation follows from the exact common counter assumption. Missing mode removes the third echo stamp on every trial, so strict checking loses all coverage and selective error is undefined. Fallback waives that pair's metadata comparison while retaining all image slots and checking remaining stamps. Arrival numbers replace source evidence entirely.

At the untouched RP3 cutoffs the learned reader accepted only 33 valid movies and 19 slips. The analytical reader accepted 74 valid movies and 64 slips. Recalibration raised coverage, with substantial false calls. On contiguous valid controls the recalibrated learned reader accepted 250/288 and the local reader 226/288, all correct.

## Equal coverage is descriptive

To compare rejection at exactly 216/288 valid answers, each policy ranks eligible synchronized test movies. Ties use parent order. The resulting score and index boundary stays fixed across every paired negative. These policies can select different parents. The boundary uses test membership, so it cannot establish a prospective pass.

| At 75% coverage | Slip | Half | Pad | Both | Lost | Donor |
|---|---:|---:|---:|---:|---:|---:|
| Learned | 200 | 216 | 196 | 206 | 181 | 13 |
| Analytical timing | 204 | 215 | 210 | 205 | 182 | 114 |
| Local RMS | 103 | 147 | 119 | 223 | 104 | 0 |
| Spatial or arrival + spatial | 205 | 206 | 205 | 211 | 203 | 7 |
| Fine + learned | 0 | 0 | 0 | 0 | 0 | 13 |
| Fine + spatial | 0 | 0 | 0 | 0 | 0 | 7 |
| Rounded + spatial | 0 | 206 | 0 | 0 | 0 | 7 |
| Missing + learned fallback | 200 | 216 | 196 | 206 | 0 | 13 |

All 216 accepted valid poses were correct for every listed reader. Strict missing mode was ineligible for this comparison. There was no substitution of another threshold.

## Motion matters

At the prospective cutoffs the local check achieved paired slip success on 64/144 irregular and 55/144 excursion parents. Learned alone achieved 0/144 and 14/144, respectively. With both amplitudes high, local succeeded on 26/32 and learned on 0/32. With both zero, local succeeded on 0/32 and learned on 1/32. These small descriptive cells do not establish a motion threshold. The receipt includes the full amplitude grid.

A fresh experiment could prospectively combine the local content check with a capture witness, then withhold new motion laws and introduce clock drift or reused counter values. The current results motivate that combination. It was not a prespecified reader here.

## Replay

Python 3.12.16 and NumPy 2.3.5. Initial CPU evaluation took 1.57 seconds elapsed and about 129 MiB peak resident memory. Different numerical libraries can change byte identity. [Regression tests](../research/test_exposure_gap.py) · [Browser test](../audit/exposure_gap_smoke.py).

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 research/exposure_gap.py | cmp - reports/exposure-gap-receipt.json
python3 research/exposure_gap.py --demo | cmp - docs/exposure-data.js
python3 -m unittest discover -s research -p test_exposure_gap.py
python3 audit/exposure_gap_smoke.py
```

The last check needs local Playwright and Chromium. In Rings open **Can matching timestamps be wrong?** Each strip shows one reconstructed channel of the first practice rim in the simulator's common coordinates. The browser checks stamps directly and uses the selected fault to label false passes. It does not run an image model. Holding pixels still changes the displayed practice strips only.
