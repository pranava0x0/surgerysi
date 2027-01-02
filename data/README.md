# Data dictionary and reading guide

Records reflect a December 25–26, 2026 snapshot. CSV files use UTF-8 with a header row. Empty CSV cells and JSON `null` mean unknown, unverified or not applicable as explained in the row; they do not mean zero. An explicit zero is used only for a supported zero, such as no human patients in an ex vivo animal-tissue dataset.

## Core sources

`sources.jsonl` is the canonical S-prefixed source ledger, one JSON object per line. `ecosystem_sources.jsonl` is the dedicated agent's E-prefixed ledger. The generated `sources.csv` is a bibliographic/access index, not a replacement for the full claim records. [The source index](../reports/sources.md) provides readable links.

Core fields:

- `id`: stable S identifier; never reused for a different document.
- `title`, `authors_orgs`, `original_url`: bibliographic identity; shortened titles are descriptive labels, not verbatim quotations.
- `publication_date`: best verified source date at its actual precision, not automatically an issue, decision or effective date. The regulatory tracker supplies `date_kind`.
- `supporting_locator`: page, section or metadata location actually used. A broad locator means the claim remains correspondingly narrow.
- `reading_scope`: abstract, selected sections, metadata, index excerpt, summary or none; no full-original reading is implied.
- `access_status`: content access result, distinct from support. `read` means the recorded scope was read, not that all underlying data were accessible. Index-only, challenged, empty-shell and inaccessible statuses remain explicit.
- `supported_claim`, `limitations`: concise paraphrase and boundary of support.
- `claim_support_status`: scope-limited support, provisional index-only support, limited metadata/summary or unverified content. It is not a statistical quality grade.
- `accessed_utc`: date consulted; not a fabricated precise retrieval timestamp.
- `mirror_url`, `resolved_url`: optional authorized mirror or observed redirect.
- `independently_replicated`: null unless a separate replication has actually been verified. Peer review is not independent replication.
- `archived_original_bytes`: false throughout the core ledger. No full originals are stored.

The E-ledger uses its documented source fields; the export script accepts both schemas without overwriting original records. Prior corrections are preserved in `audit/source-corrections.jsonl`.

## Comparison matrices

| File | Key | Reading notes |
|---|---|---|
| `models.csv` | `model_id` | Version/date, method, modalities, corpus reference, permission, validation, stage, generalization and reproducibility. M records include infrastructure and clinical bounded-function comparators, not only neural checkpoints. |
| `datasets.csv` | `dataset_id` | Count and unit are separate. Patient/site counts are not inferred from videos. Rows include benchmark candidates whose original dataset terms remain unverified. |
| `regulation.csv` | `regulation_id` | Date kind and legal/evidence status separate final law, guidance, drafts, discussion, metadata and individual decisions. |
| `institutions.csv` | Agent-defined stable institution identifier | Organizations may have multiple roles. A clinical partnership is not automatically financial investment. |
| `funding.csv` | Agent-defined funding-event identifier | Round, grant, commitment ceiling, acquisition and valuation must remain separate. Do not sum unlike categories or currencies. |
| `ecosystem_edges.csv` | Agent-defined edge identifier | Relationship type, evidence and date distinguish announced, completed and uncertain relationships. |
| `people.csv` | `person_id` | Publicly credited professional roles at source date; no private contact information. |
| `dataset_relations.csv` | `relation_id` | Full 27-pair published CAMMA split matrix plus selected derivative/component relations; not all surgical datasets. |

`source_ids` fields use semicolon-delimited identifiers. A linked source supports only the row's qualified statement, not every possible use of that organization or technology. `training_data_reference` may point to D identifiers; several models share a corpus and several corpora overlap.

Row identifiers are file-scoped except source IDs. For example, regulatory R identifiers and ecosystem-edge R identifiers are separate namespaces; joins must include the table name. Institution I, person P and financing F keys are linked through the explicit foreign-key columns.

## Evidence stages

Simulation, benchtop, ex vivo, animal, retrospective human, prospective human, authorized assistive product and clinical bounded function are not interchangeable ordinal scores. A marketed device may have weaker public evidence for a novel AI feature than a well-studied retrospective model has for a narrow measurement. Compare like tasks and endpoints.

Counts in the integrity audit are counts of records, not distinct studies, independent replications, approved systems or clinical subjects. Companion papers, model cards, corrections and regulatory summaries intentionally have separate source IDs.

## Phase B audit tables

- `annotation_audit.csv`: AA keys; dataset IDs; independent units; rater/adjudication evidence; quantitative reliability; split and external-test scope; unknown overlap.
- `study_comparison.csv`: SC keys; design and endpoints; human retrospective/randomized interpretation/preclinical distinctions; same-study warnings.
- `source_relations.csv`: SG keys; document groups belonging to a common study or unresolved cohort relationship.
- `clinical_device_studies.csv`: agent-maintained device/registry/publication crosswalk; planned and observed cohorts distinguished in each row.

The annotation table is a focused metadata extraction, not a complete PROBAST+AI score. None of these tables authorizes data access or establishes patient-level independence from absence of a reported overlap.

`research_registries.csv` records four non-device research plans with indexed update dates, status and actual-versus-estimated enrollment. Direct registry reading failed; no current status beyond that dated scope is asserted. A withdrawn zero-enrollment plan is not a negative model-performance trial.

## Phase C extensions

- [Overlap stress test](overlap_stress.csv) keys are scenario, variant and test_dataset. Each count is a source video within that dataset. shared_dev includes training and validation elsewhere. remaining is test_n minus shared_dev. In t50_only, D007 and D009 have no evaluation role and test_n is zero. [Methods](../reports/split-experiment.md).
- [Registry scan](registry_scan.csv) uses registry_id as key. query denotes broad search matches, follow_up denotes additional targeted records. Results is the registry posting flag, independent of publication. Enrollment type is essential. Individual URLs and the API vintage accompany each row. The selected research registry table also includes Japan.
- [Simulation scorecards](simulation_runs.csv) use one row per reported operation attempt, excluding missing runs and the separate peg task. Minutes and scores are developer reports. No grades were independently reconstructed.
- F026–F032 reference the same program as F019. Start dates belong in notes where announcement dates are unknown. A program ceiling cannot be added to its component awards. Their discrepancy is open.

## Independent evaluation & guide tables

- `cardiac_eval.csv`, `cardiac_shift.csv`: aggregate cardiac bypass risk-model evaluations and monthly update replay scores.
- `gyn_eval.csv`, `gyn_refresh.csv`: aggregate hysterectomy phase-prediction evaluations and refresh checks.
- `language_eval.csv`, `choice_audit.csv`: multiple-choice surgical QA model scores and answer-letter distribution audit.
- `vision_eval.csv`, `vision_check.csv`, `vision_format.csv`: synthetic motion-frame vision model evaluations and format checks.
- `robot_eval.csv`, `peg_audit.csv`: tabletop peg-transfer failure prediction scores and failure-split audit.
- `split_tradeoff.csv`: CholecT50 fold-purge training-size vs. overlap tradeoff counts.
- `guide_deals.csv`: additional financing/alliance entries rendered in the interactive field guide charts.
