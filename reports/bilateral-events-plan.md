# BE1 · Can two pulses establish two sources?

AISurgery · 26 December 2026 · main 5e953a3 · [AP1 proposal](annular-points.md). Local protocol before calibration and evaluation. Print code, plan and runtime fingerprints first and the chosen threshold before scoring. Timing lacks independent attestation. No clinical inference, footage, training or model calls.

## Paired layout contract

NumPy default_rng seeds 770000–770003 are disposable checks, 770100–770111 development, 770200–770223 evaluation. Exclude AP1 and PE4–7 seeds. Cross every layout with AA, BB, AB, BA and motion without activation, and clear, turn and obscured conditions. This gives 180 development and 360 test clips. Each has 80 ticks at 4 Hz (20 seconds). Stream two-channel 96 × 80 rasters. Retain numerical outcomes and hashes only. Require unique first rasters across layouts, identical across arms of a layout. No dropping or replacing cases.

Randomly assign physical A/B to opposite ends of a diameter with random starting orientation. Both blue ports look alike. Generate positions, latent activations and optical availability for every tick **before** rendering. Two nonoverlapping six-tick windows start at uniform integer ticks 12–21 and 53–62. The first letter then second letter selects the source of an expanding green spot. Both ports move during the windows even without activation. Add a weaker moving green highlight at an independently chosen port in each window, plus sensor noise. Use paired draws across patterns. No anatomy, fluid dynamics or side-specific appearance.

Clear has small common drift. Turn adds a signed 105–180° rotation over ticks 30–45. Obscured repeats the same turn and attenuates the start of the second window for 2–6 ticks. Half of test layouts by seed parity (even) also lose the whole field on ticks 30–45. Attenuation transmits 30% (uncertain), 0% (hidden) or 100% (visible) according to a random layout draw of 0 or 30% for the affected ticks, otherwise 100%. Complete field loss is hidden. Visibility describes the imposed mask, independent of reader response. No human adjudication. Count fully hidden events in latent denominators and disclose separately. This is a paired challenge with nested perturbations.

## Causal readers

Provide only the ordered A/B coordinates at initialization and raster stream. No seed, latent timing, mask or turn cue. Segment both blue blobs above 150, divide at the midpoint of their widest axis, estimate centroids, and measure mean top 12 green values in a 12 px radius per port. Missing locations yield no event evidence. Trigger once at the second consecutive tick above or equal to threshold, using the brighter port at trigger. Rearm after two consecutive low ticks. Withhold source on tied brightness or assignment. Use the first two triggers for the clip verdict. Retain later triggers for false-event scoring.

* Count assumes any two events came from both ports. It offers no attribution or same-source decision.
* Screen assigns current ports to starting positions by minimum sum of Euclidean distances.
* Track assigns to the last observed pair by the same rule, including across lost views.
* Guard uses Track but withholds source permanently after more than three consecutive missing pairs or an ambiguous assignment. A hidden half-turn can defeat immediate nearest-neighbor reassignment.

One global threshold from 65, 80, 95, 110, 125, 140, 155, 170. Maximize development event F1 pooled over all 180 clips, ignoring side. Match first trigger inside each active interval, at most once. Later triggers in that interval are extras. Prefer larger threshold on ties. No further calibration. Report binary bilateral, repeated or abstain. Fewer than two triggers or missing attribution in the first two (except Count) means abstain. An abstention is never a successful identification.

## Decision and uncertainty

Apply ≤5% bilateral calls across all 144 AA/BB and ≥80% bilateral calls across 48 clear AB/BA to each reader. These descriptive gates refer to raw clip decisions. Also report abstention and coverage, repeated decisions, misses including abstentions, motion-only false events and bilateral calls separately on 72 clips. Count correct clip calls even if incidental in the raw metric. Separately require both triggers in their true windows with correct ordered identities for supported attribution. Report latency from second onset for those successful clips, source errors and missing identity separately among matched events, unmatched calls, missed events and event visibility strata. Count has no identity metric.

Primary comparison is Track minus Screen false bilateral rate on rotated, unobscured AA/BB (48). Report Guard minus Track in obscured AA/BB and change in supported AB/BA recall there as paired diagnostics. Show all arms and parity subsets of obscured clips. Bootstrap whole test layouts jointly across all cells with 5,000 draws, seed 770300, 2.5th and 97.5th percentiles for differences and gate rates. Conditional on frozen threshold. Degenerate intervals do not imply population certainty. Processing or coverage gaps invalidate a complete run.
