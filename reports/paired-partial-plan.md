# PV6 · Using a single visible mark between two complete views

Local protocol before scoring. [PV5](paired-recovery.md) skipped the remaining point and aligned reversal, cover and the clock step. [LR1](landmark-return.md) ranked visible calls by distance to a static reference. Here the task is identity at one known reappearance, with moving targets and an unlabelled point in each intervening image.

## Matched inputs

Use 128 fresh layouts per geometry, seeds 24100000–24100127 and 24110000–24110127. Reserve the five offsets starting at 1000 for software checks. No fitting or selection. Display the first test layout per geometry.

* Start from the [PV5](../research/paired_recovery.py) irregular cadence, translating center and two projected marks. Draw cover start uniformly from indices 4–6, reversal from 4–8 and a +6 recorder step from 3–9, independently and counting from zero. One point is visible during three frames. Score the first complete pair afterward. Compare continued rotation with reversal at the sampled exposure. Keep the full exposure schedule and all errors fixed.
* Randomize which mark is visible first. Compare a fixed visible identity with a switch after the first or second partial frame. Reuse both full pairs before the gap and the complete return image. In the glare condition add a brighter isolated spot in the middle partial frame. In the distortion condition apply the row-dependent horizontal displacement to sections. Cross these three image conditions separately with accurate or stepped recorder time. Keep a second log with independent ±1 tick jitter as in PV5.
* Each reader receives a known A anchor at the last complete view before cover, its predecessor, three partial views and the first complete return. Use ordered images with known view type. Pick the two strongest separated points in complete frames and only the brightest in each partial one. Never pass the first visible identity, switch time, hidden labels, reversal or true timing to the readers.

## Readers and uncertainty

Compare nearest assignment and angular extrapolation using either recorder or log. Infer predecessor orientation by nearest alignment to the anchor. The fixed-identity reader assigns the first visible point by proximity to the anchored pair and the last to the closest returning point, assuming continuity. The axis reader interpolates the midpoint from anchor to return, subtracts that midpoint at each partial frame and picks the sign of each resulting vector closest in angle to the preceding oriented vector. Compare interpolation using recorder or log time. This uses the complete return image and cannot operate during the gap.

Report correct A assignments out of 128 for every reader. Rank each method by its weakest decision margin. Use absolute normalized projections for angular decisions and normalized squared-distance differences for proximity. Handle zero margins and ties deterministically with a fixed layout priority shared across methods. Count correct assignments among the top 64 and 96 separately. Record ties at each boundary, common accepted counts and paired wins and losses on common accepted layouts at 96. These are retrospective rankings without a deployable cutoff.

Primary contrasts use all layouts, the stepped clock and a switch unless specified otherwise. Compare log axis minus fixed identity and log axis minus log extrapolation on clear reversals. Compare log axis on fixed versus switching visibility, clear versus glare and clear versus distortion on reversals. Compare accurate minus stepped recorder for extrapolation and axis on continuing turns. Report descriptive paired 95% intervals over 2,000 resamples of whole layouts. No patient images, procedure guidance or claims of clinical performance.
