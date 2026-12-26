# Research opportunities, unresolved questions and phased plan

Snapshot: 2026-12-25 UTC. Priorities below are research judgments based on the inspected evidence, not market forecasts or clinical recommendations. High feasibility means public documentary/measurement work can proceed with modest resources; it does not mean a clinical system is ready.

## Opportunity ranking

| Rank | Opportunity | Evidence for the problem | Feasibility / access | Unmet measurement need | Useful deliverable |
|---|---|---|---|---|---|
| 1 | Dataset provenance and overlap audit | Strong: explicit parent/overlap relations | High for metadata; variable for files | High | Versioned graph and independence checklist [S062](https://github.com/CAMMA-public/camma_dataset_overlaps) [S086](https://ftp.itec.aau.at/datasets/ENID/index.html) |
| 2 | Model/data license and version reconciliation | Strong: distinct licenses, private components, corrections | High for cards; some unresolved text | High | Reuse-permission matrix with unknowns, not legal assumptions [S075](https://huggingface.co/nvidia/GR00T-H) [S077](https://github.com/isyangshu/SurgVISTA) [S023](https://pmc.ncbi.nlm.nih.gov/articles/PMC13272677/) |
| 3 | Annotation reliability and reporting audit | Moderate: selected labels and unclear reliability reporting | High for publication review; file access variable | High | Rater/label-boundary/missingness evidence table [S034](https://www.sciencedirect.com/science/article/pii/S1361841523000312) [S026](https://autolaparo.github.io/) |
| 4 | Gynecologic external-validity review | Moderate: directly relevant visual resources, limited verified site diversity | Medium; governed/restricted datasets | High | Case/site/split appraisal across published studies [S027](https://ftp.itec.aau.at/datasets/GLENDA/) [S085](https://ftp.itec.aau.at/datasets/LapGyn4/index.html) |
| 5 | Cardiac risk-model calibration synthesis | Strong published comparative evidence | High for literature; low without registry permission for reanalysis | High | Baseline-adjusted evidence synthesis [S038](https://academic.oup.com/ehjqcco/article/10/2/121/7176052) [S039](https://pubmed.ncbi.nlm.nih.gov/37154705/) |
| 6 | Cardiac video benchmark release audit | Moderate: direct specialty benchmark | Medium; terms and grouping unresolved | High | Task/annotation/permission reproducibility dossier [S033](https://pubmed.ncbi.nlm.nih.gov/40737812/) [S083](https://github.com/xmed-lab/SurgFormer) |
| 7 | Assistive AI human-workflow endpoint review | Prospective evidence exists in adjacent imaging | Medium; live study itself outside current scope | High | Distinguish time, error, correction burden and patient outcomes [S032](https://ai.stanford.edu/~bryanhe/publications/echonet_trial.pdf) [S067](https://www.nature.com/articles/s41591-022-01772-9) |
| 8 | Simulation benchmark validity audit | Developer disclosures identify concrete issues | Medium; raw logs/configuration unavailable | High | Scoring/fidelity/intervention reporting rubric [S003](https://veridienlabs.com/benchmarks/) |
| 9 | Multimodal synchronization and missingness audit | Strong documented capture limitations | Medium; metadata first, files permission-dependent | High | Timestamp/stream-quality research specification [S087](https://pmc.ncbi.nlm.nih.gov/articles/PMC12891575/) [S046](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment) |
| 10 | Full autonomous clinical procedure research | Preclinical demonstrations; insufficient transfer evidence here | Very low within this workspace's scope | Large but poorly bounded | Evidence requirements only; no controller or clinical implementation |

Ordering favors questions that can improve the reliability of many later studies. It does not claim that the tenth item is unimportant. Evidence for a problem, access to data and readiness to address that problem are separate judgments.

## Questions a serious researcher should ask

| ID | Priority | Unresolved question | What would resolve it | Current disposition |
|---|---|---|---|---|
| Q01 | High | What exactly was in the original Veridien post? | Accessible original with timestamp and full attribution | X inaccessible; developer benchmark page separately read |
| Q02 | High | Which model versions and interfaces were evaluated? | Provider identifiers/configuration with reproducible run metadata | Third-party names remain unverified |
| Q03 | High | What simulator and physics versions produced the benchmark? | Public configuration, rule definitions and independent fidelity assessment | Platform attribution not independently established |
| Q04 | High | Can completion and safety scores be independently reconstructed? | Permitted raw logs, exclusions, interventions and all runs | Rerendered demonstrations insufficient |
| Q05 | Resolved scope | What does the SurgVISTA correction change? | Authorized correction mirror and institutional abstract read | Adds omitted author Ömer Sümer; no performance change stated |
| Q06 | High | Which pretraining cases recur in evaluation datasets? | Publisher mappings or privacy-preserving case/group provenance | Some CAMMA relations known; broader audit incomplete |
| Q07 | High | Are TMVP data permitted for the intended study? | Explicit dataset license/DUA, version and split manifest | Code license alone insufficient |
| Q08 | High | How many independent patients/sites/operators are represented? | Dataset-specific group counts and sampling provenance | Many fields remain unknown rather than inferred |
| Q09 | High | Are visual labels clinically anchored and reproducible? | Rater protocol, reliability, adjudication and reference definition | No universal reference standard assumed |
| Q10 | High | What is the current EU AI Act device timeline? | Relevant adopted amending act and consolidated Article 113 | Official FAQ and original text differ |
| Q11 | Medium | Which FDA record matches Hugo's late-2026 general-surgery announcement? | Exact decision and current label | Manufacturer claim separated from verified urologic decision |
| Q12 | Medium | Which current software functions are included in each device label? | Version-specific labeling and decision summaries | Platform-level claims are too coarse |
| Q13 | Medium | What independent replications exist for surgical foundation models? | Separate team, frozen version, independent cases and matched metrics | Not established for main claims in this review |
| Q14 | Medium | Are apparent gains robust to stronger baselines and calibration? | Refitted baseline, grouped uncertainty and temporal/site tests | Cardiac evidence cautions against AUROC-only comparisons |
| Q15 | Medium | What is the educational benefit of AI coaching? | Appropriate learner-held-out and prospective educational outcomes | Skill-score prediction alone insufficient |
| Q16 | Medium | Is documentation assistance faithful under missing observations? | Omission/hallucination/error-correction analysis | No surgical documentation product-specific validation audited here |
| Q17 | Medium | Which datasets link video to longitudinal outcomes lawfully? | Public governance, linkage method and access terms | No such independent public benchmark verified in this pass |
| Q18 | Medium | How well are underserved settings and complex cases represented? | Geography, population, exclusions and hardware metadata | Regional coverage remains uneven |
| Q19 | Medium | Are partnership and funding announcements completed events? | Closing/disbursement/installation records with dates | Ecosystem ledger separates stages and financial types |
| Q20 | Medium | Do commercial systems improve relevant patient outcomes? | Indication-matched comparative studies with adequate follow-up | Authorization and installed base are not substitute endpoints |
| Q21 | Medium | Are dataset/model reuse terms internally consistent? | Matched code, weight, corpus and derivative-output terms | Version-specific audit needed before any reuse |
| Q22 | Lower | Which non-US regulatory decisions broaden the map? | Original national decisions and local-language labels | Canada/GB/EU partial; other jurisdictions incompletely searched |

## Phased continuation

### Phase A — completed documentary foundation

The current package records taxonomy, source reading limits, model and dataset matrices, specialty appraisals, regulatory versions, organizational relationships and a source/claim audit. Local SI Policy, DOE-MCP, sciencesleuthing and Robotics Leadership material was consulted read-only for leads. No patient dataset, original full paper, model weights or clinical system was obtained or deployed.

### Phase B — resolve consequential documentary gaps

Prioritize Q07, Q10 and Q11; Q05 was resolved during the source audit. Search authorized public mirrors and original decision registries; keep failed access attempts and versions in the correction log. Stop each search when public alternatives are exhausted rather than bypassing gates or turning missing evidence into a conclusion. For Q01–Q04, a transparent unresolved result is preferable to treating reposts as an original record.

Refresh the funding/partnership graph through primary corporate filings, grant records and institutional announcements. Preserve currencies and announcement/closing dates; do not add rounds, valuations and grant ceilings into a single “funding” total. No outreach, accounts or records requests are authorized in this session.

### Phase C — public metadata research

Create a case-overlap graph from already public dataset documentation. Proposed checks: distinct release IDs, shared source cases, derivative collections, missing grouping variables, license compatibility and whether reported “external” tests are independent. Do not obtain patient data merely to fill a metadata gap. A publishable result could be a reproducible audit protocol and transparent unknowns.

Build an annotation-reporting comparison for a small number of directly relevant cardiac and gynecologic studies. Extract declared rater numbers, label granularity, agreement statistics, temporal causality and split unit. Use two independent reviewers only if a future authorized workflow supplies them; do not claim independent review from this single-agent documentary pass plus ecosystem delegation.

### Phase D — optional nonclinical benchmark measurement, contingent on permitted access

Potential questions include sensitivity to case grouping, calibration of published risk scores, agreement under uncertain labels, and missing-modality effects. Before any data use, verify exact terms, absence of prohibited personal-data processing, a bounded analysis question and a reproducible split. Use only lawfully accessible public benchmark material and avoid identifying participants. No patient-record requests, training on patient information or model deployment are part of the present authorization.

This phase is a design direction, not work claimed completed. No new paid compute or APIs are required for the documentary work. If a proposed experiment would exceed current permissions or involve clinical use, it must remain a proposal.

### Phase E — periodic evidence refresh

Refresh regulatory status and corrections more often than historical taxonomy. Check model-card version changes, dataset releases, new independent evaluations, grant milestones and the distinction between planned and completed installations. Keep earlier claims reviewable instead of silently replacing dates. No recurring automation was scheduled.

## Completion criteria for the next review

A credible follow-up should reduce a named uncertainty, preserve the source trail and state what remains unknown. More sources alone are not progress if they repeat the same developer claim. A new result should identify its independent unit, applicable population, version, permission scope and failure conditions. The project remains a research workspace until explicitly authorized otherwise.
