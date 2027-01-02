# Package validation

Latest source access (UTC) 2026-12-26 · 804 tracked paths

Result: PASS for documentary integrity checks. This is not clinical validation, a systematic-review quality score or independent scientific replication.

Sources: 236 records / 233 distinct original URLs. Local Markdown links checked: 1450. Sensitive-pattern flags: 0.

| Table | Rows |
|---|---:|
| annotation_audit | 19 |
| cardiac_eval | 70 |
| cardiac_shift | 44 |
| choice_audit | 6 |
| clinical_device_studies | 9 |
| dataset_relations | 34 |
| datasets | 56 |
| ecosystem_edges | 232 |
| funding | 32 |
| guide_deals | 4 |
| gyn_eval | 55 |
| gyn_refresh | 99 |
| institutions | 159 |
| language_eval | 96 |
| models | 42 |
| overlap_stress | 72 |
| peg_audit | 44 |
| people | 75 |
| registry_scan | 107 |
| regulation | 42 |
| research_registries | 4 |
| robot_eval | 20 |
| simulation_runs | 10 |
| source_relations | 24 |
| sources | 236 |
| split_tradeoff | 5 |
| study_comparison | 15 |
| vision_check | 16 |
| vision_eval | 110 |
| vision_format | 4 |

Checks include CSV/JSONL parsing, source identifiers, selected foreign keys, bibliographic-index freshness, local Markdown links, URL syntax and limited secret/privacy patterns. The [critical-claim table](claim_checks.csv) is a separate interpretive audit. [Coverage limits](coverage.md) explain access and evidence limitations.

Original-URL reader probes: 102. Text returned by a probe is not treated as substantive claim verification. The [probe log](url_checks.jsonl) preserves failures and challenges. Authorized mirror readings are in the source ledger.

Frozen first-pass files verified against snapshot hashes: 29. Historical snapshot links are not validated as current project links.

The [SHA-256 manifest](sha256-manifest.json) covers the working bytes of every Git-tracked path except the manifest itself. Run `python3 -B audit/validate.py --check-index` after staging to compare all bytes with the index. It does not authenticate uncaptured remote originals. No clinical data, model/controller implementation, external publication, commit or push is part of these checks.
