# How much can a clock tell us about hysterectomy?

A gradient-boosted model given only the time since a recording began identified the surgical phase **47.6%** of the time across seven unseen hysterectomy recordings. Always guessing the most common phase got **25.0%**. The clock model missed all **263 seconds labeled specimen removal** across four recordings.

[Aggregate results](../data/gyn_eval.csv) · [Reproduction code](../research/gyn_eval.py)

## Data and prediction task

AutoLaparo consists of 21 laparoscopic hysterectomy recordings collected at Prince of Wales Hospital in Hong Kong between October and December 2018. We used the public SurgMLLMBench phase annotation export, pinned at `e1e6bb2372ab7d0fc92012c5cc1bd26d2e0b9893`. It contains 55,183 labeled seconds in 14 development recordings and 28,060 in seven held-out recordings, with contiguous frame indices and seven phases. We fit to the entire released development split. The original AutoLaparo protocol allocates 10 recordings to train, four to validation and seven to test. Each fit used the development labels. The elapsed-time models used only the zero-based frame index converted from seconds to minutes. Raw footage requires a request to AutoLaparo. We obtained the derivative open annotation files from their publisher for this noncommercial research audit and published only aggregate calculations. [AutoLaparo paper](https://arxiv.org/html/2208.02049#S3.SS1) · [Dataset and terms](https://autolaparo.github.io/) · [Pinned SurgMLLMBench export](https://huggingface.co/datasets/KIST-HARILAB/SurgMLLMBench/tree/e1e6bb2372ab7d0fc92012c5cc1bd26d2e0b9893/SurgMLLMBench/AutoLaparo)

## Results on seven complete recordings

Each recording has equal weight in the main accuracy. The interval resamples seven whole recordings 10,000 times, with the fitted models fixed. It describes variability across this small test set and excludes training variation and hospital-to-hospital differences. Balanced accuracy here averages recall across seven phases and pools seconds within each phase.

| Model and input | Mean recording accuracy | 95% recording bootstrap | Pooled accuracy | Balanced accuracy |
|---|---:|---:|---:|---:|
| Always guess the most frequent training phase | 25.0% | 20.7–29.0% | 25.1% | 14.3% |
| Logistic regression with a smooth elapsed clock | 45.9% | 34.1–53.9% | 45.3% | 30.6% |
| Gradient boosting with the elapsed clock | 47.6% | 40.2–53.5% | 47.5% | 32.9% |
| Logistic regression with the fraction of the final recording length | 52.0% | 47.9–55.7% | 52.4% | 36.8% |

The paired gain of elapsed-time logistic regression over the majority guess was **20.9 percentage points**, with a 12.1–27.5 point recording bootstrap interval. The small difference between the elapsed-time models is descriptive. The final-length row uses hindsight because the eventual duration is unavailable while a case is in progress. These independently fit models estimate how much the recording clock can explain. AutoLaparo's original video models reported 75.62–78.29% test accuracy in Table 3. The different training budgets and scoring details prevent a head-to-head comparison. [Original benchmarks](https://arxiv.org/html/2208.02049#S3.SS1)

## Where the clock fails

| Ground truth phase | Recordings with phase | Labeled seconds | Seconds recognized by clock gradient boosting |
|---|---:|---:|---:|
| Preparation | 7 | 2,050 | 15.7% |
| Dividing ligament and peritoneum | 7 | 7,050 | 92.4% |
| Dividing uterine vessels and ligament | 7 | 5,703 | 35.6% |
| Transecting the vagina | 7 | 3,192 | 25.4% |
| Specimen removal | 4 | 263 | 0.0% |
| Suturing | 7 | 6,693 | 48.5% |
| Washing | 7 | 3,109 | 12.6% |

**Transitions.** The boosted clock scored 33.5% within one minute on either side of a phase change, versus 51.2% farther away. The annotation can switch between phases during an operation. The authors discuss different ways surgeons order phases 2 and 3. These distinctions drive a benchmark in which timing alone is useful on average and unreliable on specific phases. [AutoLaparo annotation protocol](https://arxiv.org/html/2208.02049#S2.SS3)

**Changed clock.** On those same recordings with clock readings multiplied by 0.8 or 1.2, boosted accuracy fell to 38.8% and 38.5%. The logistic model scored 45.3% and 44.1%. This sensitivity check simulates disagreement between pace and the clock. It leaves all reference labels and recordings fixed.

**A flawed split.** We sampled 5,575 labels from the same seven test recordings, approximately 20%, and deliberately revealed the remaining labels to a nearest-time lookup. It scored **99.7%** on the sampled seconds, about equal to copying an answer a second or two away. The independent elapsed-time models kept whole cases separate and scored **45.2%** and **47.0%** on those same sampled seconds. This is a demonstration of leakage within recordings. It gives no evidence about whether leakage affected any published score.

## A visual model test worth running next

Run the same model on permitted, held-out footage with the original frames, a blank frame, and a clip from another case at a matched elapsed time with a different reference phase. Keep the prompt, number of frames, and time hint fixed. In a second pair of runs, give the original footage with its own timestamp and with a shifted timestamp. Freeze this design and compare against the clock baselines with paired recording-level intervals. A visual model that follows the shifted timestamp or answers consistently when the clip changes may rely on workflow timing.

Record phase recall, false labels per case, and case-level delay at transitions. Grade specimen removal separately because most cases and seconds belong to other phases. Add an external hospital with enough events to score rare stages, use full recording groups, then test disjoint surgeons or operating periods if the authorized data provide those fields. This dataset describes one procedure, one hospital, and three months of recordings. The labels refer to the preprocessed recording's point in time and do not establish the wall clock of an operation. They contain no patient outcomes for this evaluation.

## Reproduce

Run from the repository root. The reported run used Python 3.11, NumPy 2.4.6 and scikit-learn 1.9.1. The script verifies the hashes of two annotation files totaling about 25 MB, checks that recording IDs do not cross the development boundary, and prints aggregates. The logistic model uses eight knots and a cubic spline with regularization. Boosting uses 75 iterations, 15 leaves per tree, and at least 150 training labels per leaf. No search uses the held-out labels. The report and CSV omit recording identifiers.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python research/gyn_eval.py --cache /tmp/ss-gyn \
  | diff -u data/gyn_eval.csv -
```
