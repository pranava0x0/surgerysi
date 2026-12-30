# Periodic timing references during irregular capture

[Ring comparison](../docs/index.html#imaging/beacon) · [Inlet comparison](../docs/index.html#imaging/beacon/ports) · [Plan before scoring](paired-beacon-plan.md) · [Counts and intervals](paired-beacon.json) · [Replay code](../research/paired_beacon.py) · [Tests](../research/test_paired_beacon.py)

When the image clock and trigger jumped together, their difference did not reveal the fault in [the previous experiment](paired-replay.md). We added a simulated optical reference with two intensity readings per exposure. They encode a position on a repeating cycle. We varied capture spacing independently of delivery jitter.

On ring camera A with the shared jump, the trigger reader chose the original column in 452 of 480 decisions. A five-tick beacon reader chose it in 470. When only the beacon jumped, the trigger reader reached 475 and the beacon reader fell to 457. In that control the beacon reader applied a false correction to 323 accurate strip times. The beacon helps only under specific assumptions about the reference.

## Direction and ambiguity

The simulated jumps are two ticks forward or backward. Those two times differ by four ticks. On a four-tick cycle both produce exactly the same phase. On a five-tick cycle the two phases are one tick apart at their closest. Thus the four-tick beacon alone could never choose a unique direction for a true two-tick strip shift in this simulation. On ring A, when just the strip jumped, combining the four-tick phase candidates with the trigger raised the position score from 452 to 469. The same combination scored 452 when both clocks jumped together.

Clock attribution and tracking have different requirements. For the shared fault with five-tick timing on ring A, both offsets were identified correctly in 271 decisions, incorrectly in nine and left unresolved in 200. These totals include pre-jump frames. The beacon position reader needs only the strip offset and can still issue a choice without the trigger. A correct column alone cannot establish which clock failed.

## Planned paired changes in correct columns

Each cell gives percentage points with a descriptive 95% interval. Each geometry has 96 new paths with five target decisions per camera. Compare the same paths and noise draws throughout. Resample 96 whole paths with replacement 2000 times using seed 1515. Take sorted ranks 50 and 1950. Cameras reuse paths within each geometry. Intervals have no multiplicity adjustment.

| Geometry | Camera | Shared fault, beacon minus trigger at 5 | Trigger fault, beacon minus trigger at 5 | Strip fault, beacon 5 minus 4 | Strip fault, agreement minus beacon at 4 |
|---|---|---:|---:|---:|---:|
| ring | A | 3.75 [2.08, 5.62] | 4.79 [2.71, 6.88] | 3.75 [2.08, 5.62] | 3.54 [1.88, 5.42] |
| ring | B | 3.12 [1.46, 5.00] | 3.33 [1.67, 5.42] | 3.12 [1.46, 5.00] | 2.29 [1.04, 3.54] |
| ports | A | 2.71 [1.04, 4.58] | 4.58 [2.92, 6.25] | 2.71 [1.04, 4.58] | 2.29 [0.62, 4.17] |
| ports | B | 3.12 [1.46, 4.79] | 2.92 [1.04, 4.79] | 3.12 [1.46, 4.79] | 2.50 [1.04, 4.17] |

## Clock assignments and position scores

All counts are out of 480 per row. Right and wrong refer to assigning the exact signed pair of strip and trigger offsets, including zero. Unresolved includes missing readings and nonunique or incompatible candidates. The last five columns count correct issued image columns for each reader. The accurate reference uses the same images and intact strip. The [full results](paired-beacon.json) include accepted estimates, errors among them, correct applied offsets including fallback and false changes to accurate strips for every reader.

| Geometry | Camera | Condition | Period | Right | Wrong | Unresolved | Raw | Trigger | Beacon | Agreement | Accurate |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ring | A | stable | 4 | 272 | 0 | 208 | 475 | 475 | 475 | 475 | 475 |
| ring | A | stable | 5 | 271 | 0 | 209 | 475 | 475 | 475 | 475 | 475 |
| ring | A | strip | 4 | 58 | 0 | 422 | 452 | 473 | 452 | 469 | 475 |
| ring | A | strip | 5 | 271 | 0 | 209 | 452 | 473 | 470 | 469 | 475 |
| ring | A | trigger | 4 | 58 | 0 | 422 | 475 | 452 | 475 | 475 | 475 |
| ring | A | trigger | 5 | 271 | 9 | 200 | 475 | 452 | 475 | 475 | 475 |
| ring | A | shared | 4 | 58 | 0 | 422 | 452 | 452 | 452 | 452 | 475 |
| ring | A | shared | 5 | 271 | 9 | 200 | 452 | 452 | 470 | 452 | 475 |
| ring | A | beacon | 4 | 58 | 0 | 422 | 475 | 475 | 475 | 475 | 475 |
| ring | A | beacon | 5 | 57 | 224 | 199 | 475 | 475 | 457 | 475 | 475 |
| ring | A | all | 4 | 58 | 216 | 206 | 452 | 452 | 452 | 452 | 475 |
| ring | A | all | 5 | 57 | 215 | 208 | 452 | 452 | 452 | 452 | 475 |
| ring | A | offgrid | 4 | 58 | 0 | 422 | 458 | 470 | 458 | 458 | 475 |
| ring | A | offgrid | 5 | 57 | 15 | 408 | 458 | 470 | 460 | 458 | 475 |
| ring | A | warp | 4 | 272 | 0 | 208 | 464 | 464 | 464 | 464 | 464 |
| ring | A | warp | 5 | 271 | 0 | 209 | 464 | 464 | 464 | 464 | 464 |
| ring | A | warped_step | 4 | 58 | 0 | 422 | 423 | 450 | 423 | 443 | 464 |
| ring | A | warped_step | 5 | 271 | 0 | 209 | 423 | 450 | 455 | 443 | 464 |
| ring | A | clear | 4 | 58 | 0 | 422 | 480 | 480 | 480 | 480 | 480 |
| ring | A | clear | 5 | 271 | 0 | 209 | 480 | 480 | 480 | 480 | 480 |
| ring | B | stable | 4 | 272 | 0 | 208 | 463 | 463 | 463 | 463 | 463 |
| ring | B | stable | 5 | 274 | 0 | 206 | 463 | 463 | 463 | 463 | 463 |
| ring | B | strip | 4 | 57 | 0 | 423 | 447 | 458 | 447 | 458 | 463 |
| ring | B | strip | 5 | 274 | 0 | 206 | 447 | 458 | 462 | 458 | 463 |
| ring | B | trigger | 4 | 57 | 0 | 423 | 463 | 447 | 463 | 463 | 463 |
| ring | B | trigger | 5 | 274 | 9 | 197 | 463 | 447 | 463 | 463 | 463 |
| ring | B | shared | 4 | 57 | 0 | 423 | 447 | 447 | 447 | 447 | 463 |
| ring | B | shared | 5 | 274 | 7 | 199 | 447 | 447 | 462 | 447 | 463 |
| ring | B | beacon | 4 | 57 | 0 | 423 | 463 | 463 | 463 | 463 | 463 |
| ring | B | beacon | 5 | 58 | 223 | 199 | 463 | 463 | 447 | 463 | 463 |
| ring | B | all | 4 | 57 | 214 | 209 | 447 | 447 | 447 | 447 | 463 |
| ring | B | all | 5 | 58 | 215 | 207 | 447 | 447 | 447 | 447 | 463 |
| ring | B | offgrid | 4 | 57 | 0 | 423 | 452 | 457 | 452 | 454 | 463 |
| ring | B | offgrid | 5 | 58 | 22 | 400 | 452 | 457 | 454 | 454 | 463 |
| ring | B | warp | 4 | 272 | 0 | 208 | 453 | 453 | 453 | 453 | 453 |
| ring | B | warp | 5 | 274 | 0 | 206 | 453 | 453 | 453 | 453 | 453 |
| ring | B | warped_step | 4 | 57 | 0 | 423 | 418 | 446 | 418 | 444 | 453 |
| ring | B | warped_step | 5 | 274 | 0 | 206 | 418 | 446 | 451 | 444 | 453 |
| ring | B | clear | 4 | 57 | 0 | 423 | 480 | 480 | 480 | 480 | 480 |
| ring | B | clear | 5 | 274 | 0 | 206 | 480 | 480 | 480 | 480 | 480 |
| ports | A | stable | 4 | 292 | 0 | 188 | 470 | 470 | 470 | 470 | 470 |
| ports | A | stable | 5 | 297 | 0 | 183 | 470 | 470 | 470 | 470 | 470 |
| ports | A | strip | 4 | 67 | 0 | 413 | 454 | 467 | 454 | 465 | 470 |
| ports | A | strip | 5 | 297 | 0 | 183 | 454 | 467 | 467 | 465 | 470 |
| ports | A | trigger | 4 | 67 | 0 | 413 | 470 | 448 | 470 | 470 | 470 |
| ports | A | trigger | 5 | 297 | 9 | 174 | 470 | 448 | 470 | 470 | 470 |
| ports | A | shared | 4 | 67 | 0 | 413 | 454 | 454 | 454 | 454 | 470 |
| ports | A | shared | 5 | 297 | 12 | 171 | 454 | 454 | 467 | 454 | 470 |
| ports | A | beacon | 4 | 67 | 0 | 413 | 470 | 470 | 470 | 470 | 470 |
| ports | A | beacon | 5 | 68 | 233 | 179 | 470 | 470 | 457 | 470 | 470 |
| ports | A | all | 4 | 67 | 227 | 186 | 454 | 454 | 454 | 454 | 470 |
| ports | A | all | 5 | 68 | 225 | 187 | 454 | 454 | 454 | 454 | 470 |
| ports | A | offgrid | 4 | 67 | 0 | 413 | 462 | 460 | 462 | 464 | 470 |
| ports | A | offgrid | 5 | 68 | 28 | 384 | 462 | 460 | 465 | 465 | 470 |
| ports | A | warp | 4 | 292 | 0 | 188 | 444 | 444 | 444 | 444 | 444 |
| ports | A | warp | 5 | 297 | 0 | 183 | 444 | 444 | 444 | 444 | 444 |
| ports | A | warped_step | 4 | 67 | 0 | 413 | 418 | 437 | 418 | 434 | 444 |
| ports | A | warped_step | 5 | 297 | 0 | 183 | 418 | 437 | 438 | 434 | 444 |
| ports | A | clear | 4 | 67 | 0 | 413 | 480 | 480 | 480 | 480 | 480 |
| ports | A | clear | 5 | 297 | 0 | 183 | 480 | 480 | 480 | 480 | 480 |
| ports | B | stable | 4 | 294 | 0 | 186 | 459 | 459 | 459 | 459 | 459 |
| ports | B | stable | 5 | 293 | 0 | 187 | 459 | 459 | 459 | 459 | 459 |
| ports | B | strip | 4 | 67 | 0 | 413 | 443 | 456 | 443 | 455 | 459 |
| ports | B | strip | 5 | 293 | 0 | 187 | 443 | 456 | 458 | 455 | 459 |
| ports | B | trigger | 4 | 67 | 0 | 413 | 459 | 445 | 459 | 459 | 459 |
| ports | B | trigger | 5 | 293 | 8 | 179 | 459 | 445 | 459 | 459 | 459 |
| ports | B | shared | 4 | 67 | 0 | 413 | 443 | 443 | 443 | 443 | 459 |
| ports | B | shared | 5 | 293 | 16 | 171 | 443 | 443 | 458 | 443 | 459 |
| ports | B | beacon | 4 | 67 | 0 | 413 | 459 | 459 | 459 | 459 | 459 |
| ports | B | beacon | 5 | 67 | 235 | 178 | 459 | 459 | 445 | 459 | 459 |
| ports | B | all | 4 | 67 | 226 | 187 | 443 | 443 | 443 | 443 | 459 |
| ports | B | all | 5 | 67 | 225 | 188 | 443 | 443 | 443 | 443 | 459 |
| ports | B | offgrid | 4 | 67 | 0 | 413 | 452 | 453 | 452 | 451 | 459 |
| ports | B | offgrid | 5 | 67 | 32 | 381 | 452 | 453 | 454 | 452 | 459 |
| ports | B | warp | 4 | 294 | 0 | 186 | 444 | 444 | 444 | 444 | 444 |
| ports | B | warp | 5 | 293 | 0 | 187 | 444 | 444 | 444 | 444 | 444 |
| ports | B | warped_step | 4 | 67 | 0 | 413 | 412 | 437 | 412 | 434 | 444 |
| ports | B | warped_step | 5 | 293 | 0 | 187 | 412 | 437 | 441 | 434 | 444 |
| ports | B | clear | 4 | 67 | 0 | 413 | 480 | 480 | 480 | 480 | 480 |
| ports | B | clear | 5 | 293 | 0 | 187 | 480 | 480 | 480 | 480 | 480 |

## Reproduction

Run `python3 -B research/paired_beacon.py` to verify the design and model digests and rebuild the [machine-readable results](paired-beacon.json) and [browser data](../docs/paired-beacon-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_beacon.py` for the focused checks.

- **Motion and capture.** Render [ring and inlet points](../research/paired_view.py) with [opposed row scans](../research/paired_scan.py), starting at seeds 33100000 and 33110000 respectively. For each pair shift both nominal exposures by either −0.5 or +0.5 ticks with equal probability. The center spacing within a pair stays 1.5 ticks. Between pairs the interval for each camera is two, three or four ticks. Render the target, clock strips and distortion at the shifted exposures. Score frames four through eight after three clean pairs. The ninth frame supplies only a possible clear neighbor.
- **Delivery.** Use [variable delivery and the switch reader](../research/paired_gaps.py). Independently add uniform jitter of zero to 0.8 ticks and 1.5 additional ticks to the target. Decide once per target delivery. Interpolate between adjacent clear points by row time if both have arrived. Otherwise use the original predictor on the latest four earlier nominal captures, including the reader's own choices, with [frozen weights](paired-arrival.json). Resolve ties left. The [pixel detector](../research/paired_deadline.py) sees a bright point six columns to one fixed side of the original peak except in the clear control. The label is the original peak column.
- **Reference samples.** The random stream seeded with 100 times the path seed plus 96 supplies capture shifts, then a uniform timing error from −0.35 to +0.35 ticks, two independent uniform integer errors from −4 to +4 and a 15% omission probability per target. Encode cosine and sine of the noisy center phase with amplitude 100, rounded separately, plus the integer errors and a level of 128. These two simulated bytes are separate from the tracking image. Decode with atan2 after subtracting 128. The trigger has independent ±0.35 uniform timing noise and 25% omission, using the [PV14 draws](../research/paired_replay.py). All available readings accompany the target. Both periods and cameras share the random draws.
- **Clock assignment.** Test offsets −2, zero and +2 for the mean strip time and separately for the trigger. Keep an offset if subtracting it puts the reading within half a tick of the beacon phase on the circle. Assign a signed pair only when each set contains exactly one offset. Noise can move a reading across the boundary. This calculation assumes the beacon is independent and accurate apart from the specified noise.
- **Position readers.** Raw always uses zero correction. Trigger takes the signed two-tick difference if the absolute strip minus trigger gap exceeds one tick, otherwise zero. Beacon takes the unique strip candidate. Agreement takes the trigger estimate only when it belongs to the strip candidate set. Missing inputs or ambiguity cause the relevant method to withhold its offset. In that case it uses the raw time and still chooses a column. No estimate carries forward. An accepted zero counts as an estimate. A false change means applying a nonzero correction to an accurate strip.
- **Controls.** Draw a persistent step of either sign starting in frame four, five or six. Stable leaves all clocks intact. Strip changes the image clock and recorder. Trigger shifts only the trigger in the opposite direction. Shared changes strip and trigger together. Beacon changes only the periodic reference. All changes all three together. Offgrid changes the strip by 1.25 ticks in the drawn direction, outside the candidate set. Warp distorts both views by a changing row-dependent horizontal shift. Warped_step adds the strip fault to that distortion. Clear retains the strip fault without the competing pixel.

The [suture detection study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context only. No physical beacon or camera was tested. The simulation does not measure stitch identity, fluid onset or clinical effectiveness.
