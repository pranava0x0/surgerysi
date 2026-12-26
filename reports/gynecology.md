# Gynecologic surgery: evidence, datasets and translation

Snapshot: 2026-12-26 UTC. Research review only; no operative instructions or patient recommendations. See the [landscape](landscape.md), [cardiac comparison](cardiac.md), [dataset matrix](../data/datasets.csv), [device tracker](../data/regulation.csv) and [ecosystem map](ecosystem.md). E-prefixed citations belong to the dedicated ecosystem source ledger.

**December 26 update.** Japan’s SurVis-Hys label, the prospective historical-control study and the reader experiment address different endpoints. [S136](https://www.pmda.go.jp/PmdaSearch/kikiDetail/ResultDataSetPDF/343514_30600BZX00166000_A_01_01) [S135](https://center6.umin.ac.jp/cgi-open-bin/ctr_e/ctr_view.cgi?recptno=R000068776) [S140](https://pmc.ncbi.nlm.nih.gov/articles/PMC13105684/) The [reader protocol](clinical-roadmap.md) removes repeat viewing. Koike’s full methods confirm facility separation within four folds, three annotators, five specialist reviewers and exclusion of poor-quality videos. Half the sample was deliberately selected for specialist operators. The disposition of every source case remains unverified. [S112](https://www.medrxiv.org/content/10.64898/2026.05.13.26353100v1.full)

## What the evidence supports

Gynecology has useful public visual-research resources, a small prospective planning study, and several marketed surgeon-controlled platforms with specific gynecologic indications. Those are three different forms of evidence. An image classifier, a planning aid, a teleoperated robot and an autonomous simulated agent should not be described as equivalent “AI surgeons.”

The seed demonstration is analyzed once in the [landscape's benchmark section](landscape.md#what-the-seed-actually-establishes). Its developer-reported endpoint does not establish safe hysterectomy, cross-site validity or a clinically meaningful comparison between foundation models.

## Clinical and research task taxonomy

This table organizes the search; it is not a sequence of surgical actions.

| Area | Candidate research task | Essential scope distinction |
|---|---|---|
| Benign hysterectomy | Video phase recognition, workflow measurement, documentation quality, platform evaluation | Benign indications and whole-operation outcomes differ from simulated fragments |
| Myomectomy | Imaging segmentation, planning support, outcome analysis | Hysteroscopic and laparoscopic approaches create different data domains |
| Endometriosis | Lesion-image annotation, visual recognition and uncertainty analysis | Selected visible lesions are not a complete diagnostic or disease-extent reference |
| Gynecologic oncology | Imaging, risk stratification, pathology linkage and longitudinal outcomes | Cancer type/stage and oncologic outcomes must remain explicit |
| Urogynecology / pelvic-floor surgery | Anatomy representation, measurement and outcome research | Different functional outcomes and follow-up requirements |
| Fertility-related surgery | Imaging/planning and longitudinal research | Reproductive outcomes cannot be inferred from short-term workflow metrics |
| Cross-cutting training and coaching | Video feedback and skill measurement | Learner assessment requires operator-held-out validation and educational outcomes |

No validated product is implied for every task. General laparoscopy benchmarks can contribute representations, but are not substitutes for specialty-specific validation.

## Approved assistance, clinical research and prototypes

| Tool or study | Verified evidence | What can be said | What must not be inferred |
|---|---|---|---|
| da Vinci IS5000 | FDA K232610; later K251739 labeling | Adult gynecologic assistance within the specified label | An arbitrary AI add-on is cleared, or all instrument configurations share an indication [S035](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232610.pdf) [S078](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251739.pdf) |
| Hominis, subsequently branded Anovo | FDA DEN190022; separate manufacturer naming history | Surgeon-controlled adult benign gynecologic platform with specified approach/label | A branding change is a new authorization or autonomous capability [E012](https://www.accessdata.fda.gov/cdrh_docs/pdf19/DEN190022.pdf) [E034](https://www.momentissurgical.com/news/memic-innovative-surgery-announces-its-rebrand-to-momentis-surgical-to-reflect-corporate-transformation/) |
| MIRA | FDA K260817, August 20 2026 | Selected adult benign gynecologic indication added to platform labeling | Unrestricted use across populations or gynecologic oncology [E018](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260817.pdf) |
| Dexter | FDA K261398, August 11 2026 | Specified adult benign gynecologic assistance | General autonomous capability or indications beyond the current label [E035](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261398.pdf) |
| MRI-assisted planning study | Small randomized hysteroscopic myomectomy comparison | Clinical investigation of planning assistance | Learned robotic control or general gynecologic efficacy [S041](https://pubmed.ncbi.nlm.nih.gov/38144535/) |
| AutoLaparo / SurgFormer-style models | Retrospective video recognition research | Measurement of workflow-related outputs | Prospective safety improvement or operative competence [S026](https://autolaparo.github.io/) |
| GLENDA / LapGyn4 / ENID models | Image-level research resources | Evaluation of defined visual annotations | Complete clinical diagnosis, staging or independent outcome benefit [S027](https://ftp.itec.aau.at/datasets/GLENDA/) [S085](https://ftp.itec.aau.at/datasets/LapGyn4/index.html) [S086](https://ftp.itec.aau.at/datasets/ENID/index.html) |
| Veridien | Developer simulation/training material | Research lead with disclosed evaluation problems | Human clinical validation [S003](https://veridienlabs.com/benchmarks/) |

FDA K251739 includes a gynecologic contraindication tied to a force-feedback instrument configuration. The point for this review is that label granularity matters; it is not guidance on device use [S078](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251739.pdf). Hugo's initial US decision concerns urology; its general-surgery expansion is now verified by FDA K261444, decided November 13 2026, and OTTAVA's verified order concerns upper-abdominal general surgery. [E041](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K261444) [E042](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261444.pdf). None supplies a gynecologic authorization by analogy [S015](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250725.pdf) [S016](https://news.medtronic.com/2026-11-17-Medtronic-announces-FDA-clearance-of-general-surgery-procedures-for-the-Hugo-TM-robotic-assisted-surgery-RAS-system) [S099](https://www.accessdata.fda.gov/cdrh_docs/pdf25/DEN250068.pdf).

## Appraising the prospective and outcome evidence

The MRI planning study enrolled 56 participants and reports a randomized comparison. Its abstract describes reduced procedure time; reported blood-loss medians were equal despite a statistically significant distributional comparison. That is a reason to inspect effect size and clinical importance, not to declare the analysis invalid [S041](https://pubmed.ncbi.nlm.nih.gov/38144535/). Allocation concealment, blinding, analysis population, prespecified endpoints and follow-up require fuller protocol review before a strong efficacy conclusion. This review did not obtain participant data.

LACC is a randomized comparison of minimally invasive and open radical hysterectomy in cervical cancer, with unfavorable oncologic outcomes for the minimally invasive group. It is included as an endpoint-selection warning, not an AI study. The original abstract was available only through a primary index in this session; exact effect sizes are therefore not reproduced [S080](https://www.nejm.org/doi/abs/10.1056/NEJMoa1806395). Its findings cannot be generalized to benign hysterectomy, other cancers or an AI intervention without evidence.

For an AI evaluation, completion, operative time, image quality, adverse events, patient-reported outcomes and long-term recurrence are separate endpoints. Their relevance depends on the declared task and population. A study can succeed on a proximal measurement while remaining unable to answer whether patients benefit. Outcome ascertainment and follow-up should therefore be specified before comparison, rather than chosen after seeing favorable results. These are proposed research-design criteria, not clinical recommendations.

## Dataset provenance and access

**AutoLaparo** provides a directly relevant hysterectomy video resource from Prince of Wales Hospital, Hong Kong, with case-level workflow and selected visual annotations. Its project lists academic request access under CC BY-NC-SA 4.0 [S026](https://autolaparo.github.io/). The [dataset row D001](../data/datasets.csv) records the verified count. A single-site collection can support reproducible research while remaining inadequate for broad population or hospital claims. Phase-recognition accuracy should not be relabeled surgical safety.

**GLENDA, LapGyn4 and ENID** support different visual tasks and require separate version accounting. GLENDA's original overview and v1.5 download description differ [S027](https://ftp.itec.aau.at/datasets/GLENDA/). LapGyn4's collection-level image counts do not reveal a patient-independent split [S085](https://ftp.itec.aau.at/datasets/LapGyn4/index.html). ENID is explicitly derived from GLENDA and uses propagated annotations [S086](https://ftp.itec.aau.at/datasets/ENID/index.html). An evaluation that trains on the parent collection and tests on its derivative is not independent external validation.

The absence of patient identifiers in a public release may be appropriate for privacy but makes independence harder to verify. A suitable metadata release could provide nonidentifying case-group labels, split provenance and a duplication report without exposing identities. Whether any existing dataset permits such linkage remains a source-specific question.

**Broader surgical corpora** may help pretraining, but procedure labels alone do not establish gynecologic diversity. The corpus inventory should state which cases are gynecologic, whether they are educational edits or continuous recordings, and whether training material overlaps downstream benchmarks. Foundation-model licensing also needs to cover the intended reuse; publicly visible video is not automatically reusable training data.

## Why visual labels are difficult

Research proposals in this section arise from the dataset limitations above; they are not claims that each listed dataset fails every criterion.

- **Sampling:** a few frames from many cases can omit difficult transitions, occlusions or unremarkable anatomy. Dense frames from a few cases can exaggerate effective sample size.
- **Reference definition:** visual consensus is different from pathology confirmation or longitudinal outcome. Where a reference is unavailable, the output should be described as agreement with annotation, not clinical truth.
- **Observer variation:** lesion boundaries and workflow transitions may be ambiguous. Rater counts, expertise, disagreement and adjudication are useful metadata; absence of a reported reliability coefficient should remain explicit.
- **Capture shift:** camera systems, lighting, compression, smoke/occlusion and teaching overlays can alter performance. Evaluation should isolate these influences from true anatomical variation where metadata permit.
- **Population scope:** data selection may omit urgent, complex or uncommon cases. Demographic and clinical subgroup information should only be used when lawfully available, and missing fields should not be guessed.
- **Label leakage:** visible text, time position, institutional branding or operator-specific style can predict a label without learning the intended concept. De-duplication and grouped splits are necessary checks.

This analysis supports a measurement agenda: assess annotation and dataset design before ranking model architectures. It does not justify inferring diagnoses from public videos or applying models to patients.

## Universities, hospitals and clinical contributors

AutoLaparo credits the CUHK research team including Qi Dou and Yunhui Liu, with Tak-Hong Cheung among the clinical collaborators [S026](https://autolaparo.github.io/). GLENDA/LapGyn4/ENID connect Klagenfurt's visual-computing work with the publicly credited Keckstein clinical contributors [S027](https://ftp.itec.aau.at/datasets/GLENDA/) [S085](https://ftp.itec.aau.at/datasets/LapGyn4/index.html) [S086](https://ftp.itec.aau.at/datasets/ENID/index.html). The MRI study links Beijing Shijitan Hospital/Capital Medical University and Beihang researchers, including Minghuang Chen, Weiya Kong and Wenpei Bai [S041](https://pubmed.ncbi.nlm.nih.gov/38144535/). These are source-attributed examples rather than a claim of exhaustive leadership.

The [ecosystem report](ecosystem.md) expands manufacturers, funders, clinical partners and research groups. It separates a named collaborator from a funded partnership, and a commercial installation announcement from independently observed routine use. No outreach or private contact research was conducted.

## Research opportunities, ordered by feasibility

1. **Case and derivative provenance audit.** Build a metadata-only relationship graph for AutoLaparo, GLENDA, LapGyn4 and ENID. The initial deliverable can be a documented overlap/unknown table without downloading images. Success is a reproducible independence assessment, not an improved model score.
2. **Annotation-definition comparison.** Compare published label definitions, temporal granularity and rater procedures. Preserve incompatible categories instead of forcing a shared taxonomy. The output can support better benchmark reporting without specifying surgical actions.
3. **External-validity appraisal.** For published gynecologic video models, extract site, patient grouping, temporal split, exclusions, uncertainty and licensing. Separate cross-dataset tests from genuinely independent cases.
4. **Planning-study evidence review.** Evaluate prospective design and clinically meaningful endpoints using public protocols and publications. A larger study is not proposed until the existing uncertainty and reference standard are clear.
5. **Simulation benchmark measurement.** Study whether a scoring framework distinguishes endpoint success, constraint violations, intervention burden and simulator invalidity. Remain at evaluation level; do not build or execute a controller.

## Comparison with cardiac surgery

Gynecology's accessible research assets are relatively rich in selected visual annotations but limited in verified linked longitudinal outcomes. Cardiac surgery has stronger registry-oriented risk infrastructure but substantial access restrictions and a smaller directly relevant operative-video set in this review. For both, clinically deployed robotic assistance is stronger evidence of a defined product's use than of general autonomous capability. The next useful research result would make a narrower claim more trustworthy, with transparent denominators and uncertainty.

Open gaps include independent site-level validation, disease-reference quality, representativeness of complex cases, long-term outcome linkage, current commercial software labels, and evidence from underrepresented regions. These are tracked in the [phased plan](open-questions-and-plan.md); no absence claim about the entire specialty is warranted.

## Phase B: broader cohorts, stricter comparison

The additional studies materially expand gynecologic coverage, while showing why “public dataset,” “external validation” and “real-time” must be unpacked. The [annotation audit](../data/annotation_audit.csv) and [study comparison](../data/study_comparison.csv) retain the source access limits for each entry.

| Added resource | Design and contribution | Main unresolved boundary |
|---|---|---|
| GynSurg | Multitask video benchmark, with separate annotated and unannotated components | Component overlap, fold grouping, institutional wording and license inconsistency [S107](https://arxiv.org/html/2506.11356v1) [S108](https://ftp.itec.aau.at/datasets/GynSurge/) |
| SurgicalActions160 | Balanced short-clip recognition resource | Clip-to-patient mapping, natural prevalence and overlap with related collections [S109](https://ftp.itec.aau.at/datasets/SurgicalActions160/) |
| Wei et al. | Two-center development plus reported third-center instrument-detection evaluation | Exact external denominator/results, rater reliability and public data permission [S110](https://pubmed.ncbi.nlm.nih.gov/40503769/) |
| Koike et al. | Japanese multicenter retrospective phase-recognition preprint | Full case flow and test allocation; peer review and release access not established [S112](https://www.medrxiv.org/content/10.64898/2026.05.13.26353100v1.full) |
| OMLC-RS | International center-held-out ovarian ultrasound classification | Prospective decision impact and surgical outcomes, rather than retrospective reader comparison [S111](https://www.nature.com/articles/s41591-024-03329-4) |

GynSurg is especially useful for evaluating reporting quality. Its paper distinguishes action, instrument, anatomy and unannotated components, but their sizes should not be summed into a unique-patient total. Its methods compare adaptation and prompting choices; a SAM prompt computed from a reference mask introduces privileged information. Such a result can measure prompt-assisted segmentation, but should not be described as fully automatic scene understanding. The paper also contains inconsistent training-duration statements. These are reproducibility questions, not proof that the reported results are invalid. [S107](https://arxiv.org/html/2506.11356v1)

The landing page's license paragraph names a different dataset and omits a restriction stated in the paper. The disagreement is preserved in the ledger. The unannotated video component additionally requires an agreement/contact process. All three segmentation scripts shuffle patient directories into four folds. No shared locked assignment across tasks was verified. [S108](https://ftp.itec.aau.at/datasets/GynSurge/) [S117](https://github.com/Sahar-Nasiri/GynSurg/tree/main/Semantic_Segmentation_Dataset)

The Chinese instrument study adds an external-center test claim and exploratory associations between instrument motion and skill grouping. Detection metrics do not establish the validity of a skill score; skill associations do not establish that feedback improves learning. Camera movement, operator identity, case difficulty and labeling choices are potential confounders to examine in a future full-methods review. Numerical performance is not copied into a cross-study ranking because the external denominator and metric thresholds were not verified. [S110](https://pubmed.ncbi.nlm.nih.gov/40503769/)

The Japanese preprint is larger in institutional coverage than the small established public hysterectomy benchmarks. However, its headline source-video count and training-case count cannot be converted arithmetically into an external-test denominator. Institutional separation is a useful reported design feature; a full flow diagram and allocation table are needed to establish exactly what it means. A large frame count alone does not resolve selection bias from excluded or low-quality recordings. [S112](https://www.medrxiv.org/content/10.64898/2026.05.13.26353100v1.full)

OMLC-RS adds stronger geographic breadth for adjacent preoperative imaging. Its leave-one-center-out design tests a different question from random image splitting, although it remains retrospective. Reported center-level exceptions matter: an average advantage is not a guarantee at every site. The study does not test whether model-guided decisions reduce unnecessary surgery or improve cancer outcomes. [S111](https://www.nature.com/articles/s41591-024-03329-4)

The translation problem is therefore task-specific. Benign hysterectomy video labeling, endometriosis lesion recognition, ovarian malignancy assessment and cervical-cancer surgical outcomes involve different populations, labels and harms. The LACC approach trial remains relevant cautionary evidence for oncologic translation; it is not an AI trial or a blanket conclusion about benign robotic gynecology. [S080](https://www.nejm.org/doi/abs/10.1056/NEJMoa1806395)

The registered ovarian ultrasound study NCT06528236 supplies a separate research-plan lead. Its indexed record describes development and test cohorts, but the update is dated July30 2024 and no posted results were inspected. The external-cohort text itself uses internal-test wording, so labels alone cannot establish independence. No evidence links this registry to OMLC-RS; they remain separate records. [S122](https://clinicaltrials.gov/study/NCT06528236)

## Device outcomes behind the label

The [device evidence crosswalk](clinical-device-evidence.md) adds distinctions that completion-only summaries obscure. The MIRA summary reports both incomplete completion and clinically relevant nonserious events; Hominis reports complete case completion alongside delayed healing. Dexter's reviewed RAVEN cohort concerns ventral hernia, even though the decision record also carries a gynecologic label. Thus label scope, new supporting cohort and AI-feature validation must be extracted separately. These small, largely single-arm submissions do not establish comparative oncologic benefit or autonomous capability. [E047](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260817.pdf) [E048](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261398.pdf) [E049](https://www.accessdata.fda.gov/cdrh_docs/reviews/DEN190022.pdf)
