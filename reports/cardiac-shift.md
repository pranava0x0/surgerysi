# Can recent cases correct readmission forecasts?

On 1,158 later bypass operations, updating a model each month moved its total forecast from about 238 to 250 readmissions. There were 262. A simple rolling rate reached the same total and had a lower mean squared probability error. The model update still underestimated readmissions in cases recorded as female.

## Replay

We used the same 1,000 early operations, 47-case training gap and 1,158 later operations as the [cardiac model comparison](cardiac-eval.md). The fixed logistic model uses age and recorded gender. On the first day of each test month, we used the preceding 180-day window ending 30 days earlier. An operation on that cutoff day was ineligible. Each window contained 292–423 operations. This gives labels time to mature under the dataset’s 30-day outcome definition. The public file has no timestamps for when labels actually became available. [Dataset documentation](https://anhoej.github.io/qicharts2/reference/cabg.html)

We compared four policies on the same operations. Two never change after training, the training readmission rate and the logistic model. The two monthly policies use the same historical cases. The rolling rate gives everyone that month the same probability. The intercept update moves the probabilities of the logistic model up or down until their mean, calculated over the historical window, equals the window’s observed rate. It keeps the effects of age and gender fixed. No subgroup was used for separate tuning. Flipping labels on and after a monthly cutoff left all forecasts through that month unchanged.

## Results

| Policy | Total forecast | Brier score | AUROC |
|---|---:|---:|---:|
| Locked training rate | 237.4 | .175514 | .500 |
| Locked logistic model | 237.5 | .177030 | .465 |
| Monthly rolling rate | 249.8 | .175357 | .516 |
| Monthly model intercept | 249.6 | .176906 | .490 |

Brier score is the mean squared error of the probabilities. Lower is better. Updating the model intercept changed it by −.000124 versus the locked model, with a paired interval from −.001565 to +.001039. The rolling rate improved over the locked logistic model by .001673, with a paired interval for the change of −.003194 to −.000331. Against the locked constant rate, the rolling rate's change was −.000157, with a paired interval of −.001635 to +.001028. These intervals resample 18 test months 1,000 times using the predictions already calculated. Adjacent rolling windows share cases. The intervals are descriptive checks on this series. [Brier score documentation](https://scikit-learn.org/stable/modules/model_evaluation.html#brier-score-loss)

| Operations | Observed readmissions | Locked model | Updated model | Rolling rate |
|---|---:|---:|---:|---:|
| 2013, n=729 | 154 | 149.9 | 145.2 | 144.7 |
| 2014, n=429 | 108 | 87.6 | 104.4 | 105.1 |
| Recorded female, n=214 | 60 | 35.8 | 38.1 | 46.6 |
| Recorded male, n=944 | 202 | 201.7 | 211.5 | 203.3 |

The quarterly breakdown shows when the update helped. In 2013 Q3 the updated model moved its forecast down from 40.7 to 36.4 while 47 readmissions occurred. In 2014 Q1 it moved up from 44.1 to 51.9, closer to the 57 observed. An intercept can correct some shifts in the overall event rate while preserving a poor ordering of cases within the month. The recorded female subgroup remained underpredicted by about 22 readmissions after the update. Removing the age and gender terms and using the rolling rate narrowed the gap to about 13 in this cohort.

These results are from a public teaching dataset that omits hospital and patient-linkage details. The replay measures forecasts made from past labels under a known window. It cannot show that using a forecast improves care, or why the rate changed. A patient-level comparison at a second hospital should freeze window, follow-up, delayed data rules and performance thresholds in advance. Keep both a fixed and rolling rate as comparators when testing added clinical variables.

## Reproduce

Run `python -B research/cardiac_shift.py` with the dependencies listed in the [cardiac evaluation](cardiac-eval.md#reproduce). The script verifies the pinned source digest and writes only aggregate outcomes. Use `--input` with a local copy to skip downloading.

[Reproduction script](../research/cardiac_shift.py) · [Aggregate results](../data/cardiac_shift.csv)
