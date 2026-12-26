# BE1 · Can two visible events be assigned to distinct sources?

AISurgery · 26 December 2026 · [Local plan](bilateral-events-plan.md) · [Numerical receipt](bilateral-events-receipt.json) · [Simulation and readers](../research/bilateral_events.py) · [Offline checks](../audit/bilateral_events_smoke.py)

**A gap in the view changed what a correct answer meant.** When two identical simulated ports turned continuously, tracking eliminated the fixed-screen rule’s 48 false bilateral calls in 48 repeated-source clips. When the turn was hidden, Track got the ordered identities right in 5/24 two-source clips. In four of those five, the second pulse was completely masked when the call fired. In the fifth it was attenuated. Guard withheld all 24 decisions. Guard met the pooled false-call and clear-recall gates. In obscured repeated-source clips it made 3/48 false bilateral calls, or 3/22 among the clips it answered.

This is an optical simulation motivated by a urogynecology research question. All results concern generated pixels and simple rules. There was no camera, patient data, learned model or clinical inference.

## What the human studies measured

Text and metadata rechecked on 26 December 2026. Existing source and dataset records remain intact.

* [Barba et al., 2024, full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC11024013/) (S173, D054, Introduction, Methods and Results) compared historical periods after vaginal prolapse surgery. The authors used postoperative ureteral sequelae as a marker for diagnostic false negatives. They reported injuries in 11/545 and 1/380 cases. They also flagged opening motion without a clear jet as unreliable. The periods differ in time. We could not verify side-specific event labels for either group.
* [Zhao et al., BJOG 2023, abstract and data statement](https://obgyn.onlinelibrary.wiley.com/doi/abs/10.1111/1471-0528.17363) (S174, D055) measured clinician detection of bilateral jets. They reported 97.4% and 90.8% among 117 and 119 intervention completers (p = 0.051). Supporting data are available by reasonable request. The trial did not evaluate these rules.
* [Galhotra, Mendeley Data v1](https://data.mendeley.com/datasets/pssg5tf4ws/1) (S175, D056) describes timing datapoints from 91 minimally invasive hysterectomies. The metadata does not establish continuous video with independent timestamps and physical outlet identities. A targeted search of public listings for bilateral cystoscopy jet videos and side annotations identified no qualifying open benchmark in this check. That is a limited search. No data files were downloaded or access requests made.

## Frozen comparison

The [AP1 proposal](annular-points.md) asked whether two events from the same source could be mistaken for evidence of both. Each layout crosses AA, BB, AB, BA and motion without activation with clear, rotating and obscured views. A and B follow physical ports. A started on screen left in 12/24 test layouts. All 360 test clips ran, each with 80 ticks at 4 Hz. The 28,800 rasters were streamed. Reused conditions are paired within layout.

Before rendering each clip, the simulator fixes two six-tick windows, port paths and optical masks. Activation and transmitted signal are separate. The second pulse in obscured clips starts with 2–6 ticks of zero or 30% transmission. For half the layouts, both ports also disappear for the 16-tick turn. The partial signal label means uncertain by construction. These mask labels have no independent human visibility adjudication. A green highlight and port movement occur in both windows even without activation. The highlight has lower average amplitude but can exceed a weak pulse. This shared timing makes a coincident false call possible by design.

The readers receive only initial A/B coordinates and pixels. A shared detector finds blue port centers, samples nearby green intensity and triggers after two consecutive high ticks. It needs two low ticks to reset. Development used 12 separate layouts (180 clips, 288 events). The threshold **95** maximized pooled development event F1 (280 matches, 288 calls, 288 references) before evaluation. This optimizes time overlap only and can reward highlights. No held-out tuning. No side, event schedule, mask flag or future frame enters detection.

* **Count** calls both after any two triggers. It has no identity output.
* **Screen** assigns port locations to the nearest initial arrangement.
* **Track** assigns by minimum summed distance. It withholds identity on a tied tick and retries from the last unambiguous pair after a tie or gap.
* **Guard** follows Track and permanently withholds identity after more than three missing pairs or an assignment tie. Shorter dropouts were not part of the test.

The first two triggers determine the decision. Fewer than two or a missing required identity gives an abstention. The gates use raw calls. Supported attribution additionally requires both triggers in the right windows in physical order. Even this stronger criterion can credit a coincident highlight.

## Outcomes

| Rule | False both on AA/BB, 95% interval | Clear AB/BA called both | Motion only called both | Motion only called repeat | Motion only abstained | Gates |
|---|---:|---:|---:|---:|---:|---|
| Count | 133/144 (86.11–97.22%) | 48/48 | 5/72 | 0/72 | 67/72 | Fail |
| Screen | 77/144 (47.92–58.33%) | 48/48 | 2/72 | 3/72 | 67/72 | Fail |
| Track | 13/144 (4.86–13.19%) | 48/48 | 3/72 | 2/72 | 67/72 | Fail |
| Guard | 3/144 (0–4.17%) | 48/48 | 2/72 | 2/72 | 68/72 | Pass |

Gates were ≤5% false bilateral across all repeated-source clips and ≥80% recall on clear bilateral clips. Clear recall bootstrap intervals are all 100–100%. Guard’s pooled 3/144 (2.08%) includes 26 abstentions, all in the obscured condition. In that condition the same three false calls amount to **3/48 (6.25%)** across repeated-source clips and **3/22 (13.64%)** among answered clips. These subgroup rates are descriptive.

The shared detector produced **41 false triggers in 36/72 motion-only clips** (13, 14 and 14 triggers by clear, turn and obscured view). Guard issued two bilateral and two repeat decisions on those 72 clips. A clip-level abstention can still contain a false trigger.

### One decision per clip

Each cell below gives **both / repeat / abstain**. Each triple sums to 48. On AB/BA the last two numbers together are missed bilateral calls. For the identity readers the AB/BA both counts also met the ordered timing criterion in this run. Coverage is the sum of the first two counts divided by 48.

| View and truth | Count | Screen | Track | Guard |
|---|---:|---:|---:|---:|
| Clear AA/BB | 48 / 0 / 0 | 0 / 48 / 0 | 0 / 48 / 0 | 0 / 48 / 0 |
| Clear AB/BA | 48 / 0 / 0 | 48 / 0 / 0 | 48 / 0 / 0 | 48 / 0 / 0 |
| Turn AA/BB | 48 / 0 / 0 | 48 / 0 / 0 | 0 / 48 / 0 | 0 / 48 / 0 |
| Turn AB/BA | 48 / 0 / 0 | 0 / 48 / 0 | 48 / 0 / 0 | 48 / 0 / 0 |
| Obscured AA/BB | 37 / 0 / 11 | 29 / 8 / 11 | 13 / 24 / 11 | 3 / 19 / 26 |
| Obscured AB/BA | 37 / 0 / 11 | 8 / 29 / 11 | 24 / 13 / 11 | 19 / 3 / 26 |

Across all 288 active clips, Count, Screen and Track decided 266, Guard 236. Track and Guard agreed on the obscured subset with continuous port visibility (19/24 supported AB/BA, 3/24 false AA/BB, two abstentions in each group). With a gap, Track scored 5/24 supported AB/BA, 10/24 false AA/BB and nine abstentions in each. Guard abstained on all 48. The gap and continuous subsets use different layouts assigned by seed parity. The method comparisons within each subset are paired.

| Paired contrast | Difference in percentage points | 95% layout interval |
|---|---:|---:|
| Primary, turn AA/BB false calls, Track minus Screen | −100.00 | −100.00 to −100.00 |
| Obscured AA/BB false calls, Guard minus Track | −20.83 | −33.33 to −8.33 |
| Obscured AB/BA supported recall, Guard minus Track | −10.42 | −18.75 to −4.17 |

All rotations span 105–180°. The symmetric layout and turns beyond 90° make the screen failure predictable. The narrow blue markers remain easy to segment. The 5,000 bootstrap draws resample whole layouts together across readers, conditional on the fitted threshold. A degenerate interval describes uniform results in these 24 layouts. It cannot establish certainty elsewhere.

### Event identity and delay

Across 576 latent activations there were 554 first in-window triggers, 22 missed events and no extra triggers in active clips. The two windows contain 480 fully visible events (480 matched), 80 partly visible (64), eight uncertain throughout (two) and eight fully hidden (eight). At trigger time, 514 matches occurred under full transmission, 12 under attenuation and 28 under complete signal masking. Hidden matches are a warning about the scoring rule.

| Rule | Correct / wrong / withheld among 554 matches | Ordered AB/BA / 144 | Mean delay in successful AB/BA from second onset |
|---|---:|---:|---:|
| Screen | 400 / 154 / 0 | 56 | 0.250 s (56 ticks / 56 clips) |
| Track | 528 / 26 / 0 | 120 | 0.319 s (153 ticks / 120 clips) |
| Guard | 518 / 6 / 30 | 115 | 0.322 s (148 ticks / 115 clips) |

Count cannot be assigned an identity score. Delays exclude misses and abstentions and include incidental matches. In obscured AB/BA the respective delays were 0.250 s (8 successes), 0.594 s (24) and 0.684 s (19). Trigger time measures simulated time, independent of compute speed.

**Post hoc matched control.** On 14 obscured AB/BA clips with a trigger while the second signal was completely masked, every trigger also occurred at the same tick with the same labels in the corresponding motion-only clip. The [regression check](../audit/bilateral_events_smoke.py) compares the raster bytes from second onset through trigger. Seven of those calls got the second identity right for Track and three for Guard. This explains why time and identity agreement alone cannot prove visual detection. No scores were corrected or thresholds changed. A next experiment should randomize highlight timing independently, include identical counterfactuals with the pulse removed, and require evidence of visible signal before crediting a match.

## Review correction · 26 December 2026

Independent review found that the first implementation cleared Track’s reference on an assignment tie. That prevented recovery on later ticks. The corrected reader keeps the last unambiguous reference for Track. Guard alone permanently withholds identity after a tie. A [pixel regression](../audit/bilateral_events_smoke.py) first moves the pair, creates an exact tie, then presents a position where the starting map would give the wrong identity. It failed before the correction and now verifies Track’s return and Guard’s continued abstention.

An instrumented replay found zero assignment ties across 180 development and 360 evaluation clips (27,840 and 55,680 assignment checks respectively, including both screen and temporal comparisons). The plan stayed unchanged. The original receipt SHA-256 was `473d70095b3e12b9296aa8d2903577b2f160461570bdc00f15f7040d65184f4d`. Replacing only the original script digest `a7018077199a101b02f86879b90b86ede46adf085ae7ff94731768fe5f205198` in that receipt with the corrected digest reproduced the new receipt byte for byte. All numerical fields, including the development grid, threshold 95, clip records and bootstrap estimates, were unchanged.

## Reproduction

From the project root, Python 3.12.16, NumPy 2.3.5, arm64. The tests import the existing PE modules for seed checks and need their Pillow dependency.

```sh
python3 -B research/bilateral_events.py | shasum -a 256
python3 -B audit/bilateral_events_smoke.py
```

Expected SHA-256 is `26640c5918e61c6b403c4b92c3a78ba8f54714eb5614f4ceebaa005f8d5507ea`. The receipt stores the plan and executable hashes, development grid, distinct first-image hashes and all test records. Each record lists seed, pattern, view, active intervals and triggers. Intervals give zero-based start, physical source and six mask states (V, U, H). Trigger labels are Screen, Track and Guard in order, with a dash for unknown. Missing counter keys denote zero where applicable. The local run printed the plan and script hashes before development and the cutoff before scoring. Content identity is verifiable, independent timing and process isolation are not.
