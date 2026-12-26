# Public-metadata overlap and annotation audit

Updated 25 December 2026. This audit examines published metadata, not patient files, images or videos. The [dataset relations](../data/dataset_relations.csv), [source relations](../data/source_relations.csv), [annotation audit](../data/annotation_audit.csv) and [study comparisons](../data/study_comparison.csv) answer different questions. The frozen [first-pass index](../audit/phase1-snapshot/snapshot-index.json) preserves the initial four-row audit.

See the [split stress test](split-experiment.md) for an independent recalculation and the cost of preserving every test split.

## Completed checks

The dataset relation table contains 29 records: the full 27-pair CAMMA split matrix, the GLENDA–ENID derivative relation and the Cholec80–M2CAI source-component relation. Zero counts were retained. The CAMMA matrix has three dataset-pair groups, each with all nine train/validation/test combinations. Its split definitions must be retained when interpreting the counts; a later release may differ. [S062](https://github.com/CAMMA-public/camma_dataset_overlaps) [S086](https://ftp.itec.aau.at/datasets/ENID/index.html)

Selected documented relationships:

```mermaid
flowchart LR
  C[Cholec80 training] -->|4 shared videos| T[CholecT50 test]
  E[Endoscapes training] -->|5 shared videos| CT[Cholec80 test]
  G[GLENDA] -->|derived subset| N[ENID]
```

This graph illustrates exposure pathways, not an allegation that any particular model was contaminated. Establishing contamination requires that model's actual corpus, release and evaluation configuration. The 29 rows also are not 29 independent discoveries, and overlap counts must not be added into a unique-patient total.

The source table identifies repeated artifacts from the same study. A journal paper, preprint, code repository and institutional summary can corroborate provenance without providing independent replication. Review-level evidence may also reuse primary cohorts. That relationship remains unresolved for the new cardiac risk review because its complete study table was not accessible. [S113](https://pubmed.ncbi.nlm.nih.gov/42308697/)

## Annotation and independence findings

| Audit question | Documented finding | Resulting research requirement |
|---|---|---|
| Is the independent unit identified? | TMVP provides patient/video correspondence in indexed methods; several other resources primarily count clips, images or episodes | Preserve all units separately; do not infer patients from frames [S106](https://openreview.net/pdf/ac145a17582c8b255095a2f143d9d915279757c1.pdf) |
| Are labels reproducible across observers? | ASOCA specifies three-expert majority voting; several resources describe expert annotation or consensus | Seek quantitative agreement and disagreement handling; consensus alone is insufficient [S116](https://reshare.ukdataservice.ac.uk/855916/) |
| Does a public repository verify the split? | Three segmentation generators shuffle directories before splitting | Actual assignments and cross-task identity unresolved [S117](https://github.com/Sahar-Nasiri/GynSurg/tree/main/Semantic_Segmentation_Dataset) |
| Does evaluation receive extra information? | GynSurg includes reference-mask centroid prompts | Compare prompt-assisted and automatic settings separately [S107](https://arxiv.org/html/2506.11356v1) |
| Does multi-institutional collection establish an external test? | The Japanese preprint reports institutional separation; the instrument study reports a third-center test | Verify held-out-site membership, full sample flow and whether tuning used the external set [S112](https://www.medrxiv.org/content/10.64898/2026.05.13.26353100v1.full) [S110](https://pubmed.ncbi.nlm.nih.gov/40503769/) |
| Is a public resource freely reusable? | GynSurg has inconsistent license text; ASOCA files require permission; EchoCLIP has a restricted academic license | Audit data, weights, code and derivative rights independently [S108](https://ftp.itec.aau.at/datasets/GynSurge/) [S116](https://reshare.ukdataservice.ac.uk/855916/) [S119](https://github.com/echonet/echo_CLIP/blob/main/LICENSE) |

No unavailable agreement statistic, site allocation or access term is imputed. “Not verified” means the inspected source scope did not establish the field; it does not mean the original investigators failed to address it. A full formal risk-of-bias assessment would require complete methods and a specified review protocol. PROBAST+AI distinguishes development quality from evaluation bias, a useful separation for later work; this table is not a completed PROBAST+AI score. [S114](https://www.bmj.com/content/388/bmj-2024-082505)

## Proposed interoperable metadata, not a new standard

A useful future manifest would have separate entities for release, source case, recording, clip/frame range, annotation version, rater/adjudication process, split assignment and study. Use nonidentifying public grouping tokens only where permitted; preserve source-native labels with a versioned mapping rather than replacing specialty-specific phase names. Do not merge labels merely because their English names match.

For temporal media, document timestamp origin, sampling, dropped frames, synchronization uncertainty and whether a label describes a point, interval or future event. Mark whether an inference uses only information available at that time. The ImitateCholec synchronization limitations illustrate why modality presence alone does not establish alignment. [S087](https://pmc.ncbi.nlm.nih.gov/articles/PMC12891575/)

DICOM and HL7/FHIR are standards with defined scopes. A research CSV, an annotation JSON, a LeRobot release convention or this project's manifest is not equivalent to a normative clinical interoperability standard. DICOM can describe imaging objects and FHIR can represent clinical resources; neither automatically harmonizes surgical phase ontologies, benchmark split lineage or robot-stream timing. Preserve those as explicit research metadata. [S055](https://dicom.nema.org/medical/Dicom/2025c/output/chtml/part03/sect_A.32.5.html) [S054](https://hl7.org/fhir/overview.html) [S047](https://github.com/open-h/open-h-embodiment)

## Remaining limits

No raw-data deduplication, patient linkage, file-level media hashing, model training or prospective testing occurred. The audit cannot establish the absence of hidden overlap, de-identification adequacy, label validity or clinical generalization. All unknown relations remain unknown. Source access attempts and exact reading limits are preserved in the ledgers and [Phase B access log](../audit/phase2-access-checks.jsonl).
