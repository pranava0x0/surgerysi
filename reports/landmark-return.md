# What counts as a return?

**LR1 · AISurgery · 26 December 2026 · synthetic coordinates only.** This is a small test of how to score absence. The [video protocol](specialty-video-design.md) explains why selected visible frames cannot answer this question. No evaluator model, video or patient data.

## Local plan

Can camera correction improve prompt recovery yet leave a high false visibility rate at the same visible coverage? Compare two deterministic readers of the same anonymous point pairs. Both take the nearest point to the initial target. One first subtracts the measured displacement of a stable reference. Neither updates its target. The only confidence signal is distance, smaller first.

* Use 16 new parents, seeds 631201 through 631216. Cross camera translation on/off with independent local cyclic deformation on/off. Pair each return episode with a no-return episode using the same draw. Start at tick zero and evaluate ticks 1–12. The target is absent until tick 4 for odd seeds and tick 8 for even seeds. In the paired control it never returns within observation. Generate two candidates even during absence. A crossing distractor stays in both sequences and a second distractor replaces the missing target. Share the entire prefix. Use ideal position measurements with synthetic jitter. No threshold search or appearance cues.
* Within each motion cell and reader set a retrospective cutoff at the 84th smallest distance among 112 **visible** instants (75% coverage). Apply that cutoff unchanged to absent instants, including no-return controls. Fail on a tie across the boundary. This uses visibility labels to standardize coverage for a diagnostic comparison. It cannot estimate performance at a deployable threshold.
* Primary descriptive contrast with both motions on is corrected minus fixed fraction of 16 returning episodes correctly recovered by the third visible tick (delay 0–2 inclusive). Count all misses. Also report the median delay among recoveries by the end, unrecovered count, wrong identity among accepted visible calls, and wrong first calls after return. Keep false calls during the gap separate from the no-return false-call rate and number of affected episodes. Report the paired range after leaving out each parent at the original cutoffs. All four cells are reported. With translation off the two methods must agree exactly. Always silent and always reporting policies bound coverage and false visibility.

## Results

**Correction recovered more targets quickly but still raised an alarm in every no-return episode with both motions active.** At matched coverage, correct recovery by the third visible tick rose from 4/16 to 10/16 (+37.5 percentage points, leaving out one parent at a time +33.3 to +46.7). The corrected reader called the wrong identity on its first accepted visible tick in 9/16 episodes. In 98/192 observations with no return it reported a target anyway.

| Motion | Reader | Cutoff | Wrong / 84 | First wrong / episodes with a call after return | Recovered by third / 16 | Missed / 16 | Median delay if recovered | Gap false / 80 | No-return false / 192 | Affected / 16 no-return |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Neither | Both separately | 0.963 | 0 | 0/16 | 16 | 0 | 0 | 0 | 0 | 0 |
| Local | Both separately | 6.607 | 24 | 9/16 | 10 | 0 | 2 | 46 | 98 | 16 |
| Camera | Fixed | 16.430 | 60 | 7/13 | 6 | 10 | 0 | 67 | 153 | 16 |
| Camera | Corrected | 0.963 | 0 | 0/16 | 16 | 0 | 0 | 0 | 0 | 0 |
| Both | Fixed | 17.460 | 69 | 10/14 | 4 | 12 | 0 | 70 | 161 | 16 |
| Both | Corrected | 6.607 | 24 | 9/16 | 10 | 0 | 2 | 46 | 98 | 16 |

**Why the delay can mislead.** When both motions were active, the fixed reader had median delay zero among just four recoveries. The corrected reader took two ticks among all sixteen. Reporting only that median would hide twelve failures. The silent control has zero false calls and zero recoveries. Always calling produces 80/80 gap and 192/192 no-return false calls. The [tests](../research/test_landmark_return.py) also check that the paired sequences are identical before return and that disabling camera motion removes any difference between readers.

The 128 episodes reuse 16 synthetic parents. Matched absence prefixes contribute to two separate denominators, never as independent evidence. Tick duration is arbitrary. The ideal rigid reference exactly cancels translation, so identical corrected counts with and without camera motion are expected. Local motion moves the target independently of the crossing distractor. There is no reference dropout, appearance, perspective, segmentation or ambiguous identity. The two gap lengths share neither seed nor identical follow-up duration. This cannot estimate an effect of gap length. Thresholds depend on labels, there is no held-out inference, and no rates transfer to cardiac or pelvic video.

The [generator and scoring code](../research/landmark_return.py) draw a camera speed from 1.3–2.7 units per tick, a local amplitude from 4–11 and a random phase for a ten-tick sinusoid. Both candidates receive independent coordinate jitter up to one unit per axis. This local plan was written before computing the table. Its SHA-256 through the final bullet including its newline is `9d0db52ed3189273b45551d2904d1336ae593f415470316b117f0dca4acf7e01`. That identifies text only. Timing is independently unverified.

~~~sh
python3 -B research/landmark_return.py
python3 -B -m unittest discover -s research -p 'test_landmark_return.py'
~~~
