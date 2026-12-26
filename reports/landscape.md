# Surgical AI: public evidence landscape

Research snapshot: 2026-12-26 UTC. Public-source narrative evidence map, not a systematic review, clinical guide or exhaustive device inventory. Stable source IDs resolve through [the source index](sources.md) and [machine-readable ledger](../data/sources.jsonl). Read this with the [cardiac](cardiac.md), [gynecology](gynecology.md), [ecosystem](ecosystem.md), [regulatory](regulation-and-assurance.md) and [research-plan](open-questions-and-plan.md) reports. Unknown fields are retained explicitly.

**December 26 update.** The [frontier audit](frontier.md) expands the one-task appraisal below to all seven posted operation cards, reviews SharpSurg and counterfactual testing, and links to a new split experiment. [S003](https://veridienlabs.com/benchmarks/) [S126](https://arxiv.org/abs/2612.09684v1) [S127](https://arxiv.org/abs/2612.25474v1)

## Scope and central distinction

Surgical AI includes perception, prediction, documentation, training and assistance as well as robotics. Evidence that a model recognizes a video phase does not establish that it can make a clinical decision, safely manipulate tissue or improve outcomes. A robot's marketing authorization also does not authorize an arbitrary AI model attached to it. This review tracks the task, setting, human responsibility, validation population and intended use separately.

## Taxonomy

| Application | Typical inputs and outputs | Evidence that matters | Common category error |
|---|---|---|---|
| Preoperative planning | Imaging and records to segmentations, measurements or proposed plans | Reader study, external validation, prospective workflow benefit | Accurate segmentation assumed to imply safe plan |
| Imaging and perception | Images/video to anatomy, instruments, depth or motion estimates | Patient-level external splits, boundary errors, uncertainty | Frame accuracy assumed to establish clinical safety |
| Workflow recognition | Video/kinematics to phase, event or remaining-time labels | Online causal evaluation, boundary timing, rare-event recall | Future video available during evaluation but not deployment |
| Skill assessment/coaching | Video/kinematics to scores and feedback | Inter-rater reliability, held-out operators, educational transfer | Surgeon identity mistaken for skill |
| Visualization/navigation | Imaging and tracking to overlays | Registration error, latency, occlusion robustness, human factors | Attractive rendering mistaken for anatomical truth |
| Documentation | Multimodal observations to draft records | Factual omissions, unsupported statements, correction burden | Fluent text mistaken for a complete record |
| Decision support | Records/signals to risk estimates or alerts | Calibration, net benefit, temporal/site transportability | AUROC treated as clinical utility |
| Robotic assistance | Human commands and sensing to constrained support | Intended-use testing, interaction safety, training | Teleoperation called autonomous surgery |
| Bounded autonomy | Defined task plus sensing to autonomous task execution | Task boundary, intervention accounting, failure distribution | Selected task success extrapolated to an entire operation |

This taxonomy is an analytical framework, not a regulatory classification. End-to-end learning connects inputs directly to outputs; modular pipelines expose intermediate perception, prediction and checking stages. Neither architecture alone establishes assurance. A modular pipeline can accumulate correlated errors, while an end-to-end system can be difficult to diagnose under distribution shift.

## Evidence ladder

Simulation tests the modeled world. Benchtop phantoms test physical interactions with artificial material. Ex vivo or cadaver work adds biological anatomy without the complete physiology of living patients. Animal studies add physiology under species and experimental constraints. Retrospective human data support observational analyses. Prospective human validation tests a frozen system on newly encountered cases; randomized clinical evaluation can assess a defined intervention. Market authorization is a jurisdiction-, device-version- and indication-specific determination. Deployment is not itself evidence of benefit.

Record human oversight in words: continuous surgeon control; automated assistance; clinician-approved bounded task; supervised sequence; or full procedure responsibility. Avoid assigning a universal numbered autonomy level without naming its taxonomy. Record interventions, resets and human setup as part of each experiment.

For a named historical reference, Yang and colleagues' 2017 editorial proposes six levels: 0, direct human command; 1, assistance during continuous human control; 2, human-initiated task automation with intervention available; 3, human selection or approval of a generated strategy; 4, medical decisions under qualified supervision; and 5, complete operation without a human in the loop. These are discussion categories, not regulatory classifications or automatic labels for current products. Context and failure responsibility remain essential [S103](https://www.science.org/doi/10.1126/scirobotics.aam8638).

## What the seed actually establishes

The original post describes a simulated hysterectomy. Veridien says both models reached removal and failed safety checks [S001](https://x.com/VeridienAI/status/2136269723289751916). A primary Veridien benchmark page was located: it reports one simulated hysterectomy run per model, endpoint completion with safety failures, simulator defects, assumed tissue parameters and a scripted baseline that also violates a strict physical rule. Its human comparison measures a different endpoint in a different population. Replays are rerenderings. Model labels are developer-supplied, and the precise Isaac integration was not verified. This is a developer demonstration with useful failure disclosures, not a valid model ranking or clinical study [S003](https://veridienlabs.com/benchmarks/). The company separately describes training products and claimed collaborations; neither preorders nor institutional names establish clinical validation [S002](https://veridienlabs.com/).

The important research question is how evaluation distinguishes completion, rule compliance, intervention burden, realistic physical validity and patient benefit. A system can optimize an endpoint while its path invalidates the result. A simulator can also penalize a plausible action incorrectly. Both possibilities require independent adjudication; an aggregate score cannot resolve them.

## Models and techniques: what is demonstrated

The [model matrix](../data/models.csv) records versions, modalities, evidence setting, permissions and reproducibility. It is a task-based comparison; scores from different tasks are deliberately not placed on one leaderboard.

**Generalist multimodal models.** Text/image understanding, explanation and planning-like outputs can be studied without implying action competence. MedGemma 1.5 4B is a medical development model with specific access terms, not evidence of operative autonomy [S074](https://huggingface.co/google/medgemma-1.5-4b-it). For any proprietary model, the exact endpoint/version, prompts, tools, observation history and update date are part of the experiment. A name in a third-party demonstration does not establish the provider's identity or reproducible configuration.

**Specialized surgical representations.** SurgVLP and its related releases study video-language learning; their narration-based supervision is different from tissue-level or outcome ground truth [S008](https://www.sciencedirect.com/science/article/pii/S1361841525001914) [S024](https://github.com/CAMMA-public/SurgVLP). SURGE and LemonFM broaden the procedure/benchmark range but remain author-reported perception research [S025](https://github.com/CAMMA-public/SURGE) [S081](https://github.com/visurg-ai/LEMON/blob/main/README.md). SurgVISTA includes private data; its correction adds an omitted author, with no performance change stated. Reproducibility still requires separate assessment [S022](https://pubmed.ncbi.nlm.nih.gov/41639385/) [S023](https://pmc.ncbi.nlm.nih.gov/articles/PMC13272677/). Endo-FM addresses endoscopic imagery; transfer to operative views requires its own evaluation [S028](https://github.com/med-air/Endo-FM).

**Task-specific adaptation.** Fine-tuning updates a pretrained representation for labeled outputs; low-rank adaptation reduces the number of updated parameters. Surgical-DINO studies depth estimation, while SurgicalSAM and SurgSAM2 study segmentation. These outputs have different failure consequences and require different references. In particular, the Surgical-DINO comparison does not support a universal claim that self-supervised adaptation always wins [S019](https://github.com/BeileiCui/SurgicalDINO) [S021](https://arxiv.org/abs/2308.08746) [S020](https://arxiv.org/abs/2408.07931).

**Action-learning research.** Imitation learning uses demonstrations; sequence or diffusion policies represent action distributions over time. Hierarchical systems separate longer-horizon task representations from lower-level behavior. SRT and SRT-H are distinct studies; SRT-H's eight ex vivo evaluation specimens do not supply a human safety denominator [S066](https://proceedings.mlr.press/v270/kim25a.html) [S006](https://pubmed.ncbi.nlm.nih.gov/40632876/). STAR supplies another bounded, supervised preclinical line of work [S042](https://pubmed.ncbi.nlm.nih.gov/35080901/). This review does not reproduce controllers, action sequences or operative task definitions.

**Robotics foundation models and world models.** Open-H brings together heterogeneous medical robotics data and reports GR00T-H/Cosmos-H research. Current report versions and model-card licenses must be matched: N1.6 permissions cannot be carried to a newer release merely because the names resemble one another [S045](https://arxiv.org/abs/2604.21017) [S075](https://huggingface.co/nvidia/GR00T-H). A world model's plausible video does not establish physiologically correct consequences, nor does broad embodiment coverage prove safe transfer.

**Simulation and reinforcement learning.** SurRoL and Isaac-related tools enable controlled research environments [S065](https://arxiv.org/abs/2108.13035) [S004](https://developer.nvidia.com/isaac/healthcare). At a conceptual level, reinforcement learning optimizes a reward signal; this makes reward misspecification and simulator artifacts central evaluation concerns. Domain randomization varies modeled conditions, but cannot guarantee coverage of phenomena absent from the model. NVIDIA's medical-physics and AIR announcements document infrastructure ambitions and partnerships, not patient-outcome evidence [S005](https://blogs.nvidia.com/blog/medical-physics-simulation-open-source/) [S098](https://nvidianews.nvidia.com/news/nvidia-accelerates-us-leadership-with-infrastructure-across-energy-robotics-healthcare-and-quantum-research).

**Post-training, hybrid methods and uncertainty.** Preference learning can improve agreement with raters while retaining shared rater errors. A preference score is not a safety specification. Classical tracking, geometry, registration and rules can make intermediate behavior inspectable, but can fail through calibration or synchronization errors. Uncertainty estimates need testing against actual errors and distribution shift; confident-looking explanations are not calibrated probabilities. These are evaluation principles proposed here, not claims that every listed model implements these safeguards.

## Data: access, diversity and independence

The [dataset matrix](../data/datasets.csv) separates public metadata, request-based access, restricted registries and synthetic resources. No dataset or patient records were downloaded. Blank counts mean unverified, not zero; a frame or clip is not a patient, and a video may not be a complete procedure.

Three forms of diversity should be measured separately: anatomy/procedure coverage; clinical population and site coverage; and capture-system coverage. A corpus can be large on the first measure and weak on the others. Public educational videos may be edited, selected for teaching and narrated after the event. Repeated demonstrations, augmentation and consecutive frames increase observations without proportionally increasing independent cases.

The CAMMA authors document overlap among commonly used datasets. Therefore a model pretrained on one and evaluated on another may encounter the same source case [S062](https://github.com/CAMMA-public/camma_dataset_overlaps). The smaller, multicenter HeiChole evaluation is useful precisely because it exposes difficulties hidden by familiar single-source testing [S034](https://www.sciencedirect.com/science/article/pii/S1361841523000312). GLENDA-derived ENID is another explicit parent/subset relationship [S086](https://ftp.itec.aau.at/datasets/ENID/index.html). These observations motivate a provenance graph before any new benchmark comparison.

For multimodal data, synchronization is a scientific variable. ImitateCholec discloses missing hardware-level synchronization, camera-placement inconsistencies and protocol changes. Its segmented demonstrations should not be interpreted as continuously recorded operations [S087](https://pmc.ncbi.nlm.nih.gov/articles/PMC12891575/). Open-H likewise needs subset-level modality and permission checks rather than reliance on a collection-wide label [S046](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment).

Clinical outcomes and longitudinal records answer different questions from video. STS registries offer structured cardiac outcomes under governed access [S029](https://www.sts.org/sts-national-database). MIMIC-IV is a credentialed EHR resource, not a surgical-video substitute [S056](https://www.physionet.org/content/mimiciv/3.1/) [S057](https://www.physionet.org/content/mimiciv/view-license/3.1/). Risk prediction requires a time of prediction and outcome horizon; records created after that time can leak the answer. Linking video, physiology and outcomes also creates additional privacy and linkage risks that a video-only license may not address.

## Interoperability and proposed metadata

| Layer | Status in this review | Appropriate role | What remains separate |
|---|---|---|---|
| DICOM endoscopic video IOD | Formal standard; public 2025c section inspected | Image/video information object and related attributes | Phase labels, consent and model evaluation [S055](https://dicom.nema.org/medical/Dicom/2025c/output/chtml/part03/sect_A.32.5.html) |
| HL7 FHIR R5 | Standard family; overview is informative and resource maturity varies | Healthcare information exchange | Operative video semantics and robotic sensor conventions [S054](https://hl7.org/fhir/overview.html) |
| LeRobot and dataset-specific JSON/CSV conventions | De facto research packaging | Data loading and versioned representation | Medical-device compliance and clinical ontology [S047](https://github.com/open-h/open-h-embodiment) |
| Dataset phase/instrument/skill labels | Study-specific annotation schemes | Reproducible definitions within a benchmark | Equivalence across specialties and institutions |
| Proposed AISurgery provenance fields | Research proposal only | Track case grouping, source rights, versions and evaluation scope | No claim of standards-body adoption |

For a future public metadata audit, useful fields are source-case group, patient-group availability (without identity), institution-group availability, acquisition period, device/camera version, modality clocks, missing streams, annotation origin, rater qualifications, disagreements, adjudication rules, label version and permission scope. Record unavailable fields explicitly. Phase names should be mapped with a versioned crosswalk, allowing ambiguous and unmapped labels; forcing apparent equivalence can create misleading agreement. This report intentionally omits operative phase sequences.

## How to evaluate a credible research result

The following is a proposed measurement framework, not a clinical protocol:

1. **Define the claim.** Name the task, intended user, setting, population and output; distinguish retrospective measurement from real-time assistance and autonomous action.
2. **Define the independent unit.** Split before sampling frames. Group by patient/case and, for skill, by operator; separately hold out hospitals and later time periods. Search for pretraining/benchmark overlap.
3. **Audit labels.** Record missingness, disagreement, adjudication and uncertain boundaries. Report inter-rater reliability where available rather than calling consensus perfect ground truth.
4. **Use task-appropriate endpoints.** Perception needs class-specific errors and boundary quality; workflow needs temporal and rare-event errors; risk estimation needs calibration and clinical utility beyond discrimination; documentation needs unsupported content and omission rates.
5. **Quantify uncertainty.** Use confidence intervals clustered at the case/site level where appropriate, denominators for excluded and failed cases, and sensitivity analyses for labeling ambiguity. Frame-level intervals can dramatically overstate precision.
6. **Test transport and interaction.** Evaluate capture changes, missing inputs, latency and abstention. For assistive systems, measure whether users notice errors, over-rely, override or spend extra time correcting outputs.
7. **Preserve unfavorable evidence.** Report all predefined runs, resets, interventions and failures. Distinguish failure of the model, reference label and test environment.
8. **Keep clinical translation separate.** A retrospective gain may justify further study; it does not by itself establish benefit from use. DECIDE-AI offers reporting guidance for early live clinical evaluation, not authorization [S067](https://www.nature.com/articles/s41591-022-01772-9).

Google's health-evaluation announcement offers another useful separation of accuracy, safety and usefulness, but remains a developer methodology. It does not replace independent evaluation in the relevant clinical workflow [S090](https://blog.google/innovation-and-ai/technology/health/evaluating-health-ai-at-scale/).

## Contrary evidence and limits on optimism

| Observation | What it changes | What it does not establish |
|---|---|---|
| Large cardiac registry comparisons find modest ML gains and calibration limitations | Compare with strong updated statistical baselines | ML cannot be useful in another task or population [S038](https://academic.oup.com/ehjqcco/article/10/2/121/7176052) [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/) |
| Perception benchmarks vary by site, task and annotation | Report per-site and per-class performance | One challenge estimates an entire field's clinical reliability [S034](https://www.sciencedirect.com/science/article/pii/S1361841523000312) |
| A randomized echo workflow study measures reader revision | Human-workflow endpoints can be tested rigorously | Cardiac surgery benefit or action autonomy [S032](https://ai.stanford.edu/~bryanhe/publications/echonet_trial.pdf) |
| A small gynecologic planning study reports statistically significant differences | Examine effect size, trial conduct and endpoint importance | General superiority across gynecologic surgery [S041](https://pubmed.ncbi.nlm.nih.gov/38144535/) |
| LACC compares surgical approaches using oncologic outcomes | Long-term outcomes can overturn expectations based on short-term appeal | AI caused the result, or benign hysterectomy shares that result [S080](https://www.nejm.org/doi/abs/10.1056/NEJMoa1806395) |
| An authorship correction is resolved but private training data remain | Update attribution and preserve reproduction limits | Treat the correction as evidence of failed or independently validated performance [S022](https://pubmed.ncbi.nlm.nih.gov/41639385/) [S023](https://pmc.ncbi.nlm.nih.gov/articles/PMC13272677/) |

## Translation, regulation and opportunity

The [regulatory report](regulation-and-assurance.md) separates law, final guidance, drafts, discussion documents, voluntary standards and individual decisions. Device authorization is specific to version and intended use. The incumbent systems in this map mainly establish clinically used assistance; research autonomy and generalist-agent demonstrations require separate evidence. Clinical bounded automation exists in selected product categories, so the field should not be flattened into either “fully autonomous” or “no automation.” The [ecosystem comparison](ecosystem.md) records the product-specific distinctions.

The most feasible near-term public research opportunities are provenance/leakage audits, annotation reliability, model-version/license reconciliation and transparent external-validation analysis. Cardiac calibration and gynecologic cross-site workflow validity are clinically meaningful questions with more demanding data access. Simulation failure measurement is useful if fidelity limitations remain explicit. Full autonomous procedural systems have the largest assurance and data burden and are not a suitable next implementation step in this project.

These priorities are an assessment of evidence and feasible measurement, not a revenue forecast. The [ranked opportunity register](open-questions-and-plan.md) gives criteria, dependencies and stopping rules. Geographic coverage remains uneven; English-language public sources and publishable benchmark tasks are overrepresented. The map should guide a better search, not certify that omitted institutions or negative studies do not exist.

## Phase B evidence update

The [second-pass assessment](phase2-assessment.md) adds explicit comparisons of model adaptation, task-specific networks, representation pretraining, preclinical policies and simulation. It also distinguishes retrospective external validation from randomized interpretation and device-specific clinical evidence. The [expanded provenance audit](provenance-audit.md) records dataset overlap and annotation limits without accessing patient media.

Material changes include a resolved EU timeline discrepancy through consolidated law, more detailed TMVP patient/split metadata, larger multicenter gynecologic studies, GynSurg permission and prompt-assistance issues, and EchoCLIP as adjacent cardiac foundation-model evidence. These additions strengthen the case for better measurement and provenance; they do not establish autonomous clinical cardiac or gynecologic surgery. [S105](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02024R1689-20260727) [S106](https://openreview.net/pdf/ac145a17582c8b255095a2f143d9d915279757c1.pdf) [S107](https://arxiv.org/html/2506.11356v1) [S110](https://pubmed.ncbi.nlm.nih.gov/40503769/) [S112](https://www.medrxiv.org/content/10.64898/2026.05.13.26353100v1.full) [S118](https://divisionofresearch.kaiserpermanente.org/publications/vision-language-foundation-model-for-echocardiogram-interpretation/)
