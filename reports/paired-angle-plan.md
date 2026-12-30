# PV7 · Opposing projections and mismatched exposures

Local design before generation. [PV6](paired-partial.md) used a common plane and an exploratory reversal split. Test whether a second projection helps recover a visible point and whether that changes which mark is chosen at return. No training, calibration search, human images or scanner measurements.

## Matched layouts

* For each geometry use 96 fresh seeds from 25200000 (adjacent ring marks) and 25210000 (paired inlets). Reserve offsets 1000–1004 for software checks. Display the first evaluation layout in each. Reuse the [PV6 schedule](../research/paired_partial.py) with a switch of visible mark and the [PV5 paths](../research/paired_recovery.py).
* Each layout reverses once in each of three matched runs. Place the reversal one exposure before the anchor, at one of the three partial views chosen uniformly, or one exposure after the pair returns. The anchor is the last complete pair before cover. The first and third runs therefore reverse outside the anchor-to-return window.
* Keep the complete views frontal. Add depth in pixel units to the two moving marks, with a common oscillating depth and opposite offsets. Render the partial views by parallel projection at +35° and −35° around the vertical axis. Draw independent uniform horizontal measurement errors between −0.6 and +0.6 pixels before rounding. Keep row coordinates intact. Match depth and noise across conditions. Use 0° as a parallel-view control.

## Interventions and readers

Use aligned oblique images with accurate time as reference. Change one factor per control unless stated. At the visible identity switch, replace the second view with the previous exposure of the current mark, or with the actual prior visible mark. Only the former is an oracle control. Keep the current slot timestamp in both cases. Separately test a six-tick recorder step from the middle partial exposure, secondary glare at the switch, shared row-dependent distortion, a wrong anchor label and a step combined with the prior visible image.

Use nearest matching at the complete endpoints as baseline. Compare the [PV6 axis reader](../research/paired_partial.py) with three position inputs. One view assumes zero depth. The opposing pair averages horizontal projections before dividing by the known cosine and averages rows. The checked pair falls back to the first view at any exposure where the second peak saturates or the two detected rows differ by more than two pixels. Use recorded interpolation times and one supplied anchor mark. No reader sees true depth, reversal, switch or match labels.

Count correct A assignments at return out of 96 separately by geometry, intervention and reversal timing. Record mean Euclidean localization error over all three partial views relative to the current mark in the frontal plane. Also report error at the switch, fallback count and paired wins and losses. No withholding. Average equally over timings within each layout for primary contrasts. Report 2,000 paired layout bootstrap draws with descriptive 95% intervals for the following differences in each geometry.

* Aligned pair minus nearest for identity by timing. For aligned views compare paired versus single identity and single minus paired position error.
* For the pair, compare aligned minus previous visible identity, previous same mark minus previous visible identity, and aligned minus stepped identity.
* For previous visible images, compare checked minus paired identity and paired minus checked position error. For aligned images compare correct versus reversed anchor identity.

Interpret these as synthetic geometry and association tests. A complete return image is required. Do not infer physical scan reliability or procedural performance.
