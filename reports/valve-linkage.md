# VL1 · Can a sampling clock identify a mitral phantom setting?

AISurgery · 27 Dec 2026 UTC · [Interactive pairings in Cardiothoracic](https://pranava0x0.github.io/surgerysi/#cardiothoracic) · [Plan](valve-linkage-plan.md) · [Input](valve-linkage-input.csv) · [Receipt](valve-linkage-receipt.json) · [Reader](../research/valve_linkage.py) · [Controls](../research/test_valve_linkage.py)

**The ordered-flow test failed.** Given five 4D flow records and six possible 2D partners, the minimum-cost one-to-one rule recovered two settings. It paired a query to the very setting with no released 4D flow series. Sorting away the time order recovered two as well. A reader with only an estimate of cycle length recovered three and withheld two.

This is a physical-bench data linkage test. A matching algorithm can earn credit from acquisition timing even when it sees no measured flow. That matters for AI evaluation when a benchmark pairs records across modalities or uses one acquisition as a reference for another. A successful match here means the two worksheet labels agree. No human records, optical footage, clinical inferences or learned predictions enter the experiment.

## What constitutes a label?

- **VL1-A** · [Christierson, Frieberg, Lala, Töger, Liuba, Revstedt, Isaksson and Hakacova, Lund University, Zenodo v1](https://zenodo.org/records/10117609), 13 Nov 2023, DOI 10.5281/zenodo.10117609. Public [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The record, rights and [data description](https://zenodo.org/records/10117609/files/Data%20description.pdf?download=1) establish a deformable left-heart phantom and separate 2D and 4D phase-contrast MRI workbooks. Previously catalogued as [ME1-C3](motion-evidence.md). Here we use numerical flow series for the first time. The CSV is our resampling and timing transformation of their work under CC BY 4.0. Attribution does not imply endorsement.
- **VL1-B** · [Same team, 23 May 2024](https://doi.org/10.1007/s13239-024-00732-3), selected text verified via [Europe PMC full-text XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11582118/fullTextXML) after publisher access failed. See Magnetic Resonance Imaging, Investigated Flow Cases and MRI Measurements. Letter labels describe valve stiffness, numbers nominal output in L/min. The authors discuss six cases and similar velocity behavior across both methods. The released 4D **flow** workbook explicitly marks Soft-4.4 unavailable in A1. The paper’s [MRI Measurements section](https://pmc.ncbi.nlm.nih.gov/articles/PMC11582118/#Sec17) explains that the soft valve prolapsed at 4.4 L/min and the team omitted 4D PC-MRI to avoid damaging it. This does not establish the availability of other measurements elsewhere. The paper also notes a plane difference at the apex. The source family supplies one experiment, with no external replication.

These publisher-assigned settings are independent of our costs. Their support ends at condition identity. The papers and sheets do not provide a verified same-cycle pairing, independent adjudication or ground truth about the actual waveform. The missing label was known before scoring. We did not remove its 2D candidate. Six settings on a shared apparatus cannot support independent population estimates.

## Locked comparison

After checking structure, case names, clocks, adjacent opening summaries and the missing cell, we hashed the plan locally before inspecting flow values and scoring. The hash verifies content only. This is an exploratory census of the eligible release, with no development fit, unseen partition or independent timestamp. The clock control was motivated by the observed time grids.

For each sheet take the time and **total flow** fields A/B, F/G and K/L for apex, atrium and aortic valve. There are 630 2D and 600 4D flow samples across 33 plane series. We use 40 equal cycle fractions with periodic linear interpolation by index from 35 or 40 observations. Round the derived inputs to ten decimal places. The origin, sign and cycle equivalence assumptions can fail. This design does not use time to interpolate irregular samples or fit a lag.

The pairing cost is the root mean squared difference across all included samples. Ordered flow keeps mL/s, sorted flow sorts each plane separately, standardized flow centers each plane and divides by its population standard deviation. Clock uses only last timestamp × sample count / (sample count − 1) in milliseconds per plane. A nearest match may reuse candidates. Global matching minimizes the sum across all five queries, without reuse. If optima within 1e−9 disagree on a link we withhold it. The output-given diagnostic supplies the numeric suffix, making Medium-5.4 automatic. No other comparison uses the labels to constrain search.

| Reader | Nearest exact / 5 | Global correct / wrong / withheld | Unused 2D setting | Output given exact / 5 | Global exact dropping apex / atrium / aortic |
|---|---:|---:|---|---:|---:|
| Ordered | 1 | 2 / 3 / 0 | Medium-5.4 | 2 | 0 / 2 / 1 |
| Sorted | 1 | 2 / 3 / 0 | Medium-4.4 | 4 | 2 / 1 / 2 |
| Clock | 4 | 3 / 0 / 2 | Medium-4.4 | 3 | 3 / 3 / 3 |
| Standardized | 0 | 0 / 5 / 0 | Medium-4.4 | 3 | 0 / 0 / 0 |

- **Why the time shortcut works here.** The two low-output queries have estimated durations of 971.28 and 970.26 ms, close to the matching 971 and 970 ms. The two 4.4 queries have identical 1006.15 ms estimates. Nearest sends both to Hard-4.4, earning one of those two by reuse. The two optimal global solutions exchange Soft-4.4 and Hard-4.4 between those queries. Both consume the decoy. Withholding ambiguous links can still leave a certain but wrong omission.
- **Controls.** All four readers recovered the five 2D self-matches and correct omission. Reordering queries and candidates preserved the result. Of 720 equally weighted injections, 146 reach at least two correct. Of 12 output-compatible injections, nine reach at least two. These are counts under specified random assignment rules, not sampling intervals or tests of generalization. The receipt gives all pair costs, assignments and counts. Even the three correct clock links occur on correlated settings. The primary gate required 5/5, the right unused record and a strict advantage over clock and sorted.
- **Exploratory polarity check.** After inspecting signed ranges we noticed large atrial excursions in opposite directions. Outside the lock, flipping the sign of each 4D plane in every combination gives 2, 0, 4, 1, 0, 0, 3, 0 correct in +++, ++−, +−+, +−−, −++, −+−, −−+, −−− order. Reversing the atrial sign alone still consumes the decoy. The study does not establish the correct coordinate convention. No polarity chosen by these scores should be carried forward as a validated correction.

**Next falsification.** Obtain a second authorized bench release with independent run IDs, documented plane normals, external pump settings and repeated settings under different clocks. Cross clocks with settings, hold out entire runs and insert a known missing counterpart. Freeze orientations from the acquisition metadata. Compare ordered flow against the same timing and sorting controls under clock-matched distractors. Score wrong omissions separately from disputed links. A repeated advantage only when clocks differ would implicate acquisition cues.

## Replay and provenance

Checked 27 Dec 2026 UTC. Both source files matched Zenodo MD5 values. No workbooks, media or paper copies retained. The online check fetches only the two workbooks in memory, verifies SHA-256 before parsing and compares the derived CSV and numerical receipt byte for byte. The offline check requires only Python 3.9+ standard library. Source replay tested with openpyxl 3.1.5. The adjacent opening workbooks examined for feasibility have no role in the computation.

| Object | SHA-256 |
|---|---|
| [2D workbook](https://zenodo.org/records/10117609/files/MRI_2D-PC_flow.xlsx?download=1) · 41,774 bytes | `ab176c29f1cf033a9f551376937687e3e1a6f6cd4cecfc01ca12d701eac96dbd` |
| [4D workbook](https://zenodo.org/records/10117609/files/MRI_4D-PC_flow.xlsx?download=1) · 34,850 bytes | `e62df846bace4b5112de365adcb1b58115768de92744c7ee441c7b3f499ff640` |
| Data description PDF | `5d0c7c44930f1bc92762dc564850cdad7cca83a32270aedc6a849877aff8b8f3` |
| Europe PMC XML at access | `1ae0930e92a063dfabd23c3b23e8666530f2618deb7cf521fe4766235341351e` |

```sh
python3 -B research/valve_linkage.py
python3 -B -m unittest discover -s research -p 'test_valve_linkage.py'
python3 -B research/valve_linkage.py --source
```
