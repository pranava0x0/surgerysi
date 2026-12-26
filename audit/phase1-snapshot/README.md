# AISurgery research workspace

Public-source surgical AI research, with cardiac and gynecologic deep dives and an organizational/funding map. Snapshot: **2026-12-25 UTC**. All deliverables live in `/Users/pranava/Projects/AISurgery`. This is a broad narrative evidence review, not a systematic review, clinical guide or robot implementation.

The package contains **143 source records, 150 organizations, 61 people, 25 financing/grant records and 207 documented relationships**. Of the organizations, 63 are investor/funder-only nodes; the organization total is not a startup count.

## Start here

1. [Interactive ecosystem map](reports/ecosystem-map.html) — offline search across organizations, people, financing and documented relationships. No account, server or network service required.
2. [Ecosystem analysis](reports/ecosystem.md) — companies, nonprofits, universities, providers, funders and comparison with incumbents. [Map guide](reports/ecosystem-map.md).
3. [Landscape report](reports/landscape.md) — taxonomy, autonomy, methods, data, evaluation and research opportunities; includes the Veridien seed appraisal.
4. [Cardiac surgery](reports/cardiac.md) and [gynecologic surgery](reports/gynecology.md) — specialty evidence, datasets, investigators and translation barriers.
5. [Regulation and assurance](reports/regulation-and-assurance.md), [initial provenance audit](reports/provenance-audit.md), and [open questions / phased plan](reports/open-questions-and-plan.md).

## Structured evidence

| File | Contents |
|---|---|
| [Core source ledger](data/sources.jsonl) | S-prefixed original URLs, dates, authors, locators, support and uncertainty |
| [Ecosystem source ledger](data/ecosystem_sources.jsonl) | E-prefixed financing, corporate, institutional and device sources |
| [Readable source index](reports/sources.md) / [CSV index](data/sources.csv) | Bibliographic links, reading scope and access status |
| [Models](data/models.csv) | 25 version/task/method/evidence comparisons |
| [Datasets](data/datasets.csv) | 26 resources/corpora, counts and units, access, permission and validity limits |
| [Regulatory and standards tracker](data/regulation.csv) | 38 decisions, legal/guidance documents, standards and format references |
| [Organizations](data/institutions.csv) / [people](data/people.csv) | Dated roles, clinical/research credits, projects and uncertainties |
| [Financing](data/funding.csv) / [relationships](data/ecosystem_edges.csv) | Distinct event types, nonadditive amounts and source-backed connections |
| [Complete graph JSON](data/ecosystem_graph.json) | Reusable organizational network and source metadata |
| [Dataset relations](data/dataset_relations.csv) | Four selected published overlap/derivative examples |
| [Data dictionary](data/README.md) | Keys, missing values, dates, evidence stages and join conventions |

Organization nodes include funders, providers and research institutions; they are not all startups. Source counts are document records, not independent studies. Blank values mean unknown or unverified, never zero. Financing rounds, contributions, debt facilities, valuations and grant ceilings must not be summed indiscriminately.

## Main findings and limitations

Outcome completion is an inadequate standalone benchmark. Perception accuracy, clinical assistance, bounded automation, preclinical autonomy and whole-operation claims require different evidence. The map distinguishes existing manufacturer/provider tools from newer research demonstrations and preserves unfavorable or inconclusive results.

The seed X post remains inaccessible. Its developer benchmark page was read but later became inaccessible on recheck; model identities and exact simulator integration remain unverified. Important gaps include source-case independence, private training corpora, outcome linkage, non-US regulatory coverage and unresolved current legal/decision records. The EU AI Act original text and current FAQ give different timelines; no definitive current deadline is asserted.

[Coverage limits](audit/coverage.md), [critical-claim checks](audit/claim_checks.csv), [source corrections](audit/source-corrections.jsonl), [URL probes](audit/url_checks.jsonl) and [local-repo borrowing trail](audit/local-repo-leads.md) make those boundaries reviewable. Sources from SI Policy, Robotics Leadership and other local research were leads only; their public originals were checked where available.

## Validation and maintenance

See [validation results](audit/validation.md), [machine-readable results](audit/validation.json), [ecosystem checks](audit/ecosystem-validation.md) and the [SHA-256 manifest](audit/sha256-manifest.json). These validate documentary integrity, not clinical efficacy. No original source bytes are archived; hashes cover generated local files. [Original-material policy](originals/README.md).

From this canonical directory, `python3 audit/build_index.py` refreshes the source index and plain citation links; `python3 audit/build_ecosystem.py` refreshes the local graph/viewer; `python3 audit/validate.py` checks schemas, references, links and limited sensitive-content patterns, then refreshes integrity outputs. No network access or packages are required by these maintenance scripts. `audit/refine_sources.py` preserves the initial source-refinement history; it is not a routine network refresh.

No patient records, model weights, surgical controller or clinical system were obtained or built. No outreach, accounts, paid APIs, posting, commits or pushes were performed. [Progress and research chronology](PROGRESS.md).
