# Five-frame motion lost its advantage on a new porcine clip

**PE3 · AISurgery Mini · 26 December 2026.** The prespecified replication failed. In STIRC2024 session 11, the five-frame chain missed the marked region’s final center by **175.74 px**. One direct shift missed by **132.65 px**. Holding the start fixed gave the smallest error, **72.82 px**. The development-based abstention rule withheld its sole prediction.

[Interactive comparison](../docs/index.html#models/drift) · [Frozen local plan](porcine-replication-plan.md) · [Numerical receipt](porcine-replication-receipt.json) · [Reader](../research/porcine_replication.py) · [Offline controls](../audit/porcine_replication_smoke.py)

## What changed across tests

| Test session | Fixed start | Direct | Five-frame chain | Chain minus direct | Pair swaps |
|---|---:|---:|---:|---:|---:|
| [PE2 · 04/07](porcine-drift.md) | 241.69 | 371.50 | 81.32 | −290.18 | 915.69 |
| PE3 · 11/01 | 72.82 | 132.65 | 175.74 | +43.09 | 236.84 |

Distances are in native pixels. Each row represents **one clip**. Only the second row is new. We knew the first result when we designed PE3. The sign reversed and the fixed baseline beat both primary motion estimates on session 11. We cannot infer a winning cadence or an animal-level effect from these observations. We neither pooled the rows nor treated repeated frames as independent tests.

## All new results

One planned session, one attempted, one decoded, one nonempty reference. No transport, integrity or decoding failures. The first five rows each returned one prediction. The last row abstained. Signed image shifts are relative to the center of all nonzero starting mask pixels, positive right and down.

| Prespecified rule | Shift (x, y) px | Error px | % diagonal | Calls | Observation |
|---|---|---:|---:|---:|---|
| Fixed | (0, 0) | 72.82 | 4.442 | 1/1 | No compensation |
| Direct | (+176, +48) | 132.65 | 8.093 | 1/1 | Outside image |
| Five-frame chain | (−80, +68) | 175.74 | 10.721 | 1/1 | Primary comparison failed |
| Pair-swapped chain | (+280, −132) | 236.84 | 14.449 | 1/1 | Outside image |
| Ten-frame chain | (+92, +52) | 83.70 | 5.106 | 1/1 | Step sensitivity only |
| Five-frame chain with disagreement cutoff | — | — | — | 0/1 | No accepted error to estimate |

**Out-of-frame predictions count.** The initial x coordinate was 1151.13 in a 1280 × 1024 image. The direct and reordered estimates ended at x = 1327.13 and 1431.13. These are descriptive failure flags. We kept the original coordinates and errors, with no clipping or retrospective rejection. Unique correlation peaks still produced implausible locations.

**Step sensitivity.** From 528 decoded frames we took 107 samples for the five-frame rule and 54 for the ten-frame check, each including frame 527 once. Changing spacing moved the predicted center by 172.74 px and reversed the horizontal direction. Swapping adjacent interior samples moved the five-frame endpoint by 411.83 px. The swap changes direction and step lengths together. The frozen five-frame comparison remains primary.

**Disagreement and abstention.** The chain traveled 833.90 px. Its distance from direct registration reached 408.31 px at frame 445 and ended at 256.78 px. The cutoff was the largest such distance in the [PE2 development trace](porcine-drift-receipt.json) for 03/00 alone, exactly √160 ≈ 12.65 px. We compared squared distances before rounding and accepted equality. The first excess was 46.65 px at frame 15. The rule rejected the entire clip even though the gap later dipped below the limit. This maximum depends on observation length. Session 11 had 107 sampled frames versus 15 in development, or 106 versus 14 opportunities to exceed the cutoff after excluding the zero-disagreement starting frame. The actual breach occurred within the first 15 samples, so the longer observation was not necessary for this rejection. Zero coverage leaves selective accuracy undefined. Neither a breach nor a unique peak gives a calibrated probability of error.

## Selection, rights and provenance

[Schmidt and Karaoglu, STIRC2024 v1.0.0](https://zenodo.org/records/14803158#rights), 4 February 2025, lists one ZIP under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Required citations are [Schmidt et al., Point Tracking in Surgery — The 2024 Surgical Tattoos in Infrared Challenge](https://arxiv.org/abs/2503.24306) and [Schmidt, Mohareri, DiMaio and Salcudean, Surgical Tattoos in Infrared, IEEE TMI 2024](https://doi.org/10.1109/TMI.2024.3372828). We derived positions, distances and hashes only. No footage or masks are distributed.

[Sections I-A, II and III-A](https://arxiv.org/html/2503.24306v1#S2) document the acquisition family, porcine in vivo session numbers and fluorescent endpoint references. The study evaluates unoccluded endpoints. We excluded ex vivo sessions, all right views and raw infrared frames. The [PE2 decoder](../research/porcine_drift_frames.swift) checked a single video track, selected metadata keys, increasing timestamps and geometry. Nonhuman eligibility follows the exact session paths and paper. There was no independent frame-by-frame privacy audit.

The previously published archive inventory made the budget constraint known. For each unused 2024 porcine session we ranked the smallest left clip, giving priority to numbers absent from [PE1](porcine-endpoint.md). The frozen order was 11/01 (28,256,946 compressed bytes), 08/00 (33,904,637), 07/02 (27,098,901, number recurring in PE1). No two fit. Only the first entered PE3. Sessions 03 and 04 stayed excluded from new testing. No replacement. File size favors more compressible or shorter recordings. All three selected hashes differ from the 15 PE1 and PE2 hashes. Related releases and different session numbers leave animal and acquisition independence unresolved.

The selected left video covers filename times 157520–178640 ms. Archive body bytes totaled **28,502,622**, comprising two 122,008-byte directory reads, 627 bytes for the start member, 28,257,077 for video and 902 for the end member including ZIP overhead. Exact HTTP 206 intervals, the previously pinned directory digest, local headers, member sizes and CRCs were checked. No whole-archive verification, retry, additional clip, human footage, upload or retained media.

After 28,501,720 bytes the reader logged prediction SHA-256 `4b46a7027f2f75f2d5ec4451f96a398230e473892d912c81f7809c7ab6f8b26e` before requesting the end mask. The local plan and program preceded scoring. Digests verify content only. There was no independent timestamp, blinded evaluator or secret test split. Session 11 is now exposed.

## Interpretation and replay

The infrared masks supply one area-weighted center each. Changing visible area or mask shape can move that center. A center can also stay still while identities swap. Global image registration can follow other moving content. Only endpoint distances have a scoring reference. The gap trace cannot locate true drift, absence, a swap or first return. No cardiac, pelvic, clinical or model performance follows.

A useful next test would separate observation length from motion using matched-duration windows and independently measured marker positions in a nonhuman phantom. Before scoring, hold out whole layouts, lock the cadence and compare the maximum-gap rule with a duration-matched cutoff at equal development coverage. Report actual test coverage, error on calls, out-of-frame predictions and false presence during absence separately. This cannot be recovered from PE3 endpoint labels.

Use Python 3.10+ with NumPy and Pillow. Offline checks include sampling, signed shifts, dropout, threshold boundaries, archive restrictions, receipt hashes and a geometry check of all reported distances. They cannot check the original pixels or re-establish the chronology.

```sh
python3 -B audit/porcine_replication_smoke.py
```

The original run used Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0 and Apple Swift 6.4 with AVFoundation. An authorized future macOS replay with a separate transfer allowance would run `python3 -B research/porcine_replication.py --fetch-session-11`. It emits JSON on stdout and reserves the original scouting bytes in its accounting. Platform decoding can differ. No second media transfer was used for validation.
