# Does frame order change the answer?

This [offline harness](../research/paired_controls.py) turns the [40-pair tabletop proposal](research-agenda.md#1-measure-what-the-video-adds) into a synthetic test. It generates 40 pairs across eight simulated sessions. In each pair, two of four colored shapes move out and back in opposite order. The question, choices, endpoints, and complete frame multiset are identical across twins. Only their order changes. Shuffling gives both twins the exact same sequence.

## Run locally

Python 3.9+ with the standard library.

~~~sh
pair_run="$(mktemp -d /tmp/aisurgery-pairs.XXXXXX)/run"
python3 -B research/paired_controls.py generate "$pair_run"
python3 -B research/paired_controls.py verify "$pair_run"
~~~

The default seed is 620. Use `--seed N` with a fresh output directory for a new draw. The output takes about 2.2 MB on disk. It includes 1,600 trials, each with an opaque ID, plus 360 PNGs and a separate answer key. Each of 80 clips has four choice rotations under five inputs.

- **Choices only** provides four equal-length color names.
- **Question and choices** adds the motion-order question.
- **Endpoints** adds the first and last frames.
- **Shuffled frames** adds all 17 frames in the same randomized sequence for each twin.
- **Full sequence** adds all 17 frames in chronological order.

For a model run, send one trial per fresh context. Send choices, the question when present, and image pixels in listed order. Keep filenames, IDs, key, seed, source code, and scoring metadata out of the model input. Preserve repeated frames. Keep the model and prompt fixed across trials. Prepare and freeze the prompt using development sessions only.

Save one A–D response for each trial in a CSV with columns `trial_id,answer`. Score all predictions together.

~~~sh
python3 -B research/paired_controls.py score "$pair_run" "$pair_run/predictions.csv"
~~~

The score reports clip accuracy and the count of pair rotations with both answers correct, by condition and session. With four rotations per pair, the pair-rotation fraction equals the mean of each pair's four-rotation score. Four sessions are development and four are held out. Use development to pick the strongest baseline. On held-out sessions, compare full sequences against that fixed baseline, including after dropping each session in turn. The agenda proposes a ten-percentage-point gain as the spending threshold.

## Offline verification

| Rule | Full clips correct | Full pair rotations correct | Shuffled clips correct | Shuffled pair rotations correct |
|---|---:|---:|---:|---:|
| Always A | 80/320 | 0/160 | 80/320 | 0/160 |
| Longest, ties to A | 80/320 | 0/160 | 80/320 | 0/160 |
| First color whose pixels change | 320/320 | 160/160 | 160/320 | 0/160 |

All three rules scored 80/320 clips and 0/160 pair rotations on each of the other three inputs. The pixel rule finds a moving color in shuffled frames, but receives identical input for two different answers. The 50% clip score conceals that failure. Independent uniform guesses would give 25% clip accuracy and 6.25% expected pair accuracy.

These are software checks on generated shapes. A pixel rule succeeds by construction. No model, surgical video, patient data, or physical recording was used. A blinded model run can test this specific motion cue. Applying the design to recorded scenes requires checking for static clues introduced by hands, objects, shadows, or camera motion.
