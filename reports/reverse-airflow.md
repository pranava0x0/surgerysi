# RA1 · Same bubbles, two bench mechanisms

AISurgery · 27 Dec 2026 ET · [Thoracic guide](https://pranava0x0.github.io/surgerysi/#cardiothoracic/thorax) · [Plan](reverse-airflow-plan.md) · [Extract](reverse-airflow-input.json) · [Full results](reverse-airflow-receipt.json)

**Duration matched 10/11 single-label rows, yet failed the full test.** It picked one mechanism for a row marked with two. A shortcut using only printed table position produced exactly the same calls. Changing the unit of averaging flipped the comparison between the two physical signals.

## Source and permissions

**RA1-A** · Alberto Antonicelli, Fabrizio Monaco, Angelo Carretta, Bryan M. Burt, Joshua R. Sonett and Giulia Veronesi, [Journal of Clinical Medicine 11(18), 5311](https://doi.org/10.3390/jcm11185311), published 9 September 2022. Checked 27 December 2026 ET. [Publisher article](https://www.mdpi.com/2077-0383/11/18/5311), selected Methods, Results §3.1, Table 3 and disclosures. The authors tested 32 chest drainage units on a physical pleural-space simulator with pumps and pressure and flow sensors. They describe five repetitions for reliability and report no external funding or conflicts. Their broader study and its conclusions are separate from this reanalysis.

**RA1-A1** · [PMC record and rights notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC9500716/) and [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9500716/fullTextXML), same article. The [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) notice was verified before retrieval. We expanded the merged cells, replaced names with group and block codes, encoded the two marks and the notch field, and derived predictions and controls. The extracted table and results are shared under the same license. No endorsement implied. No patient data, photographs, videos, raw logs or full article files retained.

A successful XML replay retrieved 144,246 bytes in memory, capped at 150,001 bytes per attempt. SHA-256 `8376bdf18bafb5c60983425330cfd3d294ba397ca22c82dc766bb138dbe9ca7b`. Some XML requests timed out. A publisher PDF attempt was unavailable and one PMC page request returned a browser check. The publisher HTML table and XML agreed. We inspected the XML table rendered locally with original row and column spans. The live adapter reproduced the frozen extract and output byte for byte. These formats represent one source.

## What is actually being classified?

On this apparatus reverse airflow could produce bubbles through emptying of the reservoir (**E**) or bending of the water surface (**B**). The table lists vacuum level in cm of water and duration in seconds for conditions permitting reverse airflow. The authors marked observed mechanisms. Table 3 does not establish that either variable was available prospectively and independently of the event definition. In particular, the time associated with observing a mechanism may reflect how that mechanism was recognized.

The target is a **published annotation of a bench condition**. There are no independently timed onsets, blinded duplicate labels, negative trials without reverse airflow or adjudicated real leaks in this table. A dual mark does not establish simultaneous events. Nothing here tests a detector on patient recordings, estimates clinical air leakage, compares device safety or supplies operating guidance.

- Keep the 12 printed body rows, including the one with both flags. They are neither 12 independent devices nor 32 product outcomes. Do not expand a grouped row into individual units or multiply by the reported repetitions.
- Preserve six manufacturer groups A–F in source order. Manufacturer C spans two named products, which remain together in every fold. The seven table blocks reflect the printed manufacturer and product spans. Numbers 01–12 identify source rows only.
- The sole-label set has seven E and four B rows. For each held-out manufacturer, fit on sole-label rows of the other five. No held-out label enters its fold. This is grouped cross-validation on one apparatus, with overlapping training sets. The table was public. The [local plan](reverse-airflow-plan.md) preceded scoring and discloses the header, flags, order and one example visible during preview. No independently sealed holdout or external timestamp.
- Row 10 carries both marks. It never enters fitting or binary accuracy. In its own held-out fold we check whether each rule withholds a single answer. Withdrawal alone would not identify both mechanisms.

## Locked comparison

Each numeric reader uses one variable, either duration, level or their product. Within each training fold compare cuts halfway between consecutive distinct values in both directions and both constant answers. Keep every rule maximizing the mean of the two training recalls. Disagreement or a value exactly on any retained boundary produces no call. For the notch comparator take the training majority within the same notch category and withhold on a tie or absent category.

The deliberately contaminated shortcut reads no instruments. It assigns E to the first row of a block and B to later rows, counting the dual row when identifying position. Reversing order applies the same shortcut from the opposite end. This comparison tests publication structure. The numeric rules have no position input.

**Primary score** gives E and B equal weight, counting withheld answers as misses. The manufacturer score averages the fraction correct in each of six groups, again including misses. The last column records the separate response on the dual row.

| Reader | E correct /7 | B correct /4 | Called /11 | Wrong / called | Equal mechanisms | Equal manufacturers | Dual row |
|---|---:|---:|---:|---:|---:|---:|---|
| Duration | 6 | 4 | 11 | 1/11 | 92.9% | 83.3% | E |
| Vacuum level | 7 | 2 | 11 | 2/11 | 75.0% | 91.7% | B |
| Product of level and duration | 5 | 4 | 11 | 2/11 | 85.7% | 79.2% | E |
| Constant E | 7 | 0 | 11 | 4/11 | 50.0% | 75.0% | E |
| Notch only | 6 | 0 | 10 | 4/10 | 42.9% | 58.3% | Withheld |
| Printed order | 6 | 4 | 11 | 1/11 | 92.9% | 83.3% | E |
| Reversed order | 3 | 0 | 11 | 8/11 | 21.4% | 50.0% | B |

**Decision.** Duration passed the +10 percentage point margin over level (+17.86 points), the E requirement (6/7) and the B requirement (4/4 against a minimum of 3). It failed the mandatory dual-row withdrawal. The notch comparator withheld on both rows of group E because its training vote tied. A tie supplies no evidence of ambiguity recognition.

## What changes the conclusion?

**Weighting.** Duration missed the only scored row of group E. Level missed two of four in C. Averaging the six group accuracies thus penalizes duration by 1/6 and level by 1/12. The duration advantage becomes −8.33 points. Keeping the out-of-fold predictions fixed and omitting one scored group at a time gave mechanism-balanced differences from −10 to +25 points. Dropping C reversed the sign. These ranges describe sensitivity to the included groups.

**Label exchange.** Each of blocks 2–5 contains one E and one B. Swap or retain that pair, refitting all three numeric readers for each of 16 assignments. The original assignment alone reached the observed duration score. Five of 16 reached or exceeded the observed duration-minus-level gap, including the original. Two blocks share a manufacturer. This restricted enumeration preserves block totals but cannot support a population significance claim or rule out acquisition confounding.

**Position.** Duration and printed order agreed even on the sole-label error and the dual row. Reversing the order shortcut reduced correct single-label calls from ten to three. That makes the published summaries insufficient to distinguish genuine timing information from a shortcut on these cases. It does not establish that the authors used order to assign labels or that the timing rule read the table index.

A discriminating replication needs another apparatus with condition order independently randomized, time windows defined before viewing labels, and separate blinded annotation of emptying and bending with an explicit unresolved state. Include runs with neither mechanism and both, hold out entire instrument families and score the observation process separately from label attribution. Preserve the two weighting schemes so uneven group sizes remain visible.

## Replay

Python standard library, from the repository root. Only the last command accesses the network. A changed XML digest stops source replay. The tests use a second solver based on class-weighted counts to check all three numeric rules across every label exchange.

```sh
python3 -B research/reverse_airflow.py
python3 -B research/test_reverse_airflow.py
python3 -B research/reverse_airflow.py --source
```

[Source adapter and scoring](../research/reverse_airflow.py) · [Offline tests](../research/test_reverse_airflow.py)
