# BE2 · Does local contrast distinguish a pulse from background motion?

AISurgery · 26 December 2026 · base 3ad01c4. Local specification before development or evaluation. Print protocol, reader and environment fingerprints before development and cutoffs before evaluation. Hashes establish contents only. No independent timestamp, process isolation, model or clinical inference. [BE1](bilateral-events.md) motivates the matched controls.

## Challenge

Test a single event at an unknown time. NumPy default_rng seeds 780000–780003 for checks, 780100–780115 development and 780200–780239 evaluation. Keep whole layouts disjoint from AP1, PE4–7 and BE1. Require unique first images across layouts. Every layout contributes all three backgrounds and four signal arms. This gives 192 development and 480 held-out clips. Each has 48 ticks at 4 Hz, two channels and 96 × 80 pixels. Generate optical state before pixels. Stream the rasters, retaining only hashes, settings, numerical calls and summaries.

Two identical high-contrast blue ports drift and rotate. Draw pulse side uniformly and a six-tick onset uniformly from ticks 10–32 inclusive. A green spot near one center expands and shifts. Cross with a moving broad light band, traveling textured stripes affecting both ports and a moving compact look-alike near a random port. Nuisance timing is independent of pulse timing. Randomize orientation, port paths, brightness, direction, phase and sensor noise by layout. No activation-dependent port movement. Match all draws across four arms within a background.

* Motion only has no activation. Zero has the same latent activation as clear but zero transmission. Require identical raster hashes and calls for these two. Never pool them as independent negatives.
* Weak transmits 30% throughout the event. Mark it uncertain. Clear transmits 100%. These are imposed optical labels, independent of readings. No claim of perceptibility. Require equal pixels outside the pulse interval across all four arms.

## Reader and calibration

Only a causal pixel stream enters the reader. Use [BE1](../research/bilateral_events.py) segmentation and trigger debounce unmodified. The stronger of the two per-port scores triggers on the second consecutive tick at or above threshold. Two low ticks rearm. Record the winning centroid at trigger time, with ties unlocalized. A switch between high ticks is possible. Missing segmentation is low. No expected count, mask, clock, reference position, matched control or background code is available to a reader.

1. Count uses BE1 mean of the 12 brightest green values within 12 px and frozen cutoff 95.
2. Recut uses the same score with a new development-only threshold from 55 to 205 in steps of 10.
3. Contrast uses mean green in a disk of radius 4 px minus mean green in the concentric annulus from 7 through 12 px. Thresholds 5 through 125 in steps of 5. This local background subtraction assumes spatial concentration. The focal look-alike is a falsification control.

For Recut and Contrast separately require at least 80% development clear clips with an in-window call within 6 px (inclusive) of the true emitting center at trigger time. Among eligible cutoffs minimize motion-only clips with any trigger, break ties by more localized clear hits then higher cutoff. If infeasible maximize hits then minimize false clips then prefer higher threshold and report failure. No calibration on weak or zero. No adjustment after scoring.

## Endpoints

Primary paired contrast is Contrast minus Count percentage of motion-only clips with any call, on 120 held-out clips. Require a negative difference and both absolute gates for a successful claim. Show Recut as a threshold control and each background separately. Absolute gates for each reader are **≤5%** motion-only clips with a trigger (≤6/120) and **≥80%** strict clear recovery (≥96/120). Strict recovery requires exactly one trigger in the entire clip, localized in-window, and no motion-only trigger anywhere in that same six-tick interval. This counterfactual check is scoring only. Report losses to extras and control coincidences separately, also for weak. It may reject real concurrent evidence. No credit for hidden matches.

Report total calls, any-call coverage, empty outputs (operational abstentions), raw localized hits, missed events, wrong location and early/late calls. A raw hit can be incidental. At most one raw hit per activation, count later correct calls as duplicates. Report apparent coincidences for zero separately. No activation recall for motion only. Show paired differences for strict clear recovery as well. Use 5,000 whole-layout bootstrap draws (seed 780300), paired across readers, backgrounds and arms. Report percentile 95% intervals conditional on frozen cutoffs. A constant interval cannot certify performance elsewhere. Stop on incomplete cells or broken matching. No replacements.
