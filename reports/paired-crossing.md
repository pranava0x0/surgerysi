# Mark identity after a hidden crossing

[Ring view](../docs/index.html#imaging/crossing) · [Inlet view](../docs/index.html#imaging/crossing/ports) · [Design before scoring](paired-crossing-plan.md) · [Implementation](../research/paired_crossing.py) · [Measurements and example paths](paired-crossing.json)

Two marks disappear for one slot. They can cross or turn back before they reappear. Both possibilities give the tracker identical visible positions and timestamps. Each motion-only choice is correct in one member of the pair and wrong in the other. The resulting 512 correct choices in 1024 exposures per geometry follow from that construction.

We gave the marks separate three-bit tags. With independent bit errors, pooling all visible tags after the gap recovered every assignment in these simulations. Reversing both cameras’ tag readings also made them agree, this time on the wrong mark. With the target off and only the neighbor active, requiring agreement still produced 128 false intervals on 128 ring paths and 108 on 128 inlet paths. Agreement uses all post-gap observations, so it cannot guide a decision at the first return.

## Timing and coverage

Each geometry has 64 layouts, each run as a crossing and a return. Used counts retained post-gap readings out of 1024. Correct counts retained target readings. The other columns count paths out of 128. Perfect requires all eight post-gap choices correct. Issued counts switch intervals with both sources active. Hit requires an interval midpoint within 0.5 ticks of the target switch. False counts intervals issued in a separate run with the target off. Withheld estimates count toward neither hit nor false.

| Geometry | Test | Reader | Used | Correct | Perfect | Issued | Hit | False |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ring | noisy | motion | 1024 | 512 | 52 | 126 | 48 | 64 |
| ring | noisy | local | 1024 | 990 | 100 | 128 | 99 | 4 |
| ring | noisy | pool | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | noisy | agree | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | noisy | known | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | perfect | pool | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | perfect | agree | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | none | pool | 0 | 0 | 0 | 0 | 0 | 0 |
| ring | none | agree | 0 | 0 | 0 | 0 | 0 | 0 |
| ring | glare | pool | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | glare | agree | 912 | 912 | 114 | 114 | 88 | 0 |
| ring | warp | pool | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | warp | agree | 1024 | 1024 | 128 | 128 | 100 | 0 |
| ring | clock | pool | 1024 | 1024 | 128 | 128 | 8 | 0 |
| ring | clock | agree | 1024 | 1024 | 128 | 128 | 8 | 0 |
| ring | invert | pool | 880 | 288 | 36 | 110 | 32 | 74 |
| ring | invert | agree | 0 | 0 | 0 | 0 | 0 | 0 |
| ring | shared | pool | 1024 | 0 | 0 | 128 | 0 | 128 |
| ring | shared | agree | 1024 | 0 | 0 | 128 | 0 | 128 |
| inlet | noisy | motion | 1024 | 512 | 31 | 112 | 50 | 54 |
| inlet | noisy | local | 1024 | 984 | 101 | 115 | 92 | 0 |
| inlet | noisy | pool | 1024 | 1024 | 128 | 128 | 106 | 0 |
| inlet | noisy | agree | 1008 | 1008 | 126 | 126 | 104 | 0 |
| inlet | noisy | known | 1024 | 1024 | 128 | 128 | 106 | 0 |
| inlet | perfect | pool | 1024 | 1024 | 128 | 128 | 106 | 0 |
| inlet | perfect | agree | 1024 | 1024 | 128 | 128 | 106 | 0 |
| inlet | none | pool | 0 | 0 | 0 | 0 | 0 | 0 |
| inlet | none | agree | 0 | 0 | 0 | 0 | 0 | 0 |
| inlet | glare | pool | 1024 | 1024 | 128 | 128 | 106 | 0 |
| inlet | glare | agree | 960 | 960 | 120 | 120 | 98 | 0 |
| inlet | warp | pool | 1024 | 1024 | 128 | 128 | 106 | 0 |
| inlet | warp | agree | 1008 | 1008 | 126 | 126 | 104 | 0 |
| inlet | clock | pool | 1024 | 1024 | 128 | 128 | 8 | 0 |
| inlet | clock | agree | 1008 | 1008 | 126 | 126 | 8 | 0 |
| inlet | invert | pool | 864 | 432 | 54 | 104 | 44 | 50 |
| inlet | invert | agree | 0 | 0 | 0 | 0 | 0 | 0 |
| inlet | shared | pool | 1024 | 0 | 0 | 110 | 0 | 110 |
| inlet | shared | agree | 1008 | 0 | 0 | 108 | 0 | 108 |

Inverting camera B alone made the agreement rule withhold every return reading. It avoided false calls by losing every active hit. With the original noisy tags and a one-tick jump on both clocks, pooling still recovered every identity but yielded only eight timing hits per geometry. The [full scores](paired-crossing.json) include all five readers split by crossing and return.

## Differences between paired runs

First minus second in percentage points. Positive changes in false calls mean more errors. Average the two members of each layout before resampling the 64 layouts together across readers and conditions. Brackets show descriptive 95% intervals from 2000 draws with seed 2525, sorted ranks 50 and 1950, without multiplicity adjustment.

| Geometry | Outcome | First | Second | Difference |
|---|---|---|---|---:|
| ring | hit | noisy/pool | noisy/local | 0.781 [0.000, 2.344] |
| ring | false | noisy/pool | noisy/local | -3.125 [-7.812, 0.000] |
| ring | hit | noisy/agree | noisy/pool | 0.000 [0.000, 0.000] |
| ring | false | noisy/agree | noisy/pool | 0.000 [0.000, 0.000] |
| ring | hit | invert/agree | invert/pool | -25.000 [-35.938, -15.625] |
| ring | false | invert/agree | invert/pool | -57.812 [-70.312, -46.875] |
| ring | hit | shared/pool | noisy/pool | -78.125 [-87.500, -68.750] |
| ring | false | shared/pool | noisy/pool | 100.000 [100.000, 100.000] |
| ring | hit | clock/pool | noisy/pool | -71.875 [-84.375, -57.812] |
| inlet | hit | noisy/pool | noisy/local | 10.938 [5.469, 17.969] |
| inlet | false | noisy/pool | noisy/local | 0.000 [0.000, 0.000] |
| inlet | hit | noisy/agree | noisy/pool | -1.562 [-4.688, 0.000] |
| inlet | false | noisy/agree | noisy/pool | 0.000 [0.000, 0.000] |
| inlet | hit | invert/agree | invert/pool | -34.375 [-46.875, -23.438] |
| inlet | false | invert/agree | invert/pool | -39.062 [-51.562, -26.562] |
| inlet | hit | shared/pool | noisy/pool | -82.812 [-90.625, -73.438] |
| inlet | false | shared/pool | noisy/pool | 85.938 [76.562, 93.750] |
| inlet | hit | clock/pool | noisy/pool | -76.562 [-89.062, -62.500] |

## Inputs and readers

- **Images and identity.** Take the brightest pixel from the [moving point images](../research/paired_readout.py) as the midpoint of a detected pair at a common row. Each camera sees four slots with a supplied target identity, skips slot five and sees four more slots. The [fixed design](paired-crossing-plan.md) specifies the offsets, independent seed ranges and matched draws. We assume the two detections are already resolved. After the gap their order stays fixed in each path.
- **Tags.** The target emits 111 and the neighbor 000. Independently flip each bit with probability 0.22, retaining counts of ones per mark. Perfect removes the flips, none hides all return tags and glare hides tags in slots six and seven. Warp uses a sideways distorted midpoint. Clock steps both reported times from slot six by one signed tick. Invert complements the readings of camera B and shared complements both cameras. These changes leave the physical switches in place.
- **Readers.** Motion chooses the nearest column to the [four-observation forecast](../research/paired_feedback.py) using [frozen weights](paired-arrival.json). Local chooses the higher tag count and falls back to its own motion prediction on ties or missing tags. Pool sums left minus right counts across both cameras and skips the entire return on a tie. Agree requires matching nonzero signs in the separate camera totals. Known uses the target labels. The tags provide identity independently of activation. The [previous tracking study](paired-attribution.md) used a fixed offset without tags.
- **Switches.** The [exposure and timing model](../research/paired_onset.py) draws a target switch between ticks 18 and 24 after shifting the original command eight ticks later. The neighbor switches 2.5 ticks earlier or later. Ring channels respond together. Inlet channels model transit to two different distances. Each channel integrates 0.8 ticks at the [calibrated row time](../research/paired_dual.py). The reader intersects feasible switch intervals across the full sequence. Both activation runs reuse the same identity choices and noise.
- **Limits.** The [mitral suture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [bladder simulator thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supply context only. Two simulated marks bracket a moving midpoint. These trajectories and binary tags are constructed controls. No patient images, anatomical tracking measurements or clinical outcomes enter the test.

Run `python3 -B research/paired_crossing.py` to regenerate the measurements and [browser data](../docs/paired-crossing-data.js). Run `python3 -B -m unittest discover -s research -p test_paired_crossing.py` for the [checks](../research/test_paired_crossing.py).
