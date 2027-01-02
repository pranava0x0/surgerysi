# Tracking with reversed time gaps

[Ring comparison](../docs/index.html#imaging/gaps) · [Inlet comparison](../docs/index.html#imaging/gaps/ports) · [Design before scoring](paired-gaps-plan.md) · [Counts and intervals](paired-gaps.json) · [Replay](../research/paired_gaps.py) · [Tests](../research/test_paired_gaps.py)

The [previous test](paired-deadline.md) let another clear image arrive before the decision. That changed the positions in memory and sometimes made the target's estimated exposure earlier than the last observation. The frozen model treats every negative time difference as a forward step of 0.75 ticks. Here we changed the sign of that step while keeping its size and the model weights fixed.

On inlet B with variable delivery and a bright point six pixels from the mark, the original tracker made 381 correct choices out of 480. Given the same four positions at each decision, changing the sign for both the forecast and the preceding intervals corrected 83 errors and introduced six, for 458 correct. When the modified tracker stored its own choices, it corrected 82 and introduced seven, for 456 correct. The sign convention accounts for part of the error even without changing which positions the reader sees.

With a jump copied onto the image clock, the same recursive comparison on inlet B changed from 366 to 399. With the copied jump and distortion together it changed from 338 to 347. A simple reader that held or interpolated the clear position reached 417 in that last condition. There is no single ranking across controls.

## Paired differences under variable delivery and fixed glare

Percentage points with descriptive 95% intervals. The first two columns compare preserving direction in all four gaps against the original rule. The third isolates direction with the gap magnitude taken before clipping. The last compares switching to interpolation when possible against always using earlier slots. Each path contributes five decisions. Resample 96 intact paths with replacement 2000 times using seed 1313 and take sorted ranks 50 and 1950. Cameras share paths within geometry. Intervals have no multiplicity adjustment.

| Geometry | Target | Shared history | Own history | Signed minus absolute, shared | Switch minus earlier, own |
|---|---|---:|---:|---:|---:|
| ring | A | 16.46 [12.92, 20.42] | 16.46 [12.92, 20.21] | 13.54 [9.38, 17.71] | 0.62 [0.00, 1.46] |
| ring | B | 15.00 [11.88, 18.75] | 14.58 [11.46, 18.12] | 12.71 [9.38, 16.25] | 1.88 [0.83, 3.12] |
| ports | A | 15.00 [11.46, 18.75] | 14.79 [11.46, 18.33] | 12.71 [9.17, 16.25] | 2.92 [1.67, 4.38] |
| ports | B | 16.04 [12.71, 19.58] | 15.62 [12.29, 19.17] | 15.00 [11.25, 19.17] | 2.92 [1.46, 4.38] |

## Identical inputs at each decision

All counts are out of 480 per row. Later counts decisions where the next nominal clear image had arrived. Negative counts targets whose estimated row time preceded the last delivered row time. These can differ because of row scanning and clock faults. Remaining columns count correct original columns. The original tracker supplies all four positions for every forecast. These comparisons diagnose a single decision at a time.

| Geometry | Target | Condition | Schedule | Later | Negative | Original | Horizon | History | Both signs | Absolute | Signed |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ring | A | fixed | jitter | 259 | 257 | 386 | 420 | 431 | 465 | 386 | 451 |
| ring | A | fixed | early | 0 | 4 | 474 | 474 | 474 | 474 | 474 | 474 |
| ring | A | fixed | late | 480 | 476 | 405 | 449 | 405 | 457 | 394 | 418 |
| ring | A | clean | jitter | 259 | 257 | 480 | 480 | 480 | 480 | 480 | 480 |
| ring | A | jump | jitter | 259 | 257 | 386 | 420 | 431 | 465 | 386 | 451 |
| ring | A | copied | jitter | 259 | 114 | 380 | 392 | 386 | 397 | 385 | 397 |
| ring | A | warp | jitter | 259 | 257 | 342 | 390 | 392 | 442 | 341 | 437 |
| ring | A | both | jitter | 259 | 114 | 324 | 340 | 335 | 354 | 324 | 356 |
| ring | B | fixed | jitter | 234 | 234 | 394 | 424 | 436 | 466 | 393 | 454 |
| ring | B | fixed | early | 0 | 4 | 457 | 457 | 456 | 456 | 457 | 456 |
| ring | B | fixed | late | 480 | 477 | 414 | 473 | 413 | 478 | 392 | 462 |
| ring | B | clean | jitter | 234 | 234 | 480 | 480 | 480 | 480 | 480 | 480 |
| ring | B | jump | jitter | 234 | 234 | 394 | 424 | 436 | 466 | 393 | 454 |
| ring | B | copied | jitter | 234 | 94 | 373 | 384 | 379 | 388 | 377 | 388 |
| ring | B | warp | jitter | 234 | 234 | 366 | 403 | 399 | 451 | 369 | 429 |
| ring | B | both | jitter | 234 | 94 | 352 | 364 | 357 | 374 | 351 | 373 |
| ports | A | fixed | jitter | 237 | 238 | 387 | 415 | 428 | 459 | 385 | 446 |
| ports | A | fixed | early | 0 | 2 | 453 | 453 | 453 | 453 | 453 | 453 |
| ports | A | fixed | late | 480 | 475 | 415 | 448 | 414 | 466 | 407 | 441 |
| ports | A | clean | jitter | 237 | 238 | 480 | 480 | 480 | 480 | 480 | 480 |
| ports | A | jump | jitter | 237 | 238 | 387 | 415 | 428 | 459 | 385 | 446 |
| ports | A | copied | jitter | 237 | 96 | 378 | 392 | 380 | 394 | 377 | 393 |
| ports | A | warp | jitter | 237 | 238 | 359 | 379 | 397 | 430 | 363 | 418 |
| ports | A | both | jitter | 237 | 96 | 342 | 354 | 351 | 368 | 345 | 368 |
| ports | B | fixed | jitter | 237 | 236 | 381 | 412 | 422 | 458 | 370 | 442 |
| ports | B | fixed | early | 0 | 5 | 456 | 456 | 456 | 456 | 456 | 456 |
| ports | B | fixed | late | 480 | 478 | 403 | 448 | 400 | 467 | 381 | 434 |
| ports | B | clean | jitter | 237 | 236 | 480 | 480 | 480 | 480 | 480 | 480 |
| ports | B | jump | jitter | 237 | 236 | 381 | 412 | 422 | 458 | 370 | 442 |
| ports | B | copied | jitter | 237 | 103 | 366 | 383 | 386 | 404 | 364 | 405 |
| ports | B | warp | jitter | 237 | 236 | 358 | 383 | 404 | 438 | 354 | 420 |
| ports | B | both | jitter | 237 | 102 | 338 | 343 | 347 | 354 | 334 | 361 |

## Each reader stores its own choices

Counts are correct original columns out of 480. The [numerical results](paired-gaps.json) also give gains and losses relative to the original on each matched decision.

| Geometry | Target | Condition | Schedule | Original | Horizon | History | Both signs | Absolute | Signed | Latest | Row | Earlier | Switch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ring | A | fixed | jitter | 386 | 433 | 432 | 465 | 389 | 453 | 435 | 463 | 474 | 477 |
| ring | A | fixed | early | 474 | 474 | 475 | 475 | 474 | 475 | 449 | 449 | 474 | 474 |
| ring | A | fixed | late | 405 | 451 | 405 | 457 | 395 | 408 | 431 | 480 | 474 | 480 |
| ring | A | clean | jitter | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 |
| ring | A | jump | jitter | 386 | 433 | 432 | 465 | 389 | 453 | 435 | 463 | 474 | 477 |
| ring | A | copied | jitter | 380 | 395 | 381 | 394 | 387 | 394 | 435 | 441 | 432 | 441 |
| ring | A | warp | jitter | 342 | 407 | 390 | 438 | 341 | 435 | 392 | 442 | 450 | 468 |
| ring | A | both | jitter | 324 | 349 | 338 | 354 | 323 | 357 | 392 | 401 | 402 | 408 |
| ring | B | fixed | jitter | 394 | 432 | 433 | 464 | 391 | 449 | 435 | 447 | 457 | 466 |
| ring | B | fixed | early | 457 | 457 | 455 | 455 | 457 | 455 | 423 | 423 | 457 | 457 |
| ring | B | fixed | late | 414 | 471 | 413 | 478 | 395 | 449 | 451 | 480 | 457 | 480 |
| ring | B | clean | jitter | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 |
| ring | B | jump | jitter | 394 | 432 | 433 | 464 | 391 | 449 | 435 | 447 | 457 | 466 |
| ring | B | copied | jitter | 373 | 388 | 381 | 391 | 377 | 393 | 435 | 438 | 430 | 443 |
| ring | B | warp | jitter | 366 | 410 | 399 | 446 | 367 | 423 | 404 | 442 | 448 | 462 |
| ring | B | both | jitter | 352 | 368 | 352 | 365 | 352 | 368 | 404 | 416 | 395 | 418 |
| ports | A | fixed | jitter | 387 | 422 | 431 | 458 | 383 | 445 | 429 | 449 | 453 | 467 |
| ports | A | fixed | early | 453 | 453 | 453 | 453 | 453 | 453 | 425 | 425 | 453 | 453 |
| ports | A | fixed | late | 415 | 446 | 414 | 467 | 408 | 429 | 448 | 479 | 453 | 479 |
| ports | A | clean | jitter | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 |
| ports | A | jump | jitter | 387 | 422 | 431 | 458 | 383 | 445 | 429 | 449 | 453 | 467 |
| ports | A | copied | jitter | 378 | 395 | 380 | 391 | 376 | 392 | 429 | 435 | 406 | 439 |
| ports | A | warp | jitter | 359 | 389 | 399 | 428 | 363 | 416 | 391 | 428 | 427 | 448 |
| ports | A | both | jitter | 342 | 358 | 350 | 362 | 345 | 368 | 391 | 396 | 374 | 403 |
| ports | B | fixed | jitter | 381 | 418 | 421 | 456 | 366 | 442 | 439 | 461 | 456 | 470 |
| ports | B | fixed | early | 456 | 456 | 456 | 456 | 456 | 456 | 438 | 438 | 456 | 456 |
| ports | B | fixed | late | 403 | 447 | 400 | 468 | 391 | 418 | 439 | 479 | 456 | 479 |
| ports | B | clean | jitter | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 | 480 |
| ports | B | jump | jitter | 381 | 418 | 421 | 456 | 366 | 442 | 439 | 461 | 456 | 470 |
| ports | B | copied | jitter | 366 | 385 | 385 | 399 | 362 | 397 | 439 | 448 | 406 | 438 |
| ports | B | warp | jitter | 358 | 390 | 402 | 434 | 351 | 414 | 406 | 436 | 433 | 449 |
| ports | B | both | jitter | 338 | 346 | 344 | 347 | 333 | 352 | 406 | 417 | 375 | 406 |

## Methods and limits

- **Paths.** Use the [synthetic geometry](../research/paired_view.py), [opposing row scans](../research/paired_scan.py) and [PV12 detector inputs](../research/paired_deadline.py). Seeds start at 31100000 for the ring and 31110000 for the inlet, with 96 consecutive seeds per geometry. Both cameras take turns as target on each path. Score target frames four through eight after three clean pairs. At delivery, choose the nearest candidate to the forecast, resolving ties left. Only the scorer receives the label, the original peak column.
- **Delivery.** Jitter adds 1.5 ticks to each scored target and independent uniform delays of zero to 0.8 ticks to all packets, drawn in capture order from seed 100 times the path seed plus 98. Early and late add 1.49 and 1.51 ticks only to targets without jitter. The nominal spacing is 1.5 ticks. These are simulation units. No reader uses undelivered packets or revises earlier choices.
- **Controls.** Fixed adds one brighter pixel six columns from the mark on the same row, with side chosen once from seed 100 times the path seed plus 99. Clean omits this point and tests the single-candidate pipeline. Jump advances the target recorder by two ticks from frame five. Copied also advances the strip used to estimate exposure at the peak row. Warp applies a changing horizontal sinusoidal distortion by row in both cameras. Both combines warp and copied. All four fault controls retain fixed glare. None of the readers uses the recorder stamp, so jump is a negative control.
- **Time differences.** Use the [stored weights](paired-arrival.json) and [feature definition](../research/paired_arrival.py). Each of three column changes is divided by its time interval, then multiplied by the horizon from the last observation to the target. Multiply these three features by the horizon again to form three more features. Add the linear prediction to the last column. Original clips all differences to 0.75–3. Horizon changes only a negative horizon to −0.75. History does that only for negative historical intervals. Both signs does both. Absolute clips the absolute differences to the same bounds. Signed restores direction after absolute clipping. Zero stays positive at the floor. The original predictor was trained for forward forecasts. Reversing a sign probes its behavior outside that design.
- **Baselines.** Latest uses the last clear position. Row interpolates between adjacent clear positions by estimated row time when both have arrived, otherwise holding the earlier position. Fractions are bounded to the segment with midpoint fallback for non-increasing endpoints. Earlier uses only nominally earlier delivered slots in capture order with the original predictor. Switch uses Row with two neighbors and Earlier otherwise.
- **Scope.** Ring tracks a projected mitral mark and inlet tracks a point on a simulated port. The [suture detection study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context only. These generated images cannot establish stitch identity, flow onset, hardware performance or clinical benefit.

Run `python3 -B research/paired_gaps.py` to check the design and model digests and regenerate the JSON and [browser data](../docs/paired-gaps-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_gaps.py` to verify.
