# EE1 · Which echo belongs to this projection?

AI Surgery · 27 Dec 2026 ET · [Try Match](https://pranava0x0.github.io/surgerysi/#imaging/match) · [Plan](echo-encoder-plan.md) · [Receipt](echo-encoder-receipt.json) · [NumPy training](../research/echo_encoder.py)

**The networks learned a strong spatial match, but failed the acceptance target.** On 256 unseen sets they chose correctly in all four presentations on 254 sets when forced. Only 104 sets survived the confidence cutoff with every answer correct. Reversing the echo axis made **all 470 accepted answers wrong**.

The most revealing comparison came later. A direct width estimate solved 250 of 256 sets. The large advantage over raw column sums depends on the choice of baseline. The experiment cannot establish a need for a neural encoder.

## What was trained

Each synthetic solid has circular cross sections with varying radius along a shared horizontal axis. A blue projection integrates the length through each section. A perpendicular amber reslice emphasizes boundaries and adds attenuation and speckle. Each set contains two solids with the same centers and exchanged outer lobe amplitudes. Their projection and echo noise are drawn separately. No clinical images, real imaging physics, anatomy, external training assets or control signals are involved.

* **Train.** Fit two separate image encoders from scratch by binary cross entropy on 768 parent sets with smooth bulges. Each 48 × 32 grayscale image passes through 2 × 2 average pooling. A convolution spanning three adjacent columns and the entire pooled height produces 16 tanh channels. A linear layer reduces those to six features per position. Total learned parameters across both branches are 1,760. No pretrained features.
* **Compare.** Subtract each feature's spatial mean. At each of 24 positions dot the projection vector with the difference between the two echo vectors. Average across positions. Positive favors A. Swapping candidates negates the score by construction. The [browser](../docs/echo.js) shows each signed contribution, including the division by 24. The vertical cursor and colors do not enter the model.
* **Calibrate.** On another 192 smooth sets, fix each reader's cutoff at the 20th percentile of absolute gaps. For the learned pair it was 12.31963. This sets a rejection policy, not a probability. No test adjustment. The [local lock](echo-encoder-plan.md) preceded fitting. Its timing is self-reported.
* **Test.** Use 128 terrace and 128 double-notch sets. Each projection appears with both orders of the same two echoes. One complete set needs four correct answers. This checks both queries and order, with just two independent choices at most. All splits have distinct seeds. Across fitting, calibration, test and six separate illustrations, 4,888 uncorrupted single images had distinct byte hashes. Corruptions reuse test parents. The same underlying tube construction and axis convention remain common across families.

## Held-out results

| Ordinary reader | Complete forced / 256 | Complete accepted / 256 | Wrong / answered out of 1,024 |
|---|---:|---:|---:|
| Learned pair | 254 | 104 | 0 / 542 |
| Column-sum correlation | 174 | 110 | 42 / 720 |
| Untrained weights | 23 | 8 | 482 / 678 |
| Randomized training labels | 21 | 9 | 536 / 864 |
| Trained features, no spatial alignment | 11 | 2 | 426 / 870 |
| Echo brightness alone | 0 | 0 | 404 / 808 |
| Projection alone or no media, each | 0 | 0 | undefined, 0 calls |
| Known identity oracle | 256 | 256 | 0 / 1,024 |

The learned pair gained 80 complete sets and lost none against column sums. Difference **+31.25 percentage points**, 95% paired bootstrap interval +25.78 to +36.72 points, 4,000 whole-set resamples stratified by family. This interval covers variation across these sets for one fit. It omits training-seed and generator uncertainty. The paired arm exceeded the planned comparative thresholds. **Coverage was 52.9%**, below 70%, so the combined claim failed. The two families differed markedly. The model answered 412/512 presentations for terraces and only 130/512 for notches. Zero observed accepted errors does not bound unseen conditions.

Randomized labels were independent fixed binary draws per query with the same initialization and optimization budget. The pooled ablation uses the trained features before spatial centering and averages each map into one vector. Its loss of accuracy is specific to that intervention. The single-view controls cannot distinguish both sides of the constructed comparison. Ties force the first choice or abstain under the rejection rule. All three single-view or empty controls were right on exactly half of forced presentations.

| Echo corruption | Forced hits / 1,024 | Complete forced / 256 | Complete accepted / 256 | Wrong / answered | Withheld |
|---|---:|---:|---:|---:|---:|
| None | 1,020 | 254 | 104 | 0 / 542 | 482 |
| Darken 16 columns | 998 | 243 | 65 | 0 / 398 | 626 |
| Shift four pixels | 822 | 155 | 44 | 0 / 424 | 600 |
| Darken then shift | 800 | 144 | 25 | 0 / 294 | 730 |
| Reverse horizontal axis | 8 | 0 | 0 | 470 / 470 | 554 |

All stress gates failed. The distractor exchanges the outer lobes, so reversal actively favors the wrong identity. The simulation assumes registered axes. It does not test general orientation recovery, independent acquisition, segmentation or clinical interpretation.

## Shortcut check after the primary readout

[Separate exploratory plan](echo-width-plan.md) · [Code](../research/echo_width.py) · [Receipt](echo-width-receipt.json)

After observing the primary results we froze a second check on the exposed test. Estimate transverse width as the intensity-weighted standard deviation of each column after subtracting 0.15 from unit-scaled brightness and flooring at zero. Correlate those profiles. The full width rule reached 250 forced and 120 accepted complete sets, with 0/574 accepted errors. Keeping only the outer thirds gave 251 and 134. Restricting the learned score to its outer thirds gave 255 and 112. Its features still use global centering and neighboring pixels. These are descriptive comparisons. The learned advantage shrank to four forced sets over full width. This is consistent with a width shortcut.

## Exposure indices answer a different question

[IC1](imaging-clock.md) found that 7- and 11-tick signals repeat together at 77 ticks. Here all 542 accepted ordinary image decisions are reused unchanged. Both candidates share the same side index. The check is applied only after matching. One channel supplies a unique, exact exposure index per presentation. The others supply residues modulo 7 and 11.

| Joint record | Periodic calls | Exact-index calls | Invalid retained by exact index |
|---|---:|---:|---:|
| Synchronized | 542 | 542 | 0 |
| Side 77 ticks older | 542 | 0 | 0 |
| Missing index | 0 | 0 | 0 |
| Copied on arrival | 542 | 542 | 542 |
| Same time, wrong coordinate sign | 542 | 542 | 542 |

These are logical controls on stipulated metadata validity. Invalid records count as errors if retained. The sign fault here changes the hidden coordinate convention without altering any pixels or time tags. The separate horizontal reversal above actually changes the pixels. The experiment does not verify clocks or detect an unknown real lag.

## Next model experiment

The next discriminating test should **match the width profiles of the alternatives** while changing internal voids, texture and depth. Hold out whole shape generators and resample orientation independently of the answer. Add an absent-match class. Compare the width reader, these fixed weights and an axis-aware learned match, all at the same coverage. Freeze any new adapter on separate validation parents. A new measurement is needed when both views genuinely collapse two states.

* **Frozen vision comparator.** Google's [Gemma 4 E4B IT card, architecture and license](https://huggingface.co/google/gemma-4-E4B-it) lists visual input, 4.5B effective parameters, 8B with embeddings and Apache 2.0. On an authorized local stack, cache frozen image tokens for the three panels separately and learn the same small alignment head over spatial bins. Then compare with a rank-4 adapter on the last visual projection layers, conditional on runtime support. Keep the head, development scenes and updates matched. Check that the token grid preserves left and right before scoring.
* **Text comparator.** [Nemotron 3 Nano 4B BF16, architecture, inputs and terms](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16) lists 3.97B parameters and text input under the NVIDIA Nemotron Open Model License. Test the same serialized 24 signed contributions against deterministic summation and shuffled strips. This would measure reasoning over supplied features, with no image-encoder credit.
* **Availability.** Selected model-card fields rechecked 27 Dec 2026. The [community MLX conversion](https://huggingface.co/mlx-community/gemma-4-e4b-it-4bit) carries a different license tag, `gemma`. Resolve exact revision terms before any use. [Earlier Mini budget review](phantom-platforms.md) records file sizes. No checkpoint, access approval, adapter compatibility or memory fit was tested here.

## Replay

Python 3.12.16, NumPy 2.3.5, arm64 Mini. A timed run of both fits, evaluation and serialization took 0.74 s elapsed, 0.69 s user CPU, maximum RSS 117,653,504 bytes. Exact floating-point bytes can depend on runtime. Use the NumPy interpreter for the first four commands. The smoke runner uses Python with Playwright and takes the NumPy interpreter path as its argument.

```sh
python3 research/echo_encoder.py | cmp - reports/echo-encoder-receipt.json
python3 research/echo_encoder.py --demo | cmp - docs/echo-weights.js
python3 research/echo_width.py | cmp - reports/echo-width-receipt.json
python3 -m unittest discover -s research -p test_echo_encoder.py
python3 audit/echo_smoke.py /path/to/numpy-python
```

The [demo export](../docs/echo-weights.js) contains rounded trained weights, the frozen cutoff and six original synthetic practice sets. Set 5, second query opens first to demonstrate a correct call that flips to an accepted error under reversal. It is an illustration chosen for clarity, outside the test. [Focused checks](../research/test_echo_encoder.py) and [browser parity](../audit/echo_smoke.py) cover gradients, swapped order, timing and all practice scores.
