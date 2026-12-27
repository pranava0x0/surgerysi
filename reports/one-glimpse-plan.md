# PM2 · One observation, two moving cues

AI Surgery · 27 Dec 2026 ET. Local design lock before fitting or observing results. Record SHA-256 in receipt. No external registration. Use original abstract synthetic rasters only.

## Hypothesis and split

An observer who forecasts both bead motion and a passing screen will recover more opposite histories than one that photographs the predicted middle of the turn. It can sacrifice maximal separation to avoid the screen. Every eligible policy gets the same two preview rail images, the same start and endpoint and exactly one of seven interior frames. This is offline frame selection. No robot, camera, human data, action or clinical interpretation.

Fresh Python Random seeds 8431000–8431511 training, 8432000–8432255 calibration, 8433000–8433383 held out. Each parent crosses two identities, never split the twins. Test a second, harder rendering of those 384 parents separately. Check cue and film uniqueness across partitions. Reserve 8434000 onward for illustration only. Hash previews and uncompressed observations in fixed order. No PM1 training inputs or scores.

## World and information boundary

Identical marks move from a horizontal to vertical pair on a disk. The right mark ends above or below with opposite quarter turns. Initial and settled views match exactly. Turn midpoint uniform 2–6, half duration 2 ticks. A moving screen is centered within ±2.5 ticks of the turn midpoint and covers within 0.85 tick. Its interior is blank. Add a stationary reflection pair at independent angle, present also on visible endpoints. Ordinary layout has weak reflections. Hard layout has stronger reflections and an unannounced one-tick advance or delay of the screen. Cover both marks and reflections when blank. Use 64-square binary images with a variable center, radius and dot size. Canonically render endpoints. Compare signs using the normalized cross moment 2xy/(xx+yy) about detected centroid, zero on no signal, down positive.

Two rows of bright pixels give successive positions of turn and screen indicators one tick apart. Speeds independently uniform 4–9 pixels/tick, positions rounded to pixels. Zero crossing forecasts midpoint. No future frame, seed, midpoint, stress flag, truth or label goes to a selector. Shared preview for both signs. At test select first, then score only that frame. Offline oracle may see all seven frames and labels.

## Locked readers

1. Forecast time to each crossing from the last two indicator positions. Fit one small value table from training, binning absolute distance from predicted turn at 0.5, 1, 1.5, 2 and predicted screen at 0.5, 1, 1.5. Target is whether **both** directions exceed signed evidence 0.45 at this time. Use add-one binary smoothing. Select maximum estimated success, breaking ties toward predicted turn then earlier tick.
2. Compare closest time to predicted turn ignoring screen, fixed tick 4, one uniform tick per layout (independent Random 8435000), and cyclically mismatched preview from the next parent. Duplicate endpoint, withheld pixels (prior 0.5), and identical full blackout controls. Oracle selects maximal number of accepted correct calls on the pair, then fewer wrong calls, then earliest. This bounds joint recovery for the fixed reader.
3. Independently estimate probability the sign is correct on all ordinary calibration frames pooled across times and directions. Bin absolute moment at 0.15, 0.30, 0.45, 0.60, 0.75, 0.90, add one success and one failure. Clamp below at chance, exact zero stays at 0.5. Do not fit anew by policy or difficulty. Report Brier on all presentations, accepted errors, coverage, counts and abstentions. Accept only at estimated probability ≥0.95. Abstentions count as pair failures. When both possible observations coincide, report confident calls separately.

## Gates

Primary ordinary joint recovery requires gains ≥10 percentage points over timing alone and ≥15 points each over fixed and random. Require positive 2.5th percentile against timing, whole-parent paired bootstrap 4,000 draws with Random 8436000. Also require ≥60% coverage and ≤5% wrong among accepted, empty fails. Apply same absolute coverage/error criteria separately to stress. Report every reader, oracle gap and nulls. All comparisons conditional on this generator. Never infer physical, specialty or clinical performance.
