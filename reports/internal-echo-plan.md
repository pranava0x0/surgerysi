# EE2 · Is the information inside the outline sufficient?

AI Surgery · 27 Dec 2026 ET. Local lock before training or scoring. No external timestamp. Original synthetic measurements only. No changes to EE1. One fit per arm, no test tuning.

## Remove the EE1 shortcut

Make two alternatives sharing exactly the same exterior. Encode two independent longitudinal interior patterns into different transverse bands in projection and echo. Use equal-spaced four-point signed stencils proportional to [1, −3, 3, −1] so mass, centroid and second moment remain unchanged in each column. Give each sensor its own background texture shared by the two alternatives and independent zero-moment noise per image. Audit integer equality of moments 0–2 and binary supports at the EE1 floor of 0.15 after quantization. Reuse EE1's measured width correlation with numerical gaps below 1e−9 treated as ties. A deliberately strong engineered comparator estimates internal signal using the known sensor stencils and pixel-derived center. It gets no latent coefficients.

Use 32 × 48 arrays. Independent parent seeds 9821000 onward for 896 training sets, 9822000 for 224 calibration sets, 9823000 for 320 test sets and 9824000 for eight teaching sets. Train with smooth internal bulges and smooth shells. Hold out both the inner and exterior families, alternating angular ridges inside tapered shells and flat steps inside lobed shells. Check base raster hashes across partitions. One query projection and two echoes per decision. Test both queries and both candidate orders on every parent. Selectors cannot see identity, split, seed, coordinates or orientation. Keep all failures.

## Model and policies

Two distinct learned column encoders. Map each 32-pixel column through 24 tanh units and eight linear features. Subtract the spatial feature mean and normalize each image embedding to unit length. Fit by binary cross entropy on the two aligned cosine scores with inverse temperature 10, Adam step 0.003, batch 32 parents, 20 epochs, seed 9825000. Fit a second arm with fixed independent random binary training targets. No pretraining. For the primary policy score each candidate at both possible scan directions, retaining its larger cosine. Because columns share weights, reversal permutes features. Compare against fixed forward alignment, wrong alignment by rolling echoes 12 columns, untrained initialization, random labels, width, known stencil, echo-only brightness, no media, seeded random guesses and an identity oracle. The maximum, random-weight, random-label and stencil arms all search the same two directions. No extra measurements.

## Gates

Choose each reader's ordinary calibration 20th percentile absolute gap. Accept only nonzero gaps at least this large. Force ties to the first displayed position. Report wrong / answered, withholds, coverage, forced hits, and parents with all four accepted and right. Include calibration percentile 0, 50, 75 and 90 risk/coverage points for the primary arm, descriptive only. No-media withholds, random and oracle always answer.

Primary condition assigns the scan direction at random per held-out parent, shared across candidates. Require ≥70% calls and ≤5% error among calls. Require ≥15 percentage points more complete accepted parents than each of fixed, wrong alignment, width, untrained and random-label readers. Require the lower limit of a 95% whole-parent paired percentile bootstrap against fixed to exceed zero (4,000 draws stratified by family, seed 9826000). Compare stencil descriptively with no claim of superiority. Also report forward-only, reverse-only, unsupported eight-column roll after random orientation, and all-interior-erased echo controls. Repeat absolute gates on displaced data separately.

For the impossibility check construct mirror rivals by replacing the second object with the exact reversal of the first in both modalities. Score both unknown scan directions. The same two ordered echoes with opposite target slots must have equal support under the orientation-invariant reader. Require zero calls after a 1e−9 tie tolerance. Never treat abstaining on ambiguous inputs as proof of calibration elsewhere.
