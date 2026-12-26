# BE2 · Does a localized pulse survive a matched-control check?

AISurgery · 26 December 2026 · [Frozen plan](pulse-evidence-plan.md) · [Numerical receipt](pulse-evidence-receipt.json) · [Renderer and readers](../research/pulse_evidence.py) · [Offline checks](../audit/pulse_evidence_smoke.py)

**The prespecified claim failed.** Subtracting surrounding brightness reduced motion-only false calls from 119/120 clips with the original brightness detector to 23/120. This exceeded the ceiling of six. The contrast detector localized a full pulse in 96/120 clips, but only **81/120** met the strict requirement of one correct call and a quiet matched control. It recovered only **1/120 weak pulses** under that rule. No detector met both gates.

[BE1](bilateral-events.md) exposed a scoring problem in simulated bilateral event attribution. A trigger at the right moment and port could also occur with the pulse removed. BE2 isolates visual evidence for one event. It leaves the original bilateral results and clinical source records unchanged. No camera, human imagery, model training or inference, medical technique or clinical conclusion is involved.

## Held-out outcomes

Each row compares 120 motion-only clips with 120 full-transmission clips. The two engineering gates require ≤5% false clips and ≥80% strict clear recovery. Each clip counts at most once in each rate. The intervals are percentiles from 5,000 paired resamples of 40 whole layouts, conditional on the frozen cutoffs.

| Rule | Motion-only clips with a call | Rate and 95% interval | Strict clear hits | Rate and 95% interval |
|---|---:|---:|---:|---:|
| Count | 119/120 | 99.17% (97.50–100) | 7/120 | 5.83% (1.67–10.83) |
| Recut | 65/120 | 54.17% (45.83–62.50) | 47/120 | 39.17% (30.83–48.33) |
| Contrast | 23/120 | 19.17% (13.33–25.00) | 81/120 | 67.50% (56.67–77.50) |

| Paired difference in percentage points | False clips, lower is better | Strict clear hits, higher is better |
|---|---:|---:|
| Contrast minus Count | **−80.00** (−85.83 to −74.17), primary | +61.67 (+49.17 to +73.33) |
| Contrast minus Recut | −35.00 (−43.33 to −27.50) | +28.33 (+20.00 to +36.67) |

Raising the brightness cutoff alone removed many alarms. Local contrast improved both outcomes further under these calibration rules. The comparison does not establish dominance across thresholds. The brightness rule could not reach the development recall requirement and used the specified fallback.

### Which backgrounds mattered?

Each cell gives Count / Recut / Contrast, each out of 40. Each layout appears once per column condition and background.

| Moving background | Motion-only false clips | Strict clear | Strict weak |
|---|---:|---:|---:|
| Broad band | 40 / 34 / 0 | 4 / 5 / 30 | 0 / 0 / 0 |
| Traveling stripes | 40 / 12 / 9 | 0 / 28 / 31 | 0 / 5 / 1 |
| Compact look-alike | 39 / 19 / 14 | 3 / 14 / 20 | 0 / 0 / 0 |

The broad band illuminates much of the surrounding ring along with its center. A compact spot can brighten only the center. The latter generated 14 of Contrast’s 23 false clips. Even in the band condition where it rejected all controls, Contrast missed ten clear pulses. Quiet output by itself is insufficient evidence of discrimination.

### Calls, misses and withheld outputs

Coverage is the number of clips with any call, including incorrect calls. Silence is operational abstention. It cannot distinguish recognition of uncertainty from a missed event. Each row has 120 clips. Raw hits are clips with a localized in-window trigger. Reject a raw hit first for extra calls anywhere in the clip, then for any call in the six-tick window of the matched motion-only clip. These losses are disjoint. This deliberately conservative control may reject a genuine signal coinciding with background motion.

| Signal | Rule | Coverage | Silent | Raw hits | Misses | Lost to extras | Lost to twin | Strict |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Full | Count | 120 | 0 | 41 | 79 | 26 | 8 | 7 |
| Full | Recut | 108 | 12 | 68 | 52 | 18 | 3 | 47 |
| Full | Contrast | 100 | 20 | 96 | 24 | 10 | 5 | 81 |
| Weak | Count | 119 | 1 | 7 | 113 | 3 | 4 | 0 |
| Weak | Recut | 70 | 50 | 12 | 108 | 4 | 3 | 5 |
| Weak | Contrast | 24 | 96 | 7 | 113 | 3 | 3 | 1 |

The next table counts triggers. Early and late are outside the event window. Wrong includes an in-window trigger with no unique location or a location beyond 6 px. A further localized hit after the first is a duplicate.

| Signal | Rule | Total triggers | Early | Late | Wrong | Duplicate | First localized |
|---|---|---:|---:|---:|---:|---:|---:|
| Full | Count | 158 | 92 | 25 | 0 | 0 | 41 |
| Full | Recut | 144 | 46 | 28 | 2 | 0 | 68 |
| Full | Contrast | 111 | 3 | 10 | 1 | 1 | 96 |
| Weak | Count | 137 | 92 | 33 | 5 | 0 | 7 |
| Weak | Recut | 96 | 46 | 35 | 3 | 0 | 12 |
| Weak | Contrast | 27 | 3 | 10 | 3 | 0 | 7 |

**Zero transmission.** Every fully masked activation and corresponding motion-only clip had identical pixel hashes and calls. Count, Recut and Contrast emitted 137, 90 and 23 triggers respectively in each arm, with 1, 55 and 97 silent clips. Against the latent masked window, 7, 6 and 3 clips respectively had an incidental time-and-location match. None earns recovery credit. The paired arms supply one negative denominator of 120, never 240.

## Design and reproducibility

* **Fresh layouts.** 16 development layouts and 40 held out, disjoint from BE1, AP1 and PE4–7. Each layout crosses three backgrounds with four signal arms. All 192 development and 480 evaluation clips ran. Each has 48 ticks at 4 Hz. That is 23,040 held-out rasters, streamed without frame storage. Initial-image hashes can repeat across conditions within a layout. No hash crossed layouts.
* **Independent optical truth.** The simulator draws moving ports and background parameters before rendering. A single six-tick expanding spot starts between ticks 10 and 32 inclusive at a random port. The broad sweep, traveling stripes and compact moving spot use nuisance timing independent of activation. Motion and noise are shared within each matched set. Full, uncertain and hidden denote imposed 100%, 30% and 0% transmission. They are independent of detector output and lack perceptual adjudication. Paired images outside the window were checked for equality.
* **Pixel evidence.** All readers use the unchanged [BE1 segmenter and trigger rule](../research/bilateral_events.py). Count uses the mean of the brightest 12 green pixels within 12 px of each blue port and cutoff 95. Recut changes only that cutoff. Contrast uses mean green within 4 px minus the mean from 7 through 12 px. Two consecutive high ticks trigger a call at the current stronger port. Two low ticks rearm. A port change between high ticks is possible. No source identity tracking is tested. Only the scorer uses the six-tick window, the continuous port center at the trigger tick and the twin. Localization requires ≤6 px. A call that begins early and stays high can prevent a later trigger.
* **Development.** For each new rule, seek at least 39/48 raw clear hits and then minimize false clips on 48 motion-only controls. Contrast chose 55 with 45 hits and 11 false clips. No brightness cutoff reached 39. The fallback maximized raw hits, selecting 135 with 36 hits and 22 false clips. The full grid is retained. Weak and masked clips had no role in selecting cutoffs. No threshold changed after evaluation.
* **Boundaries.** High-contrast blue markers simplify segmentation. Spot shapes, scales, noise and color separation are engineered. The small development set and fixed nuisance families constrain transfer. The stress conditions differ from BE1, so this comparison applies only to these new clips. The next useful control would match distractor size and brightness to the pulse while varying only their motion relative to a moving port.

Run at the project root using Python 3.12.16 and NumPy 2.3.5 on arm64 for the recorded receipt. The seed checks also import prior experiments and their Pillow dependency.

```sh
python3 -B research/pulse_evidence.py | shasum -a 256
python3 -B audit/pulse_evidence_smoke.py
```

Receipt SHA-256 is `b851206ccf477443fd2a07e8706f18d8462be9e620007ddb58b65e86b861ffff`. The second full local run reproduced it. Protocol, script, imported BE1 reader and environment fingerprints were logged before development, then cutoffs before the held-out pass. This is a local freeze with no external timestamp or process isolation.

The receipt contains development grid entries [raw hits, false clips], estimates [percent or percentage-point difference, lower, upper], cell counts and 120 matched test records. Each record holds seed, field, candidate onset and port, stream hashes and [tick, detected centroid or null] calls. Missing counter keys denote zero where applicable. The tests recompute the paired contrasts from the call records. This is an internal check, without independent replication.
