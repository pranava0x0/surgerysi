# PM1 · Does replaying the same motion under both lights teach identity?

AI Surgery · 27 Dec 2026 ET · Local protocol before fitting or scoring. Record this file's SHA-256 in the result. Timing is self-reported. One CPU run, Python with NumPy in this checkout, no weights, human media or camera. No post-test selection.

## Observation contract

A procedural disk carries two identical bright beads. Query the bead on screen right in the first view. Show two pre-gap views, a completely covered interval, then a settled pair. The first two orientations are mount angle minus and plus a signed excursion. Standard hidden travel continues in that direction to mount angle plus a signed quarter turn. Positive goes down in screen coordinates. For a fixed layout both signs end on the same unordered pair. Render that pair once, avoiding rounding clues. The direction also controls the nuisance lamp during confounded training. In one interpretation follow the rim mark. In the other, two flashes at start-right and end-top have the same source exactly when travel is negative. These are two questions about one bit, never independent trials. No absent endpoint or event detector.

Use a 64-square integer raster. Seed ranges starting at 7321000 (512 train layouts), 7322000 (128 calibration), 7323000 (256 test), consecutive, disjoint. Each parent has both signs and both lamp polarities. Vary center, radius, bead size, orientation within ±25°, excursion 3–14°. Independently render test stress at absolute tilt 38–56° plus a stationary bright extra reflection. Keep first bead on the right and final vertical ordering intact. Alternate stress poses share parents. Check no exact duplicate films across partitions. Never send the learner seeds, angles, path, truth or split information.

## Frozen comparison

Per view measure two normalized second moments of bright pixels below the lamp strip, centered on detected light. Read lamp polarity from pixels. Stack views in order. Cover contributes no features. Supervise a tanh head with 12 hidden units, logistic output, binary cross entropy, full-batch Adam, step .025, 120 updates, initial seed 7324000. Compare:

* Biased training, both paths, lamp agrees with sign except every twentieth layout. Repeat each twice.
* Paired training, each path once under each lamp. Same observations per update. Train the same head on the final view plus lamp alone as an ablation, also paired.
* Fixed geometry comparator, sign of cross product of the two pre-gap moment vectors. No fitted confidence.

Fit no test parameters. For learned readers set a minimum absolute logit at the 20th percentile of all balanced calibration examples, accepting ties. Also require a paired reader to preserve its call when relit and flip when the two earlier images exchange order (report as a separate guard, same threshold on all four presentations). No gold labels for those interventions. Withhold on missing bright support. Forced decisions use positive on zero. Report forced hits, accepted count, wrong among accepted, Brier score for learned readers, withheld and coverage. Report worst-case paired success across all four views of a layout. Keep all denominators.

## Falsification

Primary on ordinary test with lamp opposite true direction, 512 paths. Paired training must beat biased training by at least 15 percentage points forced and lower endpoint of paired 95% percentile interval must exceed zero. Bootstrap whole parents 4,000 times (NumPy default_rng 7325000). Also require ≥75% paired coverage at ≤5% selective error here. Separate transfer criterion on all 1,024 stressed presentations requires ≥75% coverage and ≤5% selective error. Empty selections fail. Report aligned, balanced, stressed, lamp flip and order reversal diagnostics even if results are null. No causal attribution to tilt alone.

For the observability control give every balanced ordinary film two equally weighted completions. It can continue or secretly turn back behind the shutter, ending at the same pixels with the identities exchanged. Every nonempty accepted subset based only on pixels must average 50% correct over the paired truths. Report accepted wrong calls even if the guard passes. This is an impossibility example, not an estimate of hidden reversals in nature.
