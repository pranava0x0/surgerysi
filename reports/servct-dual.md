# How the reference surface changes SERV-CT stereo results

With occlusions included, the published HSM level 2 error on the first specimen was **14.76%**. On the second specimen it was **13.68% against CT** and **15.12% against structured light**. The apparent change switches from a decrease of 1.08 percentage points to an increase of 0.36. This was the only direction reversal among 13 configurations for this policy. Excluding occlusions gave none. [Edwards et al., Tables 2–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8961000/#tbl0002) · [Recomputed contrasts](servct-published.json)

## Sensitivity of published results

Bad3 is the percentage of disparities with absolute error over 3 pixels. For each contrast we took the median absolute change across configurations and counted strict order reversals among the 78 unordered configuration pairs. Each column holds the occlusion policy fixed. Values are percentage points and reversal counts.

| Change in evaluation | Occlusions excluded | Occlusions included |
| --- | ---: | ---: |
| Specimen 1 CT to specimen 2 CT | 7.78 · 7 | 7.93 · 7 |
| Specimen 1 CT to specimen 2 Creaform | 9.22 · 5 | 9.59 · 5 |
| Specimen 2 CT to specimen 2 Creaform | 1.24 · 2 | 1.11 · 2 |

Both reversals in the last row involve HSM level 3 versus the two DispNetC variants. Switching the occlusion policy alone reversed no orders on specimen 2 with either reference. This is a descriptive comparison of rounded means. Configurations share images and model families. Different surfaces can change which pixels enter the means. The table cannot identify per-pixel disagreement, isolate a specimen effect or measure uncertainty in the rankings.

[CT means](rim-visibility-ct.csv) and [Creaform means](servct-creaform.csv) adapt the bad3 columns of [Tables 2–4, Edwards et al., Medical Image Analysis 76 (2022)](https://doi.org/10.1016/j.media.2021.102302), © 2021 The Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Dispersion and other metrics are omitted. All 78 displayed input means were checked against the paper. [Code](../research/servct_dual.py) uses decimal arithmetic.

Creaform was registered to CT. The authors also used HSM level 1 and DeepPruner errors to flag outlying manual alignments before averaging. Shared registration error can survive agreement, and those methods were involved in reference construction. See [Fig. 9 and the evaluation section](https://pmc.ncbi.nlm.nih.gov/articles/PMC8961000/).

## Release and local availability

[UCL release v1](https://rdr.ucl.ac.uk/articles/dataset/SERV-CT_A_disparity_dataset_from_cone-beam_CT_for_validation_of_endoscopic_3D_reconstruction/26352199/1) · [DOI](https://doi.org/10.5522/04/26352199.v1) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the source, link the license and identify modifications. The record gives **406.66 MB combined**, rounded. [Registry metadata](https://b2find.eudat.eu/dataset/25e05c32-733f-5359-bef4-e1b7de16e149) lists file IDs 47855530 and 47857471. The available records did not establish their name mapping, exact bytes or checksums.

| Published archive | Contents | Individual bytes |
| --- | --- | --- |
| SERV-CT.zip | Simplified validation release | Unverified |
| SERV-CT-ALL.zip | Also includes CT surfaces and alignment software | Unverified, excluded |

The local checkout contained the CT means only. Neither archive, the calibration files nor the paired image and reference maps were available. **No pixel benchmark was run on SERV-CT.** No archive was transferred. The offline metadata command checks a saved [version response](https://api.figshare.com/v2/articles/26352199/versions/1) for both names, IDs, exact sizes and repository checksums. It flags the simplified file only if it is at most 30,000,000 bytes. It makes no network requests.

### Expected validation files

The [toolkit format](https://github.com/surgical-vision/servcttk#dataset-format) implies the following core files. These counts exclude any extras and are unverified against the actual ZIP directory.

| Split | Views | Stereo PNGs | Calibration JSONs | CT PNGs | Creaform PNGs | Total |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Experiment_1, development | 001–008 | 16 | 8 | 40 | 0 | 64 |
| Experiment_2, holdout | 009–016 | 16 | 8 | 40 | 40 | 104 |

Each view uses Left_rectified and Right_rectified RGB PNGs, a Rectified_calibration JSON and five PNGs per surface under Ground_truth_CT or Ground_truth_RGB. These are DepthL, DepthR, Disparity, OcclusionL and OcclusionR. File stems are the three-digit view numbers. The inventory command enumerates every expected path and records bytes or null. Scoring uses left-domain maps. It checks presence of right-domain maps without scoring them. [I/O definitions](https://github.com/surgical-vision/servcttk/blob/main/servcttk/iotools.py)

## Prospective test

[Local protocol](servct-dual-plan.md) · [Stereo runner](../research/servct_stereo.py) · [Controls](../research/test_servct_dual.py)

The protocol was fixed locally before image access. The published comparisons above are retrospective. Fit the patch-cost cutoff on specimen 1, then evaluate all of specimen 2 at common visible sites. Compare the screen with random retention at exactly matched counts within view and reference disagreement bins. The decision requires adequate coverage, lower excess error, lower bad3 on both references, no increase in either mean absolute error or the unsupported fraction, and at least six view wins.

For a prediction d and references c and r, paired mean absolute error equals **half the reference gap plus distance outside the interval** between c and r. A prediction inside that interval can fail both 3-pixel tests if the gap exceeds 6 pixels. Zero excess cannot establish physical accuracy. This decomposition quantifies disagreement without assuming the unknown physical surface lies between the two measurements.

Run from the project root. The first three commands need only Python 3.9+ and local inputs. The last two use the existing NumPy and Pillow environment. The last command below runs in-memory software controls.

```sh
python3 -B research/servct_dual.py published
python3 -B research/servct_dual.py metadata servct-v1.json
python3 -B research/servct_dual.py inventory SERV-CT
python3 -B research/servct_dual.py score SERV-CT
python3 -B -m unittest discover -s research -p test_servct_dual.py -v
```

The scorer assumes top-level numeric 3 × 4 P1 and P2 and 4 × 4 Q arrays, RGB images and masks, and single-channel 16-bit maps. Real-file compatibility still needs verification. The [protocol](servct-dual-plan.md) fixes scaling, geometry checks, mask categories, thresholds and stop conditions. Output fractions are on 0–1, while the paper reports percentages. Per-view mask and gap count arrays give total then retained. The matched column is an expectation over random subsets. A missing retained risk stays null and fails the screen.

## Specialty limits

The two static ex vivo porcine specimens show abdominal surfaces. Low texture and glare motivate a check of the stereo matcher shared by the [synthetic mitral rim and cystoscopy inlet studies](rim-visibility.md). SERV-CT cannot validate either anatomy, a beating boundary, identification of a hidden inlet, future views, synchronization or clinical performance.
