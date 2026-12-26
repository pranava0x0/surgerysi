# Can the first seconds of robot motion predict a failed peg transfer?

The five-second motion models scored between **0.37 and 0.56 AUROC** across the two tabletop peg-transfer collections. At a threshold fixed during training, boosted trees flagged **7 of 41 failures** in the first collection and **0 of 13** in the second. Each model trained on one Óbuda Open-H collection and was scored on the other. The recordings cover the same two days, with three operators listed in the first collection and two in the second. The available files do not identify individual operators. [First collection](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/blob/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda/pegtransfer_1/meta/README.md) · [Second collection](https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/blob/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda/pegtransfer_2/meta/README.md)

## What the models see

Each test uses a fixed window of 150 or 300 samples at about 30 Hz. The inputs summarize the position and opening angle of both grippers relative to their starting states. Each channel contributes six summaries covering displacement, range and movement between samples. The models do not receive episode numbers, filenames, total length, images, camera pose, or outcome labels as inputs. Episodes shorter than the requested window are excluded. The starting-pose control only sees the initial coordinates and angles. The duration control deliberately uses the length of the full recording to show what hindsight can reveal.

The binary task separates terminal failures from clean finishes and successful recoveries. AUROC measures how well a score ranks failures above other transfers, where 0.50 is a tied constant ranking. Average precision summarizes how many flagged transfers are failures as the threshold shifts. Its constant-score baseline equals the failure proportion. Intervals resample whole episodes within label strata and could be too narrow if one operator contributes correlated episodes.

The alarm threshold is the 90th percentile of out-of-fold training scores among nonfailures. The test threshold stays fixed. Reported flags are counts of episodes over that threshold. They do not measure alarms per minute or how far an alert preceded a failure.

## Results

| First window | Held-out collection | Failure episodes | Logistic AUROC | Boosted trees AUROC | Start-pose AUROC | Boosted flags on failures / recoveries / clean finishes |
|---|---|---:|---:|---:|---:|---|
| 5 s | 1 | 41 | 0.531 | 0.557 | 0.562 | 7/41 · 2/30 · 26/145 |
| 5 s | 2 | 13 | 0.506 | 0.372 | 0.633 | 0/13 · 6/41 · 13/130 |
| 10 s | 1 | 41 | 0.547 | 0.523 | 0.549 | 5/41 · 1/30 · 12/145 |
| 10 s | 2 | 12 | 0.607 | 0.625 | 0.622 | 0/12 · 1/40 · 5/123 |

Every motion model's episode-bootstrap interval included 0.50. The ten-second boosted score in collection 2 was 0.625, with an interval of 0.454–0.764. Its frozen threshold still missed all 12 failures. Average precision was 0.118 versus a failure proportion of 0.069. Initial pose alone reached similar ranking and flagged all 175 episodes in that collection. This combination leaves setup effects and threshold transfer unresolved.

Nine trials from collection 2 ended before 300 samples, including one failure. Collection 1 had no such exclusions. Changes between horizons therefore include a change in which collection 2 trials were available. Final duration alone ranked failures below 0.50 AUROC in both directions. The relationship between duration and failure may differ by collection.

## What the study can support

All 400 Parquet files were public and hash-verified. The first collection includes 41 terminal failures and the second includes 13. The organizers distribute the failure episodes separately from the usual test split, so the evaluation joins those episodes using the released outcome labels. No video was downloaded. [Original split audit](peg-audit.md)

The fields provide episode outcomes, with no timestamp for the first sign of trouble or for the start of a recovery. A prefix may already contain the event. A useful follow-up would mark those events in authorized recordings, hold out operators and recording sessions, and score lead time alongside interrupts during successful retries.

## Reproduce

Python 3.11, PyArrow 27.0.0, NumPy 2.4.6 and scikit-learn 1.9.1. The run downloads about 44 MB of motion Parquet data and metadata, checks file sizes and SHA-256 digests against the pinned repository listing, and prints aggregate metrics. Keep the cache outside this repository. The source is the Óbuda University contribution to Open-H-Embodiment, CC BY 4.0. [Open-H publication](https://arxiv.org/abs/2604.21017) · [Results](../data/robot_eval.csv) · [Code](../research/robot_eval.py)

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -B research/robot_eval.py /tmp/ss-robotrun --download \
  | diff -u data/robot_eval.csv -
```
