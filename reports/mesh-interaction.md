# MX1 · Can three physical mesh tests predict the fourth?

AISurgery · 27 Dec 2026 ET · [Prolapse guide](https://pranava0x0.github.io/surgerysi/#urogynecology/prolapse) · [Plan](mesh-interaction-plan.md) · [Calibration](mesh-interaction-development.json) · [Held-out measurements](mesh-interaction-input.json) · [Scores](mesh-interaction-receipt.json)

**The calibrated three-input rule missed by more than the one-input rule on all four prolapse meshes.** Its mean absolute error was 11.098 N/mm versus 2.646 N/mm. Reassigning the embedding ratios to different products improved the three-input score in 22 of 23 permutations. This is a failure of a fixed prediction rule on a physical bench.

## Physical evidence and scope

**MX1-A** · M. M. Maurer, B. Röhrnbauer, A. Feola, J. Deprest and E. Mazza, [Materials 8, 2794–2808, published 22 May 2015](https://doi.org/10.3390/ma8052794). [Publisher HTML](https://www.mdpi.com/1996-1944/8/5/2794), selected Methods, Results, Tables 1–3 and rights notice, checked 27 Dec 2026. The authors describe group differences and substantial variation among pelvic organ prolapse (POP) meshes. The held-out prediction and assignment tests here are our analyses. This apparatus is separate from the earlier mitral and flow studies.

**MX1-A1** · Same work, [publisher PDF, printed p. 2800](https://mdpi-res.com/d_attachment/materials/materials-08-02794/article_deploy/materials-08-02794.pdf#page=7) and [Europe PMC article XML, PMC5455575](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5455575/fullTextXML). These are three presentations of one experiment. Direct PDF retrieval returned 403. Indexed PDF table text matched the publisher HTML for all 45 selected cells. We inspected the rendered HTML table extracts visually and separately reproduced both partitions from the XML. One XML replay fetched 94,227 bytes with a 95,000-byte cap and SHA-256 `28bc97d5b7d7159d114ac0388876c4a013ebb193c2d065242812aee1b63559fb`. One repeat request timed out before a successful replay. No source images, full paper or raw tests archived.

The article and our selected, rearranged measurements and derived comparisons are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution does not imply endorsement. Product codes follow Tables 2 and 3, including Restorelle in full. Classification follows the authors' 2015 groupings. No inference about current availability, regulatory status or implant choice.

## How to read the four measurements

The study used the same tensile machine for both modes. Optical local strain and force per original width underlie the published secant stiffness values at 0.035 N/mm reference membrane tension. The strip biaxial condition restricts lateral contraction. Dimensions also differ between modes. Embedding uses soft elastomer. A common stiffness unit does not make these boundaries interchangeable.

| Cycle 10 · stiffness in N/mm | Dry | Embedded |
|---|---|---|
| Uniaxial, sides free | A | B |
| Strip biaxial, sides restricted | C | D, prediction target |

D is a separate physical test configuration. It is not algebraically derived from A, B or C. The same product, machine, measurement method and published stiffer-direction selection can correlate all four. Direction selection independent of the target is unverified. Cycle 1 of the embedded restricted test (D1) shares the target loading history and forms a deliberately confounded comparator. Directly returning D is a mechanical leakage check only.

We fixed the [plan](mesh-interaction-plan.md) after reading the headers and methods, before scoring. We parsed the development table first, then locked the code, scales and all deletion refits before extracting the four test columns. Both tables appear together on the same public page. This is a local product holdout without an external timestamp, blind custodian or independent lab. Shared material families cross the split. No patient, participant or surgical video data were used.

- **Development** · All five hernia meshes in Table 3, excluding the mean. Use the median of measured D divided by each proxy. The common-ratio estimate is C × 4/7. The raw three-input estimate C × B/A assumes embedding has the same proportional effect in both modes. Its calibrated version multiplies by 55/28. Both B and D1 receive a factor of 7/5. The constant is the training median of 1.2 N/mm.
- **Test** · All four prolapse meshes in Table 2, excluding the mean. Each contributes once. The group shift also changes input support. Dry restricted stiffness ranged from 0.9 to 2.1 in development and 3.2 to 13.1 in test. No test value was used to choose a scale or threshold. Printed values have one decimal place. Exact rational arithmetic preserves comparisons on those values alone.

## The frozen test failed

All four requirements failed. The primary rule needed lower mean absolute error (MAE), at least three strict wins, three estimates between 0.8 and 1.25 times observed D inclusive, and lower MAE than at least 20 other assignments of the embedding ratio. It had **zero wins, zero in band and one worse alternative out of 23**.

| Rule | MAE N/mm | In band /4 | Worst error factor | Correct order /6 | Tied pairs |
|---|---:|---:|---:|---:|---:|
| Calibrated C × B/A | 11.098 | 0 | 16.14 | 4 | 0 |
| Calibrated C | 2.646 | 0 | 4.50 | 4 | 0 |
| Raw C × B/A | 3.379 | 3 | 8.22 | 4 | 0 |
| Calibrated B | 5.830 | 1 | 4.39 | 3 | 0 |
| Training median | 3.425 | 1 | 9.42 | 0 | 6 |
| Calibrated D1, shared history | 2.805 | 2 | 5.04 | 4 | 0 |
| D itself, leaked answer | 0 | 4 | 1 | 6 | 0 |

Worst factor takes the larger of estimate/observed and its reciprocal. Six comparisons reuse four products. They cannot be counted as six independent observations.

| Table 2 code | Measured D | Raw | Calibrated three inputs | Calibrated C | Three-input signed error |
|---|---:|---:|---:|---:|---:|
| DMPRS | 11.3 | 13.166 | 25.861 | 7.486 | +14.561 |
| PE | 3.2 | 3.785 | 7.434 | 2.343 | +4.234 |
| Restorelle | 2.5 | 2.743 | 5.388 | 1.829 | +2.888 |
| UT | 1.5 | 12.324 | 24.209 | 6.743 | +22.709 |

For UT, embedding changed the free-side measure from 4.5 to 4.7 but the restricted one from 11.8 to 1.5 N/mm. This failure of proportional transfer was present even before calibration. Three raw estimates met the factor band while the single large miss kept raw MAE above the simpler baseline. The development correction increased every error. Product-specific corrections D/(C × B/A) ranged from 0.251 to 2.971 in training and 0.122 to 0.911 in test. These observations cannot separate differences in design, orientation, constraint or measurement variability.

**Sensitivity.** MAE advantage of the primary over the simpler rule was −8.452 N/mm. Omitting each test product in turn gave −10.530 to −5.447. Refitting after omitting each development product gave −12.832 to −1.480 on the same four tests. No omission reversed the loss. There are too few independent units here for population uncertainty estimates.

## Why the shuffle result is easy to misread

Across the 23 other ratio assignments, 22 lowered MAE, one raised it and none tied. Separately shuffling C with the ratios fixed gave 10 lower and 13 higher errors, no ties. The latter changes which underlying dry measurement is paired to each target. The [receipt](mesh-interaction-receipt.json) includes both full enumerations, with 1234 denoting the original product order.

**Post-scoring diagnostic.** For ratio shuffles the smallest possible calibrated multiplier, (55/28) × min(B/A) = 1.684, already exceeds the largest measured D/C = 0.863. Thus all 96 residuals across 24 assignments and four products are positive. MAE reduces to mean prediction minus mean target. The measured term cancels when comparing assignments. The shuffle ranking depends only on how ratios pair with C. It cannot show that the wrong product contains better evidence about D. This check explains the failure without revising the frozen outcome.

A stronger follow-up would hold out an entire second lab, overlap the dry stiffness ranges across groups, fix direction before observing D, and measure independent specimens per configuration. Report absolute errors and residual signs before interpreting any assignment control. This study evaluates a material-property proxy. It provides no model, clinical or safety validation.

## Replay

From the checkout root, Python standard library only. The first two commands are offline. The third checks a bounded article download against the pinned hash before extracting cells. Changed upstream bytes stop the replay.

```sh
python3 -B research/mesh_interaction.py
python3 -B research/test_mesh_interaction.py
python3 -B research/mesh_interaction.py --source
```

[Extraction and scorer](../research/mesh_interaction.py) · [Regression tests](../research/test_mesh_interaction.py)
