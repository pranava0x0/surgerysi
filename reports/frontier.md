# Surgical AI frontier · 26 December 2026

**Start with a reproducible audit of how surgical AI is tested. Make hysterectomy the first clinical collaboration.** We can already measure which test videos a model could have seen. With a hospital, test whether assistance improves a surgeon’s first reading of a new case, including cases where visibility is poor. Keep cardiac surgery as a second, separate test of the method.

The [split experiment](split-experiment.md) and [clinical study design](clinical-roadmap.md) are the two concrete outputs. The [map](ecosystem-map.html) covers named organizations, people and funding. This is a targeted update to [Phase B](phase2-assessment.md), based on public sources. It cannot establish who leads the field.

## What the other Mac got right and what changed

The private repository at 499bff7 contains the earlier Mac’s deliverables and [chronology](../PROGRESS.md). Both hash checks passed before editing, covering 86 manifest entries and 29 frozen files. The pasted handoff predated Git setup. No separate transcript from that Mac was available. Phase B correctly separated procedures from model functions, tracked licensing and preserved negative evidence. Its checks verified file structure. This pass also tested assumptions against primary data and code.

| Earlier stopping point | What a fresh check found | Decision |
|---|---|---|
| All 27 CAMMA overlap cells documented | All reproduced. Carrying fixed exclusions into five alternate folds leaves 23/50 test videos shared with other training sets and 28/50 when validation is included. [S062](https://github.com/CAMMA-public/camma_dataset_overlaps) [S124](https://github.com/CAMMA-public/camma_dataset_overlaps/tree/8347b9f4cb02ebe739747903e6eada272ee9d25e/resources) [S125](https://github.com/CAMMA-public/cholect50/blob/354020eb217086a07be4b225d803c7fea7760b7a/dataloader_pth.py) | Recompute exclusions per fold. A single-target design retains all 35 target training videos. See [cost and limitations](split-experiment.md). |
| GynSurg generator filenames only | Three segmentation scripts shuffle nominal patient directories separately into four folds. No shared seed or locked assignments seen. Folder naming cannot prove cross-task patient identity. [S117](https://github.com/Sahar-Nasiri/GynSurg/tree/main/Semantic_Segmentation_Dataset) | Obtain an immutable group manifest before combining tasks. Classification splits, GynSurg terms and TMVP data rights remain open. [S107](https://arxiv.org/html/2506.11356v1) [S108](https://ftp.itec.aau.at/datasets/GynSurge/) [S083](https://github.com/xmed-lab/SurgFormer) |
| Registry web pages unreadable | Public API returned all five previously targeted records. Expand URO had results posted in 2025. Patient counts change with endpoint. [E045](https://clinicaltrials.gov/study/NCT05696444) [E046](https://clinicaltrials.gov/study/NCT01524276) [S121](https://clinicaltrials.gov/study/NCT07043556) [S122](https://clinicaltrials.gov/study/NCT06528236) [S123](https://clinicaltrials.gov/study/NCT07583290) | Keep numerator, denominator, population, time and exclusion reason per endpoint. [Results](clinical-device-evidence.md) |
| Human device evidence centered on teleoperation | Japanese labeling explicitly covers recognition aids. A reader study and a prospective injury registry answer different questions. [S135](https://center6.umin.ac.jp/cgi-open-bin/ctr_e/ctr_view.cgi?recptno=R000068776) [S136](https://www.pmda.go.jp/PmdaSearch/kikiDetail/ResultDataSetPDF/343514_30600BZX00166000_A_01_01) [S137](https://www.pmda.go.jp/PmdaSearch/kikiDetail/ResultDataSetPDF/343514_30700BZX00342000_A_01_01) [S140](https://pmc.ncbi.nlm.nih.gov/articles/PMC13105684/) | Replicate the first-view effect before pursuing clinical outcome claims. |
| One simulation comparison | Direct HTML returned seven operation tasks and a separate training exercise. [S003](https://veridienlabs.com/benchmarks/) | Count failures and unequal opportunities. Require an independently graded comparison. |
| DOM stub passed | In Chromium a 390-pixel viewport had an 856-pixel document. Grid sizing fixed. [Browser test](../audit/map_smoke.py) | Test real rendering alongside schema checks. |

## What Astra actually showed

Veridien describes GPT-6.3 Astra in Codex and Claude Opus 5.6 in Claude Code. The operation cards identify **seven Astra runs and three Opus runs. Zero of ten met the developer’s completion rule.** Only three tasks have both models. Four missing runs are missing observations. The separate peg-transfer exercise had two runs per model. [S003](https://veridienlabs.com/benchmarks/) [Run table](../data/simulation_runs.csv)

| Matched simulated task | Astra score / minutes | Opus score / minutes | Why the comparison is weak |
|---|---:|---:|---|
| Hysterectomy | 25 / 26 | 20 / 106 | Both reached the removal endpoint. Both failed safety rules. The scripted reference also violated a physical constraint. |
| Appendectomy | 5 / 12 | 27.5 / 103 | Both passed 6 of 15 checks despite different scores. |
| Tubal sterilization | 25 / 13 | 30 / 92 | The cards report different check denominators, 16 and 18. |

Faster recorded times on these three attempts do not identify a model effect. Practice, harness, stopping behavior and clock conventions matter. A score is not a probability. A historical conversion rate in patients cannot calibrate simulator safety. The benchmark page discloses faults, including timing and simulated leakage. Its exact engine build, immutable model identifiers, raw trajectories and discarded runs remain unverified. We checked the original X post and [author follow-up](https://x.com/VeridienAI/status/2136269735167963250) on December 26. Both point to the same simulation study. [S001](https://x.com/VeridienAI/status/2136269723289751916) [S003](https://veridienlabs.com/benchmarks/)

**Next simulation test.** Use only an abstract, nonclinical task with known ground truth first. Freeze versions, seeds, compute and practice budgets. Include a null policy, scripted positive control and deliberate failure control. If a reference violates the benchmark’s own limits, quarantine that scenario before comparing models. Keep all attempts, even timeouts. Separate task completion, rule violations, false success, intervention requests and wall time. Score paired scenarios with uncertainty over independent scenarios. Predefine which failures invalidate a run versus the simulator. No simulator or model was run in this pass.

## Where the field is moving

| Area and groups | Strongest evidence found here | Question to test |
|---|---|---|
| Surgical video and language · Bellos, Jiang, Shin and collaborators | SurgAtlas describes 15,291 online videos including 6,182 open operations. Surg-R1 reports six external sets from five institutions. SurgCheck changes question wording on identical images and finds shortcut sensitivity. All three are preprints. [S130](https://arxiv.org/abs/2606.25905v2) [S129](https://arxiv.org/abs/2603.12430v1) [S128](https://arxiv.org/abs/2605.01911v2) | Does the advantage survive text-only, blank image, shuffled video, elapsed-time-only and unseen-center controls? Online access does not grant reuse rights. |
| Simulators and failure detection · NVIDIA, Wu and Huang teams | A December preprint reports predicted success on 18 of 24 failed fast grasps in one SurRoL test. FoMo-FD evaluates alarms across simulation and a research robot. [S127](https://arxiv.org/abs/2612.25474v1) [S131](https://arxiv.org/abs/2607.27511v2) [S005](https://blogs.nvidia.com/blog/medical-physics-simulation-open-source/) | Does the prediction change when the action changes? Report false alarms per hour, misses, time to detection and failures hidden by dropped frames. |
| Physical autonomy · Johns Hopkins and Stanford, Wei et al. | SRT-H evaluated a bounded ex vivo workflow. SharpSurg reports three live pigs, with 36 automatic recoveries and five requests for human takeover among 41 anomalies. December preprint. [S006](https://pubmed.ncbi.nlm.nih.gov/40632876/) [S126](https://arxiv.org/abs/2612.09684v1) | Count interventions, operator setup and recovery by case. Forty-one events are clustered in three animals. No human autonomy claim follows. |
| Workflow products · Intuitive, Medtronic, Theator, Proximie | Case review, timing, capture and benchmarking are already commercial product categories. [E017](https://www.intuitive.com/en-us/digital-solutions/my-intuitive) [E053](https://www.medtronic.com/en-us/healthcare-professionals/specialties/touch-surgery/performance-insights.html) [E019](https://www.medtronic.com/en-us/healthcare-professionals/specialties/touch-surgery.html) [Ecosystem](ecosystem.md) | Compare time to correct an erroneous timeline, omissions and review effort against ordinary playback. |
| Clinical assistance · Jmees, Japanese hospitals, Toronto UHN | A targeted scoping review found 20 studies of 15 deployed systems, one randomized study within its criteria. Toronto separately lists a completed randomized study with no registry results in this snapshot. [S132](https://pubmed.ncbi.nlm.nih.gov/43159751/) [NCT07186803](https://clinicaltrials.gov/study/NCT07186803) | Separate a visible anatomical cue, a changed decision and a prevented injury. Test for reliance when AI is wrong. |
| Independent testing · ARPA-H AIR, Kitware and six other teams | Kitware’s TAIR is a planned simulation and validation testbed. AIR targets adjacent neurovascular work. [S091](https://arpa-h.gov/news-and-events/arpa-h-funded-teams-transform-life-saving-stroke-interventions-autonomous-robotic) [E058](https://arpa-h.gov/explore-funding/awards/4656) | Track release and reuse terms before building on it. A credible contribution is a portable evaluation specification and failure log. |

## Clinical studies worth following

The [registry export](../data/registry_scan.csv) contains **103 broad term matches** plus four extra lookups. One of the five old records was already in the query. It includes unrelated results, even an autism study. Do not quote 103 as a surgical AI trial count or use it to estimate a publication rate. Data timestamp 22 December. Status is last posted, sometimes years old. The following are selected leads with no results posted in the API snapshot. [S139](https://clinicaltrials.gov/api/v2/studies?query.term=%28%22artificial+intelligence%22+OR+%22deep+learning%22+OR+%22computer+vision%22%29+AND+%28%22laparoscopic%22+OR+%22robotic+surgery%22+OR+%22cardiac+surgery%22+OR+hysterectomy%29)

| Group | Record and status | What to watch |
|---|---|---|
| University Health Network, Toronto | [NCT07186803](https://clinicaltrials.gov/study/NCT07186803) · completed, 64 actual | Blinded expert video assessment of critical-view achievement. A coordinator operates two models. Measure availability, switching and staffing cost. |
| Gemelli, Rome | [NCT06619002](https://clinicaltrials.gov/study/NCT06619002) · recruiting as of 2024, 100 estimated | Uterine malignancy video collection and consensus criteria. Recheck status before relying on it. |
| Chinese Academy of Sciences | [NCT07752862](https://clinicaltrials.gov/study/NCT07752862) · not yet recruiting, 2,000 estimated | Proposed full video, records and five-year follow-up. Measure qualified capture first. No public access inferred. |
| Cedars-Sinai | [NCT07036926](https://clinicaltrials.gov/study/NCT07036926) · recruiting, 100 estimated | Mitral repair patient education with unplanned utilization as endpoint. Distinguish patient-facing video from operative vision. |
| China National Center for Cardiovascular Diseases | [NCT07811583](https://clinicaltrials.gov/study/NCT07811583) · active, not recruiting, 70,000 estimated | Cardiac kidney injury prediction. Ask whether each predictor was available at the claimed time. |
| Illinois Chicago | [NCT07566078](https://clinicaltrials.gov/study/NCT07566078) · active, not recruiting, 90 estimated | Workload for both console surgeons and bedside assistants. |
| Johns Hopkins | [NCT07344155](https://clinicaltrials.gov/study/NCT07344155) · withdrawn, zero | SOAR never recruited. Feasibility and staffing can end a study before model performance matters. |

## Funding discrepancy

Seven AIR award ceilings sum to **$183.5m**. The August announcement says **up to $175.3m**. The $8.2m difference remains unexplained. Berkeley supplies the missing million multiplier in the directory display. No inference about spending, overrun or available grants. These records overlap the program envelope. [S091](https://arpa-h.gov/news-and-events/arpa-h-funded-teams-transform-life-saving-stroke-interventions-autonomous-robotic) [E061](https://engineering.berkeley.edu/news/2026/08/berkeley-researchers-receive-arpa-h-award/)

| Prime / listed investigator | Project | Ceiling USD millions |
|---|---|---:|
| Siemens Healthineers Endovascular Robotics / Kerstin Mueller | ARIES [E054](https://arpa-h.gov/explore-funding/awards/4652) | 31.1 |
| Philips North America / Alexandru Patriciu | A-RISE [E055](https://arpa-h.gov/explore-funding/awards/4653) | 33.7 |
| Magnendo / Yoonho Kim | Magnetic soft-continuum robots [E056](https://arpa-h.gov/explore-funding/awards/4654) | 32.0 |
| UC San Diego / Tania Morimoto | Soft growing robot [E057](https://arpa-h.gov/explore-funding/awards/4655) | 22.9 |
| Kitware / Rachel Clipp | TAIR testbed [E058](https://arpa-h.gov/explore-funding/awards/4656) | 17.5 |
| Stanford / Renee Zhao | M3bot [E059](https://arpa-h.gov/explore-funding/awards/4657) | 27.0 |
| UC Berkeley / Ronald Fearing | FLEX-AIR [E060](https://arpa-h.gov/explore-funding/awards/4658) [E061](https://engineering.berkeley.edu/news/2026/08/berkeley-researchers-receive-arpa-h-award/) | 19.3 |

**Unresolved.** No historical registry version diffs, independent commercial model replication, comprehensive non-US search, patient-level linkage or outcome analysis. The [source log](../audit/coverage.md) separates full-text, abstract, index and vendor evidence. A new search should prioritize posted results and null findings over another catalog of models.
