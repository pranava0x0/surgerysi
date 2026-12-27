# EE2 · What can the interior tell us?

AI Surgery · Imaging Lab · 27 December 2026 · [Try the eight practice sets](https://pranava0x0.github.io/surgerysi/#imaging/inside) · [Protocol](internal-echo-plan.md) · [Full numerical receipt](internal-echo-receipt.json)

In [EE1](echo-encoder.md) a measured-width reader already solved 250 of 256 ordinary presentations. Here the alternatives have exactly matched width profiles. With an unknown scan direction the new network answered **1,152 of 1,280** presentations, with **zero observed errors among answers**. It withheld 128. A reader with knowledge of the synthetic encoding completed one more entire set. An eight-column shift broke the network's decision rule.

## What the model sees

Each parent contains two abstract objects. Each has two independently drawn interior signals along its length. A projection and an echo encode those signals in different rows of 32 × 48 arrays. These are original coded measurements. Neither sensor simulates the physics of medical imaging.

The two objects share an exterior, center and background texture per sensor. Each gets independently perturbed interior coefficients. Each four-row pattern has weights proportional to [1, −3, 3, −1] at equal spacing. Its contributions to mass, first moment and second moment vanish. Integer checks cover every column after quantization, before and after EE1's intensity floor. The support also agrees. The [original width reader](../research/echo_width.py) ties throughout. This removes a specific shortcut. Shared noise structure and the fixed sensor patterns still make decoding easier.

Training used 896 smooth parents and calibration used another 224. The 320 held-out parents had new interior and exterior families, 160 with ridges inside tapered shells and 160 with steps inside lobed shells. Eight separate practice parents use these test families. All four seed ranges are disjoint. SHA-256 comparison found 5,792 unique base arrays. The browser receives only practice arrays and fitted parameters. No held-out pixels enter training, calibration or the demo.

A decision uses one projection and two echoes. The model gets pixels alone. Both objects serve as queries, each with both answer orders. These **four dependent presentations** count once for complete-set recovery. The primary test reverses both echoes together on 178 of 320 parents. Scores use neither the direction bit nor latent coordinates.

## Training and rejection

Each sensor has its own 32 → 24 tanh → 8 linear network shared across columns. The two networks have 1,968 trainable parameters combined. Subtracting each feature's spatial mean and normalizing the full embedding yields a cosine similarity. Training on aligned pairs minimizes binary cross entropy on ten times the score difference. Adam ran for 20 epochs, 32 parents per update, step 0.003. The random-label fit uses the same initialization and updates with independently sampled fixed targets. Evaluation uses weights rounded to nine decimals.

Reversal permutes the output columns. For each candidate separately we take the higher of its two directional scores. This spends extra comparisons on the same observations. It does not infer one consistent physical orientation across candidates. The fixed-axis reader uses the same weights once. The misalignment control rolls echo features 12 columns before direction search. The engineered reader projects columns onto the generator's known patterns using centers estimated from image support.

Each scored reader uses its own aligned calibration 20th percentile absolute score gap. For direction search the cutoff is 0.31941844, for fixed alignment 0.42856786. Gaps ≤ 10⁻⁹ tie. Ties withhold or take the first position when forced. Gaps measure separation, with no probability interpretation. Coverage varies on test. The comparison includes both the alignment policy and its calibration.

## Unknown direction

Each row has 1,280 opportunities. Errors count only answered presentations. A complete set requires four answers, all correct. Random guesses and the privileged reference always answer.

| Reader | Calls | Wrong | Complete / 320 | Forced hits |
|---|---:|---:|---:|---:|
| Learned, both directions | 1,152 | 0 | 268 | 1,278 |
| Learned, fixed axis | 634 | 104 | 111 | 812 |
| Learned, misaligned | 906 | 450 | 39 | 650 |
| Untrained | 926 | 486 | 4 | 618 |
| Random training targets | 946 | 446 | 22 | 654 |
| Known sensor patterns | 1,132 | 0 | 269 | 1,278 |
| Width | 0 | — | 0 | 640 |
| Echo brightness | 0 | — | 0 | 640 |
| No input | 0 | — | 0 | 640 |
| Random guesses | 1,280 | 629 | 21 | 651 |
| Identity oracle | 1,280 | 0 | 320 | 1,280 |

The primary gates passed. Coverage was 90%, above 70%, and observed selective error was below 5%. Complete recovery exceeded each required comparator by at least 15 percentage points. Against fixed alignment the gain was **49.06 points** with a 95% paired percentile interval of **43.44–55.00** from 4,000 parent resamples stratified by family. This interval conditions on one fit, two families and a single simulator. It excludes training-seed uncertainty. The engineered comparator was descriptive. Its 269 complete sets give no evidence that learning was necessary.

Ridges yielded 540/640 calls and 121/160 complete sets. Steps yielded 612/640 and 147/160. At calibration percentiles 0, 20, 50, 75 and 90 the errors/calls were 2/1,280, 0/1,152, 0/700, 0/330 and 0/124. The first uses the minimum calibration gap. No operating point was changed after testing.

## Where the rule fails

* **Direction alone.** All-forward and all-reversed each yielded 268 complete sets for direction search. Fixed alignment fell from 245 to 4.
* **Unmodeled translation.** After the random orientation, cyclically shifting echoes eight columns left just 152 calls (11.875% coverage), 66 wrong (43.42% selective error), 1,128 withheld and **one** complete set. Both absolute gates failed. The practice shift starts forward to isolate that action.
* **Impossible alternatives.** Exact mirror rivals have identical support under the two-direction search even when the profiles run in opposite directions. Replacing both echoes by their pixelwise average also removes object identity. Each condition yielded zero calls, so selective error is undefined. The receipt uses the primary orientation draws. A separate regression checks every parent in both orientations. Exact ties are a narrow test of rejection. They do not protect against misregistration.

## Next training decision

Before scaling, freeze a fresh test with new row patterns and withheld translations. Compare direction search against a jointly estimated shift shared by both candidates, and against the engineered reader. Include mirror and erased trials and score wrong answers at the same development coverage. Reserve a new sensor encoding for transfer. Report any loss of coverage separately.

* [Google Gemma 4 E4B IT](https://huggingface.co/google/gemma-4-E4B-it) supports image input, lists 4.5B effective parameters and 8B including embeddings, and carries Apache 2.0. If authorized locally, first verify that preprocessing preserves the narrow interior rows. Freeze visual tokens for each of the three panels, compare pooled and spatial heads, then test a rank-4 visual projection adapter with the same training parents and update budget if supported. Compare with EE2 and the known-pattern reader under identical transformations.
* [NVIDIA Nemotron 3 Nano 4B BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16) lists text input and 3.97B parameters under the NVIDIA Nemotron Open Model License. Give it anonymized per-column score contributions from a frozen encoder. Compare rejection against deterministic aggregation and shuffled column associations. This isolates reasoning over supplied evidence. It gives no credit for image perception.
* Model cards checked 27 December 2026. The [community MLX conversion](https://huggingface.co/mlx-community/gemma-4-e4b-it-4bit) has a different license tag. Verify exact revision terms, runtime support and measured memory before use. No foundation weights were fetched or run.

## Reproduce

The [local plan](internal-echo-plan.md) was hashed before fitting. Its timing has no independent attestation. A reverse-array indexing error stopped the first attempt before results were returned. It was corrected without changing the protocol. The browser export subsequently included the fixed-axis cutoff. The first successful CPU run took about three seconds for both fits and evaluation on this Mini. Exact replay here used Python 3.12.16 and NumPy 2.3.5. Floating-point libraries can affect byte identity.

```sh
python3 research/internal_echo.py | cmp - reports/internal-echo-receipt.json
python3 research/internal_echo.py --demo | cmp - docs/internal-weights.js
python3 -m unittest discover -s research -p 'test_*echo*.py'
python3 audit/internal_echo_smoke.py "$(command -v python3)"
```

The last command needs Playwright and local Chromium. Its argument selects the Python with NumPy. [Trainer](../research/internal_echo.py) · [Tests](../research/test_internal_echo.py) · [Browser pass](../docs/internal.js) · [Cross-runtime check](../audit/internal_echo_smoke.py). All evidence concerns synthetic correspondence. There are no patient images, device measurements or clinical outcomes.
