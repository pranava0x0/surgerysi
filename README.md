# AISurgery research workspace

GitHub repository: [pranava0x0/surgerysi](https://github.com/pranava0x0/surgerysi). The local project remains AISurgery.

Public-source surgical AI research, with cardiac and gynecologic deep dives and an organizational/funding map. Snapshot: **2026-12-26 UTC**. This is a broad narrative evidence review, not a systematic review, clinical guide or robot implementation.

The package contains **236 source records, 159 organizations, 75 people, 32 financing/grant records and 232 documented relationships**. Of the organizations, 63 are investor/funder-only nodes; the organization total is not a startup count.

## Imaging lab

[Training and evaluation workbench](reports/workbench.md) connects motion attribution, transfer to nonhuman robot recordings, view selection and scan registration. Open the local site and choose **Model workbench**. The motion test pairs tool, surface and camera movement at identical local image flow.

[Visual detection of activity changes](reports/activity.md) compares camera-only predictions with measured robot motion. Mark a clip from the [nonhuman recording](https://pranava0x0.github.io/surgerysi/#imaging/activity/robot), [simulated mitral ring](https://pranava0x0.github.io/surgerysi/#imaging/activity) or [simulated cystoscopy](https://pranava0x0.github.io/surgerysi/#imaging/activity/ports).

[Scan-to-camera registration](reports/section-fusion.md) follows a buried mark under deformation. Compare shallow and deep sections in the synthetic [mitral ring](https://pranava0x0.github.io/surgerysi/#imaging/fusion) and [cystoscopy inlets](https://pranava0x0.github.io/surgerysi/#imaging/fusion/ports).

[Contrastive motion matching](reports/trace-pair.md) tests missing partners, occlusion and partial stream swaps. Compare [synthetic paths](https://pranava0x0.github.io/surgerysi/#imaging/traces) with [nonhuman robot measurements](https://pranava0x0.github.io/surgerysi/#imaging/traces/robot).

[Choosing one extra image](reports/active-view.md) compares an opposite view with a calibration pattern. Inspect decisions on the [synthetic mitral ring](https://pranava0x0.github.io/surgerysi/#imaging/active) or [paired cystoscopy inlets](https://pranava0x0.github.io/surgerysi/#imaging/active/ports).

[Reconstructing a partially hidden rim](reports/rim-visibility.md) compares patch matching, learned rejection and a second viewpoint. Explore the [synthetic mitral ring](https://pranava0x0.github.io/surgerysi/#imaging/visibility) or [paired cystoscopy inlets](https://pranava0x0.github.io/surgerysi/#imaging/visibility/ports).

[Stereo depth during a clock jump](reports/stereo-delay.md) compares frame pairing on a simulated [mitral ring](https://pranava0x0.github.io/surgerysi/#imaging/stereo) and [bladder inlets](https://pranava0x0.github.io/surgerysi/#imaging/stereo/ports). A separate robot video control measures how often mismatched motion still reproduces an imposed delay.

[Camera shift and motion correspondence](reports/stereo-match.md) tests a fixed mark in both synthetic views and measures false matches on recorded robot motion. Open Calibration or Robot match in the stereo lab.

[Distinguishing a second crossing from an inverted tag](reports/paired-reference.md) tests a fixed reference at successive deadlines. [Compare the tag readings](https://pranava0x0.github.io/surgerysi/#imaging/reference).

[Mark identity after a hidden crossing](reports/paired-crossing.md) tests independent identity tags and shared readout errors. [Compare crossing and return paths](https://pranava0x0.github.io/surgerysi/#imaging/crossing).

[Assigning a switch time to the wrong mark](reports/paired-attribution.md) tests timing after a tracker selects a brighter copy. [Inspect the choices](https://pranava0x0.github.io/surgerysi/#imaging/attribution).

[Estimating a switch time from two optical arrivals](reports/paired-onset.md) compares direct ring illumination with a delayed inlet signal. [Inspect the exposures](https://pranava0x0.github.io/surgerysi/#imaging/onset/ports).

[Clock jumps under glare](reports/paired-strips.md) compares three layouts with eight visible rows each. [Inspect the timing residuals](https://pranava0x0.github.io/surgerysi/#imaging/strips).

[A clock reset during a rolling scan](reports/paired-reset.md) compares a light timing fault with a real change in row delay. [Inspect the scan row by row](https://pranava0x0.github.io/surgerysi/#imaging/reset).

[Matching pulses across two clocks](reports/paired-pulses.md) tests whether short codes help when records disappear. [Inspect the links between pulses](https://pranava0x0.github.io/surgerysi/#imaging/pulses).

[Clock calibration between frames](reports/paired-anchor.md) measures how a separate recorder changes estimated exposure times and tracking. [Compare pulse timing faults](https://pranava0x0.github.io/surgerysi/#imaging/anchor).

[Two light cycles and shared drift](reports/paired-dual.md) tests how often two timing signals agree on an incorrect exposure time. [Inspect accepted readings and fallbacks](https://pranava0x0.github.io/surgerysi/#imaging/dual).

[Scan direction under glare](reports/paired-readout.md) measures when gaps in a flashing light strip reverse apparent motion through the rows. [Compare two gap widths](https://pranava0x0.github.io/surgerysi/#imaging/readout).

[Rolling exposure and clock drift](reports/paired-patch.md) compares correcting one camera with correcting both. [Read the simulated light patches](https://pranava0x0.github.io/surgerysi/#imaging/patch) row by row.

[Periodic light and clock shifts](reports/paired-beacon.md) tests a third timing reference during irregular capture. [Change the beacon period](https://pranava0x0.github.io/surgerysi/#imaging/beacon) to compare clock assignments and tracking.

[Late trigger records](reports/paired-replay.md) compares timestamp corrections with replay of earlier choices. [Check the image clock](https://pranava0x0.github.io/surgerysi/#imaging/replay) under missed records and shared clock faults.

[Reversed time gaps](reports/paired-gaps.md) isolates how a tracker handles out-of-order observations. [Compare gains and losses](https://pranava0x0.github.io/surgerysi/#imaging/gaps) with the same four positions or each tracker’s own history.

[Timing of an ambiguous frame](reports/paired-deadline.md) compares a frozen tracker with interpolation when the next clear view arrives first. [Compare both cameras](https://pranava0x0.github.io/surgerysi/#imaging/deadline) on the ring and inlet.

[Tracking after a wrong choice](reports/paired-feedback.md) tests whether a reflection can influence later decisions. [Compare the two histories](https://pranava0x0.github.io/surgerysi/#imaging/feedback) with identical images and different starting positions.

[Tracking at frame delivery](reports/paired-arrival.md) tests a small motion model against simple forecasts and a look-ahead reference. [Delay a frame](https://pranava0x0.github.io/surgerysi/#imaging/arrival) to see which peak each tracker selects.

[Staggered scans and nearby glare](reports/paired-bracket.md) keeps the target positions fixed while changing the camera schedule. The [timing replay](https://pranava0x0.github.io/surgerysi/#imaging/bracket) shows which observations the tracker keeps.

[Row timing and motion](reports/paired-scan.md) compares opposing scan directions and measures how the choice of target time changes the result. The [scan replay](https://pranava0x0.github.io/surgerysi/#imaging/scan) shows the clock strip beside each view.

[Opposing views and mismatched exposures](reports/paired-angle.md) tests whether a second projection helps retain identity during rotation. The [interactive replay](https://pranava0x0.github.io/surgerysi/#imaging/angle) distinguishes a late view of the same mark from a late view of its neighbor.

[Identity under partial cover](reports/paired-partial.md) compares trackers when the visible mark switches. The [six-frame replay](https://pranava0x0.github.io/surgerysi/#imaging/partial) shows how glare and a clock jump affect the choice at return.

[Tracking after a hidden reversal](reports/paired-recovery.md) separates temporary errors from final identity. The [replay](https://pranava0x0.github.io/surgerysi/#imaging/recovery) shows which point each tracker selects when the two clocks disagree or the motion reverses.

[Frame swaps and target identity](reports/paired-order.md) compares a trained ordering rule with optical codes and motion alone. The [paired replay](https://pranava0x0.github.io/surgerysi/#imaging/order) follows two marks through different motions with identical camera endpoints.

[Exposure logs and clock changes](reports/paired-log.md) tests when a delayed pulse hides a backward clock jump. The [replay](https://pranava0x0.github.io/surgerysi/#imaging/log) compares tracking errors with moving or stationary reference dots and two glare intensities.

[Clock jumps, glare and spatial distortion](reports/paired-signal.md) compares the same trajectories under early, late and accurate timestamps. The [interactive replay](https://pranava0x0.github.io/surgerysi/#imaging/signal) shows how a delayed reference pulse can introduce a timing error on an accurate clock.

[Paired camera and section replay](https://pranava0x0.github.io/surgerysi/#imaging/paired) follows a mark on a moving ring or rotating inlets. [PV1](reports/paired-view.md) compares clock fitting, interpolation and confidence during camera cover. [MG1](reports/mask-grid.md) checks how sampling infrared masks changes measured displacement in porcine endoscopy.

[Can matching timestamps be wrong?](https://pranava0x0.github.io/surgerysi/#imaging/rings) In Rings, try a late frame with a rounded clock. [RP4](reports/exposure-gap.md) tests irregular motion, missing stamps and repeated exposures. Exact capture IDs caught every simulated timing fault but left unrelated content undetected.

[Can a moving rim reveal a delay?](https://pranava0x0.github.io/surgerysi/#imaging/rings) Open the timing comparison in Rings. Shift six synthetic frames by one tick, then freeze them. In [RP3](reports/ring-sync.md) the primary rule failed on partially matched pairs. A secondary learned reader caught the delays but lost all coverage with stale sensor equations.

[Align two rims with one rotation](https://pranava0x0.github.io/surgerysi/#imaging/rings). Change the sensor offset, compare learned features with the known sensor equations, then switch to unrelated echoes. [RP1](reports/ring-pose.md) recovered all 315 poses it accepted on 320 synthetic pairs, yet answered 146 of 320 unrelated pairs. Open **What does saying “unknown” cost?** in the same view for [RP2](reports/ring-reject.md). Training a rejection network eliminated those false calls on a fresh base-sensor test, but it withheld 156 of 320 valid pairs.

[Look inside two identical outlines](https://pranava0x0.github.io/surgerysi/#imaging/inside). Switch between pixels and learned features, reverse the scan or shift it eight columns. [EE2](reports/internal-echo.md) answered 90% of synthetic comparisons with unknown direction and made 66 errors in 152 answers after displacement.

[Match a projection to an echo](https://pranava0x0.github.io/surgerysi/#imaging/match) with two small image encoders trained here. Reverse the echo axis to expose a confident mistake. [EE1 training and evaluation](reports/echo-encoder.md) includes a width-based shortcut check and separate exposure-index controls.

[Compare two timing signals](https://pranava0x0.github.io/surgerysi/#imaging) or [slide through hidden depth](https://pranava0x0.github.io/surgerysi/#imaging/depth). Explore [heart motion](https://pranava0x0.github.io/surgerysi/#imaging/heart) and [pelvic plane selection](https://pranava0x0.github.io/surgerysi/#imaging/pelvis) with original geometric diagrams. [Imaging review and pilot](reports/imaging.md) · [IC1 timing experiment and replay](reports/imaging-clock.md) · [59 source readings](reports/imaging-sources.jsonl), separate from the core source count. No patient images or real-device tests.

## Tracking lab

[Spend one extra view](https://pranava0x0.github.io/surgerysi/#glimpse). Choose when to look between two identical endpoints. [PM2](reports/one-glimpse.md) recovered both paths on 317 of 384 synthetic disks with learned timing, versus 256 at the predicted peak. Under glare and shifted timing the order reversed.

[Track a rim mark](https://pranava0x0.github.io/surgerysi/#memory) or [match two flashes](https://pranava0x0.github.io/surgerysi/#memory/ports). Flip the hidden path and the right answer changes while every observed pixel stays fixed. [PM1](reports/phantom-memory.md) compares two locally trained readers with a geometric rule on synthetic images. [Model and simulator review](reports/phantom-platforms.md) separates that experiment from proposed vision-language tests.

## Specialty views

[Cardiothoracic](https://pranava0x0.github.io/surgerysi/#cardiothoracic) compares congenital tracking, adult heart surgery and thoracic workflows. [Urogynecology](https://pranava0x0.github.io/surgerysi/#urogynecology) separates prolapse reconstruction and continence research from nonoperative pelvic imaging. The [real-video benchmark plan](reports/specialty-video-design.md) records permissions, label gaps and release checks. No human surgical footage has been cleared for this benchmark; the separate porcine endpoint diagnostic does not establish human-video eligibility.

[Compare training stages and validation](https://pranava0x0.github.io/surgerysi/#models) across heart, thoracic and pelvic surgery. The [method notes](reports/specialty-training.md) trace the original tables and distinguish model adaptation, confidence checks and regulatory evidence.

[Porcine endpoint diagnostic](reports/porcine-endpoint.md) uses three real-camera, nonhuman clips with infrared reference masks. A global shift helped on one test clip and tied on the other. No individual tracking or clinical claim.

[Accumulated motion on a separate release](reports/porcine-drift.md) compares one global shift with a chain of short shifts. [Explore the two estimates by frame](https://pranava0x0.github.io/surgerysi/#models/drift). Only the endpoint has a scoring reference, with one test clip and one development clip.

[Replication on session 11](reports/porcine-replication.md) reversed the first test result. Five-frame shifts missed by 175.74 px, one direct shift by 132.65 px and holding still by 72.82 px. A rule based on disagreement in the development clip abstained on the only new clip.

[PE4 simulated phantom](reports/phantom-duration.md) tests whether matching by duration helps a tracker decide when to stop. It gained 11 long endpoints and lost 14 short ones. False calls affected every absence episode. [Compare all seven rules](https://pranava0x0.github.io/surgerysi/#models/phantom).

[PE5 local appearance](reports/phantom-appearance.md) tests a frozen template against a look-alike. Limiting the search eliminated false presence in the simulated layouts but often left a changed target unanswered after return. [Explore the paired conditions](https://pranava0x0.github.io/surgerysi/#models/appearance).

[PE6 search radius stress test](reports/phantom-radius.md) brings a look-alike inside PE5’s search radius and independently shifts the background. Only the far, aligned hybrid condition passed every criterion. [Change distance and background motion](https://pranava0x0.github.io/surgerysi/#models/radius).

[PE7 competing matches](reports/phantom-margin.md) tests whether a runner-up score and motion consistency help a tracker abstain. Both rules reduced mix-ups but withheld correct answers and missed more returns. [Compare the paired decisions](https://pranava0x0.github.io/surgerysi/#models/margin).

[AP1 annular points](reports/annular-points.md) compares two deterministic filters on 960 simulated pairs and 960 matched singletons. [Explore spacing and glare](https://pranava0x0.github.io/surgerysi/#models/annular).

[BE1 bilateral events](reports/bilateral-events.md) tests four rules on 360 simulated clips. A long gap hides a rotation. A pulse can get credit despite being completely masked. [Compare decisions and abstention](https://pranava0x0.github.io/surgerysi/#models/bilateral).

[BE2 pulse evidence](reports/pulse-evidence.md) tests whether subtracting local background light reduces false triggers. [Compare the three detectors](https://pranava0x0.github.io/surgerysi/#models/pulse) on matched simulated clips. All missed the combined targets.

[ME1 real-camera evidence audit](reports/motion-evidence.md) compares two timing conventions in a porcine cardiac release. [Explore the clocks](https://pranava0x0.github.io/surgerysi/#cardiothoracic) and [check the physical bladder phantom evidence](https://pranava0x0.github.io/surgerysi/#urogynecology). No eligible motion-only test windows were established.

[MT1 mitral transfer audit](reports/mitral-transfer.md) reanalyzes four published training comparisons on one shared test set. [Change the weight of precision and recall](https://pranava0x0.github.io/surgerysi/#cardiothoracic) to see when the ranking changes.

[SC1 sling simulator audit](reports/sling-clusters.md) asks whether a motion pattern recurs across people. Open [Urogynecology → Continence](https://pranava0x0.github.io/surgerysi/#urogynecology/continence) to test different ways the same published cluster totals could arise.

[TB1 thoracic phase audit](reports/thoracic-boundaries.md) checks whether a scoring rule can credit a phase missing from a prediction. Open [Cardiothoracic → Thoracic VATS](https://pranava0x0.github.io/surgerysi/#cardiothoracic/thorax) to compare two mirrored omissions.

[PX1 pelvic floor measurement audit](reports/pelvic-edge.md) tests whether a filter can recover peak height while missing its timing. Open [Urogynecology → Anatomy](https://pranava0x0.github.io/surgerysi/#urogynecology/anatomy) to compare two explanations for the same geometric mask.

[VL1 phantom record linkage](reports/valve-linkage.md) asks whether timing alone can match physical mitral phantom settings across MRI acquisitions. Try all four readers and three pairing rules in [Cardiothoracic](https://pranava0x0.github.io/surgerysi/#cardiothoracic).

[BF1 bladder phantom audit](reports/bladder-factor.md) tests whether changing a single shape multiplier can reproduce 15 published ultrasound estimates. Open [Urogynecology → Continence](https://pranava0x0.github.io/surgerysi/#urogynecology/continence) to compare ratios across replicas.

[AF1 aortic flow benchmark](reports/aortic-phase.md) tests whether a narrow view preserves pump-phase information across physical aortic roots. Open [Cardiothoracic → Adult heart](https://pranava0x0.github.io/surgerysi/#cardiothoracic/adult) to compare individual measurements against the pump trigger.

[MR1 mitral reference audit](reports/mitral-reference.md) tests how much a Doppler estimate gains when its benchmark uses the same signal. Switch references and omit the only Hard valve case in [Adult heart](https://pranava0x0.github.io/surgerysi/#cardiothoracic/adult).

[FP1 cross-device pairing](reports/flow-pairing.md) asks whether a phone and watch recording of the same water pump can be linked by sound. Compare timing controls under [Urogynecology → Continence](https://pranava0x0.github.io/surgerysi/#urogynecology/continence). This is an adjacent urology bench test.

[MX1 mesh interaction study](reports/mesh-interaction.md) tests whether three physical stiffness measurements predict a fourth. Switch among four held-out materials in [Urogynecology → Prolapse](https://pranava0x0.github.io/surgerysi/#urogynecology/prolapse) and compare the effect of calibration.

[RA1 reverse-airflow study](reports/reverse-airflow.md) compares two signals on a physical thoracic drainage bench. Switch between equal weighting by mechanism and by manufacturer in [Thoracic VATS](https://pranava0x0.github.io/surgerysi/#cardiothoracic/thorax) to see the comparison reverse.

[BT1 bronchoscopy study](reports/bronchoscopy-transfer.md) compares tracker selection rules across seven numbered lung phantom series. Toggle hindsight in [Thoracic VATS](https://pranava0x0.github.io/surgerysi/#cardiothoracic/thorax) to see how access to scoring answers changes the average error. Only aggregate results are published. Full replay reads the pinned upstream summary in memory.

[CM1 cardiac motion study](reports/cardiac-motion-cues.md) asks how many scan comparisons a published group average can guarantee. Change the pairing of constructed measurements in [Adult heart](https://pranava0x0.github.io/surgerysi/#cardiothoracic/adult) without changing either group’s mean or spread.

## Illustrated guide

[Live beginner’s guide](https://pranava0x0.github.io/surgerysi/) · [Local HTML](docs/index.html) · [Maintenance and artwork](audit/guide.md)

## What could a second check catch?

[Interactive guide](https://pranava0x0.github.io/surgerysi/screening.html) · [Research priorities](reports/screening/README.md) · [Astra, Nemotron and Gemma](reports/screening/models.md)

A hysterectomy team questioned a vessel seal before an instrument fault appeared. We compared FDA descriptions with follow-up investigations, tested how models read the reports and recalculated published results for endometriosis and heart bypass.

## Independent model evaluations

| Study | Main comparison | Follow-up |
|---|---|---|
| [Bypass surgery](reports/cardiac-eval.md) | Age, logistic regression and boosted trees on 1,158 later operations | [Replay monthly updates](reports/cardiac-shift.md) |
| [Hysterectomy](reports/gyn-eval.md) | Predict the phase of seven unseen operations using only elapsed time | [Confirm the last known phase](reports/gyn-refresh.md) |
| [Surgical questions](reports/language-eval.md) | Two Qwen sizes, with and without the question, across four answer orders | [Specialty selection](reports/specialty-cohorts.md) |
| [Motion](reports/vision-eval.md) | Two SmolVLM sizes on frames from synthetic clips | [Paired controls](reports/paired-controls.md) |
| [Robot practice](reports/robot-eval.md) | Predict failures from early motion in 400 tabletop attempts | [Split audit](reports/peg-audit.md) |

Each report links the data source, aggregate scores and rerun instructions. None of these tests establish clinical performance. The models received no patient images or surgical footage.

## Test design for motion and label alignment

[Can four frames reveal more than five?](reports/visual-evidence.md) Try the synthetic bead example in [Experiments → Test design](https://pranava0x0.github.io/surgerysi/#experiments/checks). The study measures when two paths look identical under different sampling schedules. The separate blinded model test is pending.

[What one missing marker changes](reports/motion-subset.md) compares two ways to measure motion across 48 synthetic presentations. A deterministic reader found opposite effects of recentering in contracting and moving fields, even though the direction scores stayed the same.

[Which markers disappear?](reports/motion-factorial.md) Holding the starting geometry fixed, losing two neighboring reference markers shifted the estimated center much more than losing two opposite markers. The synthetic follow-up checks one-to-one matching, identity errors and motion answers separately.

[Does waiting for another observation help?](reports/landmark-calibration.md) tests three synthetic readers with cutoffs set on separate geometries. Waiting reduced false sightings but gave no clear gain in clean recovery. The [video eligibility review](reports/specialty-video-design.md#surgical-video-eligibility) explains why sampled vessel masks and edited case videos cannot verify return times.

[What counts as a return?](reports/landmark-return.md) compares two synthetic point readers at matched visible coverage. Faster recovery can coexist with false sightings in every no-return episode.

The [cardiac and gynecologic evidence supplement](reports/cardiac-gyn-evidence-expansion.md) compares study populations, reader results and source tables. The [join review](reports/surgical-expansion-join-review.md) tests how a prediction can be paired with the wrong reference even when totals match. Only aggregate files and synthetic examples were available to check.

## Experiments and field guide

[Connections](https://pranava0x0.github.io/surgerysi/#organizations) · [42 models and tools](https://pranava0x0.github.io/surgerysi/#models) · [Funding](https://pranava0x0.github.io/surgerysi/#funding) · [Experiments](https://pranava0x0.github.io/surgerysi/#experiments)

- [Research agenda](reports/research-agenda.md) and [counterchecks](reports/counterchecks.md). A fixed answer letter solves 185 of 205 expert multiple-choice questions as stored. Test whether a model follows the image when the wording stays the same.
- [Paired motion controls](reports/paired-controls.md). Generate 40 pairs, hide the key and score 1,600 trials.
- [Robotics audit](reports/peg-audit.md). The standard test skips all 194 separately labeled failures across 11 Óbuda collections. Include successful retries alongside failures when testing an alarm.
- [Training label pilot](reports/pilot.md). Recover 20 training slots from five videos by changing validation membership while preserving the test lists.
- [Investment update](reports/robotics-investment.md) and [additional chart entries](data/guide_deals.csv). The updated report covers later disclosures including the Stryker alliance closing. The original ledgers above preserve each announcement as of its source date. Follow-up reports link additional primary materials directly.

## Phase C

**[Frontier and audit](reports/frontier.md)** covers the other Mac’s handoff, simulated Astra runs, clinical trials, funding discrepancies and new evidence through December 26.

- **[Reproduced split experiment](reports/split-experiment.md)** finds 28/50 test videos shared with other development sets when fixed exclusions are carried into alternate folds. The fold-specific correction keeps every test video. A single-target alternative preserves all 35 CholecT50 training videos per fold.
- **[Clinical research plan](reports/clinical-roadmap.md)** proposes a first-view reader study, dry bench controls, governance and explicit stopping conditions. Includes a tested synthetic schedule.
- [Metadata experiments](research/overlap.py) · [Registry screen](data/registry_scan.csv) · [Simulation scorecards](data/simulation_runs.csv)

## Earlier reports and updated map

1. [Interactive ecosystem map](reports/ecosystem-map.html) — offline search across organizations, people, financing and documented relationships. No account, server or network service required.
2. [Ecosystem analysis](reports/ecosystem.md) — companies, nonprofits, universities, providers, funders and comparison with incumbents. [Map guide](reports/ecosystem-map.md).
3. [Landscape report](reports/landscape.md) — taxonomy, autonomy, methods, data, evaluation and research opportunities; includes the Veridien seed appraisal.
4. [Cardiac surgery](reports/cardiac.md) and [gynecologic surgery](reports/gynecology.md) — specialty evidence, datasets, investigators and translation barriers.
5. [Regulation and assurance](reports/regulation-and-assurance.md), [expanded provenance audit](reports/provenance-audit.md), and [open questions / phased plan](reports/open-questions-and-plan.md).

6. [Phase B assessment](reports/phase2-assessment.md) — substantive second-pass findings, method comparisons and remaining limits.

7. [Clinical device evidence](reports/clinical-device-evidence.md) — nine study/cohort units, regulatory links and registry-access limits.

## Structured evidence

| File | Contents |
|---|---|
| [Core source ledger](data/sources.jsonl) | S-prefixed original URLs, dates, authors, locators, support and uncertainty |
| [Ecosystem source ledger](data/ecosystem_sources.jsonl) | E-prefixed financing, corporate, institutional and device sources |
| [Readable source index](reports/sources.md) / [CSV index](data/sources.csv) | Bibliographic links, reading scope and access status |
| [Models](data/models.csv) | 42 version/task/method/evidence comparisons |
| [Datasets](data/datasets.csv) | 56 resources/corpora, counts and units, access, permission and validity limits |
| [Regulatory and standards tracker](data/regulation.csv) | 42 decisions, legal/guidance documents, standards and format references |
| [Organizations](data/institutions.csv) / [people](data/people.csv) | Dated roles, clinical/research credits, projects and uncertainties |
| [Financing](data/funding.csv) / [relationships](data/ecosystem_edges.csv) | Distinct event types, nonadditive amounts and source-backed connections |
| [Complete graph JSON](data/ecosystem_graph.json) | Reusable organizational network and source metadata |
| [Dataset relations](data/dataset_relations.csv) | 34 overlap, ancestry and component records, including the full 27-pair CAMMA split matrix |
| [Annotation audit](data/annotation_audit.csv) / [study comparisons](data/study_comparison.csv) | 19 metadata audits and 15 study/design comparisons |
| [Source relations](data/source_relations.csv) | 24 same-study/artifact or unresolved cohort relationships |
| [Device study crosswalk](data/clinical_device_studies.csv) / [selected research registries](data/research_registries.csv) | Nine device evidence units and four selected research-registry records |
| [Data dictionary](data/README.md) | Keys, missing values, dates, evidence stages and join conventions |

Organization nodes include funders, providers and research institutions; they are not all startups. Source counts are document records, not independent studies. Blank values mean unknown or unverified, never zero. Financing rounds, contributions, debt facilities, valuations and grant ceilings must not be summed indiscriminately.

## Main findings and limitations

Outcome completion is an inadequate standalone benchmark. Perception accuracy, clinical assistance, bounded automation, preclinical autonomy and whole-operation claims require different evidence. The map distinguishes existing manufacturer/provider tools from newer research demonstrations and preserves unfavorable or inconclusive results.

We read the [original X post](https://x.com/VeridienAI/status/2136269723289751916) and the [developer scorecard](https://veridienlabs.com/benchmarks/#hysterectomy). Developer labels and some settings are known. Backend versions, complete logs and simulator integration remain unverified. Important gaps include source-case independence, private training corpora, outcome linkage, non-US regulatory coverage and unresolved current legal/decision records. Phase B resolves the EU AI Act timeline discrepancy for the specified high-risk provisions through the July 2026 consolidated text. Hugo’s general-surgery FDA decision is also matched. Dataset permissions, Veridien provenance and incomplete clinical registry histories remain explicit.

[Coverage limits](audit/coverage.md), [critical-claim checks](audit/claim_checks.csv), [source corrections](audit/source-corrections.jsonl), [URL probes](audit/url_checks.jsonl), [Phase B access checks](audit/phase2-access-checks.jsonl) and [local-repo borrowing trail](audit/local-repo-leads.md) make those boundaries reviewable. Sources from SI Policy, Robotics Leadership and other local research were leads only; their public originals were checked where available.

## Validation and maintenance

See [validation results](audit/validation.md), [machine-readable results](audit/validation.json), [ecosystem checks](audit/ecosystem-validation.md) and the [SHA-256 manifest](audit/sha256-manifest.json). These validate documentary integrity, not clinical efficacy. The manifest hashes tracked project files. It cannot verify remote originals or private responses. The 29-file [first-pass snapshot](audit/phase1-snapshot/snapshot-index.json) is also checked for unchanged bytes. [Original-material policy](originals/README.md).

Run `python3 -B research/verify.py` for offline Phase C checks. Run `python3 -B -m unittest discover -s research -p 'test_surgical_expansion*.py'` for the Mini controls and `python3 -B reports/screening/later.py --test` for the 22-item sensitivity and broader 23-item reference. Optional `python3 audit/map_smoke.py` uses Playwright and Chromium.

From this canonical directory, `python3 audit/build_index.py` refreshes the source index and plain citation links; `python3 audit/build_ecosystem.py` refreshes the local graph/viewer; `python3 audit/validate.py` checks schemas, references, links and limited sensitive-content patterns, then refreshes integrity outputs. The validator uses Git to select tracked paths and reads their working files. It excludes untracked files and the manifest itself from the hashes. The receipts use the latest source access date so unchanged inputs produce identical output. After staging the reviewed files and regenerated receipts, `python3 -B audit/validate.py --check-index` verifies the receipts and compares all working bytes with the index without writing. No network access or Python packages are required by these maintenance scripts. `audit/refine_sources.py` and the Phase B addition/integration scripts preserve one-time editing history; they are not routine refresh commands and should not be rerun as a batch.

The initial reviews used public documents. Later evaluations used public teaching records, annotations, nonclinical motion traces and local model weights. The repository contains aggregate outputs. See the [research chronology](PROGRESS.md).
