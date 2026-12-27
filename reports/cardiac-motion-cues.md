# CM1 · Same averages, opposite verdicts

AI Surgery · 27 Dec 2026 ET · [Adult heart](https://pranava0x0.github.io/surgerysi/#cardiothoracic/adult) · [Local plan](cardiac-motion-cues-plan.md) · [Published summaries](cardiac-motion-cues-input.json) · [Bounds and constructed examples](cardiac-motion-cues-receipt.json)

**The volume rule failed.** The conventional reconstruction ordered the two held-out mean volumes as expected, but the conservative bound guaranteed only one of nine comparisons. The calcium-preserving reconstruction reversed the expected direction. Both allow constructed examples in which changing only the pairing changes the majority verdict.

## Physical reference and rights

**CM1-A** · Franka Risch, Florian Schwarz, Thomas Kroencke and Josua A. Decker, [Heart rate sensitivity of virtual non-contrast calcium scores derived from photon counting detector CT data: a phantom study](https://doi.org/10.1007/s11547-024-01773-3), *La radiologia medica* 129, 401–410. Scanned in December 2022, published 6 February 2024. We checked the [publisher article](https://link.springer.com/article/10.1007/s11547-024-01773-3), selected Materials and methods, Results and Discussion, and Tables 3–4 on 27 December 2026 ET.

The apparatus moved a heart model containing an artificial coronary insert. The **programmed rate** supplies an external ordering label. It does not measure actual displacement during image acquisition. There is no independent true-volume label in this comparison. We ask whether image measurements carry a cue to the programmed setting, which could mislead a benchmark intended to measure anatomy. The authors' Discussion summarizes the within-reconstruction rate tests as nonsignificant, although the Results report one conventional 0-versus-80 bpm exception (p = 0.047). That discrepancy does not affect CM1's calculation. Our question concerns the possible ordering of pairs given only summaries.

**CM1-A1** · [Europe PMC article XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10943147/fullTextXML), same work. The open-access license explicitly grants [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) reuse. Tables 3 and 4 carry no separate exclusion for these study measurements. We selected and rescaled the authors' published means and standard deviations, calculated new bounds and created mathematical examples. These numerical adaptations are available on the same terms. No endorsement implied. No source images or individual scan data were used.

A successful replay read 82,918 bytes into memory with a 90,000-byte limit per attempt. XML SHA-256 `d7769252ae27d4ef458d49df7bb11a466b8d27cc49d423b0fb4ebf4bb20ce32c`. Direct table links failed and some XML requests timed out. We inspected the tables rendered from XML and cross-checked a separate transcription against the parser. The first parser attempted an incorrect column offset after removing the rate field and stopped on a format check. The corrected parser matches all 32 summary cells. It never uses the percentage-difference columns.

## What was held out?

Each rate pools three acquisition modes with three repeats per mode. The authors describe nine measurements per comparison group. We use the same iodinated setup throughout, keeping conventional and calcium-preserving virtual non-contrast reconstructions separate. They share scan data. No separate non-iodinated comparison, frame data or mode-level pair map enters the test.

The local [plan](cardiac-motion-cues-plan.md) was hashed before reading the outcome cells. The schema, source hash, study setup and redacted numeric formats were known. All rows were publicly accessible together. The split separates rate settings on one apparatus, with no independent custodian, new phantom, scanner holdout or external timestamp.

1. Use only rest and 60 beats/minute to decide whether higher apparent volume should predict the faster setting. Freeze the same rule separately for each additional cue and reconstruction. Withhold if the two means could coincide under rounding to one decimal place.
2. Compare 80 with 100 beats/minute in the frozen direction. A strict match counts once. A tie does not. The primary rule must order the held-out means robustly, guarantee at least five correct comparisons out of nine, and beat the background-noise guarantee in **both** reconstructions.
3. Background noise is a control for acquisition cues outside the insert. It can vary with scan settings. Heart-region noise and the Agatston score are secondary checks. Neither supplies an independent repeat of the primary study. Reversing the held-out labels tests specificity to the direction.
4. The [input](cardiac-motion-cues-input.json) records each published mean and SD as two integers in tenths. Table 3 provides the Agatston score and apparent volume (mm³). Table 4 supplies heart and background noise (HU). The codes VNCconv and VNCpc refer to the conventional and calcium-preserving reconstructions.

## What the printed summaries guarantee

Take any one-to-one pairing of the nine measurements at each test setting. Let X be the difference for a uniformly selected pair, oriented so that a strictly positive value is correct. Let d be the oriented difference of the printed means minus 0.10, allowing 0.05 rounding on each mean. Let s be the sum of the two printed SDs plus 0.10. This upper-bounds the population SD of X by the triangle inequality even under unknown pairing, for either sample or population SD conventions.

For d > 0, Cauchy–Schwarz gives E[X] ≤ E[X·1(X > 0)] ≤ √(E[X²]·P(X > 0)). Since E[X²] = Var(X) + E[X]², the number of strict successes is at least **ceil(9d² / (d² + s²))**. For nonpositive d we claim zero guaranteed. No independence assumption is needed. The guarantee is a conservative lower bound, not necessarily the smallest attainable count. The nominal sensitivity uses printed centers with no rounding allowance and multiplies the squared SD sum by 8/9 for sample SDs.

| Reconstruction | Cue | Frozen direction | Held-out means | Guaranteed /9 | Nominal /9 | Reversed labels /9 | Constructed pairings /9 |
|---|---|---|---|---:|---:|---:|---|
| Conventional | Volume | Up | Correct | 1 | 2 | 0 | 3 and 8 |
| Conventional | Background noise | Down | Uncertain | 0 | 0 | 0 | 1 and 7 |
| Conventional | Agatston | Up | Correct | 2 | 2 | 0 | 4 and 9 |
| Conventional | Heart noise | Withhold | Unscored | 0 | 0 | 0 | — |
| Calcium-preserving | Volume | Down | Reversed | 0 | 0 | 3 | 0 and 5 |
| Calcium-preserving | Background noise | Down | Reversed | 0 | 0 | 1 | 0 and 5 |
| Calcium-preserving | Agatston | Down | Reversed | 0 | 0 | 2 | 0 and 5 |
| Calcium-preserving | Heart noise | Withhold | Unscored | 0 | 0 | 0 | — |

The primary conventional mean change was positive, with d = 3.4 mm³ and s = 10.1 mm³. Its lower bound beat background by one comparison but fell below five. In the other reconstruction the direction reversed and both lower bounds were zero. Withheld cues get no credit. A zero guarantee does not mean zero observed successes. No observed per-pair success count is available.

## Constructed counterexamples

For the six non-abstaining comparisons we looked for two pairings of the same values with opposite majority decisions. These are existence examples, not recovered measurements.

- Enumerate the 32 sorted length-nine integer patterns z in [−5, 5] with sum zero and sum of squares 32. Each vector mean + SD × z/2 exactly reproduces the reported mean and **sample** SD. Exclude negative constructed measurements.
- Cross every feasible pattern for one setting with every feasible pattern for the other. For each fixed pair of lists, maximize strict wins by matching each eligible higher value to the smallest remaining lower value in the chosen direction. Maximize weak misses in the opposite direction for the minimum. The nested eligible sets make these assignments optimal. A separate subset-based solver verifies the retained extrema.
- Among examples that cross five wins, keep the largest span with deterministic first-tie selection. The [receipt](cardiac-motion-cues-receipt.json) stores constructed values in twentieths and zero-based pairing indices. These extrema apply only to each selected pair of lists. No claim of global sharpness is made.

The exercise permits arbitrary pairings consistent with the reported marginal summaries. It cannot enforce unknown scan-mode membership, voxel discretization, repeat correlations, shared reconstructions or simultaneous consistency across cues. The most useful next source would be **mode-specific paired measurements** with independently logged acquisition IDs and motion phase. They would distinguish actual ordering from the range of possibilities left open here. There is no patient, clinical or device assessment.

## Replay

Use Python 3.9 or later with the standard library. The first command verifies the pinned plan, code, inputs and result together. The tests include a perfect-separation control, exhaustive small assignments with ties, and independent checks of every example’s moments and extrema. Only the third command accesses the network.

```sh
python3 -B research/cardiac_motion_cues.py
python3 -B research/test_cardiac_motion_cues.py
python3 -B research/cardiac_motion_cues.py --source
```

[Calculator and source adapter](../research/cardiac_motion_cues.py) · [Regression tests](../research/test_cardiac_motion_cues.py)
