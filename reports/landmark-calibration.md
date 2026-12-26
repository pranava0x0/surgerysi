# Does waiting for another observation help?

**LR2 · AISurgery · Mini · 26 December 2026 · synthetic coordinates**

Waiting reduced false sightings but delayed correct returns. **The planned test did not establish a gain in clean recovery.** With a crossing distractor, requiring support from the previous tick gave 304 clean recoveries in 512 temporary gaps. Using the current stabilized position alone gave 302. All three rules failed the joint visibility and absence criterion. No footage, learned model, clinical inference or intervention was involved.

[Local plan](landmark-calibration-plan.md) · [Calibration receipt](landmark-calibration-lock.json) · [192 cells](landmark-calibration-cells.csv) · [Program](../research/landmark_calibration.py) · [Tests](../research/test_landmark_calibration.py) · [Surgical video eligibility](specialty-video-design.md)

## Primary test

A clean recovery requires silence throughout the gap and the correct identity on the first accepted call within the first three visible ticks. A false first call followed by a correction fails. The primary contrast averages the two temporary gap lengths and eight motion settings with the crossing distractor present within each of 32 held-out parent geometries. Each parent supplies 16 paired trials. The fixed-position baseline had 64 clean recoveries.

The two-tick minus stabilized difference was **+0.39 percentage points**. The 5,000-draw paired parent bootstrap interval was **−8.59 to +10.55 points**. Leaving out one parent at a time gave −2.82 to +1.61 points. Five parents improved, twelve worsened and fifteen tied. The mean was positive but the lower endpoint failed the local rule. The interval describes parent variation under this simulator at the chosen cutoffs. It excludes calibration uncertainty, other geometries and other readers.

## Where the cutoffs came from

[LR1](landmark-return.md) used the evaluation visibility labels to standardize coverage. Here each rule gets one distance cutoff from **24 separate calibration parents**. Use the 6,336th smallest of 8,448 visible scores following temporary gaps and round to six decimals. Correct and incorrect calls both count as coverage. Freeze those cutoffs for every evaluation condition. The plan, program and calibration receipt were generated locally before evaluation. They verify content, with no independent timestamp or external registration. No evaluation labels were used to set or adjust a cutoff.

| Reader | Frozen cutoff | Calls / 11,264 visible ticks | Actual coverage | Correct / visible | Wrong / calls |
|---|---:|---:|---:|---:|---:|
| Fixed | 14.850073 | 8,879 | 78.83% | 69.57% | 1,043 / 8,879 |
| Stabilized | 2.247317 | 7,544 | 66.97% | 66.51% | 52 / 7,544 |
| Two-tick | 3.668663 | 7,292 | 64.74% | 64.13% | 68 / 7,292 |

Every held-out parent had a wider reference span and a query farther from the reference midpoint than every calibration parent. The starting triangle areas overlapped, ranging from 8.06 to 602.35 square units in calibration and 28.73 to 1,247.06 in evaluation. Geometry and random seeds changed together, so the test cannot isolate the effect of geometry alone. The 75% calibration target did not carry over. There is no retrospective matching in LR2.

## Temporary gaps across all conditions

There are 1,024 episodes, half with three hidden ticks and half with seven. The remaining 13 or 9 ticks are visible. Delay zero means the first visible tick. A first wrong identity counts even when a later retry succeeds. Medians include recovered episodes only.

| Reader | False / 5,120 hidden ticks | False calls per episode | Episodes with false call / 1,024 | First wrong / attempted after return |
|---|---:|---:|---:|---:|
| Fixed | 2,218 | 2.166 | 832 | 96 / 983 |
| Stabilized | 160 | 0.156 | 144 | 16 / 1,024 |
| Two-tick | 68 | 0.066 | 44 | 32 / 1,024 |

| Reader | Correct by delay 2 including retries | Clean | Never recovered | Median delay in ticks | Clean after 3 / 7 hidden ticks, each of 512 |
|---|---:|---:|---:|---:|---:|
| Fixed | 912 | 172 | 61 | 0 | 150 / 22 |
| Stabilized | 760 | 642 | 0 | 0 | 328 / 314 |
| Two-tick | 688 | 646 | 0 | 1 | 312 / 334 |

The fixed reader recovered quickly in many trials while frequently calling during absence. Early recovery alone hides those calls. A longer gap also changes the return phase and leaves fewer follow-up ticks. The two gap columns cannot identify a pure duration effect.

## Permanent disappearance

The target never returns in 512 separate episodes of 16 ticks. There is no recovery time or missed return in this group. The two-tick rule reduced false calls to 2.05% of ticks but still called at least once in 20.31% of episodes. Distinct episodes reuse geometry and sometimes identical observations.

| Reader | False / 8,192 ticks | False calls per episode | Affected / 512 | Affected without / with crossing distractor, each of 256 |
|---|---:|---:|---:|---:|
| Fixed | 3,682 | 7.191 | 512 (100%) | 256 / 256 |
| Stabilized | 264 | 0.516 | 220 (42.97%) | 72 / 148 |
| Two-tick | 168 | 0.328 | 104 (20.31%) | 0 / 104 |

All readers fell below 70% correct identity across visible ticks following gaps and exceeded 10% affected episodes during permanent absence. Those cut points are synthetic design choices. There is no claim that alternative thresholds cannot separate the groups. The two-tick rule can follow a coherent wrong object. It only requires a nearby previous detection, even if previously rejected.

## Motion checks

Counts below are clean recoveries out of 512 temporary returns per factor level, averaging over all other switches. They are overlapping contrasts. Each pair shows off → on.

| Factor | Fixed | Stabilized | Two-tick |
|---|---:|---:|---:|
| Pan | 89 → 83 | 321 → 321 | 323 → 323 |
| Zoom | 75 → 97 | 326 → 316 | 328 → 318 |
| Local deformation | 91 → 81 | 440 → 202 | 488 → 158 |
| Crossing distractor | 108 → 64 | 340 → 302 | 342 → 304 |

Translation cancels under the shared reference geometry. Deformation moves only the target. It leaves invisible observations unchanged. With the crossing distractor disabled there were zero visible identity errors for both stabilized rules after temporary gaps. With no occlusion at all, fixed, stabilized and two-tick readers made 6,932, 5,426 and 5,732 calls on 8,192 visible ticks, including 657, 42 and 50 errors. This control has no return event.

## How to read the simulator

* Each parent contributes 16 combinations of straight pan, sinusoidal zoom, anisotropic cyclic deformation and a crossing competitor. Each combination has four visibility histories. This gives 2,048 held-out episodes and 32,768 ticks per reader. Tick zero is a known query with two ordered reference points. The generator adds independent bounded coordinate jitter. It substitutes a random background point during absence. A second point always exists and either crosses the query region or stays distant.
* The fixed rule chooses the nearest point to the starting query. Stabilization estimates translation and uniform scale from the reference pair. The two-tick rule also limits the predecessor’s query distance and the jump between candidates. It can associate two different identities. Ties favor the first point in sorted order. There is no identity hint, clock, gap length, future observation or oracle reset in the readers. This is transparent deterministic code running in process. There is no independent sandbox or secret test.
* The tests check paired prefixes, denominator conservation, abstention, retry logic, frozen cutoffs and the archived cells. A second implementation enumerates candidate pairs using squared distances and complex coordinates. It shares the generator and reproduced all 98,304 calls or abstentions, including slot indices. This does not independently validate the generator.
* In the CSV, absent_ticks is the per-episode condition. Zero means intact and 16 means permanent absence. The remaining counts sum over 32 parents. Zero returns makes delay and recovery rates undefined. Delay columns count first correct identities. A zero denominator never implies perfect performance.
* There are no pixels, appearances, missing reference points, unknown labels, varying frame rates or realistic tissue mechanics. The cardiac and pelvic studies motivate the need for independent visibility labels. Neither supplies motion parameters or event rates. A next test would require independently adjudicated continuous intervals with a persistent identity, including competing structures and confirmed no-return windows.

## Reproduce from the project root

Python 3.9.6 on the Mini, standard library only. The evaluation command recomputes calibration and refuses a mismatching receipt. Replay with pipeline failure propagation enabled. Do not regenerate the stored lock during verification.

~~~sh
set -o pipefail
python3 -B research/landmark_calibration.py calibrate | cmp - reports/landmark-calibration-lock.json
python3 -B research/landmark_calibration.py evaluate
python3 -B research/landmark_calibration.py cells | cmp - reports/landmark-calibration-cells.csv
python3 -B -m unittest discover -s research -p 'test_landmark_calibration.py'
~~~

Receipt SHA-256 `f8857f5b27e5a5bf9af4cda5220f2ee129b0164fa72872bc4ed05150360c5987`. Cell CSV SHA-256 `a91061488acd712d84d3a9d7ac4b27e4b3299187abc931d909b55b86e02c4c34`.
