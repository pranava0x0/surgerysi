# AF1 · Which part of a pump cycle survives a narrow view?

AISurgery · 27 Dec 2026 UTC · [Cardiothoracic → Adult heart](https://pranava0x0.github.io/surgerysi/#cardiothoracic) · [Plan](aortic-phase-plan.md) · [Development](aortic-phase-development.json) · [Held-out features](aortic-phase-input.json) · [Receipt](aortic-phase-receipt.json) · [Reader](../research/aortic_phase.py) · [Tests](../research/test_aortic_phase.py)

**The primary test failed.** The narrow two-component view classified 4/8 measurements on the small root and 5/8 on the large one. The full field scored 5/8 and 8/8 respectively. A separate stress test on a root without sinuses passed at 7/8 and 8/8. All are physical bench observations from a single study.

**An aggregate tie hides different errors.** The full field and a speed-only control each classified 21 of 24 held-out measurements correctly. All three full-field errors occurred late in the small root. Speed missed once on each geometry. A richer representation did not earn a consistent advantage here. This benchmark tests two discrete pump offsets, without tracking leaflets, predicting valve events, training a network or measuring clinical performance.

## Reference and permissions

- **AF1-A** · David Hasler and Dominik Obrist, [Zenodo 1163562](https://zenodo.org/records/1163562), 31 Jan 2018. The public record lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and four geometry archives. We checked the deposit description, rights, file sizes and listed MD5s before selecting ranges. The features and numerical decisions are our transformations of their particle image velocimetry data under CC BY 4.0. No source arrays, images, human observations or videos retained.
- **AF1-B** · [Hasler and Obrist, PLOS ONE 2018](https://doi.org/10.1371/journal.pone.0194384), Data Availability, experimental setup, aortic root model, flow measurements and Fig 8 caption. Selected publisher text checked 27 Dec 2026 UTC. Four silicone roots surround a bioprosthetic valve in a fluid loop. The small and large geometries vary dimensions relative to the medium design, retaining the annulus radius. NS omits the sinuses of Valsalva. SOV denotes the archive's measurement region, including in NS. The study acquired the ascending aorta and sinus regions sequentially. We used only the latter.
- **Why the labels are usable.** Cameras measure particle motion. The authors report a separate pump trigger for the acquisitions. The archive's t012 and t027 directories identify 120 and 270 ms after the reference trigger. The physical labels come from the acquisition protocol, independent of the features we compute. We cannot verify individual trigger records, exact jitter or a shared pulse across files. The paper describes 13 instants through 0.36 s. The deposit description extends to 0.39 s, while the four SOV directory listings end at t036. Both selected offsets occur in every archive. The deposit lists 4.8 L/min and the paper 4.9 L/min. Neither value enters scoring.

## Frozen comparison

Before scoring we checked the schema on one medium-root development array. The local plan and reader used indices 1, 6, 11 and 16 from each offset. Each is one instantaneous field. Four repeats per offset came from each root. Medium supplied eight fields for the templates. Small, large and no-sinus supplied eight each for evaluation. No missing or replaced members, no identical array digests. This is a geometry holdout under a shared apparatus and published protocol. There is no external timestamp, isolated evaluator or independent laboratory replication.

The first development pass stopped on identical measurement-support templates. Before any evaluation fields were read, we changed that stop to retain the collapsed reader and count every tied decision as withheld, as specified in the plan. The development artifact was then locked at SHA-256 `39516dfe5df30bf1e471679637caa1837af744b9e23229598db0e1dc45829f2c`. No reader or rule changed after evaluation.

Each field contains XYZ coordinates and three signed velocity components U,V,W. Divide Y and Z into thirds over the full rectangular grid. For each of nine regions average complete finite vectors, retaining measured zeros and encoding empty regions as zero vectors. Full width uses all X. Narrow uses the middle fifth of the grid extent in X. The two-component views keep V and W. These views are computed restrictions of volumetric observations, with no additional camera capture. The grid is normalized separately per field. Corresponding bins need not contain homologous flow structures.

Normalize the concatenated features to unit length, average within each development class, normalize again and choose the class with higher dot product. This preserves relative differences in magnitude across bins. The scalar speed control compares the mean vector **length** across individual valid nodes to its two development averages. Pooled direction instead averages vectors before normalizing. Withhold zero inputs or gaps ≤10⁻⁹. All geometric descriptions, indices and times stay outside the decision function.

## Counts and checks

Each entry gives correct early / correct late out of four each. All uncredited observations were wrong except for support, which withheld all 24. The last column shows the range of correct counts after leaving out one test geometry at a time.

| Evidence | Small | Large | No sinuses | Correct / 24 | Range / 16 |
|---|---:|---:|---:|---:|---:|
| Full width, three components | 4 / 1 | 4 / 4 | 4 / 4 | 21 | 13–16 |
| Full width, two components | 4 / 0 | 3 / 4 | 4 / 3 | 18 | 11–14 |
| Narrow, three components | 4 / 1 | 2 / 4 | 4 / 3 | 18 | 11–13 |
| Narrow, two components | 4 / 0 | 1 / 4 | 4 / 3 | 16 | 9–12 |
| Pooled direction | 3 / 1 | 3 / 4 | 3 / 4 | 18 | 11–14 |
| Mean speed | 4 / 3 | 3 / 4 | 3 / 4 | 21 | 14–14 |
| Valid fraction per bin | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 |
| Narrow two-component test view turned 180° | 4 / 1 | 1 / 3 | 4 / 4 | 17 | 9–13 |
| Always early | 4 / 0 | 4 / 0 | 4 / 0 | 12 | 8 |

The gate required at least 7/8 for both full and narrow two-component comparison readers, a difference of at most one correct and both above support in each sinus-bearing test root. The support condition is weak because the medium reference masks did not distinguish phases. On S, L and NS respectively, both readers were correct 4, 5 and 7 times. Only full was correct 1, 3 and 1 times. Only narrow was correct zero times. Both missed 3, 0 and 0. The receipt gives signed class margins, per-measurement decisions, swapped-label checks and leave-one-root totals. Positive rescaling of directional vectors preserved all calls. Reversing the reference labels reversed all calls except ties.

**Where information was lost.** In the large root, dropping U alone cost one correct response, restricting width alone cost two and doing both cost three relative to full. The small root already missed three late fields with all components. Its highest Z third had no valid vectors, also true of NS, whereas M and L populated all nine bins. The empty bins, view orientation, flow amplitude, actual geometry and measurement coverage vary together. Turning the narrow view improved the pooled count by one. These results cannot isolate a causal anatomical effect or show that the correct spatial orientation was necessary.

| Root | Valid nodes per field | Narrow valid nodes | Empty bins per field |
|---|---:|---:|---:|
| M | 20,571 | 4,915 | 0 |
| S | 14,972 | 3,790 | 3 |
| L | 28,082 | 6,033 | 0 |
| NS | 14,612 | 3,414 | 3 |

A single decision changes a phase-specific fraction by 25 percentage points. Nodes and repeated captures are correlated. We report the fixed census and omission ranges rather than sampling intervals. A discriminating follow-up would hold out an independent apparatus with externally registered geometry, matched spatial support and repeated pump offsets at different speeds. Compare the same frozen readers within speed-matched strata. This would test whether spatial direction adds information once the speed cue is controlled.

## Reproduction

Python standard library. Offline replay recomputes templates and all decisions from derived features. Online replay reads 16,487,848 response-body bytes in 36 public ranges, including central directories and local header allowances. No full ZIP is downloaded. File names preserve the publisher’s spelling. The two input artifacts pin archive metadata, directory hashes, member paths, byte ranges, SHA-256 for compressed ranges and decoded arrays, grid sizes, valid counts and derived features. Full-archive MD5 values are publisher metadata only. The reader requires HTTP 206 with matching Content-Range, checks local headers against the directory, bounds decompression and verifies CRC before parsing numeric arrays without pickle. The development rerun and preliminary metadata checks are additional to a single replay.

```sh
python3 -B research/aortic_phase.py
python3 -B -m unittest discover -s research -p 'test_aortic_phase.py'
python3 -B research/aortic_phase.py --source
```
