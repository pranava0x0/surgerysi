# Coverage and research limitations

Snapshot: 2026-12-25. This is a broad narrative evidence map with targeted specialty and regulatory deep dives. It is not a PRISMA-style systematic review; there is no exhaustive database export, prespecified search protocol, duplicate independent screening or pooled effect estimate.

| Requested scope | Delivered evidence/work | Important remaining gap |
|---|---|---|
| Taxonomy and autonomy | Landscape distinguishes applications, stages, oversight and modular/end-to-end systems | No universal numbered autonomy scale imposed |
| Models and methods | Versioned matrix; conceptual technique comparison; actual task/evidence limitations | Many exact checkpoint/data permissions and independent replications unverified |
| Institutions and funders | Dedicated ecosystem agent, original sources, funding/relationship tables and map | Public disclosures are incomplete; not all countries or organizations covered |
| Data and standards | Dataset matrix, unit/access distinctions, overlap analysis, formal/de facto/proposed distinctions | No patient-level data inspection; missing patient/site/rater fields remain null |
| Regulation and assurance | Original FDA decisions, current guidance status, EU/GB/Canada, standards metadata and privacy | EU timeline discrepancy; unverified later decisions and non-US pathways |
| Cardiac | Registry studies, cardiac video benchmark, exact platform decision, imaging boundary | Linked public operative/physiologic/outcome resource not established |
| Gynecology | Visual datasets, small planning trial, product decisions, oncology endpoint caution | Independent sites and long-term linked outcomes inadequately mapped |
| Research priorities | Evidence/access/feasibility ranking and phased measurement agenda | No clinical experiment, controller or patient-data training performed |
| Source/claim quality | Stable IDs, locators, access status, corrections, machine checks and critical-claim table | Access verification is not independent scientific replication |

## Search and selection limits

Searches followed primary papers, author repositories, dataset sites, FDA/other regulator documents and institutional sources. Local SI Policy and Robotics Leadership material supplied leads only. English-language indexed resources, well-known benchmark families and accessible regulator decisions are overrepresented. Search results can be incomplete, stale or selected by the engine. A failed page is recorded as inaccessible rather than evidence that a study or dataset does not exist.

Reading scope varies from substantive selected sections to metadata or a primary indexed abstract. Full methods, supplements, statistical analysis plans, adverse-event adjudication and external replications were not uniformly available. Qualitative conclusions are correspondingly narrower than claims of proven efficacy. The core ledger explicitly demotes known index-only sources; the ecosystem ledger separately records its reading scope.

## URL revalidation method

`url_checks.jsonl` records a final web-reader probe of the 102 core original URLs present at the start of that audit. S103 was added afterward from a substantive primary reading. Small probe excerpts tested reader availability, not renewed full-text reading. The records explicitly set `claim_content_verified_by_this_probe` to false. A returned navigation page, short shell or rendered summary is not a successful substantive verification. Manual review separately identified JIGSAWS's empty shell and the later GDPR JavaScript challenge. HTTP status codes were not available and are not invented.

Selected follow-up recoveries are recorded in the source ledger: the echo trial's author-hosted PDF, TMVP's PubMed abstract, ImitateCholec's PMC copy, and the SurgVISTA correction's PMC/institutional records. Those mirrors support the specified reading scope but do not change the failed-original-URL probe history. The ecosystem sources were checked by the dedicated agent; the core URL sweep is not presented as covering every E-prefixed URL.

The same underlying study can have a preprint, journal article, code repository and data deposit. Those are separate source records but not independent studies. Institutional announcements and vendor pages are direct evidence of what the organization claims, not independent confirmation of performance or completed deployment.

## Staged privacy/security/content review

1. Before gathering: confined writes to AISurgery; public sources only; no personal health connectors or patient records.
2. During synthesis: excluded private contact details, credentials, full copyrighted papers, operative steps and controller implementation. Local repo material used read-only.
3. Before finalization: check secret-like strings, signed URLs, private-key material, local-link integrity, citation IDs and machine-readable schemas; manually inspect flagged contexts and high-consequence clinical/regulatory claims.

The automated scan is a limited heuristic, not a security certification. No commit, push, publication, outreach, account creation, data-access request or paid service use was performed. The only executable local scripts generate documentary exports and validate the package.

## Original versus derived material

`originals/` contains a policy README, not captured source documents. Web tool readings are not claimed as archived originals. Hashes cover exact generated local file bytes only and cannot authenticate a remote source that was not captured. Derived reports paraphrase briefly and link to original material; detailed tables are bibliographic and analytical records, not copies of papers.

## Phase B scope and limits

Second-pass sources S104–S123 add a scoped EU amendment resolution, TMVP patient/split metadata, gynecologic multicenter datasets/studies, a cardiac systematic review, ASOCA access/annotation metadata and EchoCLIP model/license evidence. [Access attempts](phase2-access-checks.jsonl) record direct failures, challenges, primary-index scope and authorized institutional mirror reading. These 21 grouped records are not HTTP-status tests and do not replace the original 102-URL probe log.

The expanded audit has 17 annotation rows,14 study comparisons, 29 dataset relations and 11 source relations. It is not a registered systematic review, a complete PROBAST+AI appraisal or a data-file leakage test. Unknown site/patient mappings remain unknown. Numerical scores were omitted when external denominators, thresholds or case flow were not verified. Repeated institutional summaries, repositories and papers are not counted as independent replications.

A 29-file derived snapshot preserves first-pass conclusions and exact hashes. Current link checks exclude its historical relative links; separate hash checks verify every frozen file. Current deliverables and the snapshot are included in the new integrity manifest.

The device agent added E041–E051 and nine evidence units. Three source records revisit identical FDA URLs with deeper clinical reading; the source-relation table records that duplication. The Phase B package had 174 source records across 171 distinct original URLs, not 174 independent studies. Dedicated registry pages remained unreadable; observed cohort numbers in the device table come from FDA summaries or primary publication abstracts. Root separately records three indexed non-device registry plans, including one withdrawal with zero actual enrollment.

## Phase C · December 26

Added S124–S140 and E052–E061, with targeted corrections preserving prior scope in [the change log](source-corrections.jsonl). Searches included benchmark controls, video question shortcuts, recovery, cardiac CABG and open-heart video, Japanese hysterectomy, device labeling, trial registries and AIR award pages. Selection emphasized original evidence that could change a design choice. No comprehensive database search, duplicate reviewer, risk-of-bias adjudication or independent clinical replication. Some arXiv evidence is abstract only. Clinical trial status is dated.

Web reader failures for Veridien, selected papers and registry pages were followed by public HTTP, author repositories, Europe PMC XML or ClinicalTrials.gov v2 where available. The historical X post and full registry amendment chronology remain unavailable. S003 records a digest observed at retrieval. Its bytes are not saved and future changes cannot be reconstructed. No clinical media collected.

The literal query, selected fields, pagination and five targeted identifiers are in [registries.py](../research/registries.py). Run `python3 research/registries.py > /tmp/surgerysi-current.csv` and diff against [the dated export](../data/registry_scan.csv). Do not replace a dated snapshot without reviewing changes. The API flags and sponsor titles are register metadata. Selected primary outcomes and summaries were read for prioritization, with additional study-specific reads for NCT05696444, NCT07186803, NCT06619002, NCT07036926, NCT07344155 and NCT07752862. The discovery set was not screened for exhaustive inclusion. One prior record matched the search and four required separate lookups.
