# Cardiac surgery: evidence, data and research opportunities

Snapshot: 2026-12-26 UTC. This is research analysis, not clinical guidance. The [landscape](landscape.md) defines evidence stages; [datasets](../data/datasets.csv), [models](../data/models.csv), [regulatory decisions](../data/regulation.csv) and [ecosystem](ecosystem.md) provide structured companion records. Sources marked indexed-only support provisional statements pending original-page verification.

**December 26 update.** Open-heart tracking used six evaluation clips from three cases. CAMERA is a prospective CABG skill protocol. A separate mitral education trial measures unplanned healthcare use. See the [cardiac study design](clinical-roadmap.md) and [registry screen](frontier.md). [S133](https://pmc.ncbi.nlm.nih.gov/articles/PMC12887455/) [S134](https://pmc.ncbi.nlm.nih.gov/articles/PMC13442487/) [S139](https://clinicaltrials.gov/api/v2/studies?query.term=%28%22artificial+intelligence%22+OR+%22deep+learning%22+OR+%22computer+vision%22%29+AND+%28%22laparoscopic%22+OR+%22robotic+surgery%22+OR+%22cardiac+surgery%22+OR+hysterectomy%29)

## What is established in this review

The most defensible cardiac opportunities concern measurement, risk-model validity, imaging assistance and workflow understanding. These are different claims from autonomous surgery. A verified FDA decision expands a surgeon-controlled platform's cardiac indications; it does not establish learned autonomous operation. Registry prediction studies supply substantial human data, while the directly relevant public operative-video benchmark identified here is much smaller. Imaging studies can provide stronger prospective designs but remain adjacent to the act of surgery.

The search did not establish a general autonomous cardiac-surgery system with human clinical evidence. This is a bounded finding about the sources inspected, not a claim that every clinical automated function or unpublished study has been excluded.

## Subspecialty and task map

The following is an analytical search taxonomy. It deliberately names research outputs rather than operative actions.

| Clinical area | Relevant AI research outputs | Evidence/data distinction to preserve |
|---|---|---|
| Coronary bypass surgery | Preoperative risk estimates; imaging measurements; workflow and outcome analysis | Surgical cases are distinct from PCI/interventional cardiology |
| Valve surgery | Anatomy characterization; video workflow labels; longitudinal outcome prediction | Open or thoracoscopic surgery is distinct from transcatheter valve intervention |
| Aortic surgery | Imaging-derived measurements; risk stratification; follow-up analysis | Complex case mix and urgency must be specified |
| Congenital surgery | Anatomy representation; risk adjustment; longitudinal development/outcomes | Adult models and adult device labels cannot simply be transferred |
| Transplant and mechanical circulatory support | Risk trajectories; surveillance signals; longitudinal data integration | Different populations, repeated encounters and competing outcomes |
| Perioperative care around cardiac surgery | Documentation, resource forecasting and adverse-event prediction | An ICU model is not automatically validated for surgical decisions |

STS maintains distinct adult cardiac, congenital and mechanical-support registry resources [S029](https://www.sts.org/sts-national-database). That separation is a useful starting point for cohort definition. The categories above are not a prescribed clinical workflow and do not imply that a validated AI product exists in every row.

## Annotated evidence matrix

| Evidence | Design and task | Supported conclusion | Translation limit |
|---|---|---|---|
| IS5000 cardiac expansion, K251739 | FDA letter, January 16 2026; selected thoracoscopic cardiac indications | Market authorization for specified surgeon-controlled assistance | Instrument-specific restrictions; not autonomous clinical AI [S078](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251739.pdf) |
| STS operative risk calculator | Clinical risk-estimation resource | Established decision-support infrastructure exists | Does not supply unrestricted research data or foundation-model evidence [S030](https://www.sts.org/resources/acsd-operative-risk-calculator) |
| Chinese registry comparison | 168,565 operations; spatial and temporal testing reported | Large-cohort ML comparisons can expose limited incremental value | Primary indexed abstract only; patient-level data and full appraisal unavailable here [S038](https://academic.oup.com/ehjqcco/article/10/2/121/7176052) |
| UK national registry comparison | 227,087 operations; temporal test design | Modest improvement warrants comparison with strong baselines | Retrospective analysis, not randomized clinical use [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/) |
| TMVP-SurgVideo / SurgFormer | Video recognition and anticipation | Directly cardiac-surgical perception research | Release links exist; independent sites, terms and outcome linkage unresolved [S033](https://pubmed.ncbi.nlm.nih.gov/40737812/) [S083](https://github.com/xmed-lab/SurgFormer) |
| Echo interpretation trial | Randomized human workflow; LVEF assessment | A defined imaging-assistance intervention can be evaluated prospectively | Not an operative or postoperative-outcome trial [S032](https://ai.stanford.edu/~bryanhe/publications/echonet_trial.pdf) |
| Caption Guidance | FDA De Novo order for adult transthoracic acquisition assistance | Adjacent clinically authorized cardiac imaging support | No transfer of indication to intraoperative TEE [S068](https://www.accessdata.fda.gov/cdrh_docs/pdf19/DEN190040.pdf) |
| Additional adverse-event prediction study | Retrospective development plus prospective cohort reported | Lead for a further appraisal | Direct page challenged; no deployment inference [S040](https://pmc.ncbi.nlm.nih.gov/articles/PMC11888533/) |

## Reading the strongest human studies carefully

**Registry models.** The Chinese comparison used 105 centers with a spatial holdout and later-period testing. Its reported marginal gains and miscalibration are a useful counterweight to assuming that model complexity ensures transportability [S038](https://academic.oup.com/ehjqcco/article/10/2/121/7176052). The UK comparison used familiar clinical risk variables and found that the clinical impact of statistical improvements was modest [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/). A funding corrigendum exists; it is not evidence of a changed result [S084](https://academic.oup.com/ejcts/article/64/5/ezad370/7420379).

The methodological implication is to compare a new model against an appropriately refitted baseline, not only a stale score. Assess calibration, discrimination and decision consequences separately. A model can rank patients better while producing misleading probabilities. Temporal testing helps detect changes over time but does not substitute for external hospitals, altered coding practices or different case mix. These are proposed appraisal criteria; this report has not rerun either study.

**Randomized imaging assistance.** The EchoNet trial prospectively re-evaluated archived 2019 images: 3,495 studies from 3,035 patients received initial AI or sonographer assessment before cardiologist review. Substantial revision occurred in 16.8% versus 27.2% [S032](https://ai.stanford.edu/~bryanhe/publications/echonet_trial.pdf). This is a randomized interpretation-workflow result, not a trial of newly acquired images or improved surgical survival. A surgical application needs its own population and endpoints.

**Device authorization.** The IS5000 expansion draws on retrospective matched clinical information and literature, rather than a randomized trial of autonomous AI. The label's non-force-feedback restrictions matter when describing exactly what was authorized [S078](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251739.pdf). Clearance cannot be inherited by an experimental model, a different instrument configuration or another population. The [regulatory report](regulation-and-assurance.md) explains the decision-record approach.

## Data map and access reality

| Resource | Most useful question | Major limitation | Access in this project |
|---|---|---|---|
| TMVP-SurgVideo, D006 | Temporal recognition and anticipation in a cardiac operative view | Limited documented clinical diversity; no verified outcome linkage | Metadata and author repository only |
| STS resources, D016 | Risk adjustment, practice variation and longitudinal outcomes | Governed access; registry component definitions differ | Public information only |
| MIMIC-IV, D017 | Retrospective hospital/ICU measurement questions with explicit cohort definitions | EHR context differs from a purpose-built cardiac surgical registry | Credentialing not requested |
| EchoNet-Dynamic, D019 | Imaging representation and measurement | Acquisition domain differs from operative/intraoperative imaging | Terms and metadata only |
| CAMUS, D018 | Potential ultrasound segmentation benchmark | Counts/license not verified from dataset-detail page | Organizer provenance only |
| General surgical corpora | Representation transfer hypotheses | Shared anatomy or instrument appearance is not specialty equivalence | Metadata comparison only |

The [dataset matrix](../data/datasets.csv) carries counts and permissions without repeating them here. TMVP provides a direct surgical-video lead; the Apache-2.0 code license does not establish data rights [S083](https://github.com/xmed-lab/SurgFormer). EchoNet-Dynamic's noncommercial research agreement differs from its software license [S058](https://echonet.github.io/dynamic/). STS participant forms and manuals have access controls [S031](https://www.sts.org/research-data/registries/resources-data-managers). No credentials, hospital systems or patient files were accessed.

For cardiac research, a major missing link in this map is a publicly documented, permission-compatible combination of operative video, physiology, device events, preoperative imaging and longitudinal outcomes. This is not an assertion that such linked resources do not exist. It identifies what has not been verified for an independent public benchmark study.

## Institutions, clinical contributors and geographic scope

The UK registry paper credits Bristol-linked cardiac investigators including Hunaid Vohra, Umberto Benedetto and Gianni Angelini, with statistical/AI collaboration including Chris Holmes; these are study credits, not a ranking of leaders [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/). TMVP/SurgFormer is associated with the Lan, Si, Yan and Li research collaboration documented in its publication and repository [S033](https://pubmed.ncbi.nlm.nih.gov/40737812/). The echo trial connects Cedars-Sinai and Stanford investigators; its professional roles and task remain imaging-focused [S032](https://ai.stanford.edu/~bryanhe/publications/echonet_trial.pdf).

STS is a key clinical-data organization rather than a general-purpose model vendor [S029](https://www.sts.org/sts-national-database). Intuitive supplies the verified cardiac platform decision. The broader [institution and funding map](ecosystem.md) separates manufacturer, clinical site, research institution and funder roles. Adjacent ARPA-H neurovascular projects must not be counted as demonstrated cardiac-surgical capability merely because they use cardiovascular imaging or intravascular robots [S091](https://arpa-h.gov/news-and-events/arpa-h-funded-teams-transform-life-saving-stroke-interventions-autonomous-robotic).

This review's cardiac evidence is strongest for US, UK, China/Hong Kong and European collaborations. Evidence from other regions, pediatric populations and lower-resource practice settings is not adequately mapped. Geographic absence from the matrix is a search gap, not a capability judgment.

## Translation barriers and candidate measurements

**Population and temporal shift.** Model evaluation should specify elective/emergency case mix, adult/congenital populations, center volume, calendar period, missing variables and selection exclusions when those metadata are available. A pooled score can hide poor calibration in a subgroup. A fair evaluation should also show how much performance comes from site or administrative coding shortcuts.

**Time alignment.** A risk model must only use information available at its declared prediction time. Retrospective records may contain corrected diagnoses, later measurements or final outcomes. For multimodal work, a timestamp is not proof that two devices share a clock; missing or delayed streams should be explicitly characterized.

**Outcome definitions.** Mortality, complications, readmission, imaging measurements and workflow efficiency are different endpoints. Each needs an explicit horizon, ascertainment method and denominator. Repeated admissions or repeated imaging studies must be grouped appropriately. Missing follow-up is not necessarily a favorable outcome.

**Human interaction.** A decision-support result needs investigation of how clinicians interpret uncertainty and whether the output changes decisions or workload. An alert system can look accurate offline while imposing a substantial review burden. A prospective silent evaluation and a live intervention study answer different questions; neither should be mislabeled as the other.

The feasible public starting points are a TMVP release/annotation audit, a structured appraisal of published registry calibration results, and an imaging-domain shift map. Actual patient-level recalibration would depend on lawful data access and a separately defined nonclinical study. No clinical model or hospital integration is proposed here.

## Comparison with gynecology

Cardiac surgery has strong registry infrastructure but restricted patient-level access; gynecology offers several image/video research resources with selected visual annotations. Cardiac prediction can be dominated by case mix and outcome definitions, while gynecologic visual models face procedure/site shift and correlated frame sampling. Both need patient/case independence, versioned labels and explicit outcome linkage. Neither the number of registry records nor the number of video frames alone establishes that a model can safely act.

The [open-question register](open-questions-and-plan.md) prioritizes gaps by consequence: data permissions and independence first, label and model-version validity next, and only then stronger claims about generalization or translation.

## Phase B: model, corpus and validation depth

The second pass distinguishes three cardiac evidence layers: operative-video recognition, perioperative risk prediction, and adjacent imaging representations. They require different reference standards and cannot be ranked by one shared accuracy metric. The [study comparison](../data/study_comparison.csv) records those boundaries; [device clinical evidence](clinical-device-evidence.md) separately addresses surgeon-controlled robotic systems.

| Resource/model | Added evidence | Consequence for interpretation |
|---|---|---|
| TMVP-SurgVideo / SurgFormer | Indexed manuscript describes 57 unique patients, four operators and a 30/27 video split | Better unit definition; no verified hospital/time holdout or explicit data permission [S106](https://openreview.net/pdf/ac145a17582c8b255095a2f143d9d915279757c1.pdf) |
| EchoCLIP / EchoCLIP-R | Domain-adapted image-language representations with external image-interpretation testing | Useful adjacent foundation-model evidence; detection of a postsurgical transition is not performance of surgery [S118](https://divisionofresearch.kaiserpermanente.org/publications/vision-language-foundation-model-for-echocardiogram-interpretation/) [S119](https://github.com/echonet/echo_CLIP/blob/main/LICENSE) |
| ASOCA | Current repository describes a 40-case coronary CT collection and three-expert majority labels | Public metadata, restricted files; image segmentation does not establish operative planning utility [S116](https://reshare.ukdataservice.ac.uk/855916/) |
| Cardiac ML risk review | Thirteen heterogeneous comparisons with external-validation limitations | Adds literature coverage, not a pooled clinical benefit or independent patient cohort [S113](https://pubmed.ncbi.nlm.nih.gov/42308697/) |

SurgFormer's query-based multitask design shares information among recognition and anticipation tasks. Its reported support for offline and online inference should be assessed separately: a causal online claim depends on which observations are available at each prediction, whereas an offline video summary may legitimately use later frames. A prospective use claim would additionally require timing, missingness, clinician interaction and failure handling to be evaluated. The current evidence supports research video analysis, not that broader claim. [S033](https://pubmed.ncbi.nlm.nih.gov/40737812/)

EchoCLIP provides a different kind of transfer. Its research corpus contains more than a million ultrasound videos paired with interpretations; those are not a million independent patients. The repository describes adaptation from CLIP, while the academic license restricts users, purpose and onward transfer. Corpus access and software access remain separate questions. Neither retrieval nor a predicted imaging finding demonstrates safe intraoperative navigation. [S118](https://divisionofresearch.kaiserpermanente.org/publications/vision-language-foundation-model-for-echocardiogram-interpretation/) [S119](https://github.com/echonet/echo_CLIP/blob/main/LICENSE)

ASOCA's current deposit covers Auckland acquisitions from 2017–2020. Its original challenge description mentions additional test cases, but those must not be added to the deposited cohort without a release-level mapping. The deposit specifies majority-vote masks; quantitative rater agreement is not established by that statement. Its data files require registration and owner permission, so this project used public metadata only. [S115](https://asoca.grand-challenge.org/Home/) [S116](https://reshare.ukdataservice.ac.uk/855916/)

The large UK and Chinese surgical risk comparisons remain particularly useful counterweights to model hype. Their lessons concern comparator strength, calibration and temporal/geographic transport, not merely neural-network size. A new cardiac foundation model should be evaluated against a properly updated conventional model on the same endpoint and population. The recent review's broad AUC range mixes conditions, cohorts and validation designs and therefore is not an effect-size estimate suitable for pooling here. [S038](https://academic.oup.com/ehjqcco/article/10/2/121/7176052) [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/) [S113](https://pubmed.ncbi.nlm.nih.gov/42308697/)

A defensible next cardiac study would first specify the measurement question: case-level video annotation reliability, transport of a risk estimate, or robustness of an imaging representation. It would then define the unit, time horizon, site boundary, censoring or missingness, and intended decision consequence. Public metadata can establish whether such a study is feasible; it cannot substitute for governed access or clinical evaluation. No waveform, CT, ultrasound, registry or patient record was obtained in this pass.

CAMUS also illustrates a provenance trap: its original documentation identifies a single-site 500-patient source and a 450-patient training set, whereas third-party repackagings may advertise different train/validation allocations. This pass uses the original indexed documentation and leaves its license/test details unverified. Organizer geographic diversity is not data-site diversity. Poor-quality acquisitions were retained according to the original description, an important contrast with selected-quality benchmarks. [S120](https://www.creatis.insa-lyon.fr/Challenge/camus/databases.html)

## Registry reality check

The [non-device registry table](../data/research_registries.csv) adds a feasibility counterexample. NCT07043556 planned prospective agreement testing of AI interpretation in cardiac/liver surgery, but its indexed July2 2026 update reports withdrawal, actual enrollment zero and anticipated recruitment difficulty. This supplies no completed human validation. Direct registry access was challenged, so the dated primary-index scope is explicit. [S121](https://clinicaltrials.gov/study/NCT07043556)

NCT07583290 describes retrospective multicenter cardiac risk/responder research. Its estimated enrollment is not an observed cohort, and its historical clinical-data period does not make the AI evaluation prospectively interventional. No posted results were present in the inspected index. These records are leads for protocol/result reconciliation, not clinical-effectiveness evidence. [S123](https://clinicaltrials.gov/study/NCT07583290)

The deeper FDA reading also changes how the IS5000 cardiac evidence should be described. Its Premier comparisons use historical 2016–2023 matched cohorts, alongside literature and nonclinical bridging; they are not a prospective trial of IS5000-specific AI. The device crosswalk keeps the mitral-repair and bypass cohorts separate and does not treat matching as removal of unmeasured confounding. [E050](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251739.pdf)
