# How much coverage does a stereo ranking need?

HSM level 1 has the lowest published error in all six SERV-CT columns. To guarantee that lead against every other configuration under arbitrary pixel selection, each view must retain **more than 96.19%** of its scored pixels. At 95% retention the bounds allow ranks 1 through 4. The tightest comparison comes from CT on specimen 1 with occlusions excluded. HSM level 1 scored 8.34% and PSMNet (KITTI) 12.16%. Allowing 0.01 percentage points for rounding leaves a 3.81 point margin.

[Edwards et al., Tables 2–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8961000/#tbl0002) · [CT columns](rim-visibility-ct.csv) · [Structured light columns](servct-creaform.csv) · [Computed bounds](servct-policy.json) · [Model workbench](../docs/index.html#imaging/workbench/servct)

## What survives a change of reference or specimen?

Bad3 is the share of disparity errors over 3 pixels. The table counts comparisons for which the direction of the difference in bad3 is guaranteed under the chosen retention assumption. Each model can select different pixels. Coverage here is hypothetical. We had published means and no SERV-CT pixels or confidence scores.

| Kept in each view | Same order across both specimens, of 78 | Same order on specimen 2, of 78 | Same direction of specimen change, of 13 | HSM level 1 rank across both |
| ---: | ---: | ---: | ---: | ---: |
| 100% | 70 | 76 | 12 | 1 |
| 99% | 66 | 75 | 11 | 1 |
| 95% | 58 | 66 | 8 | 1–4 |
| 90% | 49 | 59 | 5 | 1–5 |
| 75% | 26 | 42 | 2 | 1–8 |
| 50% | 7 | 15 | 0 | 1–11 |

At 95%, **8 pairs already reverse** in the published columns. Another **12 lose a guaranteed order** under selection. Those 12 need retained results to resolve. For example, HSM levels 1 and 2 have a guaranteed order only above 96.09% under the bound.

For the specimen comparison each model is its own control. Subtract the first specimen’s CT result from the second specimen’s CT and structured light results, matching the occlusion policy each time. With occlusions included, HSM level 2 changed by **−1.08 points against CT** and **+0.36 against structured light**. A single direction would misrepresent these measurements. [Original contrasts](servct-dual.md)

## Calculation and decision

The [comparison plan](servct-policy-plan.md) is retrospective. The rank range extends its pairwise rule. We reused the [published-table replay](../research/servct_dual.py) and the displayed precision of the means. For an error fraction p and a retained fraction q greater than zero, all errors could be selected first or last. The retained rate is bounded by

```
L = max(0, (p + q − 1) / q)
U = min(1, p / q)
difference A − B in [L(A) − U(B), U(A) − L(B)]
```

Use p minus 0.005 percentage points at the lower end and p plus 0.005 at the upper end, clipped to feasible rates. The same bound applies to an average when every contributing view keeps the same fraction and the original averaging weights stay fixed. Overall coverage alone does not imply this condition. We allow arbitrary selection consistent with each mean. Shared pixels, discrete counts and per-view constraints could narrow the range.

Require every contrast to lie strictly on the same side of zero. For a consistent published order with smallest gap g in percentage points, the strict threshold is q in percent greater than 100 − g + 0.01. A tie at the boundary remains unresolved. A published reversal is recorded separately at every setting. It rules out a guarantee over the allowed selections, even if some selections could remove the reversal.

For each column separately, count competitors definitely ahead and competitors potentially ahead, counting ties against the model in the worst case. Add one to each count and take the outer ranks across columns. This avoids combining losses from incompatible scoring conditions. The [results](servct-policy.json) give zero-based worst column indices in `cell_order`, all comparison thresholds and four shifts per configuration. Values for differences are in percentage points. The display rounds interval endpoints outward to 0.001 points for plotting only.

Both measurements on specimen 2 depend on registration to CT. HSM level 1 and DeepPruner also informed alignment outlier screening in the original work. The masks can vary across columns. Two static ex vivo porcine abdominal specimens cannot establish performance on another animal, a mitral valve or a bladder. The bounds quantify evaluation sensitivity without estimating physical truth or a population confidence interval. The transcribed inputs adapt [Edwards et al., Medical Image Analysis 76 (2022)](https://doi.org/10.1016/j.media.2021.102302), © 2021 The Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We use only the mean bad3 columns and derive new comparisons.

## Measured coverage in the synthetic motion task

The existing logistic reader used the median absolute margin on 120 separate simulated ring triplets. We replayed the frozen cutoff on 100 reserved triplets per shape. In the whole-surface condition the retained answers were all correct. The residual rule was also correct on **every one of those answers**.

| Simulation | Answered out of 300 | Tool of 100 | Surface of 100 | Camera of 100 | Paired wins / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mitral ring | 148 (49.33%) | 36 | 77 | 35 | 0 / 0 |
| Cystoscopy inlets | 160 (53.33%) | 34 | 95 | 31 | 0 / 0 |

Both totals fall within 40–60%, yet every cause falls outside that band. In the frozen-marker condition neither geometry retained any camera trials. With both references missing there were no answers, so accuracy is undefined. Across all four conditions no comparison passed the per-cause coverage and positive paired gain checks on both shapes. This result concerns the screened subset only. The unscreened comparison uses a different denominator.

As a follow-up, we checked the saved calls against the stored logits and counted wins the cutoff removed. Under whole-surface motion the logistic reader beat the residual rule on 11 ring trials and 2 inlet trials. **All 13 wins were withheld.** With a frozen marker it withheld all 100 ring wins and all 92 inlet wins. Neither condition had a loss against the residual rule. Falling back to that rule on rejected trials would erase the model’s entire accuracy gain in these conditions. Conditions reuse the same seeds, so the counts should stay separate. Missing tracks yield no paired decisions.

[Predictions](workbench.json) · [Split, conditions and unscreened results](workbench.md) · [Per-condition decisions](servct-policy.json) · [Code](../research/servct_policy.py)

## Decision on a future stereo export

The [offline extension](../research/servct_coverage.py) takes the original [sparse runner](../research/servct_stereo.py) export. It checks the specimen split and counts, recomputes the [original verdict](servct-dual-plan.md) and keeps all original gates. The development cutoff is frozen. Measure coverage on common visible sites, separately from acceptance on the entire grid. Retain at least 50 of at least 100 visible sites and at least 25% coverage in every view of both specimens. Withhold decisions above 10 percentage points of absolute coverage drift between equal-view means.

Score the difference in bad3 between matched random retention and the screen within the same view and reference. Use matched counts in the original reference-gap bins. Take the smaller and larger gain within each view before averaging. Repeat with each single view omitted, preserving the original cutoff and requiring complete input first. Both specimens must have a strictly positive lower gain. The export identifies the omitted pair and which remaining views used structured light at each extreme. An in-memory test constructs a case where both fixed-reference gains are positive but switching references by view reverses the result.

If all checks pass, bound screened risk change by subtracting the high development estimate from the low holdout estimate and vice versa. Only an interval strictly above or below zero gets a direction. A pass can coexist with unresolved change. These outputs use fractions except `drift_pp`. The comparison remains conditional on retained pixels and different visibility masks. The scorer trusts the runner for cutoff provenance. It cannot authenticate an edited export.

### Reproduce locally

The first two commands replay existing data using the standard library. The tests and optional stereo export check use the existing NumPy and Pillow environment. No image acquisition or fitting runs here.

```sh
python3 -B research/servct_policy.py
python3 -B research/servct_policy.py --display
python3 -B -m unittest discover -s research -p 'test_servct_*.py' -v
node audit/archive/servct-policy-route.cjs
```

Only for a complete local output of `servct_dual.py score`, run `python3 -B research/servct_policy.py --score stereo-results.json`. That real-image step remains unevaluated. [Tests](../research/test_servct_policy.py) use constructed controls and saved predictions.
