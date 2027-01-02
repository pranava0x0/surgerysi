# Visible rows and clock jumps during a scan

[Ring view](../docs/index.html#imaging/strips) · [Inlet view](../docs/index.html#imaging/strips/ports) · [Design before scoring](paired-strips-plan.md) · [Simulation](../research/paired_strips.py) · [Scores and plotted samples](paired-strips.json)

The [previous test](paired-reset.md) found that a real change in scan speed triggered the same alarm as a jump in the timing light. Here we kept eight light rows visible and moved four of them from the edges to the center. We measured how far the light readings fell from a straight line through those rows.

On simulated ring camera A, the residual rule called 59 of 64 one-tick jumps with the center rows visible and abstained on five. With only edge rows it called none and abstained once. A continuous adjustment of the same size produced 43 false jump calls with the center visible. With four distributed pairs the rule called all 64 full jumps and all 64 continuous adjustments. A departure from a straight line alone cannot establish that the clock jumped.

## Decisions at the designated frame

Each cell gives **jump calls / abstentions / incorrect calls** out of 64. Subtract abstentions from 64 for the number classified. Incorrect calls count missed jumps or false alarms only among those classified. A jump is present in jump, small, both and warp. Slew is continuous. Speed doubles the scan rate. Stable changes neither clock nor rate.

| Geometry | Camera | Test | Edges | Center and edges | Distributed pairs |
|---|---|---|---:|---:|---:|
| ring | A | jump | 0 / 1 / 63 | 59 / 5 / 0 | 64 / 0 / 0 |
| ring | A | slew | 0 / 1 / 0 | 43 / 10 / 43 | 64 / 0 / 64 |
| ring | A | small | 0 / 0 / 64 | 0 / 41 / 23 | 0 / 38 / 26 |
| ring | A | speed | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ring | A | both | 0 / 2 / 62 | 53 / 6 / 5 | 64 / 0 / 0 |
| ring | A | stable | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ring | A | warp | 0 / 1 / 63 | 59 / 5 / 0 | 64 / 0 / 0 |
| ring | B | jump | 0 / 3 / 61 | 59 / 5 / 0 | 64 / 0 / 0 |
| ring | B | slew | 0 / 2 / 0 | 43 / 10 / 43 | 64 / 0 / 64 |
| ring | B | small | 0 / 0 / 64 | 2 / 39 / 23 | 0 / 39 / 25 |
| ring | B | speed | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ring | B | both | 0 / 5 / 59 | 54 / 4 / 6 | 64 / 0 / 0 |
| ring | B | stable | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ring | B | warp | 0 / 3 / 61 | 59 / 5 / 0 | 64 / 0 / 0 |
| inlet | A | jump | 0 / 0 / 64 | 60 / 4 / 0 | 64 / 0 / 0 |
| inlet | A | slew | 0 / 0 / 0 | 47 / 10 / 47 | 64 / 0 / 64 |
| inlet | A | small | 0 / 0 / 64 | 4 / 44 / 16 | 0 / 41 / 23 |
| inlet | A | speed | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| inlet | A | both | 0 / 2 / 62 | 56 / 7 / 1 | 64 / 0 / 0 |
| inlet | A | stable | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| inlet | A | warp | 0 / 0 / 64 | 60 / 4 / 0 | 64 / 0 / 0 |
| inlet | B | jump | 0 / 2 / 62 | 60 / 4 / 0 | 64 / 0 / 0 |
| inlet | B | slew | 0 / 2 / 0 | 48 / 9 / 48 | 64 / 0 / 64 |
| inlet | B | small | 0 / 0 / 64 | 2 / 45 / 17 | 0 / 44 / 20 |
| inlet | B | speed | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| inlet | B | both | 0 / 2 / 62 | 58 / 4 / 2 | 64 / 0 / 0 |
| inlet | B | stable | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| inlet | B | warp | 0 / 2 / 62 | 60 / 4 / 0 | 64 / 0 / 0 |

## Paired differences

Change in jump calls in percentage points when moving four edge rows to the center. More calls during continuous adjustment are false alarms. Brackets show descriptive 95% intervals.

| Geometry | Camera | One tick | Quarter tick | Continuous |
|---|---|---:|---:|---:|
| ring | A | 92.1875 [84.3750, 98.4375] | 0.0000 [0.0000, 0.0000] | 67.1875 [54.6875, 78.1250] |
| ring | B | 92.1875 [84.3750, 98.4375] | 3.1250 [0.0000, 7.8125] | 67.1875 [56.2500, 79.6875] |
| inlet | A | 93.7500 [87.5000, 98.4375] | 6.2500 [1.5625, 12.5000] | 73.4375 [62.5000, 84.3750] |
| inlet | B | 93.7500 [87.5000, 98.4375] | 3.1250 [0.0000, 7.8125] | 75.0000 [64.0625, 85.9375] |

Guard minus residual policy mean absolute time error in ticks on the designated frame with center and edge rows. Positive values favor the residual policy. Timing includes all paths, even when the classifier abstained.

| Geometry | Camera | One tick | Faster scan | Faster with jump |
|---|---|---:|---:|---:|
| ring | A | -0.0026 [-0.0074, 0.0017] | 0.1882 [0.1586, 0.2187] | 0.0057 [-0.0083, 0.0225] |
| ring | B | -0.0101 [-0.0215, -0.0019] | 0.1793 [0.1475, 0.2114] | -0.0100 [-0.0244, 0.0048] |
| inlet | A | -0.0120 [-0.0258, -0.0018] | 0.1619 [0.1319, 0.1917] | -0.0063 [-0.0151, 0.0030] |
| inlet | B | -0.0058 [-0.0136, -0.0001] | 0.1404 [0.1131, 0.1679] | -0.0157 [-0.0255, -0.0069] |

For a faster scan alone, ring A error fell from 0.208 ticks with Guard to 0.020 with the residual policy. Inlet B error fell from 0.159 to 0.019. With both a jump and a faster scan, the residual policy on inlet B gave 0.165 ticks versus 0.111 for the current fit. Even a correctly detected jump can lead to a poor estimate if the old row delay has also changed.

## Tracking and scope

On the full jump with center and edge rows, the residual policy found 314 of 320 correct columns on ring A and 311 on inlet B. Sideways distortion reduced these to 297 and 288 while leaving light readings unchanged. The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context for the two synthetic moving marks. These scores measure image columns. There are no patient images, suture outcomes or flow labels.

## Reproduction

- Use 64 new paths per geometry, reusing each path across masks, controls and camera assignments. The [fixed design](paired-strips-plan.md) gives seed ranges, masks, thresholds and contrasts. The [renderer](../research/paired_readout.py) supplies moving marks and the nonrigid control. Only the timing light is obscured.
- Use [rolling exposures](../research/paired_reset.py) of 0.6 ticks, light periods five and ten ticks and independent integer pixel noise from −6 to +6. Jump sign is random. Select frame five or six and an offset within ±0.65 ticks of its center. Slew integrates a signed linear adjustment over 1.2 ticks around the same instant. Faster scans halve row delay from that slot, rerendering marks and lights. Camera and witness remain independent and available.
- Use the [two-period fit](../research/paired_dual.py) and take the root mean square of the short-period time residuals wrapped to the nearest five-tick cycle. Call a jump above 0.080 ticks, no jump below 0.045 and abstain otherwise. Current uses median center time and fitted row delay. Guard switches to mean camera and witness time and the warm-up row delay when signed half-scan duration differs from warm-up by more than 0.25 ticks. The residual policy makes that switch only for jump calls. True uses simulated times. The [frozen tracker](../research/paired_gaps.py) uses [existing weights](paired-arrival.json) and delivered frames for five decisions per path.
- Resample matched paths 2000 times with seed 2222, taking sorted ranks 50 and 1950. Camera assignments are paired. There is no adjustment for multiple comparisons. Fixed thresholds, idealized light response and simulated motion limit generalization.
- Run `python3 -B research/paired_strips.py` to regenerate the scores and [site data](../docs/paired-strips-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_strips.py` for the [replay tests](../research/test_paired_strips.py).
