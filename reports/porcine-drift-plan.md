# PE2 · Does accumulating short shifts improve a held-out endpoint?

AISurgery Mini · 26 December 2026 · base 7572d11. Local protocol written after the record, paper, directory and PE1 review, before any 2024 member retrieval. A content digest does not independently establish timing.

## Scope fixed by metadata

* Use [STIRC2024 v1.0.0](https://zenodo.org/records/14803158), CC BY 4.0, and [Schmidt et al. §§I-A, II and III](https://arxiv.org/html/2503.24306v1#S2). In vivo sessions 03, 04, 07, 08, 11 are porcine. No ex vivo material, other archives or right views. Only the named internal endoscopic white-light clips and their two binary infrared masks. Reject unexpected tracks, geometry or identifying metadata. No display, retained media, model, capture or upload.
* Choose the smallest compressed left MP4 in each eligible session. Sort by compressed size and take the longest prefix under 21,000,000 compressed video bytes. Reserve remaining budget for mask and directory access. This yields **03/seq00 development and 04/seq07 test**. All other clips excluded. Group entire sessions, with no reassignment or substitute on failure. Session 03 also occurs in the PE1 selection by number, so keep it out of the test. Require no exact member digest match to PE1. No claim of animal or recording independence across releases.
* Enforce exact HTTP 206 byte intervals, fixed directory digest and local ZIP headers, sizes and CRC. No full file or retries. Total archive access, including scouting, below 25,000,000 bytes. Development is a plumbing check only. No changes to rules, thresholds or selection based on either clip. Freeze both sets of predictions and log a combined digest before requesting either end mask.

## Prediction and scoring

The initial query is the mean x,y of all nonzero start mask pixels in native 1280 × 1024 coordinates, origin zero. Use PE1 phase correlation on 4 × 4 mean RGB blocks, with mean removal, Hann taper, normalized cross-power and integer wrapped peaks scaled by four. Use frames 0, 5, 10, … in decode presentation order, always including the final frame exactly once. No subpixel refinement, clipping or correction from intermediate truth.

1. Hold the starting center fixed.
2. Add one global translation from first to last white-light frame.
3. Add translations between successive sampled frames. **Primary hypothesis** for session 04 is strictly lower endpoint error than rule 2. A tie or loss fails. Missing reference or either prediction leaves it unassessable.
4. Order control only. Keep endpoints fixed, swap adjacent pairs of interior samples, leave an unpaired sample in place and recompute the chain. Report how much the endpoint changes. No selection between chains.

Score Euclidean error to the independent end-mask center in pixels and percent of frame diagonal. Report every method, coverage and failures by session. Empty masks are unscorable. Abstain for any required flat input or nonunique correlation peak. A zero shift is a prediction. Stop on integrity or decode failure. Compare cumulative displacement with direct registration from frame zero at each sampled time. Report offsets, accumulated travel and their disagreement at the end and maximum across samples. This measures path dependence, not true intermediate error. Check stationary, known shift, missing signal, order, sign and identity-collision controls offline.

This is a center of pooled foreground, potentially between markers. No nearest-point matching, individual identity, visibility, disappearance, first return, patient inference or animal-level generalization. The paper selects unoccluded endpoints. Motion or changing visible area between white light and infrared capture can move the center. This release was withheld from STIROrig. Treat the PE1 baseline, related STIR acquisition and public test exposure as prior knowledge.
