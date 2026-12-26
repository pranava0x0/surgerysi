# Do fixed surgical video exclusions survive cross-validation?

**No in this simulated pooling design.** In the fixed partition, CAMMA’s recommended Cholec80 exclusions removed every mapped test-versus-development collision. If those same exclusions are reused with CholecT50’s five alternate folds, **28 of 50** held-out CholecT50 videos still occur in another source’s development pool. A fold-specific rule removes these collisions, with substantial training cost.

This is an original metadata calculation using public tables, not a claim that a published model used these combinations. The amount of score inflation, if any, is unknown. [Results CSV](../data/overlap_stress.csv) · [Code](../research/overlap.py)

## Design

1. Load only publisher split metadata at pinned revisions. Convert Cholec80 and CholecT50 IDs to the shared Endoscapes namespace. Verify partition sizes, unique membership and all 27 published intersections against the Phase B [matrix](../data/dataset_relations.csv). All matched. [S062](https://github.com/CAMMA-public/camma_dataset_overlaps) [S124](https://github.com/CAMMA-public/camma_dataset_overlaps/tree/8347b9f4cb02ebe739747903e6eada272ee9d25e/resources)
2. Keep Cholec80 and Endoscapes fixed. Vary CholecT50 between the summary split and its five alternative test folds. Follow the pinned loader’s fold order and last-five validation rule. Check identical source pools. The loader is parsed as text, never executed. [S125](https://github.com/CAMMA-public/cholect50/blob/354020eb217086a07be4b225d803c7fea7760b7a/dataloader_pth.py)
3. For each target test set, count unique videos in the union of the other two training sets. Repeat including their validation sets because tuning may use them. Deduplicate multi-source matches. For example, 12 plus 5 training overlaps with Cholec80 test yield **15** unique videos. Two recur in both sources.
4. Compare unadjusted pooling, the publisher’s fixed exclusions and a separate proposed rule. For fixed exclusions, remove CholecT50 test videos from Cholec80 train and validation, and both other development pools from Cholec80 test. Freeze those 36/7/15 Cholec80 assignments before switching folds. This stress test deliberately changes the use case.

## CholecT50 test exposure

Each cell is **training only / training plus validation** out of ten test videos. “Training only” counts every training match, even if also in validation elsewhere.

| Partition | Unadjusted | Fixed exclusions | Fold-specific exclusion | CholecT50 train retained by new rule |
|---|---:|---:|---:|---:|
| Publisher summary | 4 / 5 | 0 / 0 | 0 / 0 | 19 of 35 |
| Fold 1 | 5 / 6 | 3 / 4 | 0 / 0 | 17 of 35 |
| Fold 2 | 7 / 9 | 6 / 8 | 0 / 0 | 17 of 35 |
| Fold 3 | 6 / 7 | 5 / 6 | 0 / 0 | 18 of 35 |
| Fold 4 | 5 / 6 | 5 / 5 | 0 / 0 | 18 of 35 |
| Fold 5 | 4 / 5 | 4 / 5 | 0 / 0 | 19 of 35 |
| Five folds only | **27 / 33** | **23 / 28** | **0 / 0** | 17–19 per fold |

The five CholecT50 test sets partition its videos. Do not add the separate summary split. Cholec80 and Endoscapes test sets repeat across folds, so their counts cannot be summed across folds. In fold 2, a post hoc exclusion of exposed CholecT50 test videos would leave just **two**. Preserve the test population where possible.

## Fix and cost

Within **each** fold, reserve the union of all tests. Remove those videos from all development roles. Next reserve the remaining validation union and remove it from training. Same-role repeats remain and require grouped weighting. The rule keeps all three original tests. Across the five folds it retains 32–34 of 40 Cholec80 training videos, 17–19 of 35 CholecT50 and 114–115 of 120 Endoscapes. Validation also shrinks. It may change class coverage, difficulty and site balance. It is one conservative rule, not an optimal partition.

**Preferred first experiment if CholecT50 is the only outcome.** I tested a fourth design, t50_only. Keep its original 35 training, five validation and ten test videos per fold. Use only auxiliary training sets, after removing all matches to CholecT50 validation or test. Across five folds the auxiliary sets retain 32–34 of 40 Cholec80 and 118–120 of 120 Endoscapes training videos. There are zero mapped target collisions. The price is giving up performance claims on the other two tests. Their zero validation and test counts mean deliberate exclusion.

For equal-priority tasks, compare against a group-stratified redesign and a size-matched random thinning control. Audit pretraining separately. Reset weights and tuning for each fold. A shared checkpoint exposed to any held-out video can defeat the split.

**Next falsifiable experiment.** With permission, compare a frozen architecture under naive, size-matched and disjoint training. Use identical test cases and seeds, predeclare the task metric and report per-class support, case-level paired change and uncertainty. If the effect vanishes under size matching, do not attribute it to memorization. Unknown patient, operator, site and pretraining links remain unknown even at zero mapped overlap. All calculations here use video IDs only.

## Reproduce

Run from the repository root with Python 3.9 or newer. The first command checks the saved results and synthetic fixtures offline. The next two fetch pinned public metadata and compare the entire output without replacing the snapshot.

~~~sh
python3 research/verify.py
python3 research/overlap.py > /tmp/surgerysi-overlap.csv
diff -u data/overlap_stress.csv /tmp/surgerysi-overlap.csv
~~~
