# Calibrating two drifting lights with a separate event recorder

[Ring experiment](../docs/index.html#imaging/anchor) · [Inlet experiment](../docs/index.html#imaging/anchor/ports) · [Design before scoring](paired-anchor-plan.md) · [Full results](paired-anchor.json) · [Simulation and scoring](../research/paired_anchor.py)

In the [previous experiment](paired-dual.md), two lights agreed on the wrong exposure time when both ran fast. Here a separate recorder timestamps the same electrical events as the light controller. The events occur between or during scans and have no frame labels. We use delivered timestamp pairs to convert light readings to recorder time. We also test the conversion on events withheld from every fit.

## Absolute time and tracking

On ring camera A with both lights 4% fast and a one-tick target clock jump, mean absolute row time error fell from 0.690 ticks without calibration to 0.074 using the latest offset, 0.025 with least squares and 0.030 with the median slope. The median method found 471 correct columns out of 480, compared with 469 without calibration. On inlet B the error fell from 0.752 to 0.031 ticks with the median method, while both readers found 464 columns. Adding sideways distortion reduced median hits to 457 on ring A and 445 on inlet B.

Calibration added noise when the lights already kept time. When the recorder ran fast with the lights, it provided no clear improvement. A lasting jump in the recorder could make the result worse. Ring A error reached 1.009 ticks with the median fit.

Values are uncorrected two-light minus median mean absolute error in ticks. Positive values favor calibration. Each entry gives a paired difference and descriptive 95% interval. All three conditions include the camera jump.

| Geometry | Camera | Fast lights | Accurate lights | Recorder also fast |
|---|---|---:|---:|---:|
| ring | A | 0.659 [0.655, 0.664] | -0.023 [-0.026, -0.020] | 0.000 [-0.006, 0.006] |
| ring | B | 0.721 [0.716, 0.725] | -0.025 [-0.028, -0.022] | 0.000 [-0.006, 0.006] |
| inlet | A | 0.660 [0.657, 0.664] | -0.023 [-0.026, -0.020] | -0.003 [-0.009, 0.002] |
| inlet | B | 0.722 [0.717, 0.726] | -0.023 [-0.027, -0.020] | -0.003 [-0.010, 0.002] |

## Updating times already used for tracking

One policy keeps each time as assigned at arrival. The other applies the current median fit to all delivered observations before choosing a column. It leaves past column choices unchanged. On ring A with a single incorrect recorder entry, reapplying the fit reduced interval error from 0.076 to 0.014 ticks. Both policies found 470 correct columns. The two policies always agree on the current target time.

Interval columns give frozen minus reapplied mean absolute interval error in ticks. Tracking columns give reapplied minus frozen accuracy in percentage points. Both conditions use fast lights and a camera jump.

| Geometry | Camera | Clean interval | Clean tracking | One bad entry interval | One bad entry tracking |
|---|---|---:|---:|---:|---:|
| ring | A | 0.008 [0.006, 0.009] | 0.000 [0.000, 0.000] | 0.063 [0.052, 0.074] | 0.000 [0.000, 0.000] |
| ring | B | 0.008 [0.007, 0.010] | 0.000 [0.000, 0.000] | 0.049 [0.040, 0.059] | 0.208 [0.000, 0.625] |
| inlet | A | 0.009 [0.007, 0.011] | 0.000 [0.000, 0.000] | 0.050 [0.041, 0.060] | 0.000 [0.000, 0.000] |
| inlet | B | 0.007 [0.005, 0.009] | 0.000 [0.000, 0.000] | 0.042 [0.032, 0.052] | -0.417 [-1.250, 0.417] |

## Withheld events

Five additional events per path test the conversion separately from the images. At each delivery the reader converts the controller timestamp and we compare it with the simulated event time. No probe record enters calibration. There are 480 probes per geometry, shared across camera roles. On ring paths the median fit averaged 0.043 ticks with a clean independent recorder, 0.155 with one incorrect entry and 1.032 with a lasting recorder jump.

Differences are least squares minus median mean absolute probe error in ticks. A smaller error than least squares can still mean poor absolute timing.

| Geometry | One bad entry | Lasting jump |
|---|---:|---:|
| ring | 0.196 [0.188, 0.204] | 0.101 [0.091, 0.110] |
| inlet | 0.209 [0.201, 0.217] | 0.100 [0.092, 0.107] |

## Reproduction and limits

- **Motion.** Use 96 fresh [synthetic paths](../research/paired_view.py) per geometry from seeds 37100000 and 37110000. The [rolling row simulator](../research/paired_readout.py) and [two-light reader](../research/paired_dual.py) retain independent scan signs, half-scans of 1.2 to 1.65 ticks and two four-column light strips with periods of five and ten ticks. Both lights share a controller. Apply the [random signed target clock jump](../research/paired_replay.py) of one tick in frame four, five or six. Use outer strips by default, keeping rows 0–3 and 52–55. The narrower glare gap keeps 4–7 and 48–51. Distortion adds 5 sin(2π row / 56 + 0.41 time) pixels horizontally in both views.
- **Events.** The [design](paired-anchor-plan.md) fixes all seeds, jitter and delay ranges. Eight events starting at tick one are nominally three ticks apart. The five withheld events start at tick eleven. Each event has independent jitter up to 0.6 ticks. Uniform measurement errors are bounded by 0.03 ticks on the controller and 0.08 on the recorder. Pair delivery takes 0.2 to 1.8 ticks. Pair identities are exact and delivery preserves order. Delays affect availability only. Absolute simulation times schedule deliveries and score results. Readers receive only the timestamps available by their deadline.
- **Calibration.** Fit recorder time as a linear function of controller time with an intercept. Compare unit slope with the latest offset, least squares and median of all pairwise slopes with median residual intercept. Use the latest offset with one pair and unchanged light time with none. Correct each camera at arrival unless reapplying the fit. Faults add one tick to the fourth recorder entry alone or to every entry from the fourth. The copied-rate control makes the recorder run 4% fast. Delay adds four ticks to calibration deliveries. Other controls retain only the first two pairs or none.
- **Tracking.** Use three warm-up pairs, then score frames four through eight at [jittered delivery](../research/paired_gaps.py) including pre-jump decisions. The [detector](../research/paired_arrival.py) supplies competing peaks six columns apart except in the clear control. Use available clear neighbors for interpolation or the preceding four slots with [frozen weights](paired-arrival.json). Resolve ties left. A hit matches the column before the brighter competitor was added. Time is absolute error at the observed mark row. Interval is absolute error of the signed time difference to the latest delivered other view. True time is a diagnostic. Each target assignment reuses the same paths.
- **Uncertainty.** Use 2000 paired resamples of 96 whole paths with seed 1919 and sorted ranks 50 and 1950. No multiplicity adjustment. The simulated external clock is independent by construction except in the copied-rate test. These results do not establish hardware synchronization or clinical performance.

The [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) provide context only. No patient images, stitch outcomes or flow onset labels enter these tests.

Run `python3 -B research/paired_anchor.py` to verify the design and model hashes and rebuild the results and [browser data](../docs/paired-anchor-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_anchor.py` for the [checks](../research/test_paired_anchor.py).
