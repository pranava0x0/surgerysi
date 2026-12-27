# BT1 · Does the part 0 tracking winner transfer?

AI Surgery · 27 Dec 2026 ET · [Thoracic guide](https://pranava0x0.github.io/surgerysi/#cardiothoracic/thorax) · [Locked plan](bronchoscopy-transfer-plan.md) · [Aggregate results](bronchoscopy-transfer-receipt.json)

**Choosing the winner on part 0 added 1.544 mm of mean trajectory error** on the remaining parts compared with choosing from six other series. It lost in five of seven series, tied once and won once. Letting the selector see the scoring parts instead produced an apparent 1.644 mm advantage. The latter comparison deliberately leaks the answers.

This is a reanalysis of published visual odometry scores from a physical airway training model. Bronchoscopy is an adjacent thoracic task. These data do not evaluate VATS, surgical outcomes, independent camera-only tracking or a new model run.

## Source chain and reference dependence

- **BT1-A · Acquisition.** J. Deng, P. Li, K. Dhaliwal, C. X. Lu and M. Khadem, [IROS 2023, pp. 6557–6564](https://doi.org/10.1109/IROS55552.2023.10342034). Selected text from the University of Edinburgh [author manuscript, PDF pp. 4–5](https://www.pure.ed.ac.uk/ws/files/368239029/Feature_based_Visual_Odometry_DENG_DOA21062023_AFV_CC_BY.pdf#page=4), checked 27 Dec 2026. The authors describe a Koken lung model, a probe-mounted NDI Aurora electromagnetic sensor, camera-to-sensor calibration and two motion difficulty levels. We used no original paper result cells.
- **BT1-B · Published rerun.** University of Edinburgh SIRG Lab, [unified benchmark](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/tree/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34), pinned and checked 27 Dec 2026. The rerun date is unverified. Its [dataset mapping](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/README.md#L38-L44) and [loader](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/bronchovo/datasets.py#L67) label the stable series as phantom. The [summary generator](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/scripts/make_figures.py#L244-L250) saves one absolute trajectory error (ATE) per method and part. Only this rerun supplies BT1 outcomes.
- **BT1-B1 · Rights and scope.** SIRG Lab lists [GPL-3.0](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/LICENSE) in its [README](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/README.md#L303). We have not verified a separate right to redistribute the benchmark measurements or a reusable table of per-part differences. We therefore provide only aggregate results and our own calculation code. The [upstream score file](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/results/ate_per_sequence.json) covers multiple datasets. The calculation uses only static phantom metrics, never footage, raw trajectories or weights. Its pinned SHA-256 is `0c32ca25274568c8a8ff295bfab97a5498209d7669a205bf5d4ca53645d53942` (10,434 bytes). No grant for underlying media is assumed.
- **BT1-B2 · Coverage check.** The [pinned README](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/README.md#L151-L163) and [machine-readable summary](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/results/summary.json) were compared on 27 Dec 2026. The apparent FREAK discrepancy of 5% versus 2.87% compares different columns. The difficult phantom column reads **3%**, consistent with 2.866% in the summary. The 5% entry belongs to the separate JMRR column and plays no role in BT1. FREAK fails both coverage filters. SHA-256 for the README is `d2ef2fd09f97ac54ba9296f39f71208e52fe4592d293d050251af7b1894eb408` and for the summary `9652f83b3ece303f36bca49c9d9c9f790dd79a9d9bbf55c28c5f2f44050f6981`.

**Independent instrument, reference-assisted score.** The physical sensor provides a reference separate from the image features. In the [trajectory evaluator](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/bronchovo/evaluate.py#L52) the reference supplies the start pose and step lengths. A failed pose update repeats the previous pose. The [metric code](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/bronchovo/metrics.py#L32-L66) also fits a similarity transform against the reference before computing root mean square position error. That fit uses the whole part. BT1 asks whether **method choice** transfers under this scoring protocol. It cannot recover metric scale, independent prospective errors or failure durations from the reported ATEs.

## Locked comparison

The [unified summary](https://github.com/SIRGLab/bronchoscopy-dataset-and-benchmark/blob/2a8b58b3e56ec025498beda8b5c0dfc648f8bb34/README.md#L142-L161) reports frame-weighted tracking percentages by difficulty. We checked the two phantom columns in the rendered table. Five methods reached 50% in both groups. LoFTR and Shi-Tomasi/KLT also reached 90% in both. Those are aggregate filters. An individual part can have lower coverage. The archived summary cannot support matching the methods on identical successful updates.

The local plan preceded static score inspection and analysis. Filenames, the summary, method keys and a fragment of an excluded dynamic score were known. The full public file was accessible. There is no external timestamp or sealed holdout. **Both candidate pools were chosen with known full-set coverage, including the scoring parts.** LoFTR’s strong aggregate results were also known. The holdouts test the choice rule conditional on those pools. They cannot validate a fully independent model-selection pipeline.

1. Keep all 23 static phantom parts. Group by the seven numeric series prefixes, keeping the one mixed-difficulty series intact. Treat part 0 as the reference example and score the other 16 parts. Dynamic rows lack this partition. Repeated series names are a grouping precaution. Part numbers do not establish chronological order. Time continuity, frame disjointness, separate operators, independent acquisitions and distinct routes are unverified.
2. In each fold choose the smallest mean ATE on the **other six series**, weighting series equally and their parts equally within each series. Compare with the lowest part-0 ATE in the held-out series. This local choice needs a reference label. Both choices exclude that series’ scoring parts. Across folds the training sets overlap.
3. In memory, calculate each method’s ATE minus LoFTR ATE in millionths of a millimetre, rounded half to even. Subtraction cancels in method comparisons. The resolution is for reproducibility only. Score one mean per series. Positive gain means less error than the other-series choice. Ties follow the locked method order.
4. Deliberately choose one method on the scoring parts as a leakage control. A second, even more optimistic control selects anew on every scoring part. Report **excess error** above that per-part minimum. Zero excess means matching the best candidate on those parts, regardless of its tracking error.

## Results

The default was LoFTR in every fold. The locked plan is unchanged. The public release omits individual differences, series-level results and numerical deletion estimates because differencing them can expose individual observations. This reporting change leaves the original decisions and calculations intact.

| Choice | Excess mm · five methods | Excess mm · two methods |
|---|---:|---:|
| Default from other series | 2.024 | 0.383 |
| Part 0 | 3.568 | 1.045 |
| One choice using scoring answers | 0.380 | 0.121 |
| Best per part with answers | 0 | 0 |

The per-part minima differ between columns. Compare policies within a column. **All three primary criteria failed**. The mean gain was −1.544 mm against a +0.5 mm hurdle, wins were 1/7 against five required, and only 74/144 assignments were strictly worse against a 90% requirement.

**Assignment control.** Keep the defaults fixed. Reassign the seven first choices within the three initially easy and four initially difficult series. Among all 144 labeled assignments, 68 improved, 2 tied and 74 worsened the original cost. Unrestricted reassignment gave 2,394 better, 6 equal and 2,640 worse out of 5,040. Identity and swaps of identical choices count. With the two high-coverage candidates there were 48 better, 24 equal and 72 worse within strata, and 2,880 better, 240 equal and 1,920 worse unrestricted. These comparisons preserve the method mix. They are descriptive given shared data, repeated methods and unknown dependence.

**Sensitivity.** All seven single-series omissions with choices fixed left negative gains. Pooling the 16 scoring parts gave −1.522 mm. Dropping the mixed-difficulty series also left the gain negative. The two-method comparison lost twice and tied five times, with a mean gain of −0.662 mm. The failure persisted without lower-coverage methods.

**Hindsight caveat.** Two series have just one scoring part. On those series, a selector allowed to see the scoring answers trivially reaches the best available result. Its apparent advantage on this benchmark should not be interpreted as achievable improvement.

A stronger replication needs fresh phantom runs with verified non-overlapping time boundaries and separately logged tracking failures. Lock the selector on another apparatus. Score with and without reference-derived step lengths, using calibration-only alignment for the latter and reporting coverage alongside trajectory error. This would separate method transfer from reference assistance.

## Replay

Python standard library only. The first command checks aggregate structure, totals and provenance offline. The second exercises the scoring algorithm on invented test fixtures and checks the aggregate gates. **Only the third command reproduces the source calculation.** It reads up to 16,000 bytes from the pinned upstream URL, checks the SHA-256 before parsing, computes in memory and compares the aggregate receipt byte for byte. It saves no source data or individual results. If the file is unavailable, the offline checks alone cannot establish numerical reproduction.

```sh
python3 -B research/bronchoscopy_transfer.py
python3 -B research/test_bronchoscopy_transfer.py
python3 -B research/bronchoscopy_transfer.py --source
```

[Scorer and source adapter](../research/bronchoscopy_transfer.py) · [Tests](../research/test_bronchoscopy_transfer.py)
