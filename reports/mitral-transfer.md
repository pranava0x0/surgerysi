# MT1 · Does the same mitral point detector lead under different scoring rules?

AISurgery · 27 December 2026 UTC · [Interactive comparison](https://pranava0x0.github.io/surgerysi/#cardiothoracic) · [Input](mitral-transfer-input.csv) · [Receipt](mitral-transfer-receipt.json) · [Code](../research/mitral_transfer.py) · [Tests](../research/test_mitral_transfer.py)

**The ranking depends on the score.** In Sharan et al.’s mitral repair study, Variant 2 leads by 0.006325 in mean F1 across the four displayed training columns. Variant 1 leads in all four when precision gets more weight. Giving recall more weight favors Variant 2 on average, with two columns favoring each variant. The study reused one test set of five operations. These contrasts describe published point detections and cannot measure patient-level uncertainty.

This is a retrospective sensitivity analysis chosen after reading the tables. We used public aggregate numbers only. We had no new holdout, predictions, patient records, images, model weights or training runs.

## From a simulator to the test set

The numerical source is Sharan et al., [author manuscript v2, 31 August 2021](https://arxiv.org/pdf/2107.06941v2), §§III–V, especially [Tables II and IV, p. 9](https://arxiv.org/pdf/2107.06941v2#page=9). The [journal record](https://pubmed.ncbi.nlm.nih.gov/34310335/) identifies DOI 10.1109/JBHI.2021.3099858. We checked the author manuscript for table values. [AdaptOR’s publications page](https://adaptor2021.github.io/publications/) identifies this as organizer research on the challenge data. Treat it and the existing [AP1 sources](annular-points.md) as related evidence. We did not establish a frame-by-frame crosswalk. Source pages checked 27 December 2026 UTC.

1. **Supervised detector training.** Separate U-Net style detectors learned Gaussian landmark heatmaps from labeled simulator and operative frames. The authors describe 2,708 images from ten simulator sessions and 2,376 from four operations. Each stereo view counted separately. The model uses spatial smoothing and a local soft-argmax. The reported detection criterion uses a distance under six pixels at 512 × 288.
2. **Generator training.** The detectors stayed fixed while two ResNet generators learned unpaired translation with adversarial and cycle losses. Variant 2 added a landmark loss on translated images. Variant 1 also applied a landmark loss on images translated back to their original domain (Eqs. 6–8). Table II scores generated images with a detector used in that objective. Its best Variant 1 mean F1 of 0.5438 versus 0.0695 for CycleGAN gives the headline +0.4743. This score is coupled to the training objective. Table II lists three Variant 1 weight settings. Table IV does not identify the setting in its row label.
3. **Downstream evaluation.** For Table IV, the authors trained detectors from scratch on real images alone or with translated simulator images. This tests data augmentation. The fixed detectors served as loss functions earlier. Table IV supplies no separate evidence for detector fine-tuning, post-training confidence calibration or abstention. It reports evaluation on an additional 500 images from five unseen operations, 100 images per operation. The four columns refer to training variations over a shared test set. The Table IV caption refers to generator folds f1–f5 in Table II. Both tables display only f1–f4. We used those four columns and left the discrepancy unresolved.

## What changes when precision matters more?

For each column, precision P is the fraction of reported points that match a reference. Recall R is the fraction of references recovered. We retained each printed F1. We computed Fβ = (1 + β²)PR / (β²P + R) at β = 0.5 and 2 from the printed percentages divided by 100, then averaged scores equally across columns. The alternatives change the scoring rule at a fixed reported operating point. They cannot reconstruct the precision–recall curve. The paper did not report these alternative scores.

| Training data | Precision-weighted F0.5 | Mean printed F1 | Recall-weighted F2 |
|---|---:|---:|---:|
| Real only | 0.579448 | 0.427300 | 0.339462 |
| Real + ordinary CycleGAN | 0.550056 | 0.416850 | 0.336738 |
| Real + Variant 1 | **0.622932** | 0.479050 | 0.389838 |
| Real + Variant 2 | 0.597938 | **0.485375** | **0.408594** |

Variant 1 had higher reported mean precision (78.23% vs 70.77%). Variant 2 had higher mean recall (36.97% vs 34.70%). Both beat real-only training in mean F1. Ordinary CycleGAN, the control for adding translated images without the landmark objectives, was 0.010450 below real-only. Omitting f1 changes that contrast to +0.029200. The ordinary augmentation control shows how much a single training column can affect the comparison. Compute and sampling parity remain unverified.

| Variant 2 minus Variant 1 | Mean | Rounding envelope | Range omitting one column | Columns favoring Variant 2 |
|---|---:|---:|---:|---:|
| F0.5 | −0.024994 | −0.025107 to −0.024880 | −0.031058 to −0.021657 | 0/4 |
| F1 | +0.006325 | +0.006225 to +0.006425 | −0.006100 to +0.018333 | 2/4 |
| F2 | +0.018757 | +0.018651 to +0.018862 | +0.002383 to +0.033562 | 2/4 |

F1 differences in column order are +0.0436, +0.0316, −0.0297 and −0.0202. Omitting either of the first two reverses the mean ordering. For F2, omitting f1 gives the minimum (+0.002383), omitting f3 gives the maximum (+0.033562) and omitting f4 gives +0.029594. This diagnostic assumes corresponding column labels across rows. The full mean contrast is invariant to any reordering. No column omission removes a test operation. Neither range is a statistical confidence interval.

**Arithmetic checks.** [Section IV.C of the v2 manuscript, p. 8](https://arxiv.org/pdf/2107.06941v2#page=8) describes F1 as a harmonic mean, although the printed expression appears to omit the factor of two. All 16 printed F1 entries are compatible with 2PR/(P+R) allowing half a last decimal place independently for each printed number. Halving the first entry fails the check. We preserved the reported scores. This consistency check cannot establish which formula the authors implemented. The small differences from subtracting published row means arise from averaging the four displayed cells directly. For alternative scores, monotonicity in P and R gives a conservative contrast envelope by shifting both inputs by 0.00005 in opposite directions for the two models. F1 uses that same half-unit bound on its printed values directly. The calculation uses rational arithmetic until display.

## What would separate generator quality from detector preference?

[AdaptOR’s dataset description](https://adaptor2021.github.io/datasetinfo/) reports manually labeled points and separate test patients. Two annotators labeled test points independently, their coordinates were averaged and experts checked the result. Stereo references were removed. The replica subset alone cannot supply an independent operative evaluation. The paper does not provide case-specific counts in Table IV.

**Access and scope.** The [dataset description](https://adaptor2021.github.io/datasetinfo/) and [Data Access Agreement v2.0, §4](https://adaptor2021.github.io/assets/files/Data_Access_Agreement_AdaptOR21_v2.0.pdf) specify CC BY-NC-SA for the challenge data. The [registration instructions](https://adaptor2021.github.io/registration/) require a signed agreement, Synapse registration and organizer approval. MT1 used only published aggregate scores. We neither requested access to nor used the challenge dataset.

A discriminating follow-up would reserve entire physical replica builds and sessions before any detector or generator training. Keep paired views together. Compare real-only, duplicate-sampled real-only, ordinary translation and both landmark losses with equal optimizer steps and identical downstream initialization schedules. Include an independent detector family that never contributed to generator loss. Require blinded point references on both original and translated views, including no-point scenes, close pairs and unreadable regions. A copied source label cannot detect a shifted or erased mark.

For a separately authorized transfer test, lock all choices on development operations and reserve unseen operations and sites across every training stage. Report one-to-one matches under six pixels, false points on empty frames, coverage, per-operation precision and recall and paired operation-level differences. A gain confined to the generator’s own evaluator or absent on independently relabeled data would undermine a landmark-preservation claim. Without case linkage, independent references and permissions, that test remains uncallable. These tables support no inference about temporal tracking, clinical outcomes or safety.

## Offline replay

Run at the repository root with Python 3.9 or later.

```sh
python3 -B research/mitral_transfer.py | cmp - reports/mitral-transfer-receipt.json
python3 -B -m unittest discover -s research -p 'test_mitral_transfer.py'
python3 -B audit/specialty_smoke.py
```

The first two commands use only the standard library. The browser check requires Playwright and Chromium. The CSV contains only Table IV numeric entries in printed f1–f4 order with local training labels. SHA-256 `3f7750a9905e264f2f7069b3589d35156971ead29546b510a6a1755ac682f492` pins this transcription. The receipt hash pins the calculation. Neither authenticates the remote paper or establishes independent model replication.
