# Answer order reversed the model ranking

Two Qwen models answered the same heart and gynecology questions with no images. In both specialties the smaller model scored higher when given the choices as stored. The larger model won when we moved every answer through each possible position.

[Aggregate scores](../data/language_eval.csv) · [Question selection and reuse limits](specialty-cohorts.md) · [Inference](../research/language_eval.py) · [Scoring](../research/language_scores.py)

| Generated scene questions | Heart, original | Heart, four orders | Gynecology, original | Gynecology, four orders |
|---|---:|---:|---:|---:|
| Always choose A | 93.6% | 25.0% | 97.0% | 25.0% |
| Longest option, split ties | 53.2% | 53.2% | 71.2% | 71.2% |
| Qwen2.5 0.5B | 79.5% | 34.6% | 93.9% | 40.2% |
| Qwen2.5 1.5B | 64.1% | 59.0% | 78.8% | 72.0% |

Only **3 of 78** heart questions and **3 of 33** gynecology questions were consistently correct in every position for 0.5B. The 1.5B model got **30 of 78** and **19 of 33** right in every position. Rotation changes which letters stand for each possible answer. It preserves option length, wording and relative circular order. We tested four of 24 permutations.

## Which questions were scored?

We selected four-choice heart and gynecologic items using the [procedure and task filters](../research/specialty_items.py) on a fixed [SurgAtlas release](https://huggingface.co/datasets/filbel/SurgAtlas/tree/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b). The headline comparison uses questions about visible scenes from the authors’ generated test split that holds out source videos. These come from 32 heart and 10 gynecology videos. The correct option was first in 73 of 78 and 32 of 33 questions. We cannot determine how often the checkpoint training data included similar material.

The full run covered 204 generated and 28 expert-reviewed questions, including topics outside the scene filter. Each model scored 232 items in two conditions and four rotations, giving 1,856 forced choices. The CSV reports the releases separately. The scene subsets sit inside the full cohorts. Only one expert-reviewed gynecology item met the scene filter. One heart video appears in both releases. Avoid pooling or inferring a specialty ranking from these groups.

## What did the words give away?

We hid the question, kept all the options and asked which was correct. The smaller model chose A on all 444 scene trials in this condition. The larger model scored 53.8% for heart and 67.4% for gynecology on choices alone.

| Paired difference in percentage points, four orders | Heart (95% interval) | Gynecology (95% interval) |
|---|---:|---:|
| 1.5B over 0.5B with question | +24.4 (+16.0 to +31.6) | +31.8 (+17.2 to +42.4) |
| 1.5B over longest option | +5.8 (−10.9 to +23.1) | +0.8 (−25.0 to +21.8) |
| Adding the question to 0.5B | +9.6 (+3.9 to +14.9) | +15.2 (+7.3 to +22.3) |
| Adding the question to 1.5B | +5.1 (−0.3 to +10.9) | +4.5 (−9.7 to +17.9) |

The larger model’s lead over the smaller model survived this resampling check. Its lead over choosing the longest option remains uncertain. Similar totals can hide very different successes.

**When the longest answer was wrong.** In an exploratory breakdown after seeing the main results, 1.5B answered 50.0% correctly on the 36 heart questions with a strictly shorter correct answer. On the nine such gynecology questions it scored 75.0% with the question and 36.1% without. For the 23 gynecology questions where the right answer was uniquely longest, the corresponding scores were 70.7% and 79.3%. One top-length tie in each specialty remains in the main comparison only. Question counts this small warrant another test with balanced answer lengths before drawing conclusions about how the model reasons.

## How we scored the models

We used the MLX four-bit conversions of Qwen2.5 Instruct [0.5B](https://huggingface.co/mlx-community/Qwen2.5-0.5B-Instruct-4bit/tree/a5339a4131f135d0fdc6a5c8b5bbed2753bbe0f3) and [1.5B](https://huggingface.co/mlx-community/Qwen2.5-1.5B-Instruct-4bit/tree/8b403126fc14f14cfc99bb4cfa72ecbc129ea677). For each input we picked the highest next-token score among A, B, C and D. Free responses might differ. Each rotation was a fresh prompt. We checked batched and individual predictions for the first item under each condition. This is our own text control. We cannot infer the effect of answer order on any published video model score.

Each question gets equal weight. We average its four rotation scores before calculating an interval. The 95% intervals use 5,000 bootstrap draws of whole source videos with replacement, seed 620. Comparisons use the same draws for both methods. A single source has no interval. The CSV also reports accuracy weighting each source equally, the count of A predictions, the share of items that retained the same answer across positions and the share always correct. Model rows with the question report the paired gain over hiding it. Paired comparison rows give differences in proportions. The small set of videos limits precision. We made several exploratory comparisons without multiplicity adjustments.

## Next test

Keep each question fixed and give one video model the matching clip, a clip from another case at a similar time, a frozen frame and no image. Have independent reviewers check whether the answer is visible and whether it requires movement. Compare the correct clip against every control on the same source groups. Include enough items where the longest option is wrong. Check footage rights and training overlap first.

## Reproduce

Use an empty working directory on Apple silicon. Our inference environment used Python 3.11, `mlx==0.33.0`, `mlx-lm==0.32.2`, `transformers==5.27.1` and `numpy==2.4.6`. The scripts download the pinned files and keep prompts, weights and individual predictions outside the repository.

~~~sh
work=$(mktemp -d)
python -B research/language_eval.py Qwen2.5-0.5B --work "$work"
python -B research/language_eval.py Qwen2.5-1.5B --work "$work"
python -B research/language_scores.py "$work" | diff -u data/language_eval.csv -
~~~
