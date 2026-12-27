# PM2 · Spend one view before the screen passes

AI Surgery · 27 Dec 2026 ET · [Try the lab](https://pranava0x0.github.io/surgerysi/#glimpse) · [Local plan](one-glimpse-plan.md) · [Numerical receipt](one-glimpse-receipt.json) · [Code](../research/one_glimpse.py)

**Looking slightly off peak helped when the screen was predictable.** On 384 unseen synthetic disks, the learned timing rule recovered both possible paths on 317, versus 256 for looking nearest the predicted peak. The gain vanished when the screen arrived a beat early or late and reflections grew brighter. Under those conditions the learned rule recovered **28** pairs, versus **35** at peak.

## What the observer can buy

[PM1](phantom-memory.md) demonstrated that opposite hidden turns can give a tracker identical evidence. Here two identical beads start horizontally and finish vertically. The right bead can go up or down. Each disk has both versions. Only an interior view can distinguish them. The observer gets one of seven times, chosen before it sees either path. It must use the **same time for both**. A pair counts only if both calls are correct. Skipping either loses the pair.

This abstracts two earlier questions, tracking a [rim point](annular-points.md) and deciding whether [two events share an origin](bilateral-events.md). It assumes the marks and event locations are given. The disk contains no anatomy. [Wu et al., AdaFrame v2](https://arxiv.org/abs/1811.12432), abstract checked 27 Dec 2026, describe learning which video frames to inspect and the value of additional views. PM2 fixes access to one view and tests a specific failure mode using paired hidden histories. No external data, model, media, camera or robot was used.

**Try disk 1.** Take frame 4. The screen blocks the marks and both odds stay at 50%. Reset and ask the model. It picks frame 3, just outside the forecast shadow. Switch to the other path to keep the observation time fixed and reverse the direction. The six practice layouts use separate seeds. Practice retries are unlimited.

## Results

Each row has 384 pairs and 768 individual decisions per setting. The stress condition reuses the test parents and the same time choices. Wrong counts exclude withheld calls. A zero denominator has undefined selective error.

| One observation | Ordinary pairs | Wrong / answered | Stress pairs | Wrong / answered |
|---|---:|---:|---:|---:|
| Learned timing | 317 | 0 / 651 | 28 | 10 / 289 |
| Predicted turn peak | 256 | 0 / 514 | 35 | 8 / 309 |
| Fixed frame 4 | 153 | 0 / 365 | 13 | 52 / 314 |
| Random frame | 91 | 1 / 225 | 7 | 121 / 359 |
| Learned, next disk's preview | 124 | 1 / 286 | 10 | 97 / 349 |
| Repeat endpoint | 0 | 4 / 8 | 0 | 238 / 476 |
| No image | 0 | 0 / 0 | 0 | 0 / 0 |
| Full blackout | 0 | 0 / 0 | 0 | 0 / 0 |
| Best time in hindsight | 358 | 0 / 742 | 42 | 24 / 449 |

**Ordinary gate passed.** Learned timing gained 63 pairs and lost two against peak. Net +61/384 or **+15.9 percentage points**, paired 95% bootstrap interval +12.2 to +19.8 points. Gains over fixed and random were +42.7 and +58.9 points. Coverage was 84.8% with 117 skips. The reader remained 41 pairs short of the hindsight upper bound. Hindsight sees all seven images and both keys and maximizes accepted hits with this reader. It is outside the budget.

**Stress gate failed.** Coverage fell to 37.6% with 479 skips. Selective error was 3.46%. Against peak the rule gained one pair and lost eight, net −1.8 points (descriptive interval −3.4 to −0.5). The stress factors changed together, so their individual effects remain unresolved. Bootstrap intervals resample whole test disks 4,000 times and condition on this fit, generator and realization of random timing.

**Uncertainty can fail even when the marks are visible.** The learned selector's Brier score rose from 0.0362 to 0.1678 across all calls including skips. No image gives 0.25. Under stress, repeating the endpoint gave 0.4013. Even though both directions have identical endpoint pixels, the reader confidently answered 476 times and got exactly half wrong. It had learned to read tilt as a signal. Bright reflections can produce tilt with no identity information. A known endpoint should be assigned even odds by construction. Feeding it to the interior-frame reader is an intentional negative control.

## Why a tiny model can do this

1. **Represent time.** Two one-dimensional image rows sampled twice give position and motion for a turn cue and a passing screen. Linear extrapolation predicts each crossing. These are engineered clock cues. No raw movie understanding is needed. The screen has a forecast half-width of 0.85 tick. The cue model never sees the future image or the hidden direction.
2. **Learn the value of a view.** On 512 training disks, render all seven candidate times with both signs. Bin each time by distance from the two predicted crossings. A 5 × 4 table estimates how often both signs produce sufficiently strong correct tilt. Each cell adds one success and one failure. At test choose the highest estimated value. This predicts the usefulness of observing, separate from estimating direction.
3. **Learn how much to trust tilt.** On 256 different calibration disks measure the signed cross moment of bright pixels, centered and normalized by total spread. Seven strength bins estimate sign correctness with the same smoothing. Zero has no correct sign and contributes to the weakest bin. That bin is floored at chance. Blank inputs always return 0.5, so withholding and full blackout share a computation. Accept at 95% estimated correctness. These are empirical estimates pooled over time, with no guarantee after selecting a view or changing the optics.

## Scope and replay

The local lock preceded training and scoring. Its timestamp is self-reported. All 1,152 parent seeds are distinct. No exact nine-frame raster movie repeated across splits. Rounded rail positions do repeat. Eight of 382 distinct ordinary test previews also occurred earlier. A **post hoc** exclusion left 376 disks, with 309 recovered by learned timing and 249 by peak. No cutoff or time rule changed. The training and ordinary test generator share the same motion law. The harder setting changes the law of the nuisance screen. This measures simulated availability of evidence, with no inference about real imagery, procedures, device performance or clinical outcomes.

Use Python 3 with its standard library for the experiment. [Browser smoke](../audit/glimpse_smoke.py) also needs Playwright and Chromium. The receipt hashes each split in seed order, concatenating the four binary preview rows then both nine-frame movies in sign order. Only aggregate counts, program hashes and [six illustrative parameter sets with frequency tables](../docs/glimpse-data.js) are saved.

```sh
python3 research/one_glimpse.py | cmp - reports/one-glimpse-receipt.json
python3 research/one_glimpse.py --demo | cmp - docs/glimpse-data.js
python3 -m unittest discover -s research -p test_one_glimpse.py
python3 audit/glimpse_smoke.py
```

**Next test.** Cross screen timing error and reflection strength separately on new parents. Compare a selector that accounts for uncertainty in arrival time against this frozen rule. Include a randomized cue arm to measure how much depends on the engineered preview.
