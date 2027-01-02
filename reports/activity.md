# Detecting changes in tool activity from stereo image differences

The network trained on recording A got 25 of 30 clips right in recording B by calling every clip “neither.” It missed all five measured changes. A small network trained on simulated ring motion recovered four of those changes but made five false calls. The latter result varied sharply between recordings.

Open [the imaging site](../docs/index.html) locally and select **Changes in tool activity**. Choose CRCD B, a mitral ring or cystoscopy inlets. Mark a clip to reveal the independent activity trace. Drag Step to follow the tool point in the two simulations. The illustration always shows the target clip, including during a visual swap. Only the plotted input traces receive signal faults. Left and right share a vertical scale within a clip. Activity uses its own scale. Marks stay in memory until the clip changes. The first six examples are for inspection, not a blinded human performance study.

## What the labels measure

[Plan](activity-plan.md) · [Model, simulation and replay](../research/activity.py) · [Scores, predictions and weights](activity.json) · [Tests](../research/test_activity.py)

- **Robot measurements.** UIC Surgical Innovation and Training Lab, Oh et al., [Comprehensive Robotic Cholecystectomy Dataset](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reused the [bounded extract](stereo-delay.md#extraction-and-scoring) from ex vivo porcine work. The [extractor](../research/crcd_motion.py) retained mean absolute grayscale frame differences for each eye, absolute first differences of six measured joint coordinates per arm, and group timing summaries. No signed velocities, pedal events, contacts or phase annotations survive in these features. The experiment detects a change in a joint activity index. It cannot identify surgical phases, physical tip speed, causality or absolute latency.
- **Synthetic motion.** A programmed point travels beside a [moving mitral ring or paired inlet rims](../research/stereo_geometry.py). Its 3D step length sets the label. Each camera signal sums projected tool travel, the projected travel of one moving surface point scaled by a random factor from 0.4 to 1.4, and Gaussian noise of SD 0.07, clipped below at zero. The reference condition subtracts an independently noisy measurement of exactly that background contribution and clips again. This additive model makes separation unusually easy. There is no measured anatomy, real tissue rendering or physical specialty validation.
- **Definition.** Take three disjoint sets of 33 differences per 100-frame group. Consecutive sets can share an endpoint frame. For each recorded joint divide by its 90th percentile of nonoverlapping nine-step means from the fitting groups, then average the 12 channels per step. Compute log₂[(last 11 mean + 0.05)/(first 11 mean + 0.05)]. A value ≥1 is a rise, ≤−1 a fall and otherwise neither. The same formula uses actual programmed travel in simulation. The floor is chosen in the respective index units. These are operational labels from a separate signal, with no activity input to the visual readers. Both recorded streams share the dataset clock.
- **Split.** Use rows 1000–1999 of the first shard of [A_1](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data/A_1) and [B_1](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data/B_1). A supplies five fitting groups with 67 overlapping crops each and five calibration groups with 15 disjoint clips total. Test on all ten B groups. B was used for other earlier experiments. Its clips are dependent and represent one short excerpt. Simulation uses 300 ring fitting paths, 120 ring calibration paths and 150 new paths per test shape, with consecutive seeds starting at 891000, 892000, 893000 and 894000. Fall, neither and rise cycle in seed order with independent random motion parameters. The reader never receives clip order. Simulation and recordings have different targets and class balances.

## Visual rules and rejection

[Training implementation](../research/activity.py) · [Frozen cutoffs and confusion matrices](activity.json)

Normalize each eye by its own mean over the entire clip. The scalar baseline fits a slope through the origin on the same log contrast as the label but computed from this normalized visual signal. It uses a 0.01 denominator penalty. The network averages triplets, takes log₂ after adding 0.05 and subtracts the last five bins in reverse order from the first five. A shared 5-by-8 projection, tanh and eight output weights give 48 parameters without biases. Reversing time flips the output sign exactly. This is retrospective classification and needs the end of the clip.

Fit both readers to the activity log contrast clipped to ±2, with each eye as one example. The network uses 400 full-batch half-squared-error steps of size 0.06 with weight decay 0.005. Average scores of nonconstant eyes then classify at ±1. Withhold when neither eye varies. The additional screen vetoes conflicting eye classes and pooled scores closer to a boundary than the 40th percentile of calibration distances. Cutoffs were 0.96135 for A and 0.39342 for simulation. Distance is a heuristic, not a calibrated probability. The constant baseline always answers.

## Recorded holdout

[Per-clip B scores](activity.json) · [Untrained ratio comparison](activity-audit.json)

| Reader on B | Correct / issued of 30 | Signed changes found / 5 | False change calls |
|---|---:|---:|---:|
| Always neither | 25/30 | 0 | 0 |
| A ratio | 25/30 | 0 | 0 |
| A network | 25/30 | 0 | 0 |
| A screened | 21/22 | 0 | 0 |
| Ring ratio | 23/30 | 3 | 5 |
| Ring network | 24/30 | 4 | 5 |
| Ring screened | 19/22 | 3 | 3 |
| Unit slope, exploratory | 25/30 | 3 | 3 |

The A network failed the planned improvement over its scalar baseline. Its fitted scalar slope was near zero (−0.00097). Screening raised accuracy among answered clips but recovered no events. The ring network beat its own fitted scalar on both counts. Its screen reduced error among issued clips from 6/30 to 3/22 and lost one change. It did not beat the constant rule on overall accuracy. A false call includes a rise or fall with incorrect direction. Withheld events stay in the event denominator. Matrix rows in the JSON are fall, neither, rise. Columns follow the same order plus withheld.

[Signal interventions](activity.json) reuse labels except when reversing time. The screened ring network found 3/5 with only the left trace, 0/5 after replacing the final right third with its opening mean, and 3/5 after doubling both final thirds. Gain caused five false calls among 11 answers. With both eyes absent all visual readers abstained. A cyclic swap of both views within each three-clip group left 22 screened answers, 14 coincidentally correct and none supported by the intended images. In simulation, cycling the balanced labels makes every swap change class by construction. Reversal preserved counts while exchanging rise and fall.

## Transfer and clip boundaries

[Follow-up plan](activity-audit-plan.md) · [Audit code](../research/activity_audit.py) · [All groups, endpoint means and rotation counts](activity-audit.json)

The frozen ring reader found 1/10 changes with five false calls on A. A contributed to the joint normalization and the task design, so this is descriptive. Moving the starts from 0, 33 and 66 to 16 and 49 differences per group changed the test set and labels. It found 2/7 changes on A and 3/4 on B with three and five false calls respectively. This does not isolate a pure timing effect.

For each original group, rotate its three predictions by zero, one or two places relative to the labels. Of 59,049 configurations including identity, 729 matched or exceeded the four native B hits. On A, 39,366 matched or exceeded one hit. This finite check measures within-group localization. Correlated neighboring clips give no basis to assume exchangeability or interpret these fractions as population significance.

## Separating scene motion in simulation

[Specialty scores and ablations](activity.json) · [Projected motion generator](../research/activity.py)

| Ring-trained reader | Ring correct / issued | Ring found, false | Inlets correct / issued | Inlets found, false |
|---|---:|---:|---:|---:|
| Ratio | 109/150 | 62, 3 | 104/150 | 63, 9 |
| Network | 122/150 | 76, 4 | 116/150 | 78, 12 |
| Screened network | 81/90 | 53, 0 | 81/93 | 59, 1 |
| Network after reference subtraction | 150/150 | 100, 0 | 150/150 | 100, 0 |

Each shape has 100 changes. The scalar also recovered every clip after subtraction. This control isolates the benefit of observing background motion under the programmed additive law. It gives no evidence that a larger network is necessary or that such a reference exists in CRCD.

## Proposed independent annotation protocol

1. Record a licensed, nonhuman bench sequence with an independently logged moving target and tool carriage. Save signed encoder positions, a fixed reference in both views, exposure metadata, missing frame flags and controller events. Pulse a visible light from an independently logged switch at both ends of each run to measure clock drift. Retain synchronization uncertainty separately from label uncertainty.
2. Randomize the sequence of tool-only, scene-only, simultaneous and stationary intervals. Include independent gain changes, view covers and missing channels. Use measured displacement to verify each command. Keep contradictory or missing measurements explicitly unscorable. Preserve original frames and labels separately from derived features.
3. Two annotators blind to predictions and encoders independently mark onset and end frame ranges, visible eye, tool visibility and uncertainty. Adjudicate disagreements against the independent measurements. Keep both initial ranges. Use an event record with run code, interval bounds, event type, source channel, visibility, clock uncertainty and adjudication status. No personal fields.
4. Hold out entire runs, rig configurations and operators before fitting. Freeze thresholds and interval-matching tolerance using development runs. Match each predicted event to at most one reference. Report signed event recall, false calls per minute, onset error by visibility, abstention coverage and per-run variation. Compare a fixed reference with a moving reference and a blank control. These labels still describe bench events only.

## Reproduce

Use Python with NumPy and the existing bounded feature file. The reader verifies its digest before training. No source frames are copied into the lab. The offline tests regenerate the simulation and inspect recorded outcomes without downloading data.

```sh
python3 research/activity.py "$FEATURE_FILE"
python3 research/activity_audit.py "$FEATURE_FILE"
python3 -m unittest discover -s research -p test_activity.py
```
