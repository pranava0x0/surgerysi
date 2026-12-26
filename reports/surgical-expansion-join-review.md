# AI Surgery · What can survive a correct result table?

Mac Mini follow-up · 2026-12-26 UTC · Air snapshot `9203136` · [Evidence corrections](cardiac-gyn-evidence-expansion.md) · [Review commands](surgical-expansion-handoff.md)

**A swapped label can preserve the event total and every tested time-window count.** In two invented exports sized to the Air's held-out denominators, the join check identified both wrong rows. For the actual Air results, only the aggregate counts and file contents can be checked here. Parent-operation identity, clock origin and upstream label binding remain unverified. No evidence of a corrupted Air run.

## Comparison with the Air

Read the new reports, aggregate CSVs, preparation and scoring checks and guide exporter. Figures below come from the Air's runs. No models or original evaluations were rerun.

| Air result | Independent interpretation and next control |
|---|---|
| [Bypass evaluation](cardiac-eval.md) · [CSV](../data/cardiac_eval.csv). Among 1,158 later operations with 38 deaths, preoperative age and gender logistic versus boosted AUROC was 0.749753 versus 0.753242. Boosted average precision rose from 0.159333 to 0.323208 with hospital days. | A small ranking difference sits alongside a large hindsight effect. Require separate event time, availability time and scoring cutoff. The qicharts2 teaching rows have no established linkage to Tang's nursing video or the Chungnam waveform study in XC4–5. |
| [Monthly replay](cardiac-shift.md) · [CSV](../data/cardiac_shift.csv). For 262 readmissions the locked logistic, updated intercept and recent rate predicted 237.52, 249.60 and 249.82, respectively. The last two Brier scores were 0.176906 and 0.175357. Updated intercept predicted 38.10 of 60 observed in the recorded-female group of 214. | Similar totals can conceal different errors. The Air's maturity cutoff and label-flip test probe future dependence. The Mini's synthetic calibration example concerns correctness conditional on acceptance, a different target. No claim of abstention performance on these operations. |
| [Phase clock](gyn-eval.md) · [CSV](../data/gyn_eval.csv). The derivative export has 14 development and seven test recordings. Boosted mean recording accuracy was 47.64%, balanced accuracy 32.91%, specimen-removal recall zero over 263 seconds in four recordings. The deliberately contaminated nearest-time comparison scored 99.7% on 5,575 sampled seconds. | The derivative's 14 development recordings differ in role from the original 10 training plus four validation. XG1–3's count discrepancies concern motion and segmentation. They do not establish a defect in these **phase** labels. The Air's clock rescaling varies a feature. The Mini offset varies the binding between two clocks. |
| [Phase replay](gyn-refresh.md) · [CSV](../data/gyn_refresh.csv). At five minutes, copy 74.47% versus clock plus confirmation 76.32%, paired gain interval −2.3 to +5.8 points. On 7,052 stale seconds the combined model scored 22.23% versus clock alone 34.46%. At fifteen minutes the gain over copying was 18.30 points. | Recording means and pooled seconds have different weights. A wrong join can change which confirmation was stale even if the number of scheduled updates stays fixed. Retain source label revision, confirmation time and receipt time in separate fields. |
| [Question cohorts](specialty-cohorts.md) · [Language](language-eval.md) · [CSV](../data/language_eval.csv). On 78 heart and 33 gynecology generated scene questions, 0.5B beat 1.5B in stored order. Across four orders, 1.5B led 59.0% to 34.6% and 72.0% to 40.2%, respectively. | Link answers by semantic choice across renderings. Four orders represent repeated views of each question. The 232-item full run includes the scene subsets. No clinical ranking. |
| [Robot replay](robot-eval.md) · [CSV](../data/robot_eval.csv). Five-second boosted motion AUROC 0.556516 and 0.372020 in held-out collections 1 and 2. Flags on failures 7/41 and 0/13. | Timestamp monotonicity and spacing within an episode cannot identify a shared operator or establish failure onset. These are tabletop classification results. |
| [Vision](vision-eval.md) · [CSV](../data/vision_eval.csv) · [format](../data/vision_format.csv) · [check](../data/vision_check.csv). Both SmolVLM sizes got 40/160 ordered answers and 0/80 held-out pair rotations. Both response formats also yielded zero both-correct out of 40 pairs per model and format. | The main test has 20 distinct held-out pairs, each rotated four ways. Contact sheets and single-color checks leave native video performance open. Keep twin, session and rendering keys distinct. |

[Air's exporter](../audit/results.py) checks selected counts and relationships. The [gynecology parser](../research/gyn_eval.py) checks digests, paths, frame uniqueness, continuity and recording separation. [Refresh](../research/gyn_refresh.py) uses the same recording groups. [Robot checks](../research/robot_eval.py) compare frame index and relative timestamps. None of those aggregate exports contains a separately verified cross-stream parent and label manifest. Rebuilding the nine guide data groups in memory matched [the existing payload](../docs/results-data.js) byte for byte. This verifies data export, without a browser rendering claim.

## Reproducible join gate

[Implementation](../research/surgical_expansion_join_gate.py) · [Tests](../research/test_surgical_expansion_join_gate.py) · Python 3.9+ standard library, offline

~~~sh
python3 -B research/surgical_expansion_join_gate.py
python3 -B -m unittest discover -s research -p 'test_surgical_expansion*.py' -v
~~~

**Actual aggregate bridge.** The script pins the four cardiac and gynecology CSV hashes from the Air's [integrity manifest](../audit/sha256-manifest.json). It checks all 14 overall cardiac rows against 1,000 training, 47 gap and 1,158 test operations and endpoint counts, then four overall shift rows against the readmission denominator. Replacing a pinned CSV stops the run.

For gynecology, the script fixes the seven held-out phase counts from the boosted clock and separately pins the seven **Clock only** denominators for each replay cadence at `9203136`. It compares each named model, phase, recording count and scored-second count against those cadence-specific values. Duplicate or missing cells fail. For example, Preparation has 2,050 full seconds and 2,040, 2,042 and 2,043 scored seconds at 5, 10 and 15 minutes. The three comparators must agree within each cadence. Tests moved a second from Washing to Preparation in each comparator alone and then in all three together, at each cadence. All 12 substitutions failed while leaving totals unchanged. These checks establish agreement with the pinned tables only.

**Synthetic row contract.** A trusted acquisition plan binds each child stream and local tick to an operation, split, absolute time on the operation clock and upstream label reference. A separate ledger maps that reference to a value. A downstream export is checked against both. The six-row fixture is transcribed separately from both reference objects. It includes two children of one operation and a distinct development operation. The checker tests key coverage and uniqueness before interpreting discrepancy counts. It tracks split conflicts under both claimed and expected parents. Exact equality in milliseconds and strict position apply to this invented 1 Hz positional export only.

| Six-row challenge | Aggregate discrepancy counts | Decision |
|---|---|---|
| Clean control | 0 | Pass |
| Exchange the two complete test streams | 4 positions, no changed keyed payloads | Block positional use. Trusted realignment passes |
| Add 250 ms to one child | 2 timestamps despite unchanged spacing | Block |
| Exchange one parent assignment from each split | 2 assignments, 2 parents spanning roles | Block |
| Exchange unequal values after assigning keys | 2 labels, no changed keys or references | Block |
| Exchange source references on equal values | 2 source bindings, zero value differences | Block |

The five challenges in the table preserve the separate histograms of roles, parents, references and label values. Flags can overlap. A separate sweep changed one field at a time across six rows and seven fields. All 42 well-formed mutations produced discrepancies. A declared child with no ordered references now invalidates the plan. An unexpected development row claiming a test parent now counts both the unexpected key and the parent observed in two roles. An unknown key has no canonical clock or label to compare. The earlier [positional helper](../research/surgical_expansion_controls.py) rejects bare strings and whitespace-only identifiers even on both sides of the comparison.

**Where the fixture would reject valid exports.** Strict order protects a positional consumer. A correctly keyed export in a different order also fails here. For a key-based consumer, first verify complete, unique keys, then align by the trusted manifest before scoring. The fixture requires one unique upstream reference per tick across all children. Valid overlapping windows may reuse a reference. Such exports need an explicit map of allowed child occurrences to source ticks, with expected multiplicities and a common parent and split. Applying this fixture unchanged would reject that reuse. Equal label values from different source ticks remain valid.

**Larger controls.** Invented binary labels on 1,158 operations include 262 positives. The phase fixture uses seven invented recording lengths totaling 28,060 seconds. Both deliberately share the Air's dimensions only. The phase source assigns repeating 100-second blocks, and a separate flat-clock expression builds the exported values. The references are fixed before any corruption. No recorded lengths, clinical attributes or individual observations were reconstructed.

| Synthetic phase mask | Excluded ticks | Included seconds | After swapping values at seconds 1 and 101 |
|---|---:|---:|---|
| Full | 0 | 28,060 | Same class histogram |
| Every 5 minutes | 98 | 27,962 | Same class histogram |
| Every 10 minutes | 51 | 28,009 | Same class histogram |
| Every 15 minutes | 35 | 28,025 | Same class histogram |

The three cadence masks omit second zero and all later scheduled ticks. Both swapped seconds fall outside the omitted ticks. The readmission challenge exchanges one positive and one negative. Each damaged export triggers two label mismatches. The acceptance test concerns exact synthetic alignment, with no predictions, effect estimates or clinical validation.

**Known blind spot.** Deliberately changing the trusted ledger and downstream values together passes. Matching a self-generated reference cannot validate its source. A future governed evaluation needs an independently versioned source ledger and acquisition map, preserved before export. Real synchronization tolerances, repeated annotations and revisions require explicit rules. If a source is missing, record unknown and withhold any alignment claim. A table checksum cannot rule out upstream errors.

## Earlier independent source recheck · 2026-12-26 UTC

The final gate repair used the eight Mini additions and existing pinned aggregate inputs only. The historical response hashes below were not reverified in this pass.

The [evidence supplement](cardiac-gyn-evidence-expansion.md) carries the resolved interpretation. No remote originals were saved. Browser challenges or intermediary pages were excluded from support.

| Finding | Content actually inspected |
|---|---|
| XC1, surgeon separation | [Lan et al. PDF](https://openreview.net/pdf/ac145a17582c8b255095a2f143d9d915279757c1.pdf), indexed PDF text §§3.1 and 5.1, including the sentence immediately after the 80,299-frame count. Direct retrieval was challenged. Three additional surgeons, four cases each, distinct from the core operators by author report. No independently verified site, time or patient crosswalk. |
| XC4, segment duration | [Requested PMC PDF route](https://pmc.ncbi.nlm.nih.gov/articles/PMC13251209/pdf/) returned an intermediary. Verified the same DOI in [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13251209/) and [publisher PDF](https://link.springer.com/content/pdf/10.1186/s13019-026-04233-3.pdf), collection, annotator workload and opening Results. Both duration and rater-assignment discrepancies remain unresolved. |
| XC3, related deposit | [Zenodo v1](https://zenodo.org/records/23164700), Description, Files and related article DOI, compared with the [paper abstract and methods](https://link.springer.com/content/pdf/10.1007/s11701-026-03775-x.pdf) via indexed publisher PDF text. Restricted files untouched. |
| XR1 and XG6, possible shared readers | [PMDA label](https://www.pmda.go.jp/PmdaSearch/kikiDetail/ResultDataSetPDF/343514_30600BZX00166000_A_01_01), visually inspected both sensitivity tables pp. 3–4 and checked counts in the text layer. Compared with [Takenaka indexed PDF](https://pmc.ncbi.nlm.nih.gov/articles/PMC13105684/pdf/) and [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13105684/), reader methods and organ-specific results. The direct PMC PDF route served an intermediary. The agreements warrant deduplication review. |
| XG1, previously provisional table read | [AutoLaparo paper p. 5](https://arxiv.org/pdf/2208.02049#page=5), visual and text-layer check of Tables 1 and 2. Printed 1,127 and computed 1,177 still differ. No release files checked. |

Direct-response SHA-256 receipts follow. HTML can change between requests. Digests identify the responses read, with no stability assumption or claim about linked data. No byte hash is assigned to indexed-only PDF text.

| Response | UTC time | SHA-256 |
|---|---|---|
| PMC13251209 HTML | 05:01:29 | `654d0e47bfa962d4e43e1c559fca58ebcf7dc66d23379667e89b7d1a26e824e7` |
| Zenodo landing HTML | 05:00:59 | `4ecfb3318f787a9a2a7cec81c95e430c3607a6ddd82a49d01182596651972a15` |
| PMDA label PDF | 05:01:01 | `1129b30722ec823aae7bd31a290d6e7794b51033c30c83619f54225291948f3b` |
| PMC13105684 HTML | 05:01:48 | `1b85ece1a697c1412db15ee6a211de5173722ffb65480b98d173d18468c3149b` |
| AutoLaparo PDF | 05:01:29 | `da974628c71b0b60bf7ecab46459e47261a772a8c6cea9cac105c7fc8ed27b2f` |
