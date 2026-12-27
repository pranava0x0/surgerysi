# SC1 · Would the same sling simulator patterns show up in another group?

AISurgery · 27 December 2026 UTC · [Urogynecology → Continence](https://pranava0x0.github.io/surgerysi/#urogynecology) · [Local plan](sling-clusters-plan.md) · [Aggregate input](sling-clusters-input.csv) · [Exact counts](sling-clusters-receipt.json) · [Code](../research/sling_clusters.py) · [Tests](../research/test_sling_clusters.py)

**A larger cluster count can coexist with fewer patterns shared across people.** A retropubic midurethral sling simulator study reported 25 haptic force clusters and 18 hand motion clusters among novices. In one controlled example with equal contributions, the force signal averages 3.73 clusters shared between halves of the group and the hand signal averages 7.47. Another allocation reverses that ordering. The study totals cannot tell us which ordering occurred.

Only the group sizes and cluster totals are observations from the motion study. SC1 is a mathematical sensitivity analysis using hypothetical assignments. We used no participant records, operative footage, simulator assets, individual motion traces, model training or clinical outcomes. No participant or patient was scored.

## What was measured

* **Motion evidence.** [Siff et al., Urogynecology 32(3), March 2026, pp. 217–224](https://pubmed.ncbi.nlm.nih.gov/41627304/), [DOI 10.1097/SPV.0000000000001791](https://doi.org/10.1097/SPV.0000000000001791). The abstract’s Study design and Results describe virtual reality simulation for retropubic midurethral slings, with eight board-certified urogynecologists and sixteen novice medical students. It reports cluster totals by group along with separate movement and time comparisons. We checked the abstract only. The publisher full text was unavailable in this review. We could not establish what unit received each cluster label, the number of attempts, the contributor counts per label, how clusters were selected or whether the groups used a common partition. The input CSV preserves all three pairs of counts. We do not analyze the authors’ jerk or duration results.
* **Design control.** [Siff et al., Digital 6(1), 18, 28 February 2026](https://www.mdpi.com/2673-6470/6/1/18), §§3.3, 3.5, 4.1 and Data Availability, covers a related VR and haptic usability study. The authors describe 13 experts using version 1 and 12 trainees using version 2. Of 25 participants, 19 completed four levels, five stopped after level three and one after level one. The groups had different roles and software versions. Completion and exposure can differ even in one simulator program. The article describes data access by request. We made no request. These counts supply no attempt budget for the motion study. Participant overlap and a build crosswalk are unverified, so we neither pool the cohorts nor treat them as independent replications.

Sources checked 27 December 2026 UTC. The usability article cites the motion study as reference 13. Neither reviewed source established public permission for raw trajectory reuse. This continence task concerns hand, head and force signals in a simulator. [Sacrocolpopexy phase recognition](specialty-training.md) concerns prolapse reconstruction and cannot supply labels for this test.

## Does equal headcount remove the difference?

Assume every reported cluster is occupied by at least one person and keep all labels fixed. Draw eight of the sixteen novices uniformly without replacement, keeping each person's contributions together. Each cluster has at least a 50% chance of being present because any one of its contributors has that chance. Adding these probabilities gives a lower bound on the **mean** count. No independence between clusters is required.

| Signal | Published clusters in 8 experts | Published clusters in 16 novices | Minimum possible mean in 8 novices | Minimum mean gap |
|---|---:|---:|---:|---:|
| Hand motion | 4 | 18 | 9 | +5 |
| Head motion | 3 | 17 | 8.5 | +5.5 |
| Haptic force | 6 | 25 | 12.5 | +6.5 |

All three lower bounds exceed the expert totals. This answers a narrow counting question. Any particular draw can differ from its expectation. Fitting clusters again after sampling could change the number and meaning of the labels. A larger original group could itself change the partition. The bound cannot rule out sample size, repeated exposure, software version or measurement differences as explanations for the original findings. If the totals count model components without assignable observations, the calculation does not apply.

## Do patterns recur across people?

Split the sixteen novice slots into disjoint halves of eight. Count a label once when both halves contain it. There are 12,870 ways to select one half, or **6,435 unordered splits**. For any split the two occupied counts sum to the original total plus the shared count. A label held by just one person adds to the original total but can never cross the split.

The missing quantity is the number of distinct people contributing to each cluster. To see how much this matters, give each slot exactly two distinct labels per signal, the smallest uniform budget that can cover 25 labels. This sets 32 memberships. It does not specify attempts. Assign every label at least once, then either concentrate extra memberships in as few labels as possible or spread them evenly. Repeat with three labels per slot (48 memberships). Both are hypothetical controls. The published aggregates were known when we chose this test.

| Signal | Shared mean at 2 each, concentrated | Shared mean at 2 each, spread | Shared mean at 3 each, concentrated | Shared mean at 3 each, spread |
|---|---:|---:|---:|---:|
| Hand motion | 1 | 7.4667 | 2 | 12.8 |
| Head motion | 1 | 8 | 2.5333 | 12.8 |
| Haptic force | 0.9998 | 3.7333 | 2 | 12.2667 |

For hand motion at two each, one cluster can have 15 contributors and the remaining 17 only one apiece. The shared count is then exactly one in every split. Alternatively, 14 clusters can have two contributors each and four can have just one. Each two-person label has an 8/15 chance of crossing the split. The mean is 112/15. Both assignments obey the same totals and equal per-person budget.

For force, the concentrated two-label example has one cluster with eight contributors and 24 singletons. Exactly one split keeps all eight together. Its shared mean is 6,434/6,435. Spreading memberships instead yields 56/15. This exceeds the concentrated hand result but falls below the spread hand result. **The cross-signal ordering is unresolved.** A change in the assumed contribution budget also changes the bounds substantially.

### Exact checks and limits

For a label supported by d people, the probability it crosses is 1 − 2 × C(16 − d, 8) / C(16, 8), where C counts subsets and is zero when fewer than eight slots remain. The two excluded events put all contributors on one side or the other. Summing across labels gives the exact mean. The script assigns each label to consecutive slots around a cycle, then enumerates every split and checks agreement with that formula. Each label occupies at most 16 slots, so the cycle never assigns a label twice to the same slot. All twelve scenario histograms and exact rational means are in the receipt.

A separate integer optimization in the tests checks both endpoints over all feasible support totals. For each label it tries 1 through 16 contributors and retains the smallest and largest possible sum of crossing counts at each membership total. The cyclic assignments attain both bounds. The mean bounds are sharp under the stated budgets. The individual histograms describe the particular constructions and need not be unique. Unique labels give zero crossings, a ubiquitous label always crosses, and repeating an observation from the same slot has no effect.

The splits reuse the same slots and are highly dependent. They provide no sampling confidence interval, model accuracy, independent holdout, test of participant expertise or evidence of clinical transfer. A simulator signal can also vary with hardware and task conditions. None of these counts establishes video visibility.

## What evidence would resolve the question?

For each signal, a custodian could publish a disclosure-reviewed histogram giving the number of clusters supported by exactly d distinct participants. That aggregate alone would identify the fixed-label mean without releasing trajectories. It would still leave co-occurrence and out-of-sample recurrence unknown.

For a separate validation, freeze signal preprocessing, cluster fitting and the rule for rejecting unfamiliar patterns on development participants. Keep all sessions of each participant together. Reserve independent participants within a common simulator build and task level, then test a different build separately. Match exposure using the same number of complete attempts per person and report exclusions and incomplete sessions. Compare a duration-only baseline, hand motion alone, and hand motion plus force against a control that permutes force across participants within build and level. Score recurrence on untouched people, report rejection coverage and use participant-level resampling. A force advantage that persists after breaking its pairing would weaken a claim that the paired force signal adds information. No authorized independent sample was available here.

## Replay

From the repository root with Python 3.9 or later, the numerical audit and tests use only the standard library.

```sh
python3 -B research/sling_clusters.py | cmp - reports/sling-clusters-receipt.json
python3 -B -m unittest discover -s research -p 'test_sling_clusters.py'
python3 -B audit/specialty_smoke.py
```

The browser suite requires Playwright and Chromium. The receipt pins the local design, code and aggregate input. These hashes verify the files, without authenticating remote source pages or proving the time of the design decision.
