# Estimating a switch time from two optical arrivals

[Ring illumination](../docs/index.html#imaging/onset) · [Inlet tracer](../docs/index.html#imaging/onset/ports) · [Fixed design](paired-onset-plan.md) · [Code](../research/paired_onset.py) · [Samples and scores](paired-onset.json)

A camera can locate a moving mark before the signal reaches it. We tested how precisely the recorded intensities constrain the time of a separate command. Light reaches both channels immediately in the ring simulation. In the inlet simulation a tracer front takes time to travel from its source to each channel.

On the inlet, the first channel with corrected row times put 17 of 96 midpoints within half a tick of the command. Allowing a common transit rate and using both channels and cameras raised that count to 74. On the ring, the corresponding counts were 81 and 77. Allowing an unknown transit delay can widen the interval even when the actual delay is zero.

## Timing and missing estimates

Each row covers 96 fresh paths per geometry, paired across tests. Issued counts nonempty intervals, inside counts intervals containing the true command and hit counts midpoints within 0.5 ticks. Counts include all paths in the denominator. Error and width are means in ticks among issued estimates with a command. A dash means no such estimate. In off there was no command, so every estimate would be a false alarm.

| Geometry | Test | Reader | Issued | Inside | Hit | Absolute error | Width |
|---|---|---|---:|---:|---:|---:|---:|
| ring | clean | center | 92 | 36 | 67 | 0.367 | 0.650 |
| ring | clean | row | 96 | 96 | 81 | 0.203 | 0.745 |
| ring | clean | single | 96 | 96 | 51 | 0.562 | 3.002 |
| ring | clean | joint | 96 | 96 | 77 | 0.253 | 1.113 |
| ring | off | joint | 0 | 0 | 0 | — | — |
| ring | step | joint | 89 | 82 | 68 | 0.301 | 1.110 |
| ring | shared | joint | 90 | 67 | 58 | 0.457 | 1.036 |
| ring | glare | joint | 96 | 96 | 14 | 1.646 | 10.380 |
| ring | bright | joint | 58 | 18 | 11 | 1.712 | 1.606 |
| ring | warp | joint | 0 | 0 | 0 | — | — |
| ring | follow | joint | 96 | 96 | 78 | 0.243 | 1.090 |
| ring | late | joint | 96 | 30 | 23 | 0.695 | 1.403 |
| inlet | clean | center | 91 | 11 | 22 | 0.886 | 0.635 |
| inlet | clean | row | 96 | 22 | 17 | 0.791 | 0.789 |
| inlet | clean | single | 96 | 96 | 44 | 0.616 | 3.268 |
| inlet | clean | joint | 96 | 96 | 74 | 0.274 | 1.469 |
| inlet | off | joint | 0 | 0 | 0 | — | — |
| inlet | step | joint | 67 | 55 | 44 | 0.424 | 1.607 |
| inlet | shared | joint | 86 | 42 | 37 | 0.644 | 1.552 |
| inlet | glare | joint | 96 | 96 | 16 | 1.745 | 11.327 |
| inlet | bright | joint | 24 | 9 | 8 | 1.055 | 1.377 |
| inlet | warp | joint | 0 | 0 | 0 | — | — |
| inlet | follow | joint | 96 | 96 | 74 | 0.275 | 1.473 |
| inlet | late | joint | 92 | 47 | 45 | 0.473 | 1.227 |

On the inlet, hiding three slots under flagged glare left all 96 commands inside the joint intervals. Their mean width rose from 1.469 to 11.327 ticks and only 16 midpoints met the tolerance. With a shared clock step, 86 intervals survived but only 42 contained the command. Agreement between clocks does not establish their accuracy.

Under sideways distortion, sampling at the original column yielded no joint estimates in either geometry. Sampling at the distorted peak restored all 96 intervals in each. This uses the known peak as an idealized localization control. The experiment does not evaluate a tracker’s ability to find that peak.

## Paired changes

Joint minus the comparison reader in percentage points, including paths without estimates. Brackets are descriptive 95% intervals from 2000 paired whole-path resamples with seed 2323, sorted ranks 50 and 1950. There is no adjustment for multiple comparisons.

| Geometry | Joint test | Endpoint | Comparison | Difference |
|---|---|---|---|---:|
| ring | clean | hit | clean row | -4.167 [-12.500, 4.167] |
| ring | clean | hit | clean single | 27.083 [16.667, 38.542] |
| ring | clean | inside | clean row | 0.000 [0.000, 0.000] |
| ring | step | hit | clean joint | -9.375 [-16.667, -3.125] |
| ring | shared | hit | clean joint | -19.792 [-29.167, -11.458] |
| ring | glare | hit | clean joint | -65.625 [-75.000, -56.250] |
| ring | warp | hit | clean joint | -80.208 [-87.500, -71.875] |
| ring | follow | hit | clean joint | 1.042 [0.000, 3.125] |
| inlet | clean | hit | clean row | 59.375 [44.792, 71.875] |
| inlet | clean | hit | clean single | 31.250 [18.750, 43.750] |
| inlet | clean | inside | clean row | 77.083 [68.750, 84.375] |
| inlet | step | hit | clean joint | -31.250 [-40.625, -19.792] |
| inlet | shared | hit | clean joint | -38.542 [-51.042, -25.000] |
| inlet | glare | hit | clean joint | -60.417 [-70.833, -48.958] |
| inlet | warp | hit | clean joint | -77.083 [-85.417, -67.708] |
| inlet | follow | hit | clean joint | 0.000 [0.000, 0.000] |

## How the estimate works

- **Motion and source.** The [point renderer](../research/paired_readout.py) and [signed row delays](../research/paired_dual.py) give nine exposures per camera. The independent generator draws a sustained switch time between ticks 10 and 16. The two synthetic channels sample the mark row at nominal distances one and three. For the inlet a common delay per unit ranges from 0.4 to 1.2 ticks. The far channel responds later. The simulated channels are scalar readings, with no fluid dynamics or flow segmentation.
- **Exposure.** Intensity is 24 plus rounded 180 times the fraction of a 0.8-tick exposure after arrival, plus integer noise from −3 to +3. Nominal stamp uncertainty is ±0.04 ticks. Invert each reading with ±3.5 units for noise and rounding. A saturated sample supplies a one-sided constraint. Require a low (≤30) and high (≥198) sample per channel used. Intersect bounds across all available frames, withholding contradictory or unsupported estimates.
- **Readers.** Center uses near readings from both cameras with center timestamps. Row adds the calibrated time offset of the mark row. Both assume immediate arrival. Single uses both channels from camera A, Joint uses both channels from both cameras. Both use row times and allow an unknown transit delay per unit from 0 to 1.5 ticks. Each returns all feasible command times, using the entire sequence retrospectively. These are model bounds, not probability intervals.
- **Projection.** If near arrival lies in [a,b] and far arrival in [c,e], the feasible unit delay lies in [max(0,(c−b)/2), min(1.5,(e−a)/2)]. The earliest command uses the largest feasible delay d and equals max(a−d,c−3d). The latest uses the smallest d and equals min(b−d,e−3d). Empty intersections yield no estimate.
- **Controls.** Step shifts camera B by one signed tick starting at slot five. Shared shifts both clocks. Glare masks slots four through six. Bright forces both channels high at slot four without a mask. Warp samples a displaced mark at the original column, multiplying gain by exp(−dx²/8). Follow recenters at the displaced peak. Late adds 1.2 ticks to the far arrival only, breaking the common transit model in general. The [design](paired-onset-plan.md) specifies matched noise, seed ranges and all contrasts.

The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [in vitro bladder flow simulator thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) give context only. The synthetic labels do not measure stitch placement, clinical flow or patient outcomes. Earlier [pulse evidence](pulse-evidence.md) tested signal presence and [visible rows](paired-strips.md) tested clock changes.

Run `python3 -B research/paired_onset.py` to reproduce the scores and [browser data](../docs/paired-onset-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_onset.py` for the [tests](../research/test_paired_onset.py).
