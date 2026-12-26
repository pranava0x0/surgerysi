# Can a small image model follow the order of two movements?

**Neither checkpoint got both clips right on any of the 80 held-out paired trials.** Each got 40 of 160 individual answers right with all the frames in order. Picking one letter every time gives the same individual score by construction.

We used two real pretrained image-language models. We supplied the frames as a contact sheet. Failure here could come from the size of the shapes, reading order, the answer format or a combination. This test cannot tell us how the models would perform on native video or on surgical imagery.

[All results by session](../data/vision_eval.csv) · [Inference code](../research/vision_eval.py) · [Stimulus generator and scoring rules](paired-controls.md)

## Controlled comparison

The generator created 40 pairs in eight synthetic sessions with seed 620. A shape moves out and back, followed by a second shape. The two clips in a pair exchange the order of these movements. The question, answer choices and set of frames stay the same. Scoring requires the model to change its answer correctly. The four answer rotations are repeated measures.

| Input | SmolVLM 256M · clips | 500M · clips | 256M · pairs | 500M · pairs |
|---|---:|---:|---:|---:|
| Ordered frames | 40/160 | 40/160 | 0/80 | 0/80 |
| Identically shuffled frames | 41/160 | 40/160 | 0/80 | 0/80 |
| Endpoints only | 40/160 | 40/160 | 0/80 | 0/80 |
| Question and options | 40/160 | 40/160 | 0/80 | 0/80 |
| Options only | 40/160 | 40/160 | 0/80 | 0/80 |

These are sessions 5–8, with 20 distinct pairs. Both models also ran on sessions 1–4. Over all 40 pairs, 256M solved two of 160 ordered pair rotations and 500M solved zero. No prompts were selected on the basis of the held-out scores. Identical inputs in every control force a deterministic model to give the same answer to both clips. A zero paired score there checks the harness. A one-letter rule gets 25% of individual answers right. Independent random guessing would average 6.25% on pairs, but guesses from the two related inputs need not be independent.

## What entered the image model

Each of 17 original 104 × 56 frames was resized by nearest neighbor to 154 × 83 within a 512 × 512 white sheet, three per row in reading order. The last tile is blank. The two endpoint images occupy the first two slots for the endpoint control. The full sheet uses 64 visual tokens. For non-image tests the image placeholder and reading-order instruction are absent.

We loaded [SmolVLM 256M](https://huggingface.co/mlx-community/SmolVLM-256M-Instruct-4bit/tree/69cb5195f414ceb6398c5581254673d2c6c8d0d8) and [SmolVLM 500M](https://huggingface.co/mlx-community/SmolVLM-500M-Instruct-4bit/tree/462811eef5e83cee4df69ef545b31cd6adf0cc50) as four-bit MLX conversions. For each prompt we scored the four next-token alternatives consisting of a space and A, B, C or D. We took the highest logit. This measures forced choice. A model might generate a different answer without the constraint.

We reused embeddings for identical image inputs, and reused the prediction for exact duplicate prompts on the same image. We checked the first visual prediction against a full forward pass for each model. Each checkpoint produced scores for 1,600 trials. The simpler [pixel rule](paired-controls.md) sees the original frames separately. Its perfect score verifies that the event is available in the source. It does not give a fair comparison with a model looking at a small sheet.

## Can they name a color?

After seeing the low motion scores, we tried a simpler problem. Each picture contained one solid color. Both models picked the correct word on **4 of 4** colors. Asked to give the corresponding letter instead, each scored **4 of 16** across four answer orders. The word prompts omitted the options. The pictures were large and plain, and the primary colors differed from the original shape palette. This diagnostic raises a question about the response format but does not isolate it. [Color scores](../data/vision_check.csv) · [Code](../research/vision_check.py)

## Could a word answer fix the motion score?

We ran a second, exploratory test with 40 new pairs (seed 621), now using the four colors in the solid-color check. We took the first randomly assigned option order per pair, included the same labeled list in both prompts and changed the response instruction and candidate tokens. Both versions used the same 17-frame sheet per clip. All eight new sessions count. Since the palette, seed and rotation count changed, compare the two formats within this run.

| SmolVLM | Response | Clips right | Pairs where the predicted color changed | Both right |
|---|---|---:|---:|---:|
| 256M | Letter | 12/80 | 9/40 | 0/40 |
| 256M | Word | 19/80 | 2/40 | 0/40 |
| 500M | Letter | 19/80 | 0/40 | 0/40 |
| 500M | Word | 23/80 | 0/40 | 0/40 |

Changing the answer format raised both individual scores in this sample. Neither model solved a pair in either format. The 500M model never changed its predicted color when the order changed. A letter-only scoring problem cannot explain the entire result. The small shapes may still be hard to resolve. [Follow-up scores](../data/vision_format.csv) · [Code](../research/vision_format.py)

## Reproduce

On Apple silicon with Python 3.11, use an isolated environment with `mlx-vlm==0.8.6`, `mlx==0.33.0`, `transformers==5.27.1`, `numpy==2.4.6` and `Pillow==13.0.0`. Use an empty working directory for the default seed and pinned model snapshots.

~~~sh
work=$(mktemp -d)
python -B research/vision_eval.py SmolVLM-256M --work "$work"
python -B research/vision_eval.py SmolVLM-500M --work "$work"
{ cat "$work/SmolVLM-256M.csv"; tail -n +2 "$work/SmolVLM-500M.csv"; } | diff -u data/vision_eval.csv -
python -B research/vision_check.py "$work" | diff -u data/vision_check.csv -
python -B research/vision_format.py "$work" | diff -u data/vision_format.csv -
~~~

The runner uses local computation. No synthetic frames need to leave the machine. A further test could vary resolution before trying a model that accepts a sequence of separate frames. Use independently filmed scenes before considering any transfer claim.
