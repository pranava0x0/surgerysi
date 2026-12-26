# Can a global image shift predict where the marked region ends?

**PE1 · AISurgery Mini · 26 December 2026 · real camera, nonhuman.** On two short porcine test clips, shifting the starting center reduced error in one clip and tied in the other. This is a diagnostic of one aggregate endpoint. It cannot score individual landmark identity, continuous visibility, absence, re-entry, clinical performance or safety.

[Local protocol](porcine-endpoint-plan.md) · [Input digests and scores](porcine-endpoint-receipt.json) · [Python reader](../research/porcine_endpoint.py) · [macOS decoder](../research/porcine_frames.swift) · [Offline controls](../audit/porcine_smoke.py)

## What was available

[Schmidt and Karaoglu, STIRC2025 v1.0.0](https://zenodo.org/records/20191078), 15 May 2026, lists a single file under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The requested study citations are [Schmidt et al., Point Tracking in Surgery — The 2025 Surgical Tattoos in Infrared Challenge, v1](https://arxiv.org/html/2607.12939v1#S2) and [Schmidt, Mohareri, DiMaio and Salcudean, Surgical Tattoos in Infrared, IEEE TMI 2024](https://doi.org/10.1109/TMI.2024.3372828). The numerical summaries below are our own transformations. No clips, masks or derived images are distributed.

The challenge paper reports 234 points across 32 sequences. Sections II–III identify the four in vivo sessions as porcine. We used left endoscopic white-light video and independent infrared-derived binary masks at the start and end. No right views, raw infrared images or mixed ex vivo sessions. We selected the smallest compressed left clip below 7 MB in each eligible session before reading outcomes. Session 04 had only a 90,214,432-byte left clip. No replacement. The selection favors short clips. The paper supports the animal designation. A single video track and the selected session paths were checked, without a separate frame-by-frame privacy audit.

## Frozen comparison

The starting query is one center of mass across all nonzero mask pixels. A fixed baseline holds it still. The second translates it by phase correlation of the first and last white-light frames. The two methods use no learned weights and no fitted thresholds. The displacement is a global image shift. Tissue motion or a moving tool can dominate it. It is not a measured camera pose.

All three prediction pairs were computed before retrieving any end mask. The scorer then measured Euclidean distance to the final mask center at 1280 × 1024. Each session contributes one clip. There was no selection or tuning on performance. The plan and program were local, without independent timing or a sandboxed scorer. The two test sessions cannot establish generalization or independence by animal.

| Role | Session / sequence | Fixed error, px (% diagonal) | Shift error, px (% diagonal) |
|---|---|---:|---:|
| Development | 01 / 03 | 22.234 (1.356%) | 22.234 (1.356%) |
| Evaluation | 03 / 06 | 31.626 (1.929%) | 16.411 (1.001%) |
| Evaluation | 07 / 04 | 5.922 (0.361%) | 5.922 (0.361%) |
| Evaluation mean | 2 sessions | 18.774 (1.145%) | 11.167 (0.681%) |

Both rules produced endpoints for 2/2 test sessions. **This coverage says nothing about when to abstain inside a clip.** The challenge uses nearest endpoint distances. Two predictions can share a nearby destination, and binary masks do not give persistent individual IDs. We performed no nearest-neighbor matching. Even completely disjoint marker sets can have the same center, as the regression demonstrates. Ink area, truncation and timing differences between imaging modes can shift the center. This score cannot be compared with challenge accuracy or the [LR2 simulator](landmark-calibration.md).

## Retrieval and checks

The public file endpoint reported 961,956,392 bytes for STIRTest_2025.zip and the record gives MD5 `77a356499a748ee31f138b3f55b212b3`. That is publisher metadata. We did not verify a full archive checksum. A Python HTTP probe returned 403. The public curl range probe returned 206 for bytes 961956370–961956391. We inspected the 662-entry directory before fetching members. The run read 11,301,733 bytes of ranged bodies including its directory. Including preliminary successful ZIP probes the total was 11,455,167 bytes. No complete archive retrieval. Each requested interval required the expected Content-Range and size. The directory SHA-256, local header name and CRCs were checked. The receipt records the nine decompressed digests. The decoder used a transient local file per video, removed on closing. No media was saved in the project.

Offline checks verify direction and scale, still frames, flat-image abstention, empty masks, coincident centers, failed range handling and arithmetic. They do not independently replay the footage. The run used macOS AVFoundation, Swift 6.4, Python 3.12, NumPy 2.3.5 and Pillow 13.0.0. With these available, run this from the project root.

~~~sh
python3 -B audit/porcine_smoke.py
~~~

Optional network replay, only within a new authorized transfer budget. This reads the original pinned subset again. Compare input hashes before interpreting any decoder-dependent numerical differences.

~~~sh
python3 -B research/porcine_endpoint.py --fetch-porcine-subset
~~~

**What would test identity?** A physical phantom could supply an independent reference. Use three printed silicone patterns with stable marker IDs visible only in a separate reference channel, two for development and one held back. Reserve complete recordings and camera poses. Predefine fixed-view, translating and zoom sequences with a crossing distractor, a temporary cover and a permanent cover. Give the reader only initial positions and ordinary frames. Time-align reference and visible frames and adjudicate uncertain intervals independently. Freeze detection cutoffs on development recordings. Score per-ID endpoint error, swaps, false calls per hidden episode, first correct return by horizon, misses and no-return separately. No phantom recording was made.
