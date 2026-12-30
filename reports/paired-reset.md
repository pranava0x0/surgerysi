# A clock reset during a rolling scan

[Ring experiment](../docs/index.html#imaging/reset) · [Inlet experiment](../docs/index.html#imaging/reset/ports) · [Design before scoring](paired-reset-plan.md) · [Simulation and scoring](../research/paired_reset.py) · [Measurements and light samples](paired-reset.json)

A clock can jump while a camera is still exposing rows. A reader that fits one line through the light samples may then mistake the jump for a change in scan speed. We tested a fallback that reuses the initial scan speed when the new estimate changes sharply.

With an optical clock reset on ring camera A, this fallback reduced mean absolute time error on the affected frame from 0.153 to 0.034 ticks. With a genuine doubling of scan speed it raised error from 0.021 to 0.209 ticks. The rule triggered on every designated frame in both conditions. It detects disagreement with the initial scan, which has more than one possible cause.

## The designated frame

Each entry gives the current-fit error / fallback policy error in ticks / number of triggers out of 96. Light uses glare over the middle rows. Full exposes the entire light pattern during the same jump. Faster halves the row delay without a clock fault. Both combines faster scanning with the light reset. The event frame is selected before simulation, including in controls without a reset.

| Geometry | Camera | Light | Full | Faster | Both |
|---|---|---:|---:|---:|---:|
| ring | A | 0.153 / 0.034 / 96 | 0.194 / 0.034 / 96 | 0.021 / 0.209 / 96 | 0.143 / 0.194 / 62 |
| ring | B | 0.153 / 0.033 / 96 | 0.195 / 0.033 / 96 | 0.015 / 0.205 / 96 | 0.141 / 0.189 / 62 |
| inlet | A | 0.150 / 0.036 / 96 | 0.185 / 0.036 / 96 | 0.021 / 0.180 / 96 | 0.137 / 0.170 / 68 |
| inlet | B | 0.134 / 0.034 / 96 | 0.167 / 0.034 / 96 | 0.018 / 0.172 / 96 | 0.121 / 0.157 / 62 |

The paired difference below is current minus guarded mean absolute time error. Positive values favor the fallback. Brackets give descriptive 95% intervals over whole paths.

| Geometry | Camera | Light | Full | Faster | Both |
|---|---|---:|---:|---:|---:|
| ring | A | 0.119 [0.099, 0.140] | 0.160 [0.134, 0.187] | -0.188 [-0.216, -0.161] | -0.052 [-0.069, -0.035] |
| ring | B | 0.120 [0.100, 0.142] | 0.162 [0.138, 0.188] | -0.190 [-0.216, -0.164] | -0.048 [-0.064, -0.032] |
| inlet | A | 0.113 [0.096, 0.133] | 0.149 [0.128, 0.172] | -0.159 [-0.183, -0.137] | -0.034 [-0.051, -0.017] |
| inlet | B | 0.101 [0.080, 0.121] | 0.134 [0.110, 0.158] | -0.154 [-0.176, -0.133] | -0.036 [-0.053, -0.022] |

## Motion and later frames

The first two columns compare guarded minus current tracking accuracy across all five decisions in percentage points. The final two compare guarded minus camera-only time error in ticks on frames after the event. Each path contributes its mean over those later frames. A single camera jump and a shared light and witness jump give opposite results because the median follows the two agreeing sources.

| Geometry | Camera | Light tracking | Faster tracking | Camera jump | Light and witness jump |
|---|---|---:|---:|---:|---:|
| ring | A | 0.000 [0.000, 0.000] | 0.417 [0.000, 1.042] | -0.964 [-0.973, -0.957] | 0.928 [0.920, 0.935] |
| ring | B | 0.000 [0.000, 0.000] | -0.208 [-1.042, 0.417] | -0.970 [-0.978, -0.963] | 0.933 [0.926, 0.939] |
| inlet | A | 0.208 [0.000, 0.833] | 0.208 [0.000, 0.625] | -0.969 [-0.976, -0.961] | 0.925 [0.918, 0.933] |
| inlet | B | 0.000 [0.000, 0.000] | -0.417 [-1.042, 0.000] | -0.962 [-0.969, -0.954] | 0.926 [0.917, 0.934] |

During a light reset the current and guarded policies each found 473 of 480 correct columns on ring A and 466 on inlet B. Adding nonrigid distortion reduced the guarded counts to 457 and 443 respectively. On ring A, losing witness readings increased guarded error after the reset from 0.053 to 0.241 ticks. A correct column cannot validate a timestamp.

## Methods and limits

- **Capture.** Use 96 fresh [synthetic trajectories](../research/paired_view.py) per geometry from seeds 39100000 and 39110000. Reuse [irregular frame centers](../research/paired_beacon.py), [rolling images](../research/paired_readout.py) and [independent scan speeds](../research/paired_dual.py). Camera roles reuse the same paths. Each role places the reset relative to its own target frame center. Choose frame five or six, an offset within ±0.65 ticks and a persistent jump of ±1 tick. The simulated event time is common to both views within a role. Point position uses the row midpoint. Only the light is integrated over the row exposure.
- **Light.** A single controller drives two lights with periods five and ten ticks. Integrate each complex sinusoid over the 0.6-tick window centered on the row. If a reset falls inside, sum the integrals on either side with the phase shifted only after the reset. Scale to amplitude 90, encode opposite cosine and sine channels around 128 and add independent integer errors from −6 to +6. Glare keeps rows 0–3 and 52–55 or, for the inner mask, 4–7 and 48–51. Full keeps all 56 rows. The same visibility mask applies during warm-up, so changing masks also changes the camera baseline slightly. The browser illustration uses the first path at the designated frame. Its time axis uses the true center for display only.
- **Clocks.** Cross all combinations of the light, camera and separate witness clocks stepping together or remaining stable. Camera and witness measure the frame center with independent uniform errors within ±0.08 and ±0.12 ticks. The witness is a simulated independent timestamp source, available with the image unless dropped. Missingness removes 40% of readings in expectation. Faster scans halve signed row delays in both cameras starting with the designated slot. Rerender both light and moving points. The nonrigid control shifts the images horizontally by 5 sin(2π row / 56 + 0.41 time) pixels.
- **Readers.** Estimate signed center-to-edge duration from the [two-light fit](../research/paired_dual.py), resolving the short cycle using the long cycle nearest the camera center stamp. The warm-up median uses each camera’s first three optical duration estimates, with the running median during warm-up. Camera adds the warm-up row offset to the recorded center. Light uses the optical fit. Current combines the median center with the current row offset. Fixed uses the same center with the warm-up offset. When a witness is missing the center median becomes a midpoint. Guard uses Current unless the signed duration differs from warm-up by more than 0.25 ticks. It then uses the warm-up offset and the midpoint of camera and witness, or camera alone without a witness. True is a diagnostic using simulated row times.
- **Tracking.** Score frames four through eight at [jittered delivery](../research/paired_gaps.py) without changing past calls or times. Interpolate between clear neighbors when available or predict from four earlier slots with [frozen weights](paired-arrival.json). The [peak detector](../research/paired_arrival.py) provides a competing point six columns away except in the clear control. A hit matches the original peak column. Interval error measures the absolute error in the signed difference to the last delivered other view. The designated frame can be followed by another scan that partly overlaps the same reset.
- **Uncertainty.** Resample 96 matched paths 2000 times with seed 2121 and sorted ranks 50 and 1950. No multiplicity adjustment. The controller jump, row timing, exposure width and independent witness are simulation assumptions. Performance on physical cameras is unknown.

The [suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context only. No patient images, stitch outcomes or flow labels enter the experiment.

Run `python3 -B research/paired_reset.py` to verify the design and tracker and regenerate the measurements and [site data](../docs/paired-reset-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_reset.py` for the [checks](../research/test_paired_reset.py).
