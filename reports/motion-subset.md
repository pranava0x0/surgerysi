# What one missing marker changes

**Mini · MS1 · 26 December 2026 · base 3892e42.** On the same 48 synthetic presentations, a deterministic pixel reader produced identical direction-and-distance scores under three ways of correcting for field motion. Yet after losing one detection, recentering on the remaining targets **increased positional error by 7.08 pixels** in the contracting field and **reduced it by 7.41 pixels** in the moving field. An answer score alone missed this difference.

**No held-out Astra requests were sent.** The isolation check failed before inference. This report covers an offline geometric baseline on four synthetic parents. It provides no model ranking, patient evidence or estimate for other presentations.

[Local plan](motion-subset-plan.md) · [Frozen VH1 contract and sources](visual-evidence.md) · [Pixel reader](../research/motion_pixel_reader.py) · [Broker and scoring](../research/motion_subset.py) · [Tests](../research/test_motion_subset.py)

## Why these two fields?

[Stenmark et al., 2026, introduction and abstract](https://link.springer.com/content/pdf/10.1007/s11701-026-03775-x.pdf) discuss cardiac-cycle deformation and occlusion in open-heart tracking. The [AutoLaparo authors, Task 2](https://autolaparo.github.io/) distinguish stationary views, four directions of scope travel and two zoom directions in hysterectomy. The [paper, §§2–3](https://arxiv.org/pdf/2208.02049#page=5) describes the motion clips. These motivate separate tests for deformation around a fixed center and translation with enlargement. They do not establish that either motion is exclusive to a specialty or supply VH1 parameters. Checked 26 December using indexed publisher text for the heart paper and author material for AutoLaparo. The direct heart PDF lookup failed. No clinical images, annotations or individual records were used in MS1.

Missing points in registration are an established problem. [Myronenko and Song, Coherent Point Drift, abstract](https://arxiv.org/abs/0905.2635) address them with probabilistic alignment. We did not implement that method. The question here is narrower. Can recentering increase RMS error in one field and decrease it in another while the motion quiz scores stay unchanged? We have no priority claim.

## Isolation decision

On the Mini the bundled Codex CLI 0.180.0-alpha.5.1 reported ChatGPT login. The original file probe accepted a launcher error as evidence of denial. Its result cannot establish evaluator isolation. A local `debug prompt-input` diagnostic with a neutral probe, the requested `gpt-6.3-astra` model, read-only mode and the available feature switches disabled for shell, apps, plugins, browser, agents, web search and other tools still listed model-facing tools. These included code execution, patch and clock interfaces. The diagnostic is not an attestation of a future ephemeral session. I could not verify an empty tool list. The [CLI reference](https://developers.openai.com/codex/cli/reference/) and [configuration schema](https://developers.openai.com/codex/config-schema.json) did not establish a blanket tool prohibition for this path.

The evaluator stopped at that gate. **Model requests 0, responses 0, transport and schema failure rates unobserved.** The two earlier VH1 development probes tested delivery only. No subscription quota was inferred. No paid API or substitute model was used.

## Local plan and measurement

The [plan](motion-subset-plan.md) records the sample, primary contrast, sign criterion, controls and tie rule. The original run recorded local hashes before scoring. These identify file contents only. There was no independent timestamp or external registration. Neither the timing of the lock nor the absence of later threshold changes can be verified from those hashes. Development preceded evaluation according to the local record. One development scope parent went against the predicted sign (+0.12886 px). The known VH1 geometry and collision counts make this a designed stress test. The post-review broker changes concern preflight, replay and reporting. The plan, pixel reader and VH1 remain unchanged.

* We took evaluation parent indices 0 and 1 from each VH1 regime. Four paths per parent cross two directions with two speeds. Each of the 16 trajectories appears as four uneven frames, five regular frames and endpoints alone. There are eight opposite pairs per schedule and 32 distinct PNGs across the 48 presentations. The two richer schedules share tick 6. Only the four-view copy enters the primary calculation.
* The broker rechecks the frozen stimulus digest. The reader receives one PNG and a tick list, without labels, IDs, regime or answer order. It knows the phantom design, palette and allowed rates and returns a loss for each rate. The scorer deliberately uses the true rate for the primary alignment measurement. The secondary decoder instead selects a rate from the losses. Only the default subprocess mode separates the two processes.
* The reader finds five bright beads and sixteen inner dots by color and connected components. It estimates the initial ellipse from the beads' coordinate moments and projects their positions for each possible rate. It uses zero translation, the change in bead centroid, or the change in inner-dot centroid. None of these corrections compensates for scale. The dots move with the field and are deliberately spared the detection loss.
* At tick 6 we removed one detection at a time after segmentation, leaving the pixels intact. Each remaining bead contributes its squared distance to the nearest predicted center at the true rate. Take the square root of their mean, then average over the five omissions, four trajectories per parent and two parents per regime. This directed distance permits repeated assignments to one center. It measures alignment of a set, not identity recovery. Opposite paths share the same middle image at fixed magnitude. Tick 6 reveals magnitude alone, giving two distinct middle configurations per parent.
* The worst-omission sensitivity analysis takes the largest RMS per trajectory separately for each method. These maxima can occur under different omissions. The primary comparison uses the same omission for each method. Neither analysis treats repeated omissions as new subjects.

## Positional error at tick 6

Root mean square (RMS) error is nonnegative. Lower values mean closer alignment. The signed contrast is **Δ RMS = target-recentered RMS − fixed RMS**. Positive values mean recentering worsens alignment. Negative values mean it improves alignment. Under one missing detection, mean Δ RMS was **+7.08378 px** in the contracting field and **−7.41263 px** in the moving field. The table shows the two parent contrasts separately. All units are pixels on 192 × 168 panels.

| Field | Detections | Fixed | Targets | Dots | Parent 0 difference | Parent 1 difference | Dots minus targets |
|---|---|---:|---:|---:|---:|---:|---:|
| Contracting | All five | 9.99 | 9.99 | 10.01 | −0.001 | −0.0001 | +0.02 |
| Contracting | One missing, mean | 9.99 | 17.08 | 10.01 | +7.24 | +6.93 | −7.07 |
| Contracting | One missing, worst | 10.12 | 18.52 | 10.20 | +8.53 | +8.26 | −8.31 |
| Moving scope | All five | 20.74 | 7.46 | 7.46 | −13.32 | −13.24 | +0.001 |
| Moving scope | One missing, mean | 20.69 | 13.28 | 7.46 | −7.58 | −7.25 | −5.83 |
| Moving scope | One missing, worst | 22.37 | 13.41 | 7.77 | −9.25 | −8.67 | −5.64 |

Each of the four parent contrasts met the planned direction. A regression test reuses the detected points but independently computes the rotations with complex numbers and pools the residuals directly. It reproduces the four contrasts to five decimal places. The two regimes also differ in starting size and shape. This small within-simulator comparison cannot isolate a causal specialty effect.

**Control limits.** Clean panels show the effect without detection loss. Worst-omission results check sensitivity to which bead disappears. The inner dots supply a separate translation reference, giving dots minus targets of −7.06600 px and −5.82564 px under omission, respectively. The dots share the same simulated field and are spared dropout by design. None of these controls supplies independent observations or an external reference for clinical accuracy.

**Why it happens.** If five points have center c and point p disappears, the remaining center is (5c − p)/4. Its shift is (c − p)/4. A stationary ring of radius 40 pixels can therefore appear to move by ten pixels. In a contracting field, subtracting this invented translation can worsen alignment. In the moving field, real translation was large enough that partial correction still helped. The dot control avoids the missing-target bias by construction. Real landmarks could deform, disappear or share the same tracking failures.

## Motion answers and ambiguity

For each hypothesized speed and direction, the decoder averages squared nearest-center error over panels. It flags ties as abstentions and keeps the smallest signed rate as a forced guess. This deterministic rule uses labeled times, without interpreting text. All three corrections yielded the same totals. A pair requires both directions correct. Dropout repeats use matching left-to-right detection indices within each pair.

| Schedule | Forced correct | Both correct | Abstained | Deterministic ceilings, forced / both |
|---|---:|---:|---:|---:|
| Four uneven, clean | 16/16 | 8/8 | 0/16 | 100% / 100% |
| Four uneven, one missing | 80/80 | 40/40 | 0/80 | 100% / 100% |
| Five regular, clean | 12/16 | 4/8 | 8/16 | 75% / 50% |
| Five regular, one missing | 60/80 | 20/40 | 40/80 | 75% / 50% |
| Endpoints only | 4/16 | 0/8 | 16/16 | 25% / 0% |

The 80 decisions are five correlated perturbations of 16 trajectories. The regular schedule makes the fast opposite paths identical. Endpoint images coincide for all four alternatives. Removing a detection identically within a collision cannot resolve it. The deterministic reader reached those ceilings here. **The corrections changed position error but produced no gain on the answer metric.** No stochastic prediction, probability calibration, model abstention or inference about the remaining VH1 presentations follows. The original VH1 complete-run requirement remains in force.

## Reproduction and shipping review

From the checkout root, Python 3.9.6 and Pillow 11.3.0 on the Mini. These checks are offline. The explicit numerical replay runs the reader and scorer in the same process. It cannot verify sandbox behavior or subprocess transport.

~~~sh
python3 -B research/motion_subset.py dev --in-process
python3 -B research/motion_subset.py eval --in-process
python3 -B -m unittest discover -s research -p 'test*.py'
python3 -B research/verify.py
python3 -B audit/validate_ecosystem.py
git diff --check
~~~

**Separate macOS transport check.** Run these commands only where sandbox-exec is available. There is no automatic fallback.

~~~sh
python3 -B research/motion_subset.py dev
python3 -B research/motion_subset.py eval
~~~

**Preflight correction.** In the independent review environment, even the allowed command failed to launch. The old broker accepted generic permission text and then stopped with zero reader replies. The corrected gate first requires a successful Python child under the same sandbox profile, with an exact readiness message and empty stderr. For each protected file the broker confirms it can read the file outside the sandbox. The child must then catch a permission error for that exact path, return its path-specific confirmation, exit successfully and emit no stderr. A launch error, missing file, readable file or wrong receipt stops the run before scoring.

**Local subprocess replay on 26 December.** The corrected gate passed on this Mini for the generator, Git HEAD and plan. Each reader ran from memory outside the checkout under a profile denying network access and reads and writes to the checkout and Codex home. All 48 evaluation subprocesses returned schema-valid results. Their 4,800 loss values had the same digest as the explicit in-process replay. Development also matched across modes. This verifies local deterministic transport only. It does not retrospectively certify the earlier run or the unavailable reviewer environment. There was no model inference.

**Independent numerical check.** The reviewer reported an independent implementation of segmentation, projection and aggregation matching all 4,800 evaluation losses within 1.4 × 10⁻¹². This corroborates the numbers only. The replay digest below covers the ordered list of loss objects serialized as compact JSON with sorted keys. No raw responses, keys or images are stored by the broker.

| SHA-256 scope | Digest |
|---|---|
| MS1 plan | `1f0e9e614ac25cb52352712a439473305e94b7b5ce4d243ae5285b2320d01a31` |
| Reader source | `8ccb0e4b65c6ed20182faa477dc1498d867c9ddaae3e38be459040e863e36e48` |
| Original broker, historical digest before repair | `780213d146f2afd99f93d138ce732492d3fe3fe4729a93ea8dafd5a5abd0d185` |
| Corrected broker and scorer | `6cfd026eaa8bd7b1bf154465cb998966ca35b0405b69536747bc3e97ba0687ea` |
| Evaluation losses, both local modes | `e66718f0ba0f535b8639f7f186fc64d3ea2282aa57d06b3b732d642b6856f4bc` |
| Development losses, both local modes | `695b9ed71b60ac4aeb061d493e3cb7a1b6e91a631498fff7d2c7a420a38c1326` |
| Original VH1 evaluation presentation digest | `4de16fb18a7d2a84a9365f2db78058bb3236df14a36d34b0be8c3ce45d68a07c` |

**Next experiment.** Freeze a new synthetic factorial design with the same starting geometry in every condition. Independently turn translation and contraction on and off. Compare uniform target loss against loss on the leading edge and simultaneous landmark loss. Test whether the separate-dot advantage disappears when references fail together. Keep held-out amplitudes and evaluate one-to-one localization and identity swaps alongside forced answers. This would separate the two motion mechanisms more directly.

**Before Astra.** Require an approved subscription interface that can demonstrate an empty model-facing tool list, fresh ephemeral sessions, and denial of access to the checkout, key, broker mappings and previous responses. Check a neutral development image and a text-only probe first. Freeze a fresh disjoint subset and transport failure rules before sending anything held out. Keep the broker separate. The current report discloses the design and aggregate geometric results, so these four parents should not be presented as a new unseen challenge.
