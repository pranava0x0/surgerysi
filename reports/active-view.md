# Choosing an extra image for synthetic stereo reconstruction

A second angle can reveal a hidden rim. Both angles can also agree on a wrong disparity when they share a camera error. We tested whether the first image pair predicts when a calibration image would be more useful than another angle.

Open [the lab](../docs/index.html#imaging/active) or [the inlet scene](../docs/index.html#imaging/active/ports) in a local site preview. Compare **Camera shift** and **Depth change**. The simulated tissue images match pixel for pixel in both views. In one case the cameras share a signed three-pixel error. In the other, the true disparity changes by the same amount. Only the reference image differs. **Slipped chart** breaks the assumption that the reference is registered correctly.

[Primary plan](active-view-plan.md) · [Seed-level scores and weights](active-view.json) · [Simulation and policy](../research/active_view.py) · [Example pixels and labels](../docs/active-view-data.js)

## One additional exposure

The [existing generator and matcher](../research/rim_visibility.py) supply 32 queries on a synthetic mitral ring or paired cystoscopy inlets. Each layout starts with a source and a rectified target. One action buys one more 112 × 68 intensity image for the entire layout. Exposure counts are equal. Physical costs, access, geometry changes during acquisition and hardware feasibility are outside the simulation.

- **Turn** acquires the opposite target with the same calibration field. The matcher minimizes mean absolute intensity difference over 5 × 5 patches at disparities of 3 through 18 pixels. The frozen logistic gate scores patch cost, runner-up gap, return error, contrast and clipping. Its cutoff is the 30th percentile on separate calibration scenes. Take the higher passing score unless both pass and differ by more than a pixel in disparity. Withhold on conflict or two rejections.
- **Chart** images three marks at known disparity 10, with horizontal coordinates 24, 56 and 88. The marks share the camera error. Each has independent Gaussian jitter of 0.32 pixels and 2.5% dropout. Estimate positions by intensity centroids. Withhold the layout if a mark is missing or the center differs from the endpoint interpolation by more than one pixel. Otherwise subtract the rounded fitted line from passing first-view disparities and withhold nonpositive results. This action cannot reveal a covered point.
- **Uncertainty** turns if at least four initial matches were withheld and chooses the chart otherwise.
- **Learned** chooses the chart for positive predicted chart advantage and turns otherwise. A ridge regression uses first-view rejection count, mean score, cost, return error, clipping, contrast, median disparity, its distance from 11, disparity spread and absolute horizontal slope. Fit standardized inputs with penalty 10 and an unpenalized intercept. Training targets are differences in realized layout utility. Both outcomes are computed offline for scoring. The decision sees neither extra image, the condition, nor truth.

A **hit** requires a visible point in the selected target and disparity within one pixel of truth. A visible error is a **miss**. A call on a point hidden by occlusion, glare or the frame boundary is **unsupported**, even if the number happens to match. The renderer resolves pixel collisions by largest disparity then largest source column. **Held** means no estimate. Utility is hits minus twice the sum of misses and unsupported calls. Withholding everything gives zero. This weighting is an experimental choice.

## Held-out results

Train on 32 layouts per shape with six paired conditions per layout, giving 384 training examples. Test on 48 fresh layouts per shape under the six training conditions (clear, one band, glare, two bands, signed shift and spatial gradient) and four new conditions (weak texture, shift with cover, slipped chart and true depth change). Layouts share texture and noise across conditions. Each shape contributes 480 decisions and 15,360 point queries. This equal mix deliberately stresses calibration. It does not estimate the frequency of real faults.

Yield and failure percentages use **all queries**. The last percentage uses **only issued estimates**. Before uses no extra image. Hindsight uses the better outcome for each layout after seeing truth and serves as an upper bound for choosing between these two actions.

| Scene and rule | Charts | Hits | Misses | Unsupported | Held | Yield % | Failure % | Failed among issued % | Utility/layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Ring before | — | 6753 | 5374 | 1152 | 2081 | 43.96 | 42.49 | 49.15 | −13.12 |
| Turn | 0 | 7663 | 5603 | 285 | 1809 | 49.89 | 38.33 | 43.45 | −8.57 |
| Chart | 480 | 8206 | 1644 | 944 | 4566 | 53.42 | 16.85 | 23.98 | 6.31 |
| Uncertainty | 284 | 8939 | 2727 | 558 | 3136 | 58.20 | 21.39 | 26.87 | 4.94 |
| Learned | 353 | 9195 | 1751 | 767 | 3647 | 59.86 | 16.39 | 21.50 | 8.66 |
| Hindsight | 188 | 10202 | 1583 | 486 | 3089 | 66.42 | 13.47 | 16.86 | 12.63 |
| Inlets before | — | 6106 | 5027 | 1344 | 2883 | 39.75 | 41.48 | 51.06 | −13.82 |
| Turn | 0 | 7352 | 5424 | 534 | 2050 | 47.86 | 38.79 | 44.76 | −9.51 |
| Chart | 480 | 7819 | 1650 | 1140 | 4751 | 50.90 | 18.16 | 26.30 | 4.66 |
| Uncertainty | 241 | 8732 | 2935 | 554 | 3139 | 56.85 | 22.71 | 28.55 | 3.65 |
| Learned | 301 | 9304 | 1769 | 747 | 3540 | 60.57 | 16.38 | 21.29 | 8.90 |
| Hindsight | 207 | 9839 | 1621 | 731 | 3169 | 64.06 | 15.31 | 19.29 | 10.70 |

Learned minus comparator utility per layout, with unadjusted 95% percentile intervals from 2,000 paired resamples of the 48 seeds per shape. Each resample keeps all ten conditions and all points together. These intervals hold the training run and condition mix fixed.

| Comparator | Ring | Inlets |
|---|---:|---:|
| Turn | +17.233 [16.298, 18.102] | +18.408 [17.669, 19.106] |
| Chart | +2.352 [1.731, 2.998] | +4.235 [3.827, 4.600] |
| Uncertainty | +3.729 [2.756, 4.596] | +5.246 [4.773, 5.669] |

Both shapes met the planned utility and unsupported-call criteria against the higher-utility fixed action (chart). **The learned rule still made more unsupported calls than turning or uncertainty selection**, and more visible misses than always using the chart.

| Learned vs before | Failures corrected | Failures withheld | New failures | Initial hits lost | Calls where neither target was usable |
|---|---:|---:|---:|---:|---:|
| Ring | 2788 | 1440 | 220 | 836 | 190/482 |
| Inlets | 2639 | 1540 | 324 | 710 | 166/730 |

A corrected failure became a supported hit. New failures previously were hits or held. Lost hits can overlap new failures. Under simultaneous cover and shift the learned rule chose the chart on 48/48 ring and 47/48 inlet layouts. Utility totals were +271 and +150 against −2029 and −2441 for uncertainty. On ring glare the learned rule spent 29/48 slots on charts and scored 1016 against 1505 for turning. On low texture and slipped charts **even hindsight had negative total utility** for each shape. Both actions can fail together. The policy has no option to reject a whole scene in advance.

## Sensitivity to the mix of faults

This exploratory calculation uses the [same saved outcomes](active-view.json) without retraining. In the [interactive comparison](../docs/active-view.js), set a fraction *p* for layouts with a camera error. Give each of shift, gradient, shift with cover and slipped chart weight *p*/4. Each other condition gets (1 − *p*)/6. Multiply these weights by each rule's condition totals divided by 48 and sum. At 40% this reproduces the primary mix.

| Highest score at whole percentage inputs | Ring | Inlets |
|---|---:|---:|
| Turn | 0–9% | 0–3% |
| Uncertainty | 10–12% | — |
| Learned | 13–97% | 4–89% |
| Withhold all | 98–100% | 90–100% |

With no imposed camera errors, turning scores 20.53 and 17.86 per layout against 14.70 and 16.04 for the learned rule. At the other extreme, a quarter of the shifted group has a slipped chart. The negative scores there depend on that choice. These crossings describe arithmetic on this test set. They are neither population estimates nor thresholds for acting on a new image.

## A separate center mark

[Follow-up plan](active-anchor-plan.md) · [Mounting experiment](../research/active_anchor.py) · [All fault counts](active-anchor.json)

After observing chart slip, we kept the policy and center check frozen and simulated a separate support for the middle mark. The additional hardware assumption costs no extra image here. We paired noise and dropout on 32 fresh seeds per shape, with 1,024 queries per row and shape. Each entry shows failures with a common mount → failures with a separate center. Endpoint displacement adds or subtracts three pixels along the imposed sign.

| Condition | Ring add | Ring subtract | Inlets add | Inlets subtract |
|---|---:|---:|---:|---:|
| Shift | 832 → 0 | 831 → 0 | 927 → 0 | 926 → 0 |
| Shift and cover | 697 → 0 | 720 → 0 | 655 → 26 | 680 → 26 |
| Gradient | 821 → 0 | 821 → 0 | 909 → 0 | 918 → 0 |

All reductions came from withholding. **Zero additional failures became hits.** The remaining 26 inlet failures under cover were outside chart correction. Stable results were unchanged. A center-only disturbance under shift cost 814 ring and 904 inlet hits. Moving both supports together left all 832 and 927 shift failures in place. The exploratory halving criterion passed for endpoint slips of both signs in each scene. The benefit depends on physical independence.

## When all four images match

[Matched-world plan](active-twins-plan.md) · [Pixel equality checks and rules](../research/active_twins.py) · [Paired outcomes](active-twins.json)

We used 32 new layouts per shape. World A has a signed three-pixel camera shift and a stable reference. World B has the corresponding true disparity change and a three-pixel slip of the reference. With a common mount the source, both targets and chart were identical across the pair. We checked the arrays before scoring. Truth differs by three pixels, so the one-pixel acceptance intervals do not overlap. Any estimate based on those identical inputs must fail in at least one world. Even an otherwise perfect method that always issues the same answer in the pair could hit at most half the calls.

We then changed which dots moved in world B. A shared endpoint support moves two dots. With three independent supports only one moves, rotating by seed. The frozen learned rule selected the chart in all paired layouts. We compared the original fitted line with a rounded median correction that requires all three marks and at least one pair within one pixel. The median assumes constant camera bias. The table counts points correct in **both** worlds out of 1,024 paired queries per shape.

| Dots displaced in B | Ring line | Ring median | Inlets line | Inlets median |
|---|---:|---:|---:|---:|
| All | 0 | 0 | 0 | 0 |
| Both endpoints | 0 | 28 | 0 | 10 |
| One | 83 | 892 | 20 | 934 |

With all dots displaced and the line fit, world B had 925 ring and 988 inlet failures. With one displaced dot and the median, 890 and 933 of these became hits. None became abstentions. There were zero and two new failures respectively. Unsupported counts stayed at 13 and 32. This met the planned recovery criterion in both shapes. Under the same one-dot disturbance the line fit instead withheld 798 and 956 former failures.

Three supports help only when their disturbances are sufficiently independent. Moving all three together restored the ambiguity. The median also rejected every point under the clean spatial gradient, losing 848 ring and 903 inlet hits compared with the line. The paired benefit requires both a stable majority and nearly constant bias. This intervention changes the simulated apparatus and cannot recover information retrospectively from identical images.

## Reproduction and scope

Run from the repository root with Python and NumPy.

```sh
python3 research/active_view.py
python3 research/active_anchor.py
python3 research/active_twins.py
python3 -m unittest discover -s research -p test_active_view.py
```

Ring seeds start at 831000 for training, 832000 for testing, 833000 for the center check and 834000 for matched worlds. Inlet seeds add 10000. The primary JSON stores each condition as layout × policy × field under `layouts`, with ordering in `policies` and `fields`. The [lab](../docs/active-view.js) shows the first held-out layout per condition, using display quantization only. Tables aggregate all held-out layouts. Regression checks cover paired truth, choice isolation, error accounting and saved frames in [the tests](../research/test_active_view.py).

These are stylized disparity fields. The model can exploit the narrow simulated disparity range. The existing nonhuman clips lack paired alternate acquisitions with registered reference truth, so they cannot validate these choices. No patient data, physical depth accuracy, clinical benefit or use recommendation follows.
