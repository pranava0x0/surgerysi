# Matching pulses when records go missing

[Ring experiment](../docs/index.html#imaging/pulses) · [Inlet experiment](../docs/index.html#imaging/pulses/ports) · [Design before scoring](paired-pulses-plan.md) · [Training and replay](../research/paired_pulses.py) · [Weights, matches and scores](paired-pulses.json)

The [previous calibration test](paired-anchor.md) supplied the identity of every pulse. Here the controller and recorder lose readings independently. A pulse code can repeat, so a matching code alone cannot establish identity.

With independent losses, time alone recovered the full available set on 480 of 480 ring A decisions and 473 of 480 inlet B decisions. Adding noisy codes gave 478 and 473 respectively. Pairing by rank recovered only 10 and 13 sets. Even when the set was incorrect, many individual links could still be right.

## Recorder jump

Starting at pulse six the recorder adds one tick. Adding codes to the learned time score improved exact matching in all four camera and geometry comparisons, yet mean exposure time error increased in each. The simple fixed rule recovered more exact sets than either learned reader under this fault. On ring A it recovered 423 sets with 0.998 ticks of error and 470 correct columns. On inlet B it recovered 435 sets with 1.048 ticks of error and 458 correct columns. Correct links still include the recorder’s shifted timestamps. The known-identity diagnostic isolates that problem. A low time error on the wrong links does not establish correct pairing.

Each cell gives decisions with an exact set / mean absolute row time error in ticks / correct mark columns. Counts are out of 480 per row. Each camera uses the same 96 paths within its geometry.

| Geometry | Target | Learned time | Time and code | Known identity |
|---|---|---:|---:|---:|
| ring | A | 17 / 0.682 / 470 | 51 / 0.800 / 470 | 480 / 1.049 / 469 |
| ring | B | 16 / 0.790 / 472 | 51 / 0.897 / 471 | 480 / 1.104 / 471 |
| inlet | A | 41 / 0.701 / 463 | 85 / 0.795 / 463 | 480 / 0.996 / 463 |
| inlet | B | 40 / 0.807 / 458 | 81 / 0.898 / 458 | 480 / 1.073 / 458 |

## Paired comparisons

Each entry gives a difference and descriptive 95% interval. Loss uses independently missing readings and noisy codes. Random replaces the recorder codes with unrelated values. Jump retains noisy codes and adds the recorder fault.

Exact set recovery in percentage points, coded minus time-only. Positive favors codes.

| Geometry | Target | Loss | Random | Jump |
|---|---|---:|---:|---:|
| ring | A | -0.41667 [-1.25000, 0.00000] | -1.45833 [-3.12500, -0.20833] | 7.08333 [2.70833, 12.29167] |
| ring | B | -0.62500 [-1.87500, 0.00000] | -2.29167 [-4.37500, -0.41667] | 7.29167 [3.12500, 12.50000] |
| inlet | A | 0.20833 [-1.04167, 1.45833] | -2.29167 [-4.58333, 0.00000] | 9.16667 [2.91667, 15.83333] |
| inlet | B | 0.00000 [-1.66667, 1.25000] | -3.12500 [-5.83333, -0.62500] | 8.54167 [2.29167, 15.20833] |

Absolute row time error in ticks, time-only minus coded. Negative means codes increased error. Extra decimals show small paired differences in the simulation.

| Geometry | Target | Loss | Random | Jump |
|---|---|---:|---:|---:|
| ring | A | -0.00011 [-0.00032, 0.00000] | -0.00003 [-0.00043, 0.00029] | -0.11755 [-0.15668, -0.08144] |
| ring | B | -0.00009 [-0.00026, 0.00000] | 0.00008 [-0.00037, 0.00058] | -0.10643 [-0.14781, -0.06679] |
| inlet | A | -0.00277 [-0.00839, 0.00014] | 0.00016 [-0.00037, 0.00070] | -0.09420 [-0.12730, -0.06147] |
| inlet | B | -0.00249 [-0.00756, 0.00016] | 0.00030 [-0.00038, 0.00108] | -0.09132 [-0.12138, -0.06142] |

## Withheld pulses

Five separate events per path never enter the matchers or calibration fit. At their deadlines, convert the controller readings and compare with simulated event times. The 480 withheld events per geometry are shared across camera roles. Values are fixed-score minus coded mean absolute error in ticks. This comparison uses the fixed rule as baseline. On ring paths with the recorder jump, the coded fit averaged 0.719 ticks against 1.045 for fixed and 0.611 for learned time alone.

| Geometry | Loss | Jump |
|---|---:|---:|
| ring | 0.05336 [0.02321, 0.09657] | 0.32518 [0.26831, 0.38668] |
| inlet | 0.04185 [0.01832, 0.07137] | 0.26711 [0.22418, 0.31306] |

## Methods and controls

- **Event streams.** Use 14 pulses at 1 + 1.65i ticks for zero-based index i with uniform jitter up to 0.28 ticks. Both lights and the controller run 4% fast. The controller and recorder have additive uniform errors up to 0.03 and 0.08 ticks respectively. Each stream loses readings independently with probability 0.20. Delivery takes 0.2 to 2.8 ticks. The controller receives a random three-bit word. Each recorder bit flips independently with probability 0.10. Sort only delivered observations by their own timestamps.
- **Training.** Use 64 independent synthetic event sequences beginning at seed 38100000. The two logistic fits share 1567 candidate pairs, including 551 true matches, within a 2.5-tick window. Use an intercept, absolute and signed controller minus recorder time difference, and controller reading divided by 24. The coded fit adds the fraction of bits that differ. Use the [fixed optimization settings](paired-pulses-plan.md). Freeze both fits before scoring seeds 38110000–38110095 for ring and 38120000–38120095 for inlet. The fitted scores are link weights. Probability calibration was not evaluated.
- **Matching.** Rank links the first received timestamp in sorted order on one side with the first on the other, continuing to the shorter length. Fixed scores a link as one minus its absolute time difference divided by 1.25 ticks. Fixed and both fitted rules maximize positive link scores over increasing one-to-one pairs, allowing skips. Known identity pairs only the true common events. The [median slope reader](../research/paired_anchor.py) fits recorder time from controller time. One link gives its offset and zero links leave the clock unchanged. Convert all delivered images at each decision without revising past chosen columns.
- **Images.** Use [synthetic ring and inlet paths](../research/paired_view.py), [rolling row exposures](../research/paired_readout.py) and the [two-light reader](../research/paired_dual.py). The target camera clock jumps by one tick in either direction during frames four to six. Use three warm-up pairs and score frames four through eight at [delivery](../research/paired_gaps.py). The switch tracker interpolates available neighbors or predicts from four previous slots with [frozen weights](paired-arrival.json). Hits match the undistracted column. Interval is absolute error in the signed difference to the last delivered other view.
- **Controls.** Test complete records, loss on each side alone, four ticks of extra recorder delay, intact or unrelated codes, an extra unpaired recorder echo 0.35 ticks after the fourth reading when present, a persistent recorder jump or a shared rate error. Separately remove the target camera step, move each four-row light strip inward by four rows, distort both point images sideways with the changing row sine shift or remove the six-pixel competitor. Under distortion the coded tracker found 458 columns on ring A and 436 on inlet B, down from 470 and 458 with unchanged pulse records.
- **Scoring.** Exact means all available common pulses paired correctly with no extra links, including an empty match when both the true and inferred sets are empty. Individual link counts include repeated appearances at successive deadlines. The illustration uses the first evaluation path at target frame eight. Resample 96 whole paths 2000 times with seed 2020 and sorted ranks 50 and 1950. Intervals have no multiplicity adjustment. The learned timing relationship depends on the simulated origin, cadence, rate and noise. No hardware or clinical validation.

The [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) give context only. The experiment uses no patient images and labels neither stitch quality nor flow onset.

Run `python3 -B research/paired_pulses.py` to verify the design and frozen tracker, fit both matchers and regenerate the results and [browser payload](../docs/paired-pulses-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_pulses.py` for [regression tests](../research/test_paired_pulses.py).
