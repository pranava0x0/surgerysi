# When the ambiguous image arrives second

[Ring comparison](../docs/index.html#imaging/deadline) · [Inlet comparison](../docs/index.html#imaging/deadline/ports) · [Design recorded before scoring](paired-deadline-plan.md) · [All counts and intervals](paired-deadline.json) · [Run code](../research/paired_deadline.py) · [Tests](../research/test_paired_deadline.py)

In the [previous test](paired-feedback.md) the clear camera was late. Here the image with two candidate points arrives just before or just after the next clear view. On the ring with camera A as the target and a fixed bright point, the frozen tracker selected the correct column in 475 of 480 decisions before the boundary and 395 after it. A midpoint rule went from 448 to 469. Excluding nominally later captures kept the tracker at 475. The extra view changed which positions entered the forecast.

With a moving second point, the detector sometimes removed the correct column before any method could choose it. For inlet B this happened 139 times. The row clock method then reached 339 of 480 with the later view, two short of the 341 available columns. In another 21 decisions the two points shared a column. A correct column cannot establish identity in those frames.

## Paired changes in accuracy

Each entry is a percentage point change with a descriptive 95% interval in brackets. The first two changes compare later versus earlier arrival of the target. The last compares two readers at the later deadline. Each geometry has 96 fresh paths, each scored at five decisions. The same paths serve both cameras and all controls. Resample whole paths with replacement 2000 times, keeping each comparison paired (seed 1212, sorted draws 50 and 1950 counting from one). These intervals describe the generator, with no adjustment for multiple comparisons. The ring B tracker interval for a moving point includes zero.

| Geometry | Target | Point | Tracker change | Midpoint change | Late midpoint minus late tracker |
|---|---|---|---:|---:|---:|
| ring | A | fixed | -16.67 [-20.62, -12.92] | 4.38 [1.67, 7.29] | 15.42 [12.50, 18.54] |
| ring | A | moving | -5.21 [-8.33, -2.29] | 2.08 [0.62, 3.54] | 6.88 [4.38, 9.38] |
| ring | B | fixed | -7.92 [-10.83, -5.00] | 11.88 [8.75, 15.21] | 10.42 [7.50, 13.12] |
| ring | B | moving | -1.67 [-3.75, 0.42] | 5.42 [3.12, 7.92] | 2.92 [1.46, 4.58] |
| ports | A | fixed | -10.21 [-13.33, -7.08] | 8.12 [5.62, 10.62] | 13.12 [10.42, 15.62] |
| ports | A | moving | -4.58 [-7.29, -1.88] | 2.29 [0.62, 4.17] | 7.50 [5.21, 9.79] |
| ports | B | fixed | -11.04 [-13.75, -8.12] | 7.29 [5.21, 9.58] | 13.33 [10.83, 16.04] |
| ports | B | moving | -3.75 [-6.25, -1.25] | 3.54 [1.67, 5.42] | 5.83 [3.96, 7.92] |

## Timing and motion controls

Counts show decisions with the original column out of 480. Arrows compare 1.49 → 1.51 ticks of added delay. Missing counts excluded original columns, and shared counts coincident points. Both stay in the denominator. The [machine-readable results](paired-deadline.json) also give paths correct at the final decision and throughout, out of 96.

| Geometry | Target | Condition | Latest clear | Tracker | Earlier slots | Midpoint | Recorder | Row clock | Missing | Shared |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ring | A | fixed | 448 → 419 | 475 → 395 | 475 → 475 | 448 → 469 | 448 → 469 | 448 → 480 | 0 | 0 |
| ring | A | moving | 387 → 379 | 389 → 364 | 389 → 389 | 387 → 397 | 387 → 397 | 387 → 398 | 82 | 15 |
| ring | A | clean | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 0 | 0 |
| ring | A | jump | 448 → 419 | 475 → 395 | 475 → 475 | 448 → 469 | 448 → 430 | 448 → 480 | 0 | 0 |
| ring | A | copied | 448 → 419 | 430 → 388 | 430 → 430 | 448 → 469 | 448 → 430 | 448 → 437 | 0 | 0 |
| ring | A | warp | 396 → 393 | 450 → 370 | 450 → 450 | 396 → 461 | 396 → 461 | 396 → 480 | 0 | 0 |
| ring | A | both | 396 → 393 | 410 → 360 | 410 → 410 | 396 → 461 | 396 → 409 | 396 → 415 | 0 | 0 |
| ring | B | fixed | 415 → 450 | 460 → 422 | 460 → 460 | 415 → 472 | 415 → 472 | 415 → 480 | 0 | 0 |
| ring | B | moving | 378 → 401 | 398 → 390 | 398 → 398 | 378 → 404 | 378 → 404 | 378 → 407 | 73 | 13 |
| ring | B | clean | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 0 | 0 |
| ring | B | jump | 415 → 450 | 460 → 422 | 460 → 460 | 415 → 472 | 415 → 453 | 415 → 480 | 0 | 0 |
| ring | B | copied | 415 → 450 | 436 → 409 | 436 → 436 | 415 → 472 | 415 → 453 | 415 → 459 | 0 | 0 |
| ring | B | warp | 386 → 397 | 444 → 367 | 444 → 444 | 386 → 467 | 386 → 467 | 386 → 480 | 0 | 0 |
| ring | B | both | 386 → 397 | 405 → 356 | 405 → 405 | 386 → 467 | 386 → 418 | 386 → 423 | 0 | 0 |
| ports | A | fixed | 429 → 435 | 454 → 405 | 454 → 454 | 429 → 468 | 429 → 468 | 429 → 478 | 0 | 0 |
| ports | A | moving | 332 → 326 | 329 → 307 | 329 → 329 | 332 → 343 | 332 → 343 | 332 → 348 | 131 | 30 |
| ports | A | clean | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 0 | 0 |
| ports | A | jump | 429 → 435 | 454 → 405 | 454 → 454 | 429 → 468 | 429 → 439 | 429 → 478 | 0 | 0 |
| ports | A | copied | 429 → 435 | 411 → 390 | 411 → 411 | 429 → 468 | 429 → 439 | 429 → 448 | 0 | 0 |
| ports | A | warp | 405 → 410 | 434 → 379 | 434 → 434 | 405 → 453 | 405 → 453 | 405 → 476 | 0 | 0 |
| ports | A | both | 405 → 410 | 390 → 365 | 390 → 390 | 405 → 453 | 405 → 415 | 405 → 421 | 0 | 0 |
| ports | B | fixed | 438 → 442 | 462 → 409 | 462 → 462 | 438 → 473 | 438 → 473 | 438 → 478 | 0 | 0 |
| ports | B | moving | 318 → 312 | 325 → 307 | 325 → 325 | 318 → 335 | 318 → 335 | 318 → 339 | 139 | 21 |
| ports | B | clean | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 480 → 480 | 0 | 0 |
| ports | B | jump | 438 → 442 | 462 → 409 | 462 → 462 | 438 → 473 | 438 → 453 | 438 → 478 | 0 | 0 |
| ports | B | copied | 438 → 442 | 416 → 397 | 416 → 416 | 438 → 473 | 438 → 453 | 438 → 459 | 0 | 0 |
| ports | B | warp | 413 → 399 | 438 → 375 | 438 → 438 | 413 → 463 | 413 → 463 | 413 → 468 | 0 | 0 |
| ports | B | both | 413 → 399 | 383 → 364 | 383 → 383 | 413 → 463 | 413 → 419 | 413 → 428 | 0 | 0 |

The recorder jump alone changed the recorder interpolation and left the row clock scores unchanged. Copying that jump onto the strip also changed the row clock scores. For example, with the later view on inlet B the row clock fell from 478 to 459. Distortion alone yielded 468 and combining it with the copied jump yielded 428. Clean images offer a single candidate, so a perfect score there checks the pipeline without testing disambiguation.

## Reproduction and limits

Run `python3 -B research/paired_deadline.py` from the project root. The script checks the design and [stored model](paired-arrival.json) by digest and writes the result and [browser data](../docs/paired-deadline-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_deadline.py` to verify.

- [Synthetic motion](../research/paired_view.py) uses consecutive seeds starting at 30100000 for the ring and 30110000 for the inlet. An independent path at seed plus 100000 supplies only the second point's column. The row is shared. These are generated trajectories from one motion family.
- [Opposing row scans](../research/paired_scan.py) and [staggered deliveries](../research/paired_arrival.py) give alternating nominal captures spaced 1.50 ticks apart. Each ordinary delivery follows its nominal capture by 1.45 ticks. After three clean pairs, delay only target frames four through eight. Score each once at its arrival. The later schedule admits one extra clear observation. No unreceived image enters a decision. Nominal order does not guarantee row exposure order.
- Fixed adds a single bright pixel six columns to a seeded side of the clean peak on its row. Moving uses the independent column. Both raise the peak intensity by one. The detector keeps a second local peak only at least four columns away. Clean omits the bright pixel. Jump advances the target recorder by two ticks from frame five. Copied also advances its image clock. Warp applies the changing sinusoidal horizontal displacement to both cameras. Both combines warp and copied. These four fault controls use the fixed point. Clock edits never change delivery.
- Latest clear chooses the candidate closest to the last delivered clear position. The [frozen tracker](../research/paired_feedback.py) feeds its own choices back into the last four delivered positions. Earlier slots keeps only earlier nominal captures in capture order. The predictor was trained to forecast forward. It clips time differences to 0.75–3 ticks, including reversed differences. A later clear image can therefore produce an inappropriate forward forecast. The controls do not isolate clipping from history replacement.
- Midpoint averages the clear columns on either side of the target. Recorder and row clock interpolate using the corresponding time estimates. Fractions stay within the segment, with a midpoint fallback if the endpoints do not increase. All three use the earlier clear column alone when the later one has yet to arrive. Ties go left.

The ring point represents a projected mark in the [mitral tracking workflow](../docs/index.html#cardiothoracic/adult). The inlet represents position in the [prolapse imaging workflow](../docs/index.html#urogynecology/prolapse). See the [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) for context only. Neither supplied frames or measurements. These results cannot establish stitch identity, fluid onset, performance on physical devices or a preferred waiting time.
