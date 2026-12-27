# EE1 · Can two image encoders learn a common spatial signature?

AI Surgery · 27 Dec 2026 ET · Local lock before fitting or examining output. No external registration. One bounded NumPy fit per arm, no parameter search, no model downloads.

## Task

One synthetic projection, two speckled echo candidates. Which came from the same object? For each parent make two axial radius profiles from the same lobes in different positions, reversing the order of the end lobes. Both objects share centerlines, scale and envelope. Randomize sensor noise separately. The orthogonal views share only the axial coordinate and shape. Give every parent both queries and both candidate orders. A reader sees just one query and two candidates each time. Correctness on all four presentations counts once. This prevents an echo-only reader from answering both queries. Keep all failures.

Use 48 columns by 32 rows. The projection samples the chord length of circular cross sections. The echo samples bright boundaries, weak interior, attenuation and multiplicative noise in the perpendicular central reslice following the centerline. Identity is known by construction. No medical data, wave physics, anatomical simulation or clinical inference.

Generate 768 training parents (seeds 9541000 onward), 192 calibration (9542000), 256 test (9543000), six demo (9544000). Training and calibration use smooth Gaussian bulges. Test alternates flat terraces and paired notches, 128 unseen parents per family. Hold out entire parents. Check image hash separation across partitions. On identical test parents separately attenuate a block of 16 echo columns and shift both echoes sideways by four pixels with zero fill. Also reverse both echo scans to challenge axis orientation. Report each shift separately. Do not use test labels for fitting or rejection thresholds.

## Training

Pool each image in 2 × 2 blocks. Learn separate filters on three neighboring columns spanning the pooled height, 16 tanh channels and 6 linear embedding channels per modality. Remove the spatial mean of each channel. Compare by aligned dot products averaged across 24 columns. Optimize binary cross entropy for correct versus alternate echo, both queries, Adam step 0.004, 18 epochs of 32 parents, initial seed 9545000. Control with independently randomized correct labels per training query held fixed, otherwise same initialization and budget. Also evaluate the untrained initialization, mean-pooled learned descriptors without alignment, and Pearson correlation between column sums. Projection-only and blank always tie. Echo-only picks the brighter candidate. A label oracle is the ceiling. Scores never use seed, identity or exposure tags.

For each visual reader fix the absolute score gap cutoff at its ordinary calibration 20th percentile. Accept ties at the cutoff but never a zero gap. For forced scoring break ties toward the first position. Report forced hits, complete four-way successes, coverage, wrong conditional on calling, abstentions and complete accepted parents. No-media and oracle use their explicit decisions. Withheld counts as a failure for complete accepted recovery.

## Hypothesis

On the two held-out families pooled equally, the learned aligned reader must exceed both the random encoder and shuffled-label reader by ≥15 percentage points in complete forced recovery and beat the column-sum comparator by ≥5 points, with positive lower paired interval against column sums. Also require ≥70% coverage with ≤5% wrong among calls. Repeat the absolute coverage/error gate separately on each stress condition. Empty calls fail. Bootstrap 4,000 whole-parent draws stratified by family, seed 9546000. Report all readers regardless of outcome. A simple comparator winning is informative.

## Timing is a separate decision

For each ordinary test presentation keep the same images and frozen selection. Compare accepting that selection as a valid joint record under equal exposure IDs, an injected 77-tick stale record, a missing index, a receipt-time copy and a simultaneous coordinate sign error. Test two ideal periodic marks (7,11) versus an independent nonrepeating acquisition counter. Only compare the query and selected echo after selection. Missing required marks withhold. Both candidates have the same side timestamp. For invalid records count every retained decision as erroneous. Require the counter to preserve clean calls, withhold all 77-tick stale calls and fail to detect the same-time sign error. These are logical checks under perfect tags. No new recognition score or inferred time from pixels.
