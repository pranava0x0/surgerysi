# Frame pairing and target identity during camera cover

A tracker can finish on the right mark after following the wrong sequence. When the optical code was applied after two sections traded places, the learned reader identified the final ring mark in **191 of 192 sequences**. It restored the complete order in **133**. For the simulated inlets those counts were **181 and 103**.

[Replay](../docs/index.html#imaging/order) · [Design before fitting](paired-order-plan.md) · [Generator, training and scorer](../research/paired_order.py) · [All results and weights](paired-order.json) · [Display rasters and labels](../docs/paired-order-data.js) · [Reconstruction tests](../research/test_paired_order.py)

## Clean sections with one frame swap

Each geometry has 96 held-out layouts. Each layout produces two motions, a half turn and a return. Their starting camera images match byte for byte, as do their finishing images. The correct identity of the final mark is opposite. The five intermediate section images carry the motion evidence. With just the camera endpoints a deterministic reader must fail on one member of every pair.

Order counts sequences with every section restored to its original slot. Final A counts sequences ending on the correct mark, regardless of earlier errors. Joint requires both outcomes on that sequence. Pair requires correct final identity on both motions of a layout, regardless of order.

| Geometry | Reader | Order /192 | Final A /192 | Joint /192 | Pair /96 |
|---|---|---:|---:|---:|---:|
| Ring | Camera only | — | 96 | — | 0 |
| Ring | Recorded | 0 | 158 | 0 | 66 |
| Ring | Optical code | 180 | 192 | 180 | 96 |
| Ring | Motion | 190 | 190 | 190 | 94 |
| Ring | Learned | 192 | 192 | 192 | 96 |
| Ring | True order | 192 | 192 | 192 | 96 |
| Inlets | Camera only | — | 96 | — | 0 |
| Inlets | Recorded | 0 | 155 | 0 | 66 |
| Inlets | Optical code | 182 | 192 | 182 | 96 |
| Inlets | Motion | 177 | 177 | 177 | 81 |
| Inlets | Learned | 189 | 191 | 189 | 95 |
| Inlets | True order | 192 | 192 | 192 | 96 |

The learned rule restored more orders than either single cue. The optical code alone matched or exceeded its final identity score. This comparison uses one synthetic motion family and a known maximum of one swap. A correct final assignment does not establish an uninterrupted track.

## Stress tests with the frozen reader

| Geometry | Condition | Order /192 | Final A /192 | Joint /192 | Pair /96 |
|---|---|---:|---:|---:|---:|
| Ring | Intact | 192 | 192 | 192 | 96 |
| Ring | Jump alone | 192 | 192 | 192 | 96 |
| Ring | Swap and jump | 192 | 192 | 192 | 96 |
| Ring | Code added late | 133 | 191 | 133 | 95 |
| Ring | Glare and swap | 175 | 129 | 114 | 45 |
| Ring | Distortion and swap | 188 | 188 | 187 | 92 |
| Inlets | Intact | 191 | 192 | 191 | 96 |
| Inlets | Jump alone | 191 | 192 | 191 | 96 |
| Inlets | Swap and jump | 189 | 191 | 189 | 95 |
| Inlets | Code added late | 103 | 181 | 103 | 86 |
| Inlets | Glare and swap | 172 | 149 | 135 | 62 |
| Inlets | Distortion and swap | 184 | 188 | 184 | 92 |

* **Clock step.** A two-tick increase begins at a random slot from 2 through 4 counting from zero. It preserves order. Every reader ignores absolute time, so identical results with and without the step are a negative control. [PV3](paired-log.md) tests clock fitting under the separate assumption of correct frame pairing.
* **Code added late.** The six-bit word now identifies the receiving slot. Its bits no longer travel with the exchanged image. The optical-only reader restored zero complete orders in either geometry. The motion-only reader was unchanged. The mixed reader still gave the unreliable optical cue weight.
* **Glare.** One middle frame has a saturated distractor. Even with true order, only 42 ring and 64 inlet layouts had both identities correct. Changing order can accidentally compensate for a detection error. True order therefore provides a reference for tracking with noisy points, without guaranteeing the highest final score.
* **Distortion.** A horizontal shift varies sinusoidally with row and time. Only intermediate images bend. The final camera images and target identities stay fixed. In the intact clean inlet control the model also made one unnecessary edit while retaining the correct final identity.

## Paired uncertainty

Each entry is the learned reader's pair success rate on clean swaps minus the named comparator, in percentage points. The brackets show descriptive 95% intervals. Resampling uses the same 96 whole layouts for both sides, retaining both motions. The limits are sorted draws 50 and 1,950 out of 2,000 counting from one. These intervals condition on one trained model and one generator. Zero-width intervals mean all sampled differences were zero.

| Comparator | Ring | Inlets |
|---|---:|---:|
| Recorded order | 31.25 [22.92, 40.62] | 30.21 [19.79, 39.58] |
| Optical code | 0.00 [0.00, 0.00] | −1.04 [−3.12, 0.00] |
| Motion | 2.08 [0.00, 5.21] | 14.58 [8.33, 21.88] |
| Learned on intact inputs | 0.00 [0.00, 0.00] | −1.04 [−3.12, 0.00] |
| Learned with late code | 1.04 [0.00, 3.12] | 9.38 [4.17, 15.62] |
| Learned under glare | 53.12 [43.75, 63.54] | 34.38 [25.00, 44.79] |
| Learned under distortion | 4.17 [1.04, 8.33] | 3.12 [0.00, 7.29] |

## Acquisition and training

Each sequence has seven 80 × 56 grayscale rasters. Two equally bright marks rotate around a translating center. The initial radius parameter is uniform over 4.8–6.3 px for ring marks and 10.5–14 px for inlets. It varies over time, with vertical displacement scaled by 0.88. A smooth half turn or a partial turn and return changes the relative orientation. The endpoint renderer explicitly reuses identical positions and jitter across motions, reversing the final label for the half turn. [PV1](../research/paired_view.py) supplies the spot rasterizer. No anatomical background or calibrated radiology geometry enters the simulation.

A separate log has one random six-bit word per exposure. The image strip flips each bit independently with probability 0.12. The reader removes the strip before detecting two peaks, suppressing points within a two-pixel radius of the first. The target peaks have intensity 210. Glare adds a peak of 255, and the separate distortion condition shifts horizontal coordinates by up to five pixels. The display crops out the code strip and shows the first evaluation layout in each geometry.

The training set has 48 disjoint layouts per geometry. Both motions appear in clean ordered and swapped versions, giving 384 examples across 96 layouts. The target is the correct permutation. The candidate list has the as-recorded order followed by ten possible section swaps. Exact ties prefer that listing order. A tracker propagates the initial identity by minimizing summed squared distances for the two possible assignments at each transition. It receives no final labels. Only the true-order reference receives the actual permutation.

The four model inputs are the total number of differing bits divided by three, summed squared motion normalized per step by the sum of squared pair separations, squared second differences of a unit vector at twice the pair angle summed and divided by four, and an indicator for editing. Doubling the angle makes the orientation invariant to exchanging mark names. The motion baseline minimizes the sum of the two motion inputs. The optical baseline minimizes bit mismatches.

A conditional logistic model scores each candidate with a linear combination of the inputs. Starting from zero, training takes 200 full-batch cross-entropy steps at rate 0.25 with a 0.01 weight decay term in the gradient. The four coefficients are rounded to eight decimal places before testing. The [receipt](paired-order.json) records them in feature order. There is no model selection on evaluation layouts. Performance on other motion distributions, multiple swaps, repeated frames, real capture clocks or tissue is unknown.

## Specialty context

**Mitral annuloplasty.** The [suture detection paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) and [AdaptOR label description](https://adaptor2021.github.io/datasetinfo/) motivate the distinction between finding two points and retaining their identities. [AP1](annular-points.md) tested separation in single images. This experiment uses a local two-dot projection. Its half turn is a deliberately ambiguous image transformation. No operative frames or measured suture motions were used.

**Cystoscopy during prolapse repair.** The [two-inlet phantom thesis](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) supplies bench context. [BE1](bilateral-events.md) tested optical event attribution. Here only inlet identity is scored. The data cannot establish pump actuation, flow onset or any patient outcome.

## Reproduction

Run `python3 -B research/paired_order.py` with Python 3.12 and then `python3 -B -m unittest discover -s research -p test_paired_order.py`. The plan digest checks local consistency without independent timestamping. The tests refit the ranker, check disjoint layouts, reconstruct both demo tracks directly from the stored fields and strip observations, and test the unchanged timestamps and altered pixels separately. No downloads are needed.
