# Can we keep more labeled surgical videos without changing the tests?

**Yes, if we can change which videos two other collections use for tuning.** Across five rounds of a simulated study, we recovered 20 of 86 discarded CholecT50 training slots. Those 20 slots came from just **five distinct videos** that recur across rounds. We used public video IDs only. We have no evidence yet that this improves predictions.

[Five-round results](../data/split_tradeoff.csv) · [Reproduce the calculation](../research/split_tradeoff.py) · [Original overlap experiment](split-experiment.md)

## A swap in one round

Imagine one recording has two sets of labels. CholecT50 uses it to teach a model to identify surgical actions. Cholec80 uses it to tune the model. That gives the model a chance to see the same operation before someone checks its performance.

Our earlier rule kept the recording for tuning and discarded its training labels. This time we moved it into training in both collections. We moved a different Cholec80 training recording into tuning to take its place. That replacement had to be absent from every other retained training set. We did the same for Endoscapes.

In round 1, four Cholec80 swaps and one Endoscapes swap raised the CholecT50 training count from 17 to 22. Both designs used 147 distinct training videos in total. The new design lets researchers use more kinds of labels on the same footage. Which videos the model sees changes.

## What did we recover?

Each round starts with 35 CholecT50 training videos. A slot is one video in one round. A video may fill slots in several rounds. Tuning means choosing settings using separate validation examples.

| Round | Earlier rule | After swaps | Gain | Expected gain from random swaps | Blocked by tests |
|---|---:|---:|---:|---:|---:|
| 1 | 17 | 22 | 5 | 2.03 | 13 |
| 2 | 17 | 20 | 3 | 0.69 | 15 |
| 3 | 18 | 22 | 4 | 2.00 | 13 |
| 4 | 18 | 22 | 4 | 1.31 | 13 |
| 5 | 19 | 23 | 4 | 1.31 | 12 |
| **Training slots over five rounds** | **89** | **109** | **20** | **7.34** | **66** |

**Why stop at 109?** Of the original 175 slots, 66 share an ID with a test in the same round. Preserving all three tests rules those out. The swaps recover every remaining original CholecT50 training slot. If all published tuning assignments must also stay fixed, these swaps are off the table.

## Checks and comparison

- The script reads [CAMMA’s mapping and split tables](https://github.com/CAMMA-public/camma_dataset_overlaps/tree/8347b9f4cb02ebe739747903e6eada272ee9d25e/resources) and parses the five groups in the [CholecT50 loader](https://github.com/CAMMA-public/cholect50/blob/354020eb217086a07be4b225d803c7fea7760b7a/dataloader_pth.py). It reproduces the earlier per-collection counts before swapping.
- In each round, the code checks all three test sets for exact equality with the originals. It checks that no mapped ID spans training, tuning or testing. CholecT50 retains its post-exclusion tuning IDs. Both other collections retain their post-exclusion training and tuning counts. Distinct video counts in each role stay unchanged relative to the earlier rule.
- A blind comparison chooses the same number of swaps uniformly from eligible tuning videos in each collection. If four of eight videos would recover a slot, four random picks recover two on average. Summing those expectations gives 7.34. Targeting known conflicts gives a mechanical advantage. This comparison measures label availability only.
- Replacements use the lowest eligible IDs so another researcher can reproduce the counts. IDs may correlate with time or equipment. The five rounds share footage and cannot establish five independent replications.

## What would change the recommendation?

**Next test.** Obtain permission for the footage, annotations and revised splits. Compare the earlier rule, random swaps and targeted swaps. Add a fourth run with the targeted swaps but hide the recovered action labels. That isolates the contribution of the labels while keeping footage identical. Freeze training settings and compute budget. Start each round from fresh weights or an independently audited checkpoint.

Measure action recognition on the same held-out videos using mean average precision across action classes. Also report rare-class coverage and results on both other tasks. Resample by original video, keeping repeated observations together. Audit patient, hospital and prior training overlap separately. Video IDs alone cannot resolve those links.

If the targeted version fails to beat the hidden-label run, the case for extra labels weakens. If gains disappear across replacement choices, or either other task declines beyond a prespecified tolerance, keep the simpler rule. Any confirmed cross-role match invalidates the affected round. These modified development splits need separate reporting from official benchmark results.

## Reproduce

Python 3.9+ with the standard library. The first command uses synthetic examples offline. The second retrieves pinned metadata and compares all five rows against the checked-in results.

~~~sh
python3 -B research/split_tradeoff.py --fixture
python3 -B research/split_tradeoff.py | diff -u data/split_tradeoff.csv -
~~~
