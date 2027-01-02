# Timing from rolling image patches

[Mitral mark](../docs/index.html#imaging/patch) · [Inlet](../docs/index.html#imaging/patch/ports) · [Original plan](paired-patch-plan.md) · [Follow-up design](paired-patch-followup.md) · [Data and example pixels](paired-patch.json) · [Code](../research/paired_patch.py) · [Tests](../research/test_paired_patch.py)

With a shared clock jump, a tracker could choose the correct image column while both clocks were wrong. In the first simulation, correcting only the target camera brought its mean absolute timing error down to 0.011 ticks on ring A. Tracking fell from 469 to 459 correct choices in 480 decisions. The second camera still used its shifted time.

We then tested four correction policies on new paths. With the shared jump on ring A, correcting both cameras reached 470 correct decisions, compared with 443 for the target alone and 467 for neither. The small difference from leaving both untouched matters. Two shifted clocks can preserve the interval between images. Correcting one can disrupt it. These comparisons do not establish timing accuracy from tracking success.

## Follow-up on new paths

This follow-up was designed after seeing the first results. Both cameras see complete patches. Starting at frame four, apply row rotation independently to the indicated streams. Earlier observations, delivery deadlines, tracker weights and images stay fixed. The other camera supplies the clear view. Each count is out of 480. The last column is both minus target alone in percentage points with a paired 95% interval.

| Geometry | Target | Condition | Neither | Target | Other | Both | Difference |
|---|---|---|---:|---:|---:|---:|---:|
| ring | A | stable | 469 | 469 | 469 | 470 | 0.21 [0.00, 0.62] |
| ring | A | shared | 467 | 443 | 452 | 470 | 5.62 [3.54, 7.92] |
| ring | A | step | 452 | 469 | 452 | 470 | 0.21 [0.00, 0.62] |
| ring | A | drifting_step | 452 | 452 | 465 | 469 | 3.54 [1.67, 5.42] |
| ring | B | stable | 464 | 464 | 464 | 464 | 0.00 [0.00, 0.00] |
| ring | B | shared | 461 | 439 | 442 | 464 | 5.21 [3.33, 7.29] |
| ring | B | step | 443 | 464 | 442 | 464 | 0.00 [0.00, 0.00] |
| ring | B | drifting_step | 443 | 440 | 457 | 462 | 4.58 [2.71, 6.46] |
| ports | A | stable | 463 | 463 | 463 | 463 | 0.00 [0.00, 0.00] |
| ports | A | shared | 461 | 446 | 436 | 463 | 3.54 [1.67, 5.42] |
| ports | A | step | 436 | 463 | 436 | 463 | 0.00 [0.00, 0.00] |
| ports | A | drifting_step | 436 | 439 | 458 | 463 | 5.00 [3.12, 7.08] |
| ports | B | stable | 464 | 464 | 464 | 464 | 0.00 [0.00, 0.00] |
| ports | B | shared | 460 | 439 | 445 | 464 | 5.21 [2.71, 7.92] |
| ports | B | step | 445 | 464 | 445 | 464 | 0.00 [0.00, 0.00] |
| ports | B | drifting_step | 445 | 444 | 464 | 466 | 4.58 [2.29, 6.88] |

## First experiment

The [previous beacon study](paired-beacon.md) sampled an ideal exposure center. Here each row receives light at a different instant. Covering the bottom 40 rows shifts the average toward the first rows. On ring A with cover and a target clock jump, accounting for row time reduced mean absolute error from 0.902 to 0.012 ticks. With a drifting light source and target jump, the same reader had 1.522 ticks of error. Subtracting the latest delivered reference camera residual reduced that to 0.123. That subtraction also cancels part or all of a clock jump shared by the cameras.

### Planned paired contrasts

The first three columns of differences are in ticks. Positive means the second method has less absolute error. The last is the change in correct columns in percentage points over all five decisions per path. Each interval resamples intact paths.

| Geometry | Target | Cover + jump, pooled minus rotated | Drift + jump, rotated minus relative | Shared jump, rotated minus relative | Drift + jump, relative minus rotated tracking |
|---|---|---:|---:|---:|---:|
| ring | A | 0.890 [0.860, 0.941] | 1.399 [1.378, 1.418] | -1.371 [-1.419, -1.326] | 5.42 [3.33, 7.50] |
| ring | B | 0.918 [0.879, 0.967] | 1.540 [1.520, 1.560] | -1.587 [-1.589, -1.584] | 3.75 [2.08, 5.42] |
| ports | A | 0.907 [0.873, 0.953] | 1.350 [1.330, 1.373] | -1.404 [-1.447, -1.362] | 5.21 [3.33, 7.08] |
| ports | B | 0.948 [0.905, 1.004] | 1.489 [1.468, 1.510] | -1.587 [-1.590, -1.585] | 7.29 [4.79, 9.79] |

### Timing error and position

Each reader column gives mean absolute error in ticks from onset and correct image columns over all 480 decisions. Timing averages each path first. N counts target observations from onset, including missing patches. The same assigned onset defines the scoring window without a jump. The [data](paired-patch.json) also report accepted counts, errors above half a tick and correct columns from onset.

| Geometry | Target | Condition | N | Raw | Pooled | Rotated | Relative |
|---|---|---|---:|---:|---:|---:|---:|
| ring | A | step | 370 | 1.600 / 452 | 0.012 / 473 | 0.011 / 473 | 0.015 / 473 |
| ring | A | stable | 370 | 0.000 / 473 | 0.012 / 473 | 0.011 / 473 | 0.015 / 473 |
| ring | A | cover | 370 | 0.000 / 473 | 0.873 / 465 | 0.012 / 473 | 0.015 / 473 |
| ring | A | covered_step | 370 | 1.600 / 452 | 0.902 / 465 | 0.012 / 473 | 0.015 / 473 |
| ring | A | glare | 370 | 1.600 / 452 | 0.016 / 473 | 0.012 / 473 | 0.015 / 473 |
| ring | A | missing | 370 | 1.600 / 452 | 0.657 / 461 | 0.657 / 461 | 0.659 / 461 |
| ring | A | drift | 370 | 0.000 / 473 | 1.522 / 446 | 1.522 / 446 | 0.123 / 472 |
| ring | A | drifting_step | 370 | 1.600 / 452 | 1.522 / 446 | 1.522 / 446 | 0.123 / 472 |
| ring | A | combined | 370 | 1.600 / 452 | 1.491 / 456 | 1.452 / 448 | 0.129 / 472 |
| ring | A | shared | 370 | 1.600 / 469 | 0.012 / 459 | 0.011 / 459 | 1.382 / 471 |
| ring | A | warp | 370 | 0.000 / 454 | 0.012 / 454 | 0.011 / 454 | 0.015 / 454 |
| ring | A | warped_step | 370 | 1.600 / 424 | 0.902 / 437 | 0.012 / 454 | 0.015 / 454 |
| ring | A | clear | 370 | 1.600 / 480 | 0.012 / 480 | 0.011 / 480 | 0.015 / 480 |
| ring | B | step | 370 | 1.600 / 443 | 0.012 / 459 | 0.011 / 459 | 0.015 / 459 |
| ring | B | stable | 370 | 0.000 / 459 | 0.012 / 459 | 0.011 / 459 | 0.015 / 459 |
| ring | B | cover | 370 | 0.000 / 459 | 0.874 / 453 | 0.012 / 459 | 0.016 / 459 |
| ring | B | covered_step | 370 | 1.600 / 443 | 0.931 / 453 | 0.012 / 459 | 0.016 / 459 |
| ring | B | glare | 370 | 1.600 / 443 | 0.015 / 459 | 0.012 / 459 | 0.015 / 459 |
| ring | B | missing | 370 | 1.600 / 443 | 0.657 / 454 | 0.657 / 454 | 0.658 / 455 |
| ring | B | drift | 370 | 0.000 / 459 | 1.639 / 441 | 1.640 / 441 | 0.099 / 459 |
| ring | B | drifting_step | 370 | 1.600 / 443 | 1.639 / 441 | 1.640 / 441 | 0.099 / 459 |
| ring | B | combined | 370 | 1.600 / 443 | 1.673 / 446 | 1.709 / 441 | 0.112 / 459 |
| ring | B | shared | 370 | 1.600 / 457 | 0.012 / 437 | 0.011 / 437 | 1.598 / 458 |
| ring | B | warp | 370 | 0.000 / 455 | 0.012 / 455 | 0.011 / 455 | 0.015 / 455 |
| ring | B | warped_step | 370 | 1.600 / 428 | 0.931 / 432 | 0.012 / 455 | 0.016 / 455 |
| ring | B | clear | 370 | 1.600 / 480 | 0.012 / 480 | 0.011 / 480 | 0.015 / 480 |
| ports | A | step | 406 | 1.600 / 436 | 0.011 / 460 | 0.011 / 460 | 0.016 / 461 |
| ports | A | stable | 406 | 0.000 / 460 | 0.011 / 460 | 0.011 / 460 | 0.016 / 461 |
| ports | A | cover | 406 | 0.000 / 460 | 0.872 / 458 | 0.011 / 460 | 0.016 / 461 |
| ports | A | covered_step | 406 | 1.600 / 436 | 0.918 / 457 | 0.011 / 460 | 0.016 / 461 |
| ports | A | glare | 406 | 1.600 / 436 | 0.015 / 460 | 0.011 / 460 | 0.016 / 461 |
| ports | A | missing | 406 | 1.600 / 436 | 0.664 / 449 | 0.663 / 449 | 0.666 / 449 |
| ports | A | drift | 406 | 0.000 / 460 | 1.472 / 435 | 1.472 / 435 | 0.121 / 460 |
| ports | A | drifting_step | 406 | 1.600 / 436 | 1.472 / 435 | 1.472 / 435 | 0.121 / 460 |
| ports | A | combined | 406 | 1.600 / 436 | 1.515 / 444 | 1.403 / 437 | 0.132 / 460 |
| ports | A | shared | 406 | 1.600 / 459 | 0.011 / 438 | 0.011 / 438 | 1.415 / 460 |
| ports | A | warp | 406 | 0.000 / 445 | 0.011 / 445 | 0.011 / 445 | 0.016 / 445 |
| ports | A | warped_step | 406 | 1.600 / 407 | 0.918 / 430 | 0.011 / 445 | 0.016 / 445 |
| ports | A | clear | 406 | 1.600 / 480 | 0.011 / 480 | 0.011 / 480 | 0.016 / 480 |
| ports | B | step | 406 | 1.600 / 429 | 0.012 / 460 | 0.012 / 460 | 0.016 / 460 |
| ports | B | stable | 406 | 0.000 / 461 | 0.012 / 460 | 0.012 / 460 | 0.016 / 460 |
| ports | B | cover | 406 | 0.000 / 461 | 0.875 / 437 | 0.012 / 460 | 0.016 / 460 |
| ports | B | covered_step | 406 | 1.600 / 429 | 0.960 / 438 | 0.012 / 460 | 0.016 / 460 |
| ports | B | glare | 406 | 1.600 / 429 | 0.016 / 460 | 0.012 / 460 | 0.016 / 460 |
| ports | B | missing | 406 | 1.600 / 429 | 0.664 / 448 | 0.664 / 448 | 0.666 / 448 |
| ports | B | drift | 406 | 0.000 / 461 | 1.591 / 426 | 1.591 / 426 | 0.102 / 461 |
| ports | B | drifting_step | 406 | 1.600 / 429 | 1.591 / 426 | 1.591 / 426 | 0.102 / 461 |
| ports | B | combined | 406 | 1.600 / 429 | 1.551 / 432 | 1.661 / 426 | 0.119 / 459 |
| ports | B | shared | 406 | 1.600 / 461 | 0.012 / 440 | 0.012 / 440 | 1.599 / 460 |
| ports | B | warp | 406 | 0.000 / 435 | 0.012 / 436 | 0.012 / 436 | 0.016 / 436 |
| ports | B | warped_step | 406 | 1.600 / 404 | 0.960 / 415 | 0.012 / 436 | 0.016 / 437 |
| ports | B | clear | 406 | 1.600 / 480 | 0.012 / 480 | 0.012 / 480 | 0.016 / 480 |

## Reproduction and limits

- **Acquisition.** Use [synthetic trajectories](../research/paired_view.py), [opposing row exposures](../research/paired_scan.py), [irregular frame times](../research/paired_beacon.py) and [delivery jitter](../research/paired_gaps.py). The first run starts at seeds 34100000 and 34110000 for ring and inlet. The follow-up uses 34200000 and 34210000. Each range has 96 consecutive seeds. Cameras exchange target and reference roles on the same paths. Score frames four through eight. The ninth supplies only a possible clear neighbor. Each trial draws an onset in frames four through six and a sign for the 1.6-tick step using [the earlier timing design](../research/paired_replay.py).
- **Patch.** Four columns beside the simulated view encode cosine, inverted cosine, sine and inverted sine across 56 rows. For row y, sample at frame center plus or minus 1.2 times (y − 27.5) / 27.5 ticks. The beacon period is five ticks. Drift changes its rate by 8% from time zero in the direction of the clock step. For angular frequency w, the average over the centered 0.6-tick window scales amplitude 90 by sin(0.3w)/(0.3w). Round each channel, add 128 and independent integer noise from −6 through +6 with seed 100 times the path seed plus 95. Keep noise fixed across conditions. The patch is simulated separately, so it never enters the motion detector.
- **Clock readers.** Raw takes the reported time. Pooled subtracts opposite channels and sums the resulting vectors. Rotated first turns each vector back to frame center using the calibrated scan direction, row delay and nominal light rate. Reject vectors shorter than 60 and require at least eight rows. Subtract the phase time from the measured strip mean. Relative also subtracts the rotated residual of the other camera's latest delivered image. Wrap each final correction to the nearest five-tick cycle and subtract it from the target row time. This assumes a limited offset range. No unavailable patch is carried forward. Missing estimates leave the original time unchanged. The first experiment keeps all reference camera times as received.
- **Conditions.** Stable and step use complete patches. Cover keeps only the first 16 rows, alone or with a step (covered_step). Glare saturates the middle 32 rows with a step. Missing erases the target patch in frames five and seven with a step. Drift runs alone, with a step (drifting_step) or with step and cover (combined). Shared shifts both camera clocks by slot. Warp applies changing horizontal row distortion to the two tracking views. Warped_step combines distortion, step and cover. Clear retains the step without the competing bright point. All other conditions include a point six columns away. Example patches use the first path at target frame seven.
- **Tracking.** Use the [peak detector](../research/paired_deadline.py) and [switch rule](../research/paired_gaps.py) with [stored weights](paired-arrival.json). Interpolate between clear views when both neighbors have arrived. Otherwise predict from earlier slots using the reader's own previous choices. Choose at delivery, breaking ties left. Score the peak column before glare was added. A hit cannot establish physical identity. The clear control with one candidate tests the scoring pipeline.
- **Uncertainty.** Each paired interval uses 2000 resamples of 96 whole paths with replacement and sorted ranks 50 and 1950. Seeds are 1616 and 1617 for the two runs. These are descriptive intervals without adjustment for multiple comparisons. Rate sign and jump sign are coupled. Scan direction and nominal frequency are known. Neither the light sensor nor its calibration was tested on hardware.

The [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) provide context only. No clinical, stitch identity or flow onset conclusions follow from these simulated images.

Run `python3 -B research/paired_patch.py` to check the plans and model, then regenerate the data and [browser payload](../docs/paired-patch-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_patch.py` to verify.
