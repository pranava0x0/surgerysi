# Heart and gynecology question cohorts

The SurgAtlas releases contain too few expert-reviewed multiple-choice gynecology items for a specialty ranking. The larger generated release provides a starting point for checking whether a model can guess the answer without video. Its scene-focused set contains **78 heart questions across 32 source videos** and **33 gynecology questions across 10 source videos**.

## What went into the cohorts

The loader matches the authors’ recorded procedure names against explicit patterns. Heart includes operations on valves, coronary arteries and heart chambers, plus selected congenital and support procedures. Gynecology includes hysterectomy, removal of uterine fibroids or ovarian cysts, surgery for endometriosis and pelvic support repair. It leaves out operations on peripheral blood vessels, brain ventricles and procedures where vaginal access or an extraction route is the only gynecology-related feature. It uses the source description as given, with no clinical reclassification from video. [Loader](../research/specialty_items.py) · [Data revision](https://huggingface.co/datasets/filbel/SurgAtlas/tree/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b)

The scene-focused filter keeps six author-labeled categories covering visible anatomy, instruments, actions, orientation and state. The label does not guarantee a question requires video. It may contain a clue to an apparent answer, or a model may infer the answer from common medical associations. SurgAtlas generated the questions from segment captions and neighboring text. The authors separately describe expert review of a small subset. [SurgAtlas paper, sections 3.2.5 and 3.2.6](https://arxiv.org/html/2606.25905v2#S3.SS2.SSS5)

| Release and cohort | All four-choice items | Source videos | Scene-focused items | Scene-focused source videos | Open / minimally invasive in scene-focused set |
|---|---:|---:|---:|---:|---:|
| Expert-reviewed, heart | 25 | 21 | 14 | 14 | 13 / 1 |
| Expert-reviewed, gynecology | 3 | 3 | 1 | 1 | 0 / 1 |
| Original generated test, heart | 83 | 79 | 61 | 59 | 54 / 7 |
| Original generated test, gynecology | 7 | 7 | 5 | 5 | 0 / 5 |
| Source-video-disjoint generated test, heart | 156 | 39 | 78 | 32 | 52 / 26 |
| Source-video-disjoint generated test, gynecology | 48 | 12 | 33 | 10 | 0 / 33 |

We counted distinct combinations of source video, clip interval, question and answer choices. Sources are distinct released video IDs. We cannot verify how many patients, hospitals or surgeons those IDs represent. The source-video-disjoint split is the authors’ train/test protocol. It excludes sources from their training partition. Exposure during training of other models remains unknown. Our selected source groups in the two generated releases do not overlap. The expert and disjoint heart cohorts share one source. [Author split description](https://huggingface.co/datasets/filbel/SurgAtlas/blob/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b/source_video_disjoint_split/README.md) · [Cross-release checks](counterchecks.md)

## How much can a model guess?

The figures below are calculated answer-key baselines on the scene-focused generated cohort. Always selecting A uses no question text. Choosing the longest response uses only character count and splits credit when choices tie.

| Specialty | First choice is correct | Longest option, expected accuracy | Always select A with four balanced rotations |
|---|---:|---:|---:|
| Heart | 73 / 78 · 93.6% | 53.2% | 25% |
| Gynecology | 32 / 33 · 97.0% | 71.2% | 25% |

Rotating the choices removes the positional advantage. It leaves the length cue intact. The loader verifies the structured choices against the rendered options and removes both option blocks when a released question contains a duplicate. Any experiment that rotates only the choice array while keeping the original options in the question prompt preserves the original clue. [Loader](../research/specialty_items.py) · [Public runner check](counterchecks.md)

Questions cluster within recordings. The three largest sources supply 19 of the 78 heart items and 15 of the 33 gynecology items. Anatomy or risk labels cover 39 heart items and 22 gynecology items. The gynecology label combines procedures with different visible anatomy, and all its scenes use minimally invasive cameras. Compare conditions within each specialty on the same items. Use source-video weighting and paired resampling when estimating uncertainty. Treat an average across the two groups as a description of this test mix. A high text-only score suggests the model can recover answers from nonvisual cues. The contribution from footage remains unmeasured by a text-only result.

## A specialty test worth running when media access is settled

| Specialty | Primary visual endpoint | Required controls | Practical constraint |
|---|---|---|---|
| Heart | Within the same case, does the model recover the right anatomical outline after occlusion or a change of view? Report localization error by structure and fraction of scorable frames. | Compare original video with time-only, still-image and shuffled-frame inputs. Use the same visibility criteria and match coverage between models. Count wrong confident outlines and time to regain the correct one. | TMVP-SurgVideo reports 57 thoracoscopic mitral cases with phase and instrument labels. Those labels support recognition or anticipation. Anatomy tracking needs a separate reference. Recent open-heart segmentation used six evaluation clips from three cases, which limits precision. [TMVP](https://pubmed.ncbi.nlm.nih.gov/40737812/) · [Thoracoscopic data and code](https://github.com/xmed-lab/SurgFormer) · [Open-heart tracking](https://pmc.ncbi.nlm.nih.gov/articles/PMC13442487/) |
| Gynecology | In hysterectomy video, does a model correctly mark a visible target and abstain when it is obscured? For a reader study, count newly wrong marks alongside corrections at the same viewing time. | Match clips by stage and camera view. Include target-absent clips and paired clips in which the target is obscured. Test unassisted repeated review separately from an AI highlight. | AutoLaparo contains 21 cases from one hospital. GynSurg’s anatomy subset covers five videos and focuses quantitative reporting on uterus, ovary and tube. Those references cannot measure ureter-specific performance. [AutoLaparo](https://autolaparo.github.io/) · [GynSurg methods](https://arxiv.org/html/2506.11356v1#S2.SS2.SSS2) · [Reader-study plan](clinical-roadmap.md) |

Start with the experimentally checkable claim that adding correct visual evidence improves performance on the same items. Cross text-only, correct clip, time-shuffled clip and matched wrong clip. Keep answer choices and scoring fixed. Ask independent reviewers to label which items really require motion, which a still frame can resolve and which lack sufficient visible evidence. A gain that disappears when the footage is paired with the wrong item supports visual dependence. A gain on matching and mismatched footage may reflect procedure recognition or a general prompt effect. Report both before claiming fine-grained understanding. [Paired synthetic test](paired-controls.md)

SurgAtlas’s paper says its public-data training mixtures include AutoLaparo and LapGyn4. A study evaluating SurgAtlas-VLM on related gynecology images should check split membership and cross-dataset duplication before treating them as independent. For cardiac work, the SurgFormer code license does not establish rights to the linked video files. [SurgAtlas training mixture](https://arxiv.org/html/2606.25905v2#S3.SS2.SSS7) · [SurgFormer repository](https://github.com/xmed-lab/SurgFormer) · [Gynecology access and overlap](gynecology.md)

## Reproduce

```sh
python3 -B research/specialty_items.py --release disjoint --visible-only
python3 -B research/specialty_items.py --release expert --visible-only
```

The loader checks file digests at the pinned revision and prints only aggregate counts. Use `--cache-dir` with a temporary directory for local repeat runs. We inspected annotation files only. The SurgAtlas dataset README says CC BY-NC 4.0 while its license file says CC BY 4.0. We treat use here as noncommercial and publish counts and code. Reuse of the underlying videos has its own permissions. [README](https://huggingface.co/datasets/filbel/SurgAtlas/blob/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b/README.md) · [License file](https://huggingface.co/datasets/filbel/SurgAtlas/blob/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b/LICENSE)
