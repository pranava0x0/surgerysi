# ME1 · Which clock could support a real motion-only test?

AISurgery · Mini · 26 Dec 2026 ET (27 Dec UTC) · [Plan](motion-evidence-plan.md) · [Receipt](motion-evidence-receipt.json) · [Verifier](../research/motion_evidence.py) · [Tests](../audit/motion_evidence_smoke.py) · [Heart](https://pranava0x0.github.io/surgerysi/#cardiothoracic) · [Urogynecology](https://pranava0x0.github.io/surgerysi/#urogynecology)

**Event scoring is uncallable.** No reviewed source established both independently measured moving-off intervals and a verified clock shared with eligible optical footage. No event holdout was formed. The false-call rate and recall are undefined. The result below measures a discrepancy between published timing conventions on real files. No pixels, human recordings, physiological signals or synthetic clips were analyzed.

## Cardiac finding · One input, two time scales

[ME1-C1 · Sørensen et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11729283/) describe porcine cardiac imaging in two animals. Published online 3 Dec 2024, January 2025 issue, DOI 10.1364/BOE.543373. Selected text checked in Methods, Results §§3.3–3.4, Discussion and Data availability, reference 40. [ME1-C2 · S. Sørensen, Zenodo 10818883](https://zenodo.org/records/10818883), 14 Mar 2024, CC BY 4.0, is the linked data and code release. These are a single source family.

Three of nine members are AVI files. Each range returned HTTP 206 for bytes 0–191 with a total matching the published file size. All three prefixes declare 248 × 248 video with a stream length of 5,578 samples. We calculated the nominal playback span from the stream header. No decoder ran.

| Release member | Bytes listed | Main period (µs) | Main frame count | Stream rate / scale | Nominal span |
|---|---:|---:|---:|---:|---:|
| vid_142050.avi | 1,029,346,304 | 33,333 | 4,294,967,295 | 2,147,483,640 / 71,582,788 = 30 Hz | 185.933 s |
| vid_142250.avi | 1,029,346,304 | 33,333 | 4,294,967,295 | 2,147,483,640 / 71,582,788 = 30 Hz | 185.933 s |
| VIDEO1.avi | 17,464,180 | 21,276 | 5,578 | 47,000,000 / 1,000,000 = 47 Hz | 118.681 s |

The two larger files have identical prefixes but different publisher MD5s. Their global counts are all-one bits and differ from the stream lengths. The declared RIFF extent ends 392 bytes before each listed file end. The meaning of the tail and the actual decoded lengths remain unknown. The verifier retains both counts and uses stream length for arithmetic only. See Microsoft’s [AVI layout](https://learn.microsoft.com/en-us/windows/win32/directshow/avi-riff-file-reference) and [stream time units](https://learn.microsoft.com/en-us/windows/win32/api/vfw/ns-vfw-avistreaminfoa). Nominal span means sample count divided by rate, distinct from first-to-last sample spacing.

### Linkage to the release scripts

* [Fig7_PPG_plot_HSV.m](https://zenodo.org/records/10818883/files/Fig7_PPG_plot_HSV.m?download=1), lines 2–20 and 202–249, reads the two long files, sets 5,578 samples per 120 s and reindexes a subset beginning at sample 378. Under that convention the effective rate is 46.4833 Hz. The two long headers each project **65.933 s longer** than 120 s, beyond the planned one-sample tolerance. These are two checks of one convention, with no verified independent animal split.
* [Fig8_Histogram_timeseries.m](https://zenodo.org/records/10818883/files/Fig8_Histogram_timeseries.m?download=1), lines 3–33 and 54–82, uses vid_142050.avi. A time vector assumes two minutes, but the plot computes elapsed time with 20-frame groups at 30 Hz, selects 40 through 160 s and resets the origin. Over **3,600 frame steps**, the two conventions imply **77.447 s versus 120.000 s**, a **42.553 s difference**. Comparing elapsed steps avoids treating their origins as synchronized. This does not measure physical drift.
* The final paper’s §3.4 says 20 frames per histogram, while the Fig. 10 caption says 20 seconds. A 20-frame group occupies 430.3 ms or 666.7 ms under the two script scales. Keep the discrepancy open. The script names and final figure numbers differ. We did not reproduce the figures or infer which clock was used in publication.
* [Fig9-10_DRS_colour.m](https://zenodo.org/records/10818883/files/Fig9-10_DRS_colour.m?download=1) names a spectroscopy CSV. That name supplies no verified frame join. The paper describes a two-minute MP4 in Visualization 1. We found no verified mapping from that MP4 to VIDEO1.avi or from the three AVIs to distinct animals. Similar durations, equal frame counts and filenames cannot establish independence. Do not use one derivative to tune and another to test.

## What is eligible by specialty?

This targeted screen covers the following records. Source-specific access limits are part of the result. The new ME1 identifiers are local to this audit. The historical dataset and source ledgers are unchanged.

| Record and scope | Material and granularity | Access and missing evidence |
|---|---|---|
| ME1-C1/C2 · Porcine cardiac endoscopy | Release scripts and header fields above. Images are themselves a source of time-varying signal. | Public [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No per-animal file crosswalk, independently timed absent-event windows or image privacy review established. Motion in an animal is insufficient to label a negative. |
| ME1-C3 · [Christierson et al., mitral phantom](https://zenodo.org/records/10117609), 13 Nov 2023 | Deformable left-heart replica. Nine workbooks covering pressure, MRI and echo measurements, one description PDF and one CAD archive. | Public CC BY 4.0. Eleven top-level entries checked, no standalone optical video listed. No archive inspection. Flow measurements cannot be assigned to C2 frames. |
| D052 · [AdaptOR replica training](https://adaptor2021.github.io/datasetinfo/) | 2,708 monocular frames from ten sessions, 33,872 point annotations. Stereo correspondence removed. | [Approval and agreement](https://adaptor2021.github.io/registration/), CC BY-NC-SA as listed. A suture point cannot certify a moving-off interval. Existing [AP1 review](annular-points.md). |
| ME1-X1 · [DRENDS v1.0](https://zenodo.org/records/17598453), 13 Nov 2025 | Dynamic stereo phantom and ex vivo porcine tissue. Frame-level point clouds, calibration and three lighting conditions. Adjacent motion source. | Public CC BY 4.0. Seven entries, about 117.5 GB in total. Depth can help measure motion. The description does not establish a target-off clock or a specialty-matched optical task. No ZIP fetched. |
| D048/D050 · [STIRC2025](https://zenodo.org/records/20191078) and [STIRC2024](https://zenodo.org/records/14803158) | Previously reviewed porcine subsets, infrared endpoint references and white-light clips. | CC BY 4.0, shared acquisition ancestry. No clips retained locally. Prior exposure and no independent continuous event-negative labels. [PE1](porcine-endpoint.md), [PE2](porcine-drift.md), [PE3](porcine-replication.md) were left frozen. |
| ME1-U1 · [Daykan et al., robotic sacrocolpopexy simulator](https://cris.tau.ac.il/en/publications/a-cost-effective-model-for-training-in-robot-assisted-sacrocolpop/), Dec 2023, DOI 10.1007/s00192-023-05604-3 | Direct prolapse reconstruction setting. Institutional abstract describes an animal-tissue training model and demonstration video. | No verified open footage grant, independent run count, event timestamps or motion-only labels in the abstract. A demonstration cannot substitute for an outlet-flow reference. |
| ME1-U2/U3 · [Mohammadi et al., May 2025 proceedings](https://espace2.etsmtl.ca/id/eprint/32022/1/200%20-%20Development%20of%20a%20bladder%20flow%20simu.pdf) and [Mohammadi, ÉTS thesis abstract, 12 Dec 2025](https://pure.etsmtl.ca/en/studentTheses/design-validation-and-testing-of-an-in-vitro-bladder-flow-simulat/) | Silicone bladder, independently controlled inlets, pressure sensing, ultrasound and particle image velocimetry. Three waveform programs. Treat the records as related work. | Access to the abstracts verified. No open synchronized optical corpus, independent off windows, build crosswalk or redistribution terms established. The full thesis host returned a challenge. No use of unverified preview text. |

Zenodo entries C2, C3 and X1 were checked against the embedded public release metadata on 27 Dec UTC. The receipt preserves DOI, publication date, license identifier, member names, sizes and publisher checksums. No other study is assumed to inherit those terms.

## Urogynecology · What should the reference measure?

In the ÉTS abstract, programmed durations of 4.00, 3.50 and 5.00 s correspond to reported measured summaries of 3.8 ± 0.3, 3.3 ± 0.2 and 4.9 ± 0.2 s respectively. These summaries describe different waveform programs. The public abstract does not give a per-run timeline or a usable independent build denominator. A difference in mean duration is neither an onset offset nor a correction to apply to a camera. The two physical inlets are relevant to the ambiguity in [BE1](bilateral-events.md). [BE2](pulse-evidence.md) remains a simulation. Neither supplies the missing observed reference.

The discriminating next test would use an existing, cleared bench release with **three separate records** for each outlet and window.

1. Command identity and device timestamps, including inactive channels.
2. Independently measured flow at each physical outlet, including verified absence and uncertainty. Keep command-only windows ineligible.
3. Optical frame timestamps and blinded visible-source annotations. Record obscuration separately from absence. Keep uncertain intervals in the accounting.

Match the same background motion with flow off and on. Separate repetitions from the same side from a change of side. On a paired off window any trigger counts against the detector. On a paired on window require the correct source and timing. Compare true joins with swapped ports and a shifted time map on nonperiodic sequences. If these corruptions leave the outcome unchanged, the task has failed to discriminate attribution. A silent rule must fail the positive gate.

For cardiac data require a separately measured mechanical reference and an acquisition-time map, with one animal or bench build per grouping unit. Do not treat a phase derived from the tested pixels as an independent label. Do not transfer a bladder waveform, cardiac periodicity or a timestamp correction across devices. The [plan](motion-evidence-plan.md) defines the prospective partition, controls, fixed windows and thresholds. No dataset cleared entry. No claims about procedure quality or patient outcomes.

## Replay

From the canonical root, using only the Python standard library.

```sh
python3 -B research/motion_evidence.py
python3 -B audit/motion_evidence_smoke.py
python3 -B research/motion_evidence.py --verify-source
```

The first command checks the original receipt, plan and arithmetic. The frozen receipt retains the original producer’s code hash. The [project manifest](../audit/sha256-manifest.json) pins the current verifier separately. After review, the verifier also checks that the declared nested AVI chunks and bitmap header fit their parents, including word padding. After `hdrl`, the declared RIFF extent must allow 12 bytes for the mandatory `movi` list header. Any space left inside RIFF must be zero or an even number of at least 8 bytes, enough for another chunk header inside or alongside the list. Tails of 14, 16 or 18 bytes after `hdrl` are therefore impossible. The 192-byte prefix cannot establish whether the list exists or contains valid data. Tests pin the receipt and include corrupt headers, a no-discrepancy control, changed licensing and rejected ranges. The optional third command re-fetches three public HTML records (300,000 byte cap each), three small MATLAB files (18,595 bytes combined) and 576 bytes of AVI header prefixes per replay. It rejects redirects, nonmatching ranges and changed records. It does not execute third-party scripts. Server availability can change.

The live replay matched the [receipt](motion-evidence-receipt.json), SHA-256 `706022742aec294a9423e11aea4f75daf95e3fe4fc4ace156618064b9c15f590`. Full-file publisher MD5s were checked for the three scripts only. AVI SHA-256 entries cover bytes 0–191 only. All calculations and tabulations are derived here. No raw media was retained or published.
