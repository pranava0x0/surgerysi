# Matching stereo video to motion when the partner may be missing

[Study plan](trace-pair-plan.md) · [Encoder and controls](../research/trace_pair.py) · [Scores, cutoffs and weights](trace-pair.json) · [Interactive examples](../docs/index.html#imaging/traces)

A motion encoder can retrieve the correct window while both cameras follow a cover. It can also become more willing to answer when the cutoff rises. In the opening example the left eye picks A and the substituted right eye picks B. Only B clears the cutoff. Without the cutoff the disagreement blocks the answer.

## Evidence and split

- **Synthetic.** Track the first mark on a simulated mitral repair ring or one inlet rim in the cystoscopy scene. Use the first 100 frames of the [existing surfaces](../research/stereo_geometry.py). Motion inputs are absolute XYZ differences. For each projected eye the idealized image change is 1 − exp(−squared pixel displacement / 16), plus independent Gaussian noise with standard deviation 0.025, clipped below at zero. This approximates a moving spot. Occlusion replaces motion summaries directly. There is no rendered tissue or measured anatomy. Fit on 200 ring paths from seed 851000 and calibrate on 100 from 852000. Evaluate 100 new ring paths from 853000 and 100 paths on the unseen inlet geometry from 854000. Conditions reuse paths and noise.
- **Nonhuman.** UIC Surgical Innovation and Training Lab, Oh et al., [Comprehensive Robotic Cholecystectomy Dataset](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse the [bounded extract](stereo-delay.md#extraction-and-scoring) of ex vivo porcine work. The [extractor](../research/crcd_motion.py) derived mean absolute frame differences per eye and absolute differences of 12 joint channels. Keep the eyes separate here. Each recording contributes ten adjacent, disjoint 100-frame windows from rows 1000–1999 of its first shard. Fit on the first five windows of [A_1](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data/A_1), calibrate on its final five, evaluate on [B_1](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data/B_1). B was previously examined in [timing work](stereo-match.md). It is separate from fitting but already familiar. Row grouping supplies weak correspondence labels. The common clock cannot establish absolute latency. Natural visibility is unknown. Neither specialty is recorded here.

## Self-supervised retrieval

Each five-window block supplies positives from the original pairing and negatives from the other four paths. Center each 93-sample vector and normalize to unit length, leaving zero vectors at zero. Correlation uses the central visual changes and simultaneous summed motion. The learned encoder combines raw and square-root motion at seven offsets from −3 through +3 with shared weights for both eyes. Its dot product with the visual vector scores a candidate. There is no fitted image backbone or search for a time offset.

Start at zero. Minimize five-way softmax cross-entropy with weight decay 0.02 for 120 full-batch updates of size 0.5. On summed synthetic motion the 14-weight training loss fell from 1.609 to 0.287. With separate joint channels the 168-weight model went from 1.609 to 0.390 on only five training windows. The transfer test applies the ring weights and ring cutoff unchanged to summed robot motion. Differences include sensing, motion, scaling and task.

At test time query i gets itself and the next three cyclic windows, or the four other windows when absent. Rotate slots by i. A fixed guess of A would hit 2 in 5 present queries. No model receives slot, path or time identifiers. Windows share distractors and eyes are paired. Treat the counts as descriptive, especially the two blocks from B.

Flat or incomplete traces and tied winners get no vote. A unique winner must exceed the cutoff. One vote suffices, two conflicting votes withhold. Calibrate at the median and 90th percentile of the best absent scores per eye, using linear interpolation. The robot calibration uses just ten eye scores. The percentile does not guarantee a pair-level error rate.

## Held-out results

Entries show correct windows / answers issued. Coverage is answers divided by queries. The final column counts false matches on separate absent banks at the strict cutoff. The [full scores](trace-pair.json) include every query and condition.

| Test set | Rule | No cutoff | Median | Strict | Absent accepted |
|---|---|---:|---:|---:|---:|
| Ring | Correlation | 87/97 | 87/97 | 65/74 | 14/100 |
| Ring | Ring encoder | 89/99 | 89/99 | 70/80 | 19/100 |
| Inlets | Correlation | 97/99 | 97/99 | 94/96 | 20/100 |
| Inlets | Ring encoder | 97/99 | 97/99 | 96/98 | 22/100 |
| B | Correlation | 4/9 | 4/9 | 4/8 | 5/10 |
| B | Ring transfer | 4/9 | 3/8 | 3/5 | 3/10 |
| B | Robot encoder | 3/10 | 2/7 | 2/4 | 4/10 |

**No rule passed** the strict joint target of at least 50% coverage, at least 90% correct among answers and at most 10% absent accepted. The synthetic encoder retrieved 96 of 98 issued inlet queries, yet accepted 22 missing partners. On B its three correct answers at 50% coverage give little evidence about performance on another recording.

## Failure controls

A supported call requires the correct original window and no invalid contributing eye. Count invalid eyes passing even when a later conflict blocks the answer. With an absent partner both eyes lack a valid match. On B, validity refers only to imposed faults.

- Substitute the next candidate in the right eye. At the strict cutoff the ring encoder passed 78 of 100 wrong eyes on rings and 99 on inlets. Replace that eye with the excluded fifth path instead and 19 and 22 passed. Only 43 of 59 ring answers and 74 of 82 inlet answers had support. Both eyes following the excluded path gave zero supported calls.
- Give a moving cover precisely the original summaries. Scores are identical to the clean case. The 70 and 96 correct window identities now have zero support. No trace-only classifier can distinguish these constructed pairs. A constant right trace casts no vote. With both traces constant every rule withholds.
- Add 13 pixels to both horizontal origins. Differences cancel the shift. Add 4 sin(0.43 t) pixels instead and the ring encoder issues only 6 ring and 23 inlet answers. With local bending at 0.77 radians per frame it issues none, while correlation retrieves 96/98 and 99/99. Rescale the first recorded channel by 100 and the separately normalized robot scores stay fixed. Summed motion changes, with strict correlation moving from 4/8 to 6/9 on B.

## When checking disagreement first helps

[Exploratory design](trace-order-plan.md) · [Paired calculation](../research/trace_order.py) · [All changes](trace-order.json)

Inspection of the wrong-right results prompted this reanalysis of the same scores. Keep the veto if unique winners split before thresholding. On ring queries with a swapped right eye, the strict cutoff originally admitted 39 previously conflicting pairs, 27 wrong. Preserving disagreement reduced wrong calls from 32 to 5 and answers from 46 to 7. None of those seven had full support. With an unrelated right cover, the same veto discarded 31 supported ring answers and 57 supported inlet answers. It changed no strict absent counts. Lower error counts here come at a substantial coverage cost.

## Can partial swaps teach the model to reject a corrupted view?

[Follow-up plan](trace-veto-plan.md) · [Logistic models](../research/trace_veto.py) · [Counts by block](trace-veto.json)

Use fresh ring seeds from 855000 for fitting and 856000 for calibration, pairing clean and bent versions. Test ring and inlet seeds from 857000 and 858000. Keep the original block counts. Split the 93 samples into thirds. Use the means and minima across thirds of the 14 local similarities. Fit 28 weights and an intercept with 200 updates of size 0.5 and weight decay 0.02. Contrast intact pairs against next-path negatives. In the second fit replace half the negative mass with pairs whose middle third comes from the next path. Recalibrate all rules on the 90th percentile of the best absent score across **both** eyes per query. These cutoffs differ from the primary test.

The target was fewer invalid passes at a new splice location with at most five lost clean supported calls per shape. When the final third changed, right-eye passes went from 30 to 32 per 100 rings and 49 to 48 per 100 inlets. Supported answers / issued went from 28/51 to 27/53 and 47/82 to 49/81 respectively. With just the last ten samples changed, passes went from 41 to 40 and 74 to 71. Clean support rose from 62 to 64 on rings and stayed at 89 on inlets. The final-third criterion failed on rings. No new recorded windows entered this follow-up.

## Proposed 4B-class experiment

No 4B model was run. First test whether spatial evidence adds anything to these summaries. Generate 2,000 training clips and 400 calibration clips from separate scene families, plus 400 held-out clips with unseen camera mounts and occluders. Group paired worlds, motion variants and every derived negative by parent scene before splitting. Keep both existing CRCD excerpts for diagnostics only. Require new independently held-out licensed nonhuman recordings with visibility annotations for a recorded visibility test.

1. Sample eight stereo frame pairs per clip with local mark and background crops. Project aligned motion chunks into eight tokens per candidate. Shuffle candidate positions uniformly. Balance intact, missing, swapped and partially obscured examples. Include co-moving distractors with and without a visible distinguishing mark.
2. Freeze an eligible local vision encoder and 4B backbone. Train a small motion projector and retrieval head first. Compare with rank-8 adapters on the last four attention blocks, one epoch, effective batch 16, at most 2,048 tokens per example. Mask unknown labels. Predict partner or absent, per-eye support by third, and an explicit unknown for indistinguishable observations. Pair the retrieval loss with masked support cross-entropy. Never supervise identical inputs with contradictory visibility labels.
3. Compare against correlation, trace-only, vision-only and shuffled-motion controls. Freeze thresholds on calibration scenes. Report wrong and unsupported calls at matched coverage, absent acceptance, unknown recall and counts by held-out scene or recording. Stop if the added pixels cannot separate marked distractors or if gains vanish when positions are shuffled. This is a robotics data-quality task without a clinical endpoint.

## Reproduction

Use Python 3.12 and NumPy 2.2.6. The [offline tests](../research/test_trace_pair.py) refit the synthetic models and reconstruct all decisions from saved scores. To refit the recorded model, set `CRCD_FEATURES` to the retained JSON from the [original extraction](stereo-delay.md#extraction-and-scoring). The first command checks its revision and digest. No training command downloads data.

```sh
python3 research/trace_pair.py "$CRCD_FEATURES"
python3 research/trace_veto.py
python3 research/trace_order.py
python3 -m unittest discover -s research -p test_trace_pair.py
```
