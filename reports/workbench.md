# Tool motion, surface motion and camera pan

A stationary tool can look mobile when the surface beside it moves. In this synthetic test, a distant surface mark and a fixed mark separate three causes of local image flow when the surface moves as a whole. Local deformation breaks that separation. The logistic reader then makes exactly as many false tool calls on the surface trials as true calls on their matched tool trials at every cutoff.

Open [the local site](../docs/index.html) and select **Model workbench**. Each position in the three grids represents one matched scene. Read across the grids at the same position. Change the condition or move the margin cutoff to see which answers disappear. Teal dots are correct, orange crosses are errors and dashes are withheld. The table keeps both baselines and the unscreened model visible.

[Plan fixed before scoring](workbench-plan.md) · [Source, fit and exports](../research/workbench.py) · [Seed-ordered predictions, weights and scores](workbench.json) · [Offline checks](../research/test_workbench.py)

## What transfers between tasks

| Task | Training and target | Main limit |
|---|---|---|
| [Motion source](workbench.json) | Fit on simulated mitral rings. Test new rings and paired cystoscopy inlets. Identify tool-only events. | The reference marks must respond to the motion they represent. |
| [Activity transfer](activity.md) | Train on simulated tool travel or robot recording A. Predict rises and falls in an activity index from stereo changes. | The [CRCD B excerpt](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data/B_1) has joint measurements. They do not identify what moved in the image. |
| [View choice](active-view.md) | Predict whether a turn or a calibration chart will recover more useful depth estimates in simulation. | A chart cannot uncover a rim. A turn can repeat a shared camera error. |
| [Scan overlay](section-fusion.md) | Fit a deformation and learn a correction from shallow samples. Score a hidden target in each synthetic shape. | Surface agreement survives a reversal of shear beneath the sample. Deep samples bypass correction. |

The ring represents a mitral repair scene in cardiothoracic surgery. The paired inlets represent a cystoscopy scene in urogynecology. Both use [invented surfaces](../research/stereo_geometry.py). The nonhuman recording is ex vivo porcine cholecystectomy. No specialty footage, clinical labels, physical tool tracking or patient scans were used. The workbench displays [original activity scores](activity.json), [view scores](active-view.json) and [registration scores](section-fusion.json) with their own denominators. There is no common accuracy scale across tasks.

## Matched controls

Project the near and distant vertices of each surface into the left view for 25 frames. Use vertex 0 and the opposite ring vertex 18 or the other inlet vertex 16. Take 24 signed two-dimensional differences. Call the near flow u and the distant flow v. Construct three sets of tracks per seed, shown before noise.

| Actual cause | Local patch | Distant surface | Fixed mark | Tool moved |
|---|---|---|---|---|
| Tool | u/2 | 0 | 0 | Yes |
| Surface | u/2 | v | 0 | No |
| Camera pan | u/2 | u/2 | u/2 | No |

The local patch averages tool and surface flow equally. Tool-only motion replays the near trajectory against a stationary surface. Camera pan adds a uniform image translation. These are constructed flow vectors, with no photometric rendering, physical robot poses or automated tracking. Add Gaussian noise of standard deviation 0.34 projected pixels per step per component, independent between tracks and shared across causes and conditions for each seed. Matched inputs intentionally rule out shortcuts from magnitude and noise.

Local deformation leaves the distant surface mark stationary. A frozen marker leaves only noise in the fixed track during pan. Missing references remove both auxiliary tracks. In the local deformation pair the entire observation is identical under two different labels. A deterministic reader with these inputs must give the same answer to both. A different cutoff cannot resolve that pair.

## Readers and coverage

For each reference, sum the dot products of its measured flow with measured local flow over all steps and divide by summed squared local flow, floored at 1e−9. Denote these two features by d and f.

- Local only always predicts no tool movement, the majority label within every matched triplet.
- The residual rule predicts tool motion when 1 − d − f is positive. Under equal mixing, the estimated tool track is twice local flow minus both reference tracks. The rule requires its projection to exceed one local unit.
- Logistic regression uses d, f and an intercept. Each positive receives twice the weight of each negative. Start at zero, take 600 full-batch steps of size 0.3 on weighted mean binary cross entropy and add 0.002 times each slope to its gradient. Predict positive for a positive logit.
- Withhold below a chosen absolute logit margin. Thresholds are the 25th, 50th, 75th and 90th percentiles on coherent calibration triplets. Off issues every available answer. Both reference readers always withhold if either reference is missing. Margin is a ranking heuristic, not a probability.

Fit on 240 ring seeds starting at 921000. Calibrate on 120 from 922000. Test 100 fresh ring seeds from 923000 and 100 fresh inlet seeds from 924000. The unit of variation is the seed. Each seed supplies three correlated trials. Conditions reuse noise and motion. Fixed seeds, class balance and the restricted generator limit transfer.

## Results

[Full counts and per-trial calls](workbench.json) use tool, surface, camera order. A positive call is 1, a negative is 0 and a withheld decision is −1. Complete means all three calls correct and issued. Each row has 100 triplets, 100 tool trials and 300 possible answers.

| Scene and condition | Reader | Correct / issued | Tool hits | False surface | False camera | Complete |
|---|---|---:|---:|---:|---:|---:|
| Ring, coherent | Local only | 200/300 | 0 | 0 | 0 | 0 |
| Ring, coherent | Residual | 289/300 | 100 | 11 | 0 | 89 |
| Ring, coherent | Logistic | 300/300 | 100 | 0 | 0 | 100 |
| Inlets, coherent | Residual | 298/300 | 100 | 1 | 1 | 99 |
| Inlets, coherent | Logistic | 300/300 | 100 | 0 | 0 | 100 |
| Ring, local | Logistic | 200/300 | 100 | 100 | 0 | 0 |
| Ring, local | Median screen | 71/107 | 36 | 36 | 0 | 0 |
| Inlets, local | Logistic | 200/300 | 100 | 100 | 0 | 0 |
| Inlets, local | Median screen | 65/99 | 34 | 34 | 0 | 0 |
| Ring, frozen | Logistic | 293/300 | 100 | 0 | 7 | 93 |
| Inlets, frozen | Logistic | 293/300 | 100 | 0 | 7 | 93 |

The learned reader improved complete triplets over the residual rule in the coherent control. The median screen failed the planned requirement to reduce false surface calls without losing hits. In the frozen-marker condition the median screen gave no wrong answers but completed zero triplets on either shape. With missing references both reference readers withheld every trial. An empty set of answers has undefined accuracy.

## Independent recording protocol

The [retained CRCD features](../research/crcd_motion.py) contain whole-view absolute changes and absolute joint differences. The [other porcine tracking comparison](porcine-replication.md) has endpoint masks. Neither supplies independently measured tool, camera and surface motion. No new recording was acquired or reserved. The existing [activity comparison](activity.md) held B out of fitting for that task, using only a short excerpt previously examined for other questions. It is not a new blinded validation.

For a future licensed nonhuman bench test:

1. Log signed tool carriage, surface stage and camera encoder positions on independent channels. Save a fixed fiducial, a distant surface mark, exposure, dropped frames and synchronization pulses visible in both eyes. Calibrate displacement and stationary noise on development runs.
2. Randomize isolated tool, surface, camera, combined and stationary periods. Match projected local travel and duration across isolated causes using the same preset bins. Include local deformation, reference occlusion and a deliberately stale mark. Preserve unmatched and mixed events separately.
3. Reserve complete recordings and rig configurations before choosing thresholds. Two blinded readers mark earliest and latest plausible start and end frames per eye, visible sources, occlusion and doubt. Hide commands, encoder traces and predictions while labeling. Keep original labels. Adjudicate against measured movement, with a separate unscorable state for conflicting or missing logs.
4. Store one row per interval with anonymous run code, split, frame bounds, clock uncertainty, measured travel per encoder, cause, matched set, per-eye visibility, reference status, both blinded marks and adjudication. Keep names and device identifiers out of the export.
5. Freeze onset tolerance and movement thresholds on development data. Match each prediction once. Report tool recall including withheld events, false calls by distractor, complete matched sets, coverage, unscorable counts and variation across reserved recordings.

## Reproduction

Run from the existing checkout with NumPy. The workbench reads the preceding reports locally. No remote requests or weights are needed.

```sh
python3 research/workbench.py
python3 -m unittest discover -s research -p test_workbench.py
```

[Browser smoke test](../audit/workbench_smoke.py) requires a working Playwright Chromium installation.
