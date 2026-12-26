# MF1 · Does the radius of reference markers change the cost of losing them?

Local design lock · 2026-12-26 · Mini · base f4b5f5c. No independent timestamp, external preregistration or secrecy. MS1 results are known. No MF1 runs at this lock. Preserve all cells, ties, signed rates and parents. Stop on malformed inputs, missing outputs or broken collision controls. Report failures and deviations. No threshold, subset or hypothesis changes based on evaluation. No model inference.

## Question and design

In MS1 the two fields began with different geometry and reference dots never disappeared. Here both reference rings coexist. The primary hypothesis is that losing the forward fifth of both rings hurts outer-ring translation correction more than inner-ring correction, conditional on losing the foremost target. A fixed fraction lost farther from the center can induce more centroid drift. This is a test of anonymous detection coordinates, without image perception, patient data or clinical inference.

Use Python random.Random with a separate seed per parent. Development seeds 412901 and 412902. Evaluation seeds 927401 through 927412 inclusive. Draw target starting angle uniformly in [0, 2π/5), reference angle in [0, 2π/10), and field heading in [0, 2π). Then draw four independent peak amplitudes uniformly in the ranges below, in table order. Neither development nor evaluation parents are shared with VH1. Parameters are observable to the generator only.

| Factor | Off | Development on | Evaluation on |
|---|---:|---:|---:|
| C · stronger vertical than horizontal contraction | 0 | .10–.15 | .21–.28 |
| D · asymmetric horizontal deformation | 0 | .02–.04 | .08–.12 |
| T · translation along the heading, pixels | 0 | 7–11 | 18–26 |
| Z · uniform zoom increment | 0 | .04–.08 | .14–.22 |

Cross all 16 binary combinations within every parent. Initial ellipse radii 42 and 34 pixels, center (128,128). Five anonymous targets at radius multiplier 1 and two sets of ten reference points at .55 and 1.50. For tick t let q = (1 − cos(πt/6))/2. Before adding center and translation Tq, use x = 42r(1+Zq)[(1−Cq/3)cos θ + Dq cos(2θ)] and y = 34r(1+Zq)(1−Cq)sin θ. Round to nearest integer pixels. Reference angles stay fixed. Targets rotate by signed rates −2, −1, +1, +2 slots per 12 ticks. Compute coordinates by canonical offsets so aliases are exact. Every condition including rate and missingness shares identical tick-zero observations within parent.

At tick 6 only, cross intact targets, uniform single loss (enumerate all five omissions with weight 1/5) and leading single loss with four reference masks on both rings. Masks are intact, two most forward, two most rearward, and an antipodal pair starting with the most forward. Use projection along the parent heading even when translation is off, with lexicographic coordinate tie-breaks. The rings share angles, so the same angular sector is removed on both using the outer ordering. These are structured detector failures, not natural occlusion frequencies. Uniform loss includes the leading case. The mask conditions are paired interventions.

## Readout and analysis

Use separate offline broker and deterministic reader. Only sorted visible coordinates by channel and ticks enter the reader. Do not pass settings, removals, identities or labels. Compare no correction, target, inner and outer centroid shifts since tick zero. Also test an outer-ring symmetry control using the largest cluster of pair midpoints within 1.5 pixels of a candidate midpoint, earliest lexicographic tie, then average that cluster. Central symmetry can break under D.

Fit translation only. Predict the starting ellipse rotated according to each candidate. For each tick minimize the sum of squared distances over all injections from visible detections to five predicted positions. Resolve exact assignment ties lexicographically. Divide by visible count. For primary localization use the square root at tick 6 under the true rate. This is oracle-assisted registration, not a forecast. Also measure RMS to the true corresponding visible identities. Retain the unmatched slot under single loss. Count visible identity mismatches against tick zero and reciprocal two-way swaps separately, including errors where one identity was hidden. Do not count a longer cycle as a two-way swap.

**Primary contrast, pixels.** Within parent, average outer minus inner assignment RMS over all signed rates and 16 motion cells with leading target loss. Subtract that same difference with references intact from the difference with leading reference loss. Positive support requires a mean above 1 px, positive in at least 10 of 12 evaluation parents and a positive lower 95% descriptive bootstrap limit. Otherwise report failure of this criterion. Use 5,000 draws of 12 parents with replacement, Random(71139), sorted ranks 125 and 4875 (one-based). Also show leave-one-parent-out range. These summarize variation over the chosen simulator design only.

**Secondary.** Report all C/D/T/Z cells and all target × reference masks with balanced means. Compare leading with trailing and antipodal reference loss. Compare inner and outer versus target recentering with leading target loss, and symmetry versus outer centroid by D. Include fully clean, translation off and all-off motion controls. Compute each main effect on the primary contrast by on minus off within parent. Keep secondary patterns exploratory. Never pool the five uniform omissions as five independent parents.

**Motion and identity.** Select the signed rate with minimum equal-panel mean squared assignment distance at ticks (0,6,8,12), (0,3,6,9,12) and (0,12). Flag exact ties as abstentions and force the smallest tied signed rate. Report forced and both-opposites accuracy, ambiguity and tick-6 identity mismatch and reciprocal swaps for the two schedules containing tick 6, including clean and leading co-loss. Compare against the exact same-input deterministic ceilings. The four-view schedule can resolve all rates. Regular five merges fast opposite paths. Endpoints merge all rates. Validate these collisions on reader inputs, independent of labels. A correct forced answer need not imply correct localization or identity.
