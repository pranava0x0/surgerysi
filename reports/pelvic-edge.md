# PX1 · Right height, wrong frame?

AISurgery · 27 December 2026 UTC · [Urogynecology → Anatomy](https://pranava0x0.github.io/surgerysi/#urogynecology) · [Design](pelvic-edge-plan.md) · [Receipt](pelvic-edge-receipt.json) · [Reader](../research/pelvic_edge.py) · [Tests](../research/test_pelvic_edge.py)

**A temporal filter recovered peak height and missed peak timing in all 576 artifact sequences.** In a second test, moving the same extra pixels from one side of a mask to the other reversed an edge reader’s direction in all 220 matched pairs with Dice ≥ 0.99. These are constructed counterexamples. They show what the metrics can miss, without estimating how often an imaging system makes these errors.

## Why pelvic floor imaging?

* [Szentimrey et al., Medical Physics, published 25 March 2023](https://aapm.onlinelibrary.wiley.com/doi/10.1002/mp.16389), §§2.1–2.6 and Data Availability. The study compares segmentation networks on midsagittal pelvic floor ultrasound. Its nnU-Net pipeline extracts distances from masks. A pubic symphysis centroid defines a reference line. One measurement uses an extreme point in a selected bladder region, with a separate rule for minimal descent. Structure-specific post-processing was tuned with Dice. The authors use connected components for some structures and explicitly describe no such post-processing for the bladder. They assessed measurements as well as overlap. They report patient-wise separation of 91/5/39 people and 167/10/71 images across training, validation and test, one expert reference and unavailable data. PX1 borrows only the distinction between an edge and a moving reference.
* [Anterior pelvic ultrasound cine study, online 7 January 2024](https://pubmed.ncbi.nlm.nih.gov/38185941/), DOI 10.1002/jum.16392, abstract Methods. The study describes a CNN pipeline with frame-by-frame analysis and selection of two frames with the largest difference. That motivates checking frame selection independently of amplitude. Our test fixes the first frame, uses an artificial peak and does not reproduce the study’s measurement or algorithm.
* [PFUS1 v1, Zenodo 10800787](https://zenodo.org/records/10800787) describes frame-indexed polygons for eight structures. Its metadata does not establish an independent adjudicated peak frame for this experiment. See the [D041 review](specialty-video-design.md) for unresolved counts. No assumption of shared cohorts or permissions across these sources.

Primary text and metadata checked 27 December 2026 UTC. These are nonoperative imaging examples relevant to urogynecology. This audit uses original integer geometry only. We accessed no participant records, polygon files, scans, video or model weights. Pixels have no physical scale here. Results cannot assess a person, a clinical system or visibility during a procedure.

## What the reader sees

For each of 24 layouts a filled ellipse represents the target. A 13 × 13 square supplies a horizontal reference through its centroid. Positive y points down. At each frame the measurement is the target's deepest pixel row minus the reference's mean row. We subtract the first reading. Truth comes from the prescribed geometry and motion, independently of the measured masks.

The design crosses six horizontal radii with four vertical radii. A rectangular tab is 1, 3, 5 or 9 pixels wide and 6, 10 or 14 pixels tall. It joins the ellipse at its extreme row unless a one-row gap is specified. The experiment deliberately places errors where an extreme statistic is sensitive. An upper tab adds the same area at the opposite extreme. A genuine lower tab and a spurious lower tab yield identical observations. Only the latent truth changes.

The grid was specified locally before enumeration, after reasoning about likely failures. The plan hash identifies its contents without proving chronology. No fitting or unseen population sample. Measurements stream over layouts. No generated image files are retained.

## Peak height and timing

The target displacement across nine frames is `0 1 2 4 6 4 2 1 0` pixels. Both shapes also move together by `0 2 4 2 0 −2 −4 −2 0`. One lower tab appears in frame 3 or 7. Frames are numbered from one. Each interpretation covers 24 layouts × 12 tab sizes × 2 locations = **576 sequences**. The same sequences are scored twice under opposing explanations.

The edge reader uses the most extreme occupied row. The fifth-column reader takes the largest four-connected component, finds the deepest row of each occupied column, sorts them and takes the fifth deepest. The optional centered median uses three consecutive readings, repeating the endpoints. It requires future information. All estimates below use the observed reference.

| Reader | Extra pixels · height MAE | Peak unique / tied / missed | Genuine change · height MAE | Peak unique / tied / missed |
|---|---:|---:|---:|---:|
| Edge | 6 px | 0 / 0 / 576 | 0 px | 576 / 0 / 0 |
| Edge + median | 0 px | 0 / 0 / 576 | 6 px | 0 / 0 / 576 |
| Fifth column | 3.5 px | 288 / 0 / 288 | 3.5 px | 288 / 0 / 288 |
| Fifth column + median | 1 px | 0 / 288 / 288 | 7 px | 0 / 0 / 576 |

MAE is mean absolute error in maximum displacement from frame 1. A tie includes the true peak among multiple estimated maxima. A miss excludes it. None of the alternatives lowered artifact MAE without increasing genuine-change MAE. With no tab, both unfiltered rules recovered all 24 peaks exactly. Both medians underestimated every clean peak by 2 px and tied on all 24.

**Why the median looks perfect.** The guide illustrates radii 28 and 18 with a 1 × 10 tab in frame 3. This example was chosen for explanation after the run. The 1,577-pixel target has Dice 3,154/3,164 (99.68%) against the observed mask if the tab is spurious. Under the genuine interpretation Dice is 100%.

| Displacement in pixels | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Truth if extra pixels | 0 | 1 | 2 | 4 | **6** | 4 | 2 | 1 | 0 |
| Raw edge, also truth if genuine | 0 | 1 | **12** | 4 | 6 | 4 | 2 | 1 | 0 |
| Median under either interpretation | 0 | 1 | 4 | **6** | 4 | 4 | 2 | 1 | 0 |

At frame 4 the middle of 12, 4 and 6 is 6. At frame 5 the middle of 4, 6 and 4 is 4. The peak moves one frame early. A tab in frame 7 moves it one frame late. Every chosen tab height puts the apparent excursion above 6. This exact cancellation depends on the waveform and timing. It is not an expected error rate for generic noise.

## Equal overlap, opposite readings

Between two frames the target moves −3 px relative to the square. Both move together by either −6 or +6 px. Every tab condition has **576 trials**. Each lower artifact and its upper control have identical second-frame Dice, computed as twice the intersection divided by the sum of the two areas. Frame 1 is exact. At zero reference bias, the extreme reader measures −3 px with an upper tab and height minus 3 px with a lower tab. This reverses the sign on 576/576 matched pairs, including 220/220 where both Dice values reach 0.99. The fifth-column reader reversed on 16/220 high-overlap pairs. Both pan directions reuse the same geometry.

| Reader, zero reference bias | Clean wrong / 48 | Upper wrong / 576 | Lower wrong / 576 | Detached wrong / 576 | Genuine wrong / 576 |
|---|---:|---:|---:|---:|---:|
| Screen edge without reference | 24 | 288 | 480 | 480 | 96 |
| Referenced edge | 0 | 0 | 576 | 576 | 0 |
| Largest component edge | 0 | 0 | 576 | 0 | 0 |
| Fifth column | 0 | 0 | 288 | 0 | 288 |
| Agreement guard | 0 | 0 | 288 | 0 | 0 |

Wrong includes zero change. All readers answered every trial except the guard, which withheld 288 lower and 288 genuine trials. The guard reports the component edge only if it and the fifth-column estimate agree in nonzero direction. On the lower artifacts it answered, **288/288 were wrong**. On their genuine twins 0/288 were wrong. This fails the planned joint criterion of zero wrong calls and at least half coverage. Identical input masks with opposite true directions force any deterministic sign answer to fail at least one twin.

Largest-component filtering fixes disconnected pixels here but retains every attached tab. The fifth-column reader discards the effect of a narrow tab. At widths five and nine the artificial flat end occupies at least five columns, while the clean ellipse has only one deepest column. The resulting extra pixel of displacement helps explain its residual errors.

**Reference control.** Shift only the observed square by −4 px in frame 2 and every clean referenced estimate becomes +1 px, reversing all 48 signs. A +4 px bias gives −7 px, with the same absolute error but 0/48 sign reversals. Raw screen coordinates ignore this bias and remain vulnerable to common translation. The receipt separates both biases, all reader denominators, coverage and error among answers.

## Transfer limits and follow-up

There is no ultrasound texture, out-of-plane motion, anatomical constraint, physical calibration or learned segmentation in these masks. The layouts and perturbations are correlated deterministic controls. Counts describe the finite grid, with no independent sampling interval. The balanced twins provide no estimate of how often a feature is genuine.

A future authorized evaluation would need disjoint examinations grouped by participant and acquisition site, independently labeled reference coordinates and target edges, and separate rater windows for plausible peak frames. Compare raw and filtered readings on identical held-out sequences. Report signed and absolute displacement errors, unique peak hits, ties, misses, abstentions and reference-only failures by acquisition condition. Keep future-looking filters separate from streaming methods. Without that evidence, performance on real imaging remains unknown.

## Replay

From the project root with Python 3.9 or later. The analysis and numerical tests use only the standard library. The browser suite requires Playwright and Chromium.

```sh
python3 -B research/pelvic_edge.py | cmp - reports/pelvic-edge-receipt.json
python3 -B -m unittest discover -s research -p 'test_pelvic_edge.py'
python3 -B audit/specialty_smoke.py
```
