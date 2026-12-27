# BF1 · Can one shape multiplier explain the bladder phantom measurements?

AISurgery · 27 Dec 2026 UTC · [Urogynecology → Continence](https://pranava0x0.github.io/surgerysi/#urogynecology) · [Design](bladder-factor-plan.md) · [Table input](bladder-factor-input.csv) · [Numerical receipt](bladder-factor-receipt.json) · [Verifier](../research/bladder_factor.py) · [Controls](../research/test_bladder_factor.py)

**No, under a fixed-input replay.** The reported volumes cannot all come from one shared set of dimensions per target multiplied by a different constant per row. Even if we let every row have any positive multiplier, we need an additional **2.0211%** of relative tolerance beyond rounding to fit all 15 entries. This is a compatibility bound on summaries. It cannot establish which scans were used, where differences arose or how accurately the AI measured individual images.

## What the source supplies

**BF1-A** · Cho, Song, Jang and Yoo, [Bioengineering 10(5), 525](https://doi.org/10.3390/bioengineering10050525), 26 Apr 2023. Selected sections checked in the [publisher article](https://www.mdpi.com/2306-5354/10/5/525) and [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10215791/fullTextXML). Equation (1) on p. 5 and Table 2 on p. 8 also checked visually in the [publisher PDF](https://mdpi-res.com/d_attachment/bioengineering/bioengineering-10-00525/article_deploy/bioengineering-10-00525.pdf). All are versions of one study. Our input transcribes the coefficient and three volume columns from Table 2, simplifying the headers to target mL, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The article's Data Availability Statement requires a request for underlying data. None requested or used. No participant observations, images, model weights or raw repeats.

The study evaluates a compact classification and segmentation network on tissue-mimicking bladder phantoms. Its volume calculation uses depth from the sagittal view and height and width from the transverse view. The paper describes random image splits and later reports separately acquired images for the integrated test. It uses the US-16 phantom type in both the dataset description and integrated evaluation. A new physical unit, separate operators and independent geometry are unverified. This is adjacent nonoperative bladder measurement evidence for the continence view. It cannot evaluate pelvic surgery.

Section 3.2 reports 30 separately acquired images and five measurements per phantom. Table 2 gives one volume per row and target. Whether the rows used the exact same acquisitions, axis values, rounding pipeline and reduction across repeats is unresolved. Do not count the 15 entries as independent scans. Methods gives 0.7 as an example for unknown shape. We use the table's 0.72. The equation approximates volume. Our test asks a stricter question about exact multiplication on unchanged inputs, which the authors did not promise.

## Why the comparison works

If a pipeline uses exactly the same three dimensions for each target every time, its outputs have form **row multiplier × target product**. The multiplier cancels in the ratio between two targets. The target product can be arbitrary and need not equal the nominal volume. A different view scale shared by all rows for a given target is already absorbed into this product. Reusing the same repeats and taking their arithmetic mean would also preserve this property.

For the 150 and 300 mL targets, the Unknown row gives 317.34 / 157.45 = **2.0155**. The Cuboid row gives 402.86 / 184.34 = **2.1854**. Applying the first ratio to 184.34 would predict **371.54 mL**. The guide shows the most different row for each selection to make the contrast visible. The calculation below uses every entry.

| Constraint | Minimum additional tolerance | With ±0.05 mL rounding | Range dropping one row | Range dropping one target |
|---|---:|---:|---:|---:|
| Published coefficients fixed | 2.7112% | 2.6847% | 1.7966–2.7112% | 2.4207–2.7112% |
| Any positive multiplier per row | 2.0211% | 2.0015% | 1.0354–2.0211% | 1.4572–2.0211% |

For the fixed case, Unknown and Cuboid at 150 mL set the bound. For the free case, the four entries in the example set it. Unknown coefficient precision alone cannot explain the result. The conclusion persists after removing any one row or target. We cannot separate variation in acquisition, dimensions, software, averaging or reporting. No inference of an error by the authors follows.

**Separate accuracy check.** Against the known nominal labels, 5 of 15 table entries fall within ±6%, including all three for 0.72 and two for 0.66. None straddles the boundary under rounding. This is compatible with the paper's conditional summary. These coefficient choices share targets. The count is neither an accuracy rate over independent trials nor a recommendation for choosing a coefficient.

## Exact calculation and controls

For each volume x, let L and U be x ±0.005 mL. Seek a fit in [(1−d)L, (1+d)U] with the smallest common nonnegative d. This is an allowance around printed intervals, distinct from error against the nominal label.

1. With fixed coefficient c, intersect [(1−d)L/c, (1+d)U/c] across rows for each target. The tightest lower-to-upper ratio at zero slack is 2802521/2654568.
2. With free coefficients, for each row and each ordered target pair a,b require base(b) / base(a) ≥ L(b)/U(a) × (1−d)/(1+d). This exactly encodes pairwise overlap of the allowed row-multiplier intervals. Intervals on a line have a common point if every pair overlaps.
3. Multiplying around any directed cycle cancels the bases. The product must be at most one. This suffices because, in the absence of an expanding cycle, maximum path products from a unit source give feasible bases. There are only two- and three-target simple cycles. For the binding pair the unrelaxed product is 2537100219/2340038561. If R is the largest geometric mean over cycles, minimum d is (R−1)/(R+1). The fixed case uses the largest ratio directly.
4. The verifier compares rationals exactly and rounds the optimum up by less than 10⁻¹² to construct a feasible rational witness. The tests also check bounds on either side using an independent log-space formulation with row and column nodes.

**Omission diagnostic.** At printed precision, dropping fewer than 12 cells with fixed coefficients or eight cells with free coefficients never works. The exhaustive search found 125 and 2,025 minimal omission sets respectively. With free coefficients every one of the 30 four-cell and 60 six-cell simple loops fails the alternating-product check. Without a loop at most seven entries can connect five rows and three targets. This is a stress test of the unchanged-input assumption. We retain every original value.

The controls accept a rounded common-product table and reject a single large perturbation. They cover exact boundary contact, permutations, changes of units, and an example where every two-target check passes but a three-target cycle fails. The plan was hashed locally after seeing the table, before computation. No independent timestamp, holdout, confidence interval or population estimate is implied.

**Decisive follow-up.** A future authorized phantom benchmark should publish a repeat key and paired sagittal and transverse acquisition IDs, axis triples before rounding, coefficients and the aggregation rule. Replay all coefficients on each frozen triple and compare with independently reacquired views in a separate arm. A discrepancy persisting on fixed inputs points toward processing or reporting. Variation confined to reacquisition would be consistent with changing inputs. Reserve whole replica geometries for any learned comparison.

## Replay

Python standard library. The first two commands are offline. The optional third reads only the public article XML into memory and verifies the digest, DOI, license and all table fields. If the XML changes, review it before accepting a new hash.

```sh
python3 -B research/bladder_factor.py
python3 -B -m unittest discover -s research -p 'test_bladder_factor.py'
python3 -B research/bladder_factor.py --source
```

Accessed 27 Dec 2026 UTC. XML SHA-256 `85efcf24c59b063928f8cc1304aa1dd0bcd56a1a9ffb0d086f333f4be79b2a68` (77,637 bytes). PDF SHA-256 `6c11ee96c53d37e319f6ee851bdb29625380946008b9df0302103de3e4d507b8` (6,060,001 bytes). Source documents were processed in memory.
