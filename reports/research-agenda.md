# Can a model pass a surgical video test with the camera off?

**Yes, for a small but revealing part of one public question bank.** In two SurgAtlas files, choosing A every time gives 185 correct answers out of 205 multiple-choice questions. Even if we move the correct answer around, choosing the longest response gives about 65%. Neither rule reads the question or sees the operation.

**First project to build** · A small test suite that measures how much the video actually helps. Then apply the same idea to robot recordings. Does the movement reveal an impending failure, or does the file name give away the result? Both can be investigated before working with a hospital.

This initial plan used public annotations and file metadata. We subsequently ran [surgical questions without video](language-eval.md), [paired motion tests](vision-eval.md) and [failure prediction on practice recordings](robot-eval.md). The [bypass](cardiac-eval.md) and [hysterectomy](gyn-eval.md) studies test what simpler inputs can predict.

## What the answer key reveals

We checked all 2,892 rows in the two files labeled `expert_validated` at a [fixed SurgAtlas revision](https://huggingface.co/datasets/filbel/SurgAtlas/tree/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b). Only 205 rows (7.1%) offer four choices. The other 2,687 require written answers. The multiple-choice rows come from 186 source videos.

| Questions | A | B | C | D | Always pick A | Pick the longest answer |
|---|---:|---:|---:|---:|---:|---:|
| Minimally invasive, 106 | 92 | 12 | 2 | 0 | 86.8% | 66.0% |
| Open surgery, 99 | 93 | 5 | 1 | 0 | 93.9% | 63.7% |
| **Combined, 205** | **185** | **17** | **3** | **0** | **90.2%** | **64.9%** |
| Same 205, four rotations each | 205 | 205 | 205 | 205 | 25.0% | 64.9% |

**Two different shortcuts.** Rotating each list four ways places the correct choice in each position once. This guarantees 25% for any fixed letter. Rearranging the choices leaves their lengths intact. In 127 of 205 questions, the right answer was strictly longer than every alternative. Another 15 had a tie for longest. We count characters in the stored option text and split credit equally among tied options. The resulting 64.9% is an expectation. Even counting every tie as a miss gives 62.0%.

**Second check.** In the two `test_vqa_full` files, A is correct for 670 of 755 multiple-choice rows (88.7%). Length alone gives 68.1% expected accuracy. The two groups of files share 14 multiple-choice source video IDs and one exact match on source, interval and displayed question. Keep them separate. We counted rows as shipped, including repeats.

**Limit on the conclusion.** The [SurgAtlas paper, sections 3 and 4 and Tables 3 and 6](https://arxiv.org/html/2606.25905v2) describes a model judging answers across question formats. The [released code](counterchecks.md) retains the original order and repeats the options. We could not verify which prompts the authors used for the reported scores. The paper lists 1,462 open-surgery expert items and we found 1,464 in the release. The [dataset description](https://huggingface.co/datasets/filbel/SurgAtlas/blob/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b/README.md) also calls the expert files subsets of the full files, whereas very few multiple-choice items match exactly. Resolve the release and scoring versions before attempting a comparison. This audit cannot tell us whether a published model relied on either shortcut or how the paper’s scores would change.

### Reproduce the count

[Audit script](../research/choice_audit.py) · [Six aggregate rows](../data/choice_audit.csv). Python 3.9 or newer, standard library only. The first command tests scoring on synthetic questions offline. The second fetches about 20.4 MB of annotations into memory, checks four file digests, verifies option labels against prompts and answer letters against keys, and compares results with the saved table. No GPU or account needed in our run.

~~~sh
python3 -B research/choice_audit.py --fixture
python3 -B research/choice_audit.py | diff -u data/choice_audit.csv -
~~~

The table counts source videos and shared items **only among multiple-choice rows**. A shared item matches the source video ID, start, end and full question including displayed options. Rewording can hide a match. Shared source IDs say nothing about patient identity. The pooled rows already include their two partitions.

Attribution · Calculations from Bellos et al., SurgAtlas, © 2026 the SurgAtlas authors. Only aggregate counts and derived scores are included. The [README](https://huggingface.co/datasets/filbel/SurgAtlas/blob/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b/README.md) specifies [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), while the [license file](https://huggingface.co/datasets/filbel/SurgAtlas/blob/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b/LICENSE) specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep reuse noncommercial pending clarification. Neither notice grants rights to source media. No videos or annotation text are redistributed here.

## 1. Measure what the video adds

**Where others are.** [SUREON](https://arxiv.org/abs/2603.06570v2) already uses models that cannot see the video to filter questions and refine wrong answers. [SurgCheck](https://arxiv.org/abs/2605.01911v2) tests changes in wording. Repeating a text-only test has limited value. The harder question is whether the *same* model gives the right answer when only the visual evidence changes.

**This week, on a laptop.** Freeze the two rules above. Test them on a separately sourced question set after checking terms and question format. Predeclare the eligible questions before reading the keys. Include a shuffled-key check within each question type. Report the answer distribution, exact matches, unique sources and results by question type. Keep the existing files for development, given that we already inspected them. If the shortcuts disappear elsewhere, publish the version-specific finding and retire the broader claim.

**Start with the [working synthetic control](paired-controls.md), then collect original footage.** Film pairs of tabletop scenes with household tools and colored blocks. In one clip a tool moves the blue block first, in its twin it moves the yellow block first. Keep the same objects, question, choices, initial and final frames. Randomize filenames, strip audio and vary backgrounds independently. Hold out entire recording sessions. This tests whether time and motion matter. It says nothing about anatomical recognition.

| Input on the same pair | What a strong score might mean |
|---|---|
| Choices alone, then question plus choices | Wording or prior knowledge narrows the answer |
| First and last frame only | Setup or final state leaks the order |
| Correct video with frames shuffled | A single telltale frame may suffice |
| Full video, then its twin | An answer that changes correctly on both clips supports sensitivity to motion order |

For a pilot, record 40 pairs in eight sessions. Run four option rotations for each input. Five inputs × 80 clips × four rotations gives 1,600 predictions per model. At an assumed two seconds each, budget about 53 minutes of inference plus processing. At ten seconds per clip and 8 Mb/s, original video takes about 0.8 GB. Time ten predictions before renting compute.

**Decision.** Give a pair one point if both answers are correct and zero otherwise. Average rotations within each pair. Compare full video against a baseline chosen on development sessions, then show all baselines separately. Preselect a ten-percentage-point gain as a pilot spending threshold. Require consistent direction when leaving out each held-out session. If a static view matches full video, redesign the scenes. Eight sessions support debugging, with too little information for precise generalization claims. A second camera and independent recording team are the next test before seeking permission for surgical clips.

## 2. Catch a failed transfer without interrupting a recovery

A robot drops a practice peg. Sometimes the operator picks it back up and finishes. Would an alarm trigger on every wobble? [FoMo-FD](https://arxiv.org/abs/2607.27511v2) already evaluates robot failure detection and delay. Our contribution could be an independent replay test that makes recoveries a separate outcome and exposes any use of future information.

The [Óbuda study materials](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/blob/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda/pegtransfer_1/meta/README.md) describe three operators and a tabletop setup. The [split audit](../data/peg_audit.csv) finds 145 clean transfers, 30 recoveries and 41 failures for the first peg task. All 41 failures fall outside the named training, tuning and test groups. A set designed to teach successful movement can reasonably exclude them. It cannot measure missed failures on its own.

1. **Start with the labels.** The [split file](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/blob/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda/pegtransfer_1/meta/info.json) groups outcomes by episode number. A threshold on that number alone recovers the failure label. Strip episode number, path, total duration, final state and padding from model inputs. Keep grouping fields in an audit table. Verify operator and session identifiers before claiming independence.
2. **Replay only the past.** At fixed elapsed times, compare elapsed time alone, recent gripper movement, and motion plus video. Include a deliberately invalid full-duration predictor as a check for shortcuts. For early warning, two independent reviewers must mark the first observable failure and recovery times without seeing predictions. Until then, report episode classification only.
3. **Keep the cost of an alert visible.** At a threshold frozen on development data, count failed transfers detected before the marked failure, false alerts per hour on clean runs and alerts during successful recoveries. Merge consecutive alerts using a fixed interval. Report failures with no warning, missing footage and early terminations. Repeat after dropping 10% of frames and after delaying video by 250 ms. Simulate these changes during replay only.
4. **Stop if the simplest rule wins.** Advance to a physical practice board only if motion adds earlier detections at the same clean-run alert rate without more interruptions of recoveries. Show counts by operator. Three operators cannot support a population claim. Use the second peg collection as an additional test only after checking for shared participants, sessions and files.

Start with movement records from the tabletop subset. A single 75-minute camera stream at an assumed 8 Mb/s would take about 4.5 GB. The [full collection](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment) spans multiple settings, including clinical material. Restrict access to the named CC BY 4.0 tabletop subset and retain attribution. No live robot connection is needed.

## 3. Find out when a second look helps more than an overlay

In a [hysterectomy study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13105684/), surgeons identified the ureter, the tube carrying urine from kidney to bladder, more often with AI assistance. Reported sensitivity rose from 43.5% to 58.1%. The same clips appeared unaided first and aided later. A new study can isolate the value of a second look and measure mistakes caused by misleading highlights.

**What the average can hide.** Suppose 1,000 matched judgments went from 435 correct to 581. One possible explanation is 146 corrections and zero newly wrong answers. Another is 246 corrections and 100 newly wrong answers. Both yield the same net gain. Both examples use invented counts to illustrate the published percentages.

**Prepare now.** Extend the [synthetic reader schedule](../research/reader_design.py) with a simulated second response for each case. First record an unaided mark. Then randomly show either the same view again or the view with a highlight, for equal time. Keep each reader’s cases distinct across arms. Use synthetic shapes to check logging, concealed assignments and scoring. Simulate helpful, neutral and misleading overlays. A neutral overlay should give no systematic advantage over a second look. A misleading one should increase the count of previously correct answers changed to wrong. If the analysis misses that harm while showing a net gain, fix the analysis.

**With a hospital.** Keep the [first-view comparison](clinical-roadmap.md) as the primary study. Run the second-look experiment separately on disjoint cases under review, with saved predictions and independent expert references. Count reversals, abstentions, time, poor visibility and false marks when the structure is absent. Agree on the maximum tolerable increase in newly wrong marks before unblinding. If uncertainty includes unacceptable harm, stop at retrospective evaluation. Neither faster review nor improved localization demonstrates fewer injuries.

## Where to spend the next month

| Priority | Deliverable | Reason to stop or pivot |
|---|---|---|
| Week 1 | Reproducible answer checks on a second eligible source and a version comparison | Order and length effects confined to one export |
| Week 2 | Tabletop video pairs with fixed questions and a held-out recording session | Static images solve the task |
| Weeks 3–4 | Offline peg replay with a failure timeline and a separate recovery score | No timing reference or no reliable way to group recordings |
| Before a hospital meeting | A synthetic example showing both corrections and newly introduced errors | No clinical partner can define a meaningful gain and a tolerable harm margin |

If a lab grants access to existing labeled footage first, the [training-label recovery experiment](pilot.md) is a separate opportunity. Its most informative comparison keeps the footage fixed and hides only the recovered labels. That can distinguish the value of extra annotations from the effect of changing which operations the model sees.
