# AP1 · Can a detector separate two marks on a ring?

AISurgery · 26 December 2026 · [Study plan](annular-points-plan.md) · [Numerical receipt](annular-points-receipt.json) · [Reader and renderer](../research/annular_points.py) · [Tests](../audit/annular_points_smoke.py)

**Neither scale met the specified close-pair criterion.** In the synthetic fields, fine smoothing recovered 220/480 pairs at the two shortest distances and broad smoothing recovered 117/480. The paired difference was **+21.46 percentage points** (whole-layout bootstrap 95% interval +17.08 to +25.42). The entire advantage came from 5 px. At 9, 14 and 22 px the broader filter recovered more pairs. The filters had separate cutoffs, so this compares two calibrated pipelines. These are deterministic pixel measurements on original rasters. No learned model, camera, human media or outcome assessment was involved.

## Why count points?

[Sharan et al., 2021, Methods and Tables 1–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8616891/) (S170, M042) used a U-Net with a Gaussian filter and local spatial soft-argmax to locate suture points in mitral annuloplasty images. In 512 × 288 input coordinates the paper calls a hit at a distance **less than 6 pixels**. Its close subset includes points within 15 px. Increasing target heatmap width from 2 to 3 lost a larger fraction of true positives in that subset. Occlusion, specular reflections and illumination vary. These conditions motivate AP1. Filtering color contrast does not reproduce supervised heatmap training.

| Published evaluation | Unit and split | Variant 1 target σ | Reported point F1 at 6 px |
|---|---|---:|---:|
| A.1 operative | 4 surgeries, 2,376 frames, fourfold cross-validation | 3 | 0.4798 |
| B.1 silicone replicas | 10 simulator sessions, 2,708 frames, fivefold cross-validation | 2 | 0.7734 |
| A.2 additional operative test | Challenge test listing gives 5 other patients, 500 frames | 3 | 0.4290 |

The first two rows are domain-specific configurations and cross-validation results. Neither is an external-site result. The paper identifies the [AdaptOR 2021 split](https://adaptor2021.github.io/datasetinfo/) (S171, D051–D053). Treat this as one source family. Training includes 23,938 operative and 33,872 simulator landmarks. Left and right views were counted separately and pairing references removed. Group by patient or simulation session before splitting. Two students labeled the data. Test positions average independent annotations, with expert review and consensus for unclear points. This can obscure disagreement at small separations. Organizer terms say CC BY-NC-SA without a version on that page. [Registration](https://adaptor2021.github.io/registration/) (S172) requires a signed agreement, Synapse account and approval. Current availability, independent sites, frame mapping and downstream reuse remain unverified. No request or data retrieval.

## What failed

Each row below has **240 pair images and 240 matched singleton images**. The four mutually exclusive pair outcomes are exact, one call, empty and other (at least two calls with a mismatch or extra). Shared is a subset of one call, within both six-pixel disks. Singleton outcomes are exact, split (at least two calls), empty and wrong location. Empty is a threshold abstention even when the reference is hard to see.

| Gap | Filter | Pair exact | One | Shared | Empty | Other | Single exact | Split | Empty | Wrong |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | Fine | 111 | 74 | 62 | 43 | 12 | 145 | 8 | 83 | 4 |
| 5 | Broad | 0 | 197 | 193 | 35 | 8 | 152 | 4 | 80 | 4 |
| 9 | Fine | 109 | 85 | 0 | 34 | 12 | 154 | 8 | 74 | 4 |
| 9 | Broad | 117 | 86 | 0 | 29 | 8 | 158 | 4 | 74 | 4 |
| 14 | Fine | 116 | 95 | 0 | 17 | 12 | 157 | 8 | 71 | 4 |
| 14 | Broad | 121 | 97 | 0 | 14 | 8 | 161 | 4 | 71 | 4 |
| 22 | Fine | 139 | 81 | 0 | 8 | 12 | 179 | 10 | 49 | 2 |
| 22 | Broad | 145 | 75 | 0 | 12 | 8 | 177 | 6 | 55 | 2 |

| Group | Images per count | Pair exact fine / broad | Single exact fine / broad | False splits fine / broad |
|---|---:|---:|---:|---:|
| Even | 320 | 289 / 228 | 296 / 303 | 24 / 16 |
| Dim | 320 | 143 / 106 | 204 / 200 | 0 / 0 |
| Glare | 320 | 43 / 49 | 135 / 145 | 10 / 2 |
| Open | 480 | 250 / 214 | 327 / 346 | 17 / 9 |
| Partial edge | 480 | 225 / 169 | 308 / 302 | 17 / 16 |
| All | 960 | 475 / 383 | 635 / 648 | 34 / 18 |

Lighting and edge rows overlap. The receipt gives all 96 reader × count × condition cells with 40 layouts each. Both readers cleared the pooled ≤5% split ceiling (3.54% and 1.88%) but missed ≥192/240 exact at each of 5 and 9 px. Fine also exceeded 5% in even light alone. Low false splitting in dim light coexisted with 116 and 120 empty singleton outputs out of 320. The gate is an engineering choice.

| Input | References | Reader | Calls | Matched | Missed | Extra | Empty images / 960 |
|---|---:|---|---:|---:|---:|---:|---:|
| Pair | 1,920 | Fine | 1,406 | 1,358 | 562 | 48 | 102 |
| Pair | 1,920 | Broad | 1,299 | 1,267 | 653 | 32 | 90 |
| Single | 960 | Fine | 717 | 669 | 291 | 48 | 277 |
| Single | 960 | Broad | 698 | 666 | 294 | 32 | 280 |

No extra was within tolerance of a reference. A singleton split can include a distant glint. One shared detection could also be one surviving point. At 14 and 22 px the disks cannot intersect. Exact recovery requires maximum-cardinality one-to-one matching without extras, minimizing distance second. On exact pairs only, mean absolute separation errors were 0.410 px (475 fine) and 0.363 px (383 broad). The selected subsets differ and broad had no exact 5 px examples. No correspondence across time or thread identity is tested.

## Replay and limits

The reader sees RGB only. The generator places green thread tips of varying width on a circular rim. One point is removed for each matched control. A partial edge cuts into the marks while keeping both geometric centers exposed. Color is deliberately distinctive. Glare can erase pixel evidence even with the center geometrically exposed. This tests sensitivity to these particular nuisances and a 4 px suppression radius close to the smallest gap. It cannot estimate repair quality, task completeness, real image performance or clinical efficacy.

The process printed plan and script hashes before development and selected response cutoffs of 42 (fine, 382/768 exact) and 18 (broad, 354/768) before scoring 40 held-out layouts. Development used 16 other layouts. All 56 noise hashes differ. No exclusions. The 5,000 paired bootstrap draws reuse each selected layout across both methods and all close conditions. Intervals omit calibration uncertainty and transfer to other renderers. Hashes show local content identity. Timing and isolation lack independent attestation. No frames stored.

Run from the project root using Python 3.12.16, NumPy 2.3.5 on arm64 for the recorded bytes. The seed audit imports the existing PE modules and their Pillow dependency. The first command should print `371f7cac1ab1db6ab242871e7ed2b7ae7375ff174e06d20819adc9447650eccc`.

```sh
python3 -B research/annular_points.py | shasum -a 256
python3 -B audit/annular_points_smoke.py
```

## Urogynecology · Two events from which side?

**Separate proposal, unrun.** Counting two visible events can still give the wrong bilateral answer. The following primary records were checked on 26 December 2026, as were the cardiac sources above.

* [Barba et al., 2024](https://link.springer.com/article/10.1007/s00192-024-05745-z) (S173, D054) studied 925 vaginal hysterectomies with high uterosacral suspension for prolapse. [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/38393333/) and indexed publisher Methods, Results and Discussion were available. Postoperative ureteral injuries were 11/545 in 2013–17 and 1/380 in 2018–22. Historical changes confound this comparison. The authors flag opening movement without a clear jet as unreliable. Injury counts cannot serve as per-event detection labels.
* [Zhao et al., BJOG 2023](https://obgyn.onlinelibrary.wiley.com/doi/abs/10.1111/1471-0528.17363) (S174, D055) reported a randomized trial at three Toronto hospitals. The publisher abstract reports clinician bilateral jet detection of 97.4% versus 90.8% in the vitamin B2 and D5W arms among 117 and 119 intervention completers, respectively (p = 0.051). The data statement specifies reasonable request. No verified continuous video, side labels or AI evaluation.
* [Galhotra, Mendeley Data v1](https://data.mendeley.com/datasets/pssg5tf4ws/1) (S175, D056) describes timing data for 91 benign minimally invasive hysterectomies under CC BY 4.0. This adjacent cohort's metadata cannot establish independent side-specific video labels. No files reviewed.

A future procedural simulation could hold out 24 entire layouts × five sequences (AA, BB, AB, BA, opening motion without flow) × three conditions (clear, view rotation, obscuration). Keep separate development layouts. Randomize outlet placement relative to the screen. Compare a two-event counter with a tracker retaining outlet identity. Record latent source and onset separately from independently adjudicated visible evidence and uncertain intervals. Test false bilateral calls on all 144 repeated-side sequences, motion-only false calls on 72, and bilateral recall on 48 clear AB/BA sequences. Report coverage, missed or delayed correct attribution and uncertainty by layout. Require a separate frozen protocol before scoring. A visible event cannot establish patency or exclude injury. No human media, access request or intervention is proposed.
