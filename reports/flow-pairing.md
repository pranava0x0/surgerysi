# FP1 · Can a phone and watch reveal a shared pump run?

AISurgery · 27 Dec 2026 UTC · [Urogynecology → Continence](https://pranava0x0.github.io/surgerysi/#urogynecology) · [Plan](flow-pairing-plan.md) · [Scores and hashes](flow-pairing-input.json) · [Receipt](flow-pairing-receipt.json) · [Range reader](../research/flow_prefix.py) · [Scorer](../research/flow_pairing.py) · [Tests](../research/test_flow_pairing.py)

**Eight of nine intended pairs were recovered, but none had a stable best offset within 20 ms.** A timing comparison can identify the matching file without establishing synchronization. The small test passed its retrieval gate. The strongest limit is that the release has only one file per setting per recorder. A distinctive rhythm at a given rate could support pairing without any shared instantaneous event.

This is a study of evaluation leakage risk across recording devices. It did not measure contamination of any published model. It uses a physical water stream in an adjacent urology experiment based on a standing male proxy. Transfer to pelvic surgery, female anatomy or patient recordings is unknown. No clinical flow estimates, human data or trained models.

## Sources and rights

- **FP1-A** · Alvarez, Arjona, Bahillo and Bernardo-Seisdedos, [Scientific Data, 13 Jun 2025](https://doi.org/10.1038/s41597-025-05358-1). Selected sections of the [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12166036/fullTextXML) checked for recording protocol, Data Records, Technical Validation and usage notes. Water from a peristaltic pump was recorded in a controlled environment. Outlet height varied with flow. Pump delivery was checked separately with a graduated cylinder at selected settings. Those checks do not establish instantaneous flow during the recorded excerpts.
- **FP1-B** · Same source family, [Figshare v1, 13 Jun 2025](https://doi.org/10.6084/m9.figshare.27606642.v1), [public record](https://figshare.com/articles/dataset/Annotated_dataset_of_simulated_voiding_sound_for_urine_flow_estimation/27606642). The description documents simultaneous acquisition and trimming 80 s to 60 s. The record and [file metadata](https://api.figshare.com/v2/articles/27606642) establish [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The score matrices and decisions are our transformations of this material. No raw media, reconstructed signal traces or playback. Only pump recordings were selected.
- **Reference.** Pair a phone file to the watch file carrying the same programmed setting. This external label is independent of the correlation calculation. It is a proxy for a shared acquisition based on the protocol, without separate run IDs, hardware time codes or a verified sample clock. Device, placement, acquisition settings and acoustic response vary together.

## Fixed protocol

One development format check used the 1 mL/s watch prefix before the plan. Both endpoints (1 and 50 mL/s) were reserved for development. The fixed rules and code hashes precede scoring the nine intermediate settings (5 through 45 mL/s by fives). The two partitions ran in order in one process. No rates or files were replaced. No independent timestamp or sandbox is claimed.

Each recorder contributes eight seconds per setting. Use mono signed 16-bit samples at the original 48,000 Hz (phone) or 44,100 Hz (watch). Within each 10 ms bin take the natural log of one plus mean squared first differences. Correlate the resulting patterns after centering each two-second window. No rate value, filename, metadata or peer decision enters a pair score.

1. Compare phone seconds 1–3 to each watch candidate at 201 offsets from −1 to +1 s by 10 ms. A positive offset selects later watch samples. Retain the best offset separately for **every** candidate.
2. Apply that offset without refitting to phone seconds 5–7 and the corresponding watch window. The search and scoring samples do not overlap even at the extreme offsets.
3. Select the highest later score independently for each phone. Duplicates are allowed. Undefined comparisons and ambiguous maxima within 10⁻¹⁰ cause abstention. Scores are saved to 12 decimal places. No abstentions occurred. The initial score and later re-search each select and score on the same samples within their own window.

| Comparison | Correct / 9 | Wrong | Mean intended score minus best other |
|---|---:|---:|---:|
| Carry early offset | 8 | 1 | +0.1446 |
| Initial search | 8 | 1 | +0.1682 |
| No offset | 3 | 6 | −0.0361 |
| Search again later | 7 | 2 | +0.1309 |
| Reverse watch pattern | 3 | 6 | −0.1116 |
| Circular shift by 50 bins | 3 | 6 | −0.0747 |
| Sort both patterns | 4 | 5 | −0.0014 |

The last three controls use the same carried windows. Sorting removes order while preserving energy distributions. The gate required at least six correct, three more than each reverse and shift comparison, and two more than sorted. The 2×2 development comparison paired both queries with the 1 mL/s watch (1/2). Development results were excluded from all nine-way counts.

## What changed between windows?

Offsets below are the best offsets for the **intended** watch file. The later score uses the early offset. The final column compares that score with the strongest different-setting candidate.

| Phone setting (mL/s) | Watch picked | Early offset (ms) | Later optimum (ms) | Later score | Margin |
|---|---|---:|---:|---:|---:|
| 5 | 5 | +960 | −40 | .6336 | +.4867 |
| 10 | 10 | −310 | +20 | .5288 | +.3717 |
| 15 | 15 | +870 | −130 | .3771 | +.2608 |
| 20 | 20 | +580 | +750 | .2840 | +.1546 |
| 25 | 25 | +400 | −50 | .1672 | +.0272 |
| 30 | 30 | +140 | +530 | .2955 | +.0708 |
| 35 | 35 | −970 | −110 | .0793 | +.0073 |
| 40 | 40 | +500 | −710 | .1843 | +.0307 |
| 45 | 15 | +610 | +760 | .0778 | −.1080 |

The 45 query reused the 15 watch. None of nine intended pairs (including none of eight hits) retained a best lag within two bins. Multiple similar correlation peaks, periodicity or changes in the observed signal could move the optimum. Offset movement cannot be interpreted as recorder drift. No hardware synchronization test was available.

Removing each entire setting from both sides and reselecting produced 7/8 for eight removals and 8/8 when dropping 45. Only two of 362,880 equally weighted bijections reached eight hits against the fixed calls. That random assignment reference breaks the true rate correspondence too. It cannot establish that the signal is specific to the acquisition. Repeated windows or candidate pairs are not independent experiments.

**Next discriminating experiment.** Require multiple independently restarted runs per setting and a separate trigger. Supply only same-setting distractors, compare overlapping and nonoverlapping windows, and hold out an entire fixture. Recovery only when overlap is preserved would support a shared transient explanation. Until that comparison is possible, keep simultaneous recordings and all their segments in the same benchmark partition.

## Reproduction and provenance

Checked 27 Dec 2026 UTC. Figshare file 55094771, Audio_FlowDataset.rar, listed size 1,351,866,760 bytes, publisher MD5 `401eaf2c9530499ab3ccca8bfecae98a` (not verified over the full file). The [RAR5 quick-open specification](https://www.rarlab.com/technote.htm) defines the directory offsets. The reader checks record CRCs, exact HTTP 206 extents, indexed and local member header agreement, paths, declared PCM schema and decoded sample counts. It stops decoding before member EOF. No full member CRC verification. The receipt input pins SHA-256 for each compressed prefix, member header and decoded excerpt. XML SHA-256 `d128f963ec433fd9a432cc6d06fc534db7e3e085e2595ea1ae577b660de49560`.

The optional source replay reads 23,132,797 response-body bytes in 24 ranges, including 22 prefixes of 1,050,000 bytes each. Separate preliminary format checks are additional. Python standard library suffices to score the saved comparisons. Source replay and signal tests use NumPy. Source replay additionally needs system libarchive with RAR5 support. No source files are written. A different decoder or numerical environment may require comparison against the pinned hashes before interpreting any discrepancy.

```sh
python3 -B research/flow_pairing.py
python3 -B -m unittest discover -s research -p 'test_flow_pairing.py'
python3 -B research/flow_pairing.py --source
```
