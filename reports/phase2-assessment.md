# Phase B assessment: what the second pass changes

Evidence cut-off: 25 December 2026. This is a targeted documentary review, not an exhaustive systematic review, clinical recommendation or replication. The [first-pass snapshot](../audit/phase1-snapshot/snapshot-index.json) preserves the earlier package. The [study comparison](../data/study_comparison.csv), [annotation audit](../data/annotation_audit.csv) and [device evidence review](clinical-device-evidence.md) make the units of evidence explicit.

## Material changes

**The EU timeline discrepancy is substantially resolved.** The July 2026 consolidated AI Act incorporates the Digital Omnibus amendment. Article 113(c) schedules the specified high-risk provisions for December 2027 or August 2028 depending on classification. This is a scoped legal change, not a general suspension of medical-device duties. Original 2024 text remains a historical source; the current tracker now records the amendment separately. [S104](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32026R1744) [S105](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02024R1689-20260727)

**The Hugo regulatory gap is resolved.** FDA K261444 matches the general-surgery expansion announcement. Its label remains indication-specific, and the clinical evidence evaluates a surgeon-controlled platform. See the [device crosswalk](clinical-device-evidence.md). [E041](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K261444) [E042](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261444.pdf)

**Cardiac video evidence is better characterized, but reuse permission remains unresolved.** TMVP's manuscript index identifies patients and its video split, rather than just a large frame count. That narrows Q07 without answering license, hospital, time or annotator-independence questions. Its manuscript, journal record and repository describe one research contribution. They cannot be counted as three validations. [S033](https://pubmed.ncbi.nlm.nih.gov/40737812/) [S083](https://github.com/xmed-lab/SurgFormer) [S106](https://openreview.net/pdf/ac145a17582c8b255095a2f143d9d915279757c1.pdf)

**Gynecologic video coverage is larger than the first-pass public-benchmark picture.** GynSurg, a Chinese multicenter instrument study and a Japanese multicenter phase-recognition preprint extend the evidence base. Their permissions and validation designs differ materially. Public availability of a paper does not establish access to its clinical video corpus. [S107](https://arxiv.org/html/2506.11356v1) [S108](https://ftp.itec.aau.at/datasets/GynSurge/) [S110](https://pubmed.ncbi.nlm.nih.gov/40503769/) [S112](https://www.medrxiv.org/content/10.64898/2026.05.13.26353100v1.full)

**Permission and evaluation details can reverse the apparent readiness of a resource.** GynSurg's paper and landing page have inconsistent license statements. Its SAM experiments include reference-mask-derived prompts, which provide information that an unaided system would not possess. ASOCA's public documentation leads to permission-gated data files. EchoCLIP uses a restricted academic software license rather than a permissive open-source license. [S107](https://arxiv.org/html/2506.11356v1) [S108](https://ftp.itec.aau.at/datasets/GynSurge/) [S116](https://reshare.ukdataservice.ac.uk/855916/) [S119](https://github.com/echonet/echo_CLIP/blob/main/LICENSE)

**Completion-only concerns also appear in clinical-device evidence.** The Hominis review reports complete case completion together with delayed healing, while MIRA distinguishes serious from nonserious events. These are endpoint distinctions, not evidence that the platforms are unsafe overall. They explain why completion, event severity, recovery time and comparative benefit need separate denominators and follow-up. [E047](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260817.pdf) [E049](https://www.accessdata.fda.gov/cdrh_docs/reviews/DEN190022.pdf)

## Compare studies by what they establish

| Evidence family | Strongest supported inference | Inference not justified | Next documentary check |
|---|---|---|---|
| Cardiac registry models | Risk discrimination and calibration can be compared in real operative cohorts | More complex ML necessarily improves decisions or patient outcomes | Endpoint-matched calibration, baseline refitting, temporal/site validation [S038](https://academic.oup.com/ehjqcco/article/10/2/121/7176052) [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/) |
| Cardiac video recognition | Specialty-specific video tasks can be studied on identified cases | Real-time clinical assistance or autonomous competence | Causal input window, case/site/time manifest, dataset terms [S033](https://pubmed.ncbi.nlm.nih.gov/40737812/) [S106](https://openreview.net/pdf/ac145a17582c8b255095a2f143d9d915279757c1.pdf) |
| Gynecologic phase/detection studies | Retrospective model performance, sometimes with site separation | Fewer complications, better coaching or prospective utility | External denominators, exclusion flow, annotations and workflow-impact studies [S110](https://pubmed.ncbi.nlm.nih.gov/40503769/) [S112](https://www.medrxiv.org/content/10.64898/2026.05.13.26353100v1.full) |
| Ovarian ultrasound classification | Center-held-out retrospective diagnostic testing across multiple countries | Improved surgical selection or outcomes in live practice | Reference standards, referral spectrum and prospective decision-impact protocol [S111](https://www.nature.com/articles/s41591-024-03329-4) |
| EchoNet randomized interpretation | AI initialization can alter expert correction burden under the studied design | Randomization proves a new-acquisition or surgical-outcome benefit | Match archived acquisition, interpretation timing and patient/study units [S032](https://ai.stanford.edu/~bryanhe/publications/echonet_trial.pdf) |
| Teleoperated device studies | Indication-specific device performance and regulatory evidence | An autonomous AI feature was clinically validated | Match label, configuration, cohort, registry and endpoints [S078](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251739.pdf) [E012](https://www.accessdata.fda.gov/cdrh_docs/pdf19/DEN190022.pdf) |
| Simulated or ex-vivo policies | Performance within a defined research environment | Transfer to human surgery or general surgical autonomy | Independent environment, failure analysis and intervention accounting [S006](https://pubmed.ncbi.nlm.nih.gov/40632876/) [S003](https://veridienlabs.com/benchmarks/) |

A 2026 cardiac risk review adds breadth, but its heterogeneous study endpoints and limited external validation do not override the large primary comparisons with modest gains. Its reported registration identifier was not independently checked here. No pooled effect, patient total or formal review-quality grade is fabricated from the abstract. [S113](https://pubmed.ncbi.nlm.nih.gov/42308697/)

## End-to-end versus modular approaches

These terms require an explicit boundary. A neural network may be trained end-to-end for image classification while remaining one module in a clinician-led workflow. A video-language representation is not an action policy. A hierarchical action policy can contain learned modules yet still require a controlled preclinical setup. These distinctions are essential when comparing the following research designs.

| Approach | What pretraining/posttraining supplies | Demonstrated boundary in this package | Main evaluation trap |
|---|---|---|---|
| Generalist multimodal agent | Broad visual/language priors; task prompting or scaffolding | Developer simulation with uncertain model identity | Treating terminal completion as safe performance [S003](https://veridienlabs.com/benchmarks/) |
| Surgical video-language pretraining | Video/text alignment, often narration-derived; task adaptation afterward | Representation and downstream task benchmarks | Educational sources may overlap benchmarks; speech is incomplete supervision [S008](https://www.sciencedirect.com/science/article/pii/S1361841525001914) [S024](https://github.com/CAMMA-public/SurgVLP) |
| Specialty multitask network | Shared visual features with task-specific prediction heads and temporal interactions | SurgFormer recognition/anticipation | Offline future context can be mistaken for causal online capability [S033](https://pubmed.ncbi.nlm.nih.gov/40737812/) |
| Adapted general visual model | Decoder tuning or parameter-efficient adaptation | GynSurg segmentation comparisons | Reference-derived prompts change the information available at evaluation [S107](https://arxiv.org/html/2506.11356v1) |
| Cardiac image-language model | Domain adaptation of CLIP using expert interpretations | EchoCLIP retrieval and image-interpretation benchmarks | Zero-shot downstream testing does not mean no domain training, no leakage or clinical readiness [S118](https://divisionofresearch.kaiserpermanente.org/publications/vision-language-foundation-model-for-echocardiogram-interpretation/) [S119](https://github.com/echonet/echo_CLIP/blob/main/LICENSE) |
| Imitation/sequence policy | Learns action distributions from demonstrations; language may organize tasks | SRT/SRT-H preclinical demonstrations | Episodes, trials and specimens are different independent units [S006](https://pubmed.ncbi.nlm.nih.gov/40632876/) [S066](https://proceedings.mlr.press/v270/kim25a.html) |
| Simulation/world-model research | Synthetic observations and repeatable environment variation | SurRoL/Isaac research environments | Repeating the same physics and geometry is not independent validation [S004](https://developer.nvidia.com/isaac/healthcare) [S065](https://arxiv.org/abs/2108.13035) |
| Classical/hybrid pipeline | Explicit geometric, temporal or statistical structure plus learned components | Risk baselines and modular perception comparators | Lower component error need not improve the whole workflow [S038](https://academic.oup.com/ehjqcco/article/10/2/121/7176052) [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/) |

Preference optimization, reinforcement learning, diffusion policies and world models are relevant technique families, but this review does not establish a human cardiac or gynecologic outcome advantage for any of them. Comparing training strategies requires matched data, splits, prompts, compute and endpoint definitions. A larger pretrained model with privileged labels is not a controlled comparison against a smaller model with ordinary inputs.

For future nonclinical measurement, separate representation transfer from task learning: inspect whether the backbone was frozen, adapted or fully fine-tuned; whether labels or text from the evaluation set entered training; and whether model selection repeatedly used the nominal test set. Report the effective independent sample, calibration and uncertainty alongside average accuracy. This is a proposed assessment design, not an experiment performed here.

## What the independence audit actually checked

The [dataset relation table](../data/dataset_relations.csv) now contains the full 27-pair published CAMMA split matrix, a GLENDA–ENID derivative relation and a M2CAI source-component relation. Counts are transcribed factual metadata; no media hashes, patient identifiers or clinical records were examined. Zero means the source reports zero for that exact pair, not universal independence. [S062](https://github.com/CAMMA-public/camma_dataset_overlaps) [S086](https://ftp.itec.aau.at/datasets/ENID/index.html)

The [source relation table](../data/source_relations.csv) separates repeated descriptions of one study from case overlap across different studies. Shared authors, institutions or model families do not prove shared patients. Conversely, a different paper title, annotation task or train/test filename does not prove independence. Unknown relationships remain unknown.

The annotation audit distinguishes rater expertise, adjudication and quantitative agreement. Majority vote or consensus creates a reference label; it does not measure how reliably independent observers reproduce it. ASOCA illustrates the distinction directly. For video, neighboring frames and overlapping clips also share information, so their counts cannot substitute for patient- or case-level uncertainty estimates. [S116](https://reshare.ukdataservice.ac.uk/855916/) [S107](https://arxiv.org/html/2506.11356v1)

## Registry feasibility and missing results

The [non-device registry check](../data/research_registries.csv) identifies a withdrawn prospective cardiac/liver AI interpretation study with zero actual enrollment in its dated official index. This is evidence about feasibility, not a negative model-performance result. Two other indexed records describe observational research plans with no inspected posted results; estimates and old status dates are retained explicitly. None is silently matched to a publication. [S121](https://clinicaltrials.gov/study/NCT07043556) [S122](https://clinicaltrials.gov/study/NCT06528236) [S123](https://clinicaltrials.gov/study/NCT07583290)

## Priorities after this pass

1. Resolve exact dataset reuse terms and versioned case/fold manifests for TMVP and GynSurg through future authorized public releases. No contact or account request was made.
2. Obtain readable public full methods for the newer multicenter gynecology studies before grading their external validation or comparing numerical results.
3. Reconcile device registries, publications and FDA summaries at the cohort and configuration level. A trial registration is a protocol record, not proof of results.
4. Extend annotation auditing with independent reviewers if later authorized. The current table is a scoped documentary audit, not a full PROBAST+AI assessment. [S114](https://www.bmj.com/content/388/bmj-2024-082505)
5. Keep Veridien's original post/model provenance unresolved unless an authentic accessible source appears. Repeated failed access and repost agreement do not establish the original content.

The strongest immediate research opportunities remain measurement, provenance and permission work. This second pass provides concrete examples of each problem, rather than upgrading simulation or retrospective scores into clinical claims.
