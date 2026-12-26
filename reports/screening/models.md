# What did each model actually see?

The video questions test how well a language model can pick the answer from text alone. The device test measures whether a model distinguishes a reported error from a denial or an incomplete description. Neither measures clinical safety. The original simulator runs are separate [developer claims](README.md).

## Surgical questions

| Four answer orders | Heart text | Heart choices only | Gynecology text | Gynecology choices only |
|---|---:|---:|---:|---:|
| GPT-6.3 Astra | 92.6% | 86.5% | 93.9% | 89.4% |
| Nemotron 3 Nano 4B | 68.3% | 61.2% | 73.5% | 61.4% |
| Gemma 4 E4B | 59.9% | 48.1% | 65.9% | 52.3% |

Each score with the question includes all four answer options. Each heart score uses 312 decisions on 78 questions. Gynecology uses 132 decisions on 33 questions. The choices-only input replaced the stem with a generic request to pick a correct option. Even Astra with the question removed outscored both smaller models with it. This is exactly why we need a different task for visual evidence.

**Local model comparison.** With the stem present, Nemotron beat Gemma on 29 heart items, tied on 35 and lost on 14, counting how many of the four rotations were correct per question. That translates to an 8.3 percentage point advantage (paired 95% interval +2.2 to +15.0). For gynecology the counts were 13 wins, 13 ties and seven losses, a 7.6 point gap (−6.8 to +22.6). Each comparison resamples whole source videos. A different sample could reverse the gynecology result. [Paired table](paired.csv) · [Calculation](paired.py)

The 232 items cover 204 generated and 28 expert-reviewed questions. The headline uses the same 78 heart and 33 gynecologic generated scene questions from 32 and ten source videos as [the original experiment](../language-eval.md). “Original” means the supplied choice order. “Rotated” averages the four cyclic orders including the original. Every correct answer appears in every position once. No images, reference answers, source titles or procedure labels were provided outside the items. The question and options sometimes identify the procedure. Source-video IDs do not establish unique patients or institutions. Prior model exposure is unknown. [SurgAtlas selection and use terms](../specialty-cohorts.md)

For uncertainty, the [scorer](../../research/language_scores.py) resamples whole source videos 5,000 times. The 95% intervals condition on the particular responses. They omit variation across prompts, batches and model generations. Four rotations of a question count as repeated measurements. The CSV includes a paired gain for adding the question, source-balanced scores and the smaller expert-reviewed subset. The 25 expert-reviewed heart questions gave 91% for Astra, 61% for Nemotron and 57% for Gemma. Just three expert-reviewed questions cover gynecology and only one concerns a visible scene.

[Scores for all subsets](model-scores.csv) · [Astra and simple baselines](astra.csv)

## Device reports

**Historical scores on the original 29 summaries.** The [public quiz](alarm-vignettes.csv) now omits incidental outcomes and procedural details. Fifteen summaries changed. The report keys, specialties, labels and [recorded scores](alarm-models.csv) are unchanged. No model has been rescored on this shortened wording. The original prompts used authored summaries, never raw FDA narratives.

We authored a single plain-language summary and a three-way key for each of 17 cardiac procedure reports and 12 hysterectomy reports coded for sealing problems. The task asks whether the summary documents an explicit machine error or fault message or log entry, including one discovered after the event. “Negative” means an explicit negative statement. “Unknown” means that the summary gives insufficient information. The machine can have a genuine malfunction in all three categories. The source data and [screening rules](robot-screen.md) explain how the reports were selected.

| Model | Correct decisions | Always correct on all three orders | Explicit positive | Explicit negative | Missing information |
|---|---:|---:|---:|---:|---:|
| Astra | 87/87 | 29/29 | 6/6 | 6/6 | 17/17 |
| Nemotron | 43/87 | 8/29 | 1/6 | 6/6 | 1/17 |
| Gemma | 65/87 | 15/29 | 3/6 | 6/6 | 6/17 |

The final three columns require a correct response in every position. In the 51 presentations of 17 summaries with no explicit machine error evidence, Nemotron selected the explicit negative 34 times. Gemma did so 15 times. This error would matter in a log review. A missing signal must not be summarized as an all-clear.

For later FDA descriptions in their original wording, we use the 22-item sensitivity analysis that follows the question. The broader 23-item reviewer reference includes a failed self-test without an explicit message or log entry. [Later reports and comparison with a simple text rule](later.md)

Each summary appeared in three answer orders. We scored how many were correct in all three. Seventeen summaries leave the error evidence unspecified. An always-unknown baseline gets 17/29. A literal error/fault keyword check retrieves all six positive summaries and all six explicit negatives. These are rewritten examples from one reviewer who also supplied the labels. They test reading of the summaries, which often contain strong cues, and cannot estimate automatic extraction from raw narratives. Near-duplicate descriptions and the small, unrepresentative sample prevent a real-world performance estimate.

[Shortened examples](alarm-vignettes.csv) · [Scores by label](alarm-models.csv) · [Astra script](alarm_test.py)

## Execution and limits

Astra used the hosted Codex CLI model identifier `gpt-6.3-astra`, low effort. Each ephemeral context contained 29 items, randomized with a separate rotation schedule for every question. Each item appeared at most once per context. The runner requested letters, disabled memory and web search, and validated response lengths. All 64 surgical batches passed on the first attempt. The operator never fed reference answers to Astra. The 29 short device summaries formed one batch for each of three rotations. The hosted model ID is not an immutable snapshot.

The local reference runs used the original NVIDIA Nemotron 3 Nano 4B Q4_K_M and Google Gemma 4 E4B instruction-tuned QAT Q4_0 GGUF files on an M1 MacBook Air with 8 GB memory. Each weight file matched the publisher’s SHA-256. E4B is Google’s effective-size designation. The Mini’s previously installed Gemma 4 12B differs from the requested four-billion-scale model. The comparison uses the E4B edition selected in the Mini session.

Local models receive independent prompts using each checkpoint’s chat template with thinking disabled. The model selects the highest immediate score among valid next-letter tokens. Astra generated multiple letters in sequence. It could use context from other questions and can spend more compute before answering. Comparing these results does not isolate the effect of model size, architecture or training. A fairer follow-up would use the same isolated response protocol everywhere.

## Reproduce

Use the repository root. Keep weights, input caches and per-item results in a private temporary directory outside version control. Use separate empty directories for independent repetitions. Review [annotation terms](../specialty-cohorts.md) first. Only aggregate model results are published.

To reproduce the historical quiz inputs, use a checkout with Air commit `c9550b6` in its history. Extract the original CSV privately and verify SHA-256 `e13891348b538f9343d2d1c79515b081cb0db934c53ae6ea99f3d1b91f112c06`. Both runners verify this digest when the variable below is set. Without it, they use the shortened examples, which constitute a different experiment. Never compare a new run on those examples with the archived scores as a replication.

~~~sh
export PYTHONPATH=research
work=$(mktemp -d)
export AISURGERY_ORIGINAL_QUIZ="$work/original-quiz.csv"
git show c9550b6a1aa04ee8027783d343ca5cf28a3130e9:reports/screening/alarm-vignettes.csv > "$AISURGERY_ORIGINAL_QUIZ"
shasum -a 256 "$AISURGERY_ORIGINAL_QUIZ"
python3 -B reports/screening/astra_eval.py "$work"
python3 -B reports/screening/alarm_test.py "$work/alarms"
diff -u reports/screening/alarm-scores.csv "$work/alarms/alarm-scores.csv"
~~~

Astra requires a signed-in Codex CLI with access to this model. The scorer uses NumPy. Hosted results can change. Run the local models as described in [the local setup](local.md). To rebuild the guide from checked aggregate tables, run `PYTHONPATH=research python3 -B reports/screening/summarize.py`. Use `--work "$work"` only with original private response files to recompute the surgical and local device aggregates. Shortened quiz outputs are excluded. The Astra device summary input is the fixed, reviewed `alarm-scores.csv` compared above.
