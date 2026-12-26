# PE3 · Does the five-frame chain win again?

AISurgery Mini · 26 December 2026 · base 8ac4c07. Local plan after reading PE1 and PE2, including their results and archive size table. Before any new range reads. No external timestamp or independent blinding.

## Selection

Use only [STIRC2024 v1.0.0](https://zenodo.org/records/14803158#rights), CC BY 4.0. [Schmidt et al. §II](https://arxiv.org/html/2503.24306v1#S2) identifies porcine sessions 03, 04, 07, 08 and 11. Exclude entire exposed 2024 sessions 03 and 04. From each remaining session choose the smallest compressed left white-light MP4, breaking ties by archive path. Prioritize session numbers absent from PE1, then ascending compressed size, then path. This is a conservative precaution about possible related acquisitions. Numbering alone cannot establish overlap or animal independence.

Take the longest prefix under 34,000,000 compressed video bytes. The [PE2 inventory](porcine-drift.md) implies **11 only** (28,256,946 bytes), before 08 (33,904,637) and 07 (27,098,901, number also used in PE1). No possible pair fits. One new test session, one clip. No substitution, retries, tuning or advancement to a different clip on failure. All archive range bodies together must stay under 35,000,000 bytes including directory inspection. Pin the PE2 ZIP directory hash, require HTTP 206 and exact intervals, verify local headers, sizes and CRCs. Reject any of the three member hashes matching any PE1 or PE2 member. Only the video and its two binary endpoint masks are eligible. No right, ex vivo or raw infrared images. No retained media, display or uploads.

## Locked comparisons

Reuse [PE2 processing](porcine-drift-plan.md), integer phase correlation on 4 × 4 blocks and its zero-based start-mask centroid. Keep the same four rules including the pair-swap control. Include frame zero and the last decoded frame exactly once. **Primary** success requires strictly lower Euclidean endpoint error for the five-frame chain than for one direct shift, in native pixels before rounding. Equality or higher error fails. Report the fixed baseline regardless. Do not pool with PE2.

* Step sensitivity. Also chain every tenth frame plus the last, using the same sampled images. Report its error and distance between the two chained endpoints. No selection of a winning cadence for the primary.
* Abstention diagnostic. From only the archived PE2 development session 03, take the maximum sampled direct versus five-frame chain distance (squared cutoff 160 px²). Issue the five-frame prediction only if **every** sampled pair is available and within this inclusive bound. Report the first breach and coverage. This is an intentionally simple development envelope from one short clip. No probability calibration, fitted model or guarantee of error detection.
* Withhold a prediction for a missing start or any required flat image or tied peak. Zero shift is a call. Stop on bad integrity or failed decoding. A missing reference or primary prediction leaves the test unassessable. Record coverage and failures separately from correctness. Freeze all predictions and record the digest before fetching the end mask. Report all available scores in pixels and percent of the 1280 × 1024 diagonal.

No inference about continuous motion error, visibility, identity, reentry, animals, human procedures or clinical performance. The foreground center weights every nonzero pixel equally. Temporal disagreement is observable without intermediate labels. Its cause is unknown.
