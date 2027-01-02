# Late timing records and tracking errors

[Ring experiment](../docs/index.html#imaging/replay) · [Inlet experiment](../docs/index.html#imaging/replay/ports) · [Plan before scoring](paired-replay-plan.md) · [Full counts](paired-replay.json) · [Code](../research/paired_replay.py) · [Tests](../research/test_paired_replay.py)

A delayed trigger record sometimes corrected the time of an image after the tracker had chosen a point. We compared updating the times in memory with repeating the previous choices using those times. We scored only the choices issued at the original deadlines.

With a persistent two-tick clock step, one-frame record delay and 25% omission probability, updating the stored times alone came within one correct choice of full replay in every geometry and camera combination. On inlet B, replay changed six earlier entries in memory. It scored 457 correct decisions out of 480, compared with 456 for updating times alone and 434 for leaving the strip unchanged. Replay corrected 27 errors and introduced four relative to leaving the strip unchanged. The small difference between replay and updating times does not establish equivalence.

## Which clock moved?

The comparison detects disagreement. Under a shared step the recorder, image strip and trigger all agreed on the wrong time. No path triggered a correction. When only the trigger moved in the opposite direction, the same residual appeared as when the strip moved. The reader then applied an unnecessary correction on 94 of 96 ring paths and 91 of 96 inlet paths. Inlet B fell from 462 to 445 correct decisions with replay.

This ambiguity applies to a reader using the strip minus trigger residual alone. Absolute cadence or another independent measurement could distinguish these cases. The generator has regular spacing and a known step size. The noise never obscures a two-tick disagreement on a received record. The experiment tests availability, attribution and downstream errors under these assumptions.

## Persistent step with delayed, incomplete records

Percentage point differences in correct columns with paired 95% descriptive intervals. Each geometry has 96 independent paths and five decisions per path. Both cameras and all controls reuse the paths. Draw 96 whole paths with replacement 2000 times, seed 1414, and take sorted ranks 50 and 1950. No multiplicity adjustment. A zero-width interval means the observed path totals gave no spread for that contrast.

| Geometry | Target | Forward minus raw | Retime minus forward | Replay minus retime | Replay minus raw |
|---|---|---:|---:|---:|---:|
| ring | A | 5.42 [3.54, 7.50] | 0.21 [0.00, 0.62] | 0.00 [0.00, 0.00] | 5.62 [3.75, 7.71] |
| ring | B | 4.58 [2.92, 6.67] | 0.42 [0.00, 1.04] | 0.00 [0.00, 0.00] | 5.00 [3.12, 7.08] |
| ports | A | 3.12 [1.46, 5.00] | 0.42 [0.00, 1.04] | -0.21 [-0.62, 0.00] | 3.33 [1.46, 5.21] |
| ports | B | 4.38 [2.08, 6.67] | 0.21 [0.00, 0.62] | 0.21 [0.00, 0.62] | 4.79 [2.50, 7.08] |

## All conditions

Changed and flagged count paths out of 96 with any true strip offset and any nonzero applied correction, respectively. Exact counts correct current offsets out of 480, including zero before a step. Revisions count earlier stored columns that changed between consecutive internal replays. One entry can change more than once. Raw through clean count correct issued columns out of 480. Clean is a matched run with the original accurate strip and the same images. Gains and losses compare replay against raw at the same deadlines.

| Geometry | Target | Condition | Changed | Flagged | Exact | Revisions | Raw | Forward | Retime | Replay | Clean | Gains | Losses |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ring | A | immediate | 96 | 96 | 480 | 0 | 447 | 476 | 476 | 476 | 476 | 31 | 2 |
| ring | A | delayed | 96 | 96 | 384 | 4 | 447 | 474 | 476 | 476 | 476 | 29 | 0 |
| ring | A | sparse | 96 | 94 | 359 | 4 | 447 | 473 | 474 | 474 | 476 | 27 | 0 |
| ring | A | stable | 0 | 0 | 480 | 0 | 476 | 476 | 476 | 476 | 476 | 0 | 0 |
| ring | A | stamp | 0 | 0 | 480 | 0 | 476 | 476 | 476 | 476 | 476 | 0 | 0 |
| ring | A | common | 96 | 0 | 93 | 0 | 447 | 447 | 447 | 447 | 476 | 0 | 0 |
| ring | A | trigger | 0 | 94 | 214 | 2 | 476 | 465 | 463 | 463 | 476 | 1 | 14 |
| ring | A | brief | 96 | 75 | 290 | 6 | 474 | 468 | 471 | 471 | 476 | 1 | 4 |
| ring | A | warp | 0 | 0 | 480 | 0 | 464 | 464 | 464 | 464 | 464 | 0 | 0 |
| ring | A | warped_step | 96 | 94 | 359 | 8 | 421 | 456 | 456 | 456 | 464 | 38 | 3 |
| ring | A | clear | 96 | 94 | 359 | 0 | 480 | 480 | 480 | 480 | 480 | 0 | 0 |
| ring | B | immediate | 96 | 96 | 480 | 0 | 436 | 465 | 465 | 465 | 465 | 31 | 2 |
| ring | B | delayed | 96 | 96 | 384 | 3 | 436 | 461 | 462 | 462 | 465 | 28 | 2 |
| ring | B | sparse | 96 | 94 | 359 | 4 | 436 | 458 | 460 | 460 | 465 | 25 | 1 |
| ring | B | stable | 0 | 0 | 480 | 0 | 465 | 465 | 465 | 465 | 465 | 0 | 0 |
| ring | B | stamp | 0 | 0 | 480 | 0 | 465 | 465 | 465 | 465 | 465 | 0 | 0 |
| ring | B | common | 96 | 0 | 93 | 0 | 436 | 436 | 436 | 436 | 465 | 0 | 0 |
| ring | B | trigger | 0 | 94 | 214 | 5 | 465 | 452 | 448 | 448 | 465 | 4 | 21 |
| ring | B | brief | 96 | 75 | 290 | 7 | 461 | 457 | 461 | 459 | 465 | 2 | 4 |
| ring | B | warp | 0 | 0 | 480 | 0 | 465 | 465 | 465 | 465 | 465 | 0 | 0 |
| ring | B | warped_step | 96 | 94 | 359 | 14 | 421 | 447 | 449 | 450 | 465 | 32 | 3 |
| ring | B | clear | 96 | 94 | 359 | 0 | 480 | 480 | 480 | 480 | 480 | 0 | 0 |
| ports | A | immediate | 96 | 96 | 480 | 0 | 436 | 462 | 462 | 462 | 462 | 30 | 4 |
| ports | A | delayed | 96 | 96 | 384 | 8 | 436 | 455 | 456 | 456 | 462 | 23 | 3 |
| ports | A | sparse | 96 | 91 | 351 | 8 | 436 | 451 | 453 | 452 | 462 | 19 | 3 |
| ports | A | stable | 0 | 0 | 480 | 0 | 462 | 462 | 462 | 462 | 462 | 0 | 0 |
| ports | A | stamp | 0 | 0 | 480 | 0 | 462 | 462 | 462 | 462 | 462 | 0 | 0 |
| ports | A | common | 96 | 0 | 103 | 0 | 436 | 436 | 436 | 436 | 462 | 0 | 0 |
| ports | A | trigger | 0 | 91 | 232 | 5 | 462 | 445 | 442 | 444 | 462 | 4 | 22 |
| ports | A | brief | 96 | 70 | 293 | 11 | 455 | 449 | 450 | 450 | 462 | 1 | 6 |
| ports | A | warp | 0 | 0 | 480 | 0 | 443 | 443 | 443 | 443 | 443 | 0 | 0 |
| ports | A | warped_step | 96 | 91 | 351 | 10 | 412 | 433 | 435 | 434 | 443 | 24 | 2 |
| ports | A | clear | 96 | 91 | 351 | 0 | 480 | 480 | 480 | 480 | 480 | 0 | 0 |
| ports | B | immediate | 96 | 96 | 480 | 0 | 434 | 462 | 462 | 462 | 462 | 34 | 6 |
| ports | B | delayed | 96 | 96 | 384 | 5 | 434 | 458 | 460 | 461 | 462 | 31 | 4 |
| ports | B | sparse | 96 | 91 | 351 | 6 | 434 | 455 | 456 | 457 | 462 | 27 | 4 |
| ports | B | stable | 0 | 0 | 480 | 0 | 462 | 462 | 462 | 462 | 462 | 0 | 0 |
| ports | B | stamp | 0 | 0 | 480 | 0 | 462 | 462 | 462 | 462 | 462 | 0 | 0 |
| ports | B | common | 96 | 0 | 103 | 0 | 434 | 434 | 434 | 434 | 462 | 0 | 0 |
| ports | B | trigger | 0 | 91 | 232 | 5 | 462 | 447 | 444 | 445 | 462 | 3 | 20 |
| ports | B | brief | 96 | 70 | 293 | 7 | 458 | 451 | 453 | 454 | 462 | 2 | 6 |
| ports | B | warp | 0 | 0 | 480 | 0 | 434 | 434 | 434 | 434 | 434 | 0 | 0 |
| ports | B | warped_step | 96 | 91 | 351 | 9 | 403 | 429 | 428 | 429 | 434 | 36 | 10 |
| ports | B | clear | 96 | 91 | 351 | 0 | 480 | 480 | 480 | 480 | 480 | 0 | 0 |

## Methods and controls

- **Inputs.** Reuse the [ring and inlet trajectories](../research/paired_view.py), [opposed row scans](../research/paired_scan.py), [bright point and detector](../research/paired_deadline.py) and [variable delivery schedule](../research/paired_gaps.py) with new seeds starting at 32100000 and 32110000. Use 96 consecutive seeds in each geometry. Each camera in turn supplies the ambiguous target on frames four through eight after three clear pairs. The second point stays six columns to one seeded side. An image without glare supplies a single candidate. Score the column of the original peak before adding glare.
- **Transport.** All image packets receive independent uniform delivery jitter of zero to 0.8 ticks. Targets add 1.5 ticks. The next clear view sometimes arrives first. Use the same emitted packets and deadlines across timing changes. No correction alters their order.
- **Clocks.** Draw onset uniformly from frames four through six and direction uniformly from −2 and +2 ticks. Seed the stream with 100 times the path seed plus 97. Each trigger samples the nominal target center plus independent uniform noise from −0.35 to +0.35 ticks. Pair by frame index. Measure the strip center by its sample mean divided by eight. A constant strip shift moves the fitted row time and center equally. If center minus trigger exceeds one tick in magnitude, estimate a two-tick offset with that sign. Otherwise estimate zero. Subtract the estimate from the measured target row time. The recorder stamp never enters the predictor.
- **Availability.** Immediate delivers each trigger with its target. Delayed delivers it at the next target decision. Sparse also omits each trigger independently with probability 0.25. A trigger arriving after the final decision has no effect. All other controls use sparse delivery. Hold the most recent available offset, starting at zero. The same trigger noise and omissions are paired across cameras and controls within a path.
- **Faults.** Immediate, delayed and sparse apply the persistent step to both recorder and strip. Stable changes neither. Stamp changes only the recorder. Common adds the same step to the trigger as well as recorder and strip. Trigger shifts only the trigger in the opposite direction. Brief shifts recorder and strip for the onset frame only. Warp distorts both views horizontally by row and time with accurate clocks. Warped_step adds the persistent recorder and strip step. Clear keeps the persistent step and omits glare.
- **Decisions.** When the next clear image has arrived, interpolate clear positions by row time. Otherwise use the original predictor on the last four nominally earlier observations, with [frozen coefficients](paired-arrival.json) and [original gap limits](../research/paired_arrival.py). Choose the closest candidate and resolve ties left. Raw uses uncorrected strip time. Forward stores each time with the correction available then. Retime updates stored times using the last available record at or before each slot and keeps earlier chosen columns. Replay also recomputes earlier choices in original delivery order with only imagery available at each earlier deadline. Current results remain immutable once issued. Clean uses the same decision rule with an accurate strip.
- **Scope.** These generated paths represent a projected mitral mark and an inlet position. The [suture detection study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) provide context only. The test does not measure physical device latency, stitch identity, fluid onset or clinical benefit.

Run `python3 -B research/paired_replay.py` to verify the plan and model digests and regenerate the report data and [browser counts](../docs/paired-replay-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_replay.py` for the focused checks.
