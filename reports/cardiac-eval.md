# Can two facts predict outcomes after heart bypass surgery?

We fit two machine learning models using age and recorded gender, then scored them on 1,158 later operations in a public coronary artery bypass grafting teaching dataset. Logistic regression and boosted trees ranked deaths similarly. Neither beat the constant training rate on readmission. Adding days spent in hospital improved the boosted death model on paper. These days would be unknown before the operation.

## Held-out results

We trained on 1,000 operations in 2011–2012. We left a 30-day gap of 47 operations before the holdout started on January 1, 2013, allowing the training outcomes time to occur. The test data contain 38 deaths and 262 readmissions in 18 months of 2013–2014. Both endpoints are measured from surgery, using the source labels. We discarded the gap from both sides. Surgery dates determined the split and bootstrap blocks. The model inputs excluded them. The operation was the analysis unit. [qicharts2 data manual](https://anhoej.github.io/qicharts2/reference/cabg.html) · [Dataset vignette](https://anhoej.github.io/qicharts2/articles/qicharts2.html#case-3-coronary-artery-bypass-graft)

| Features and model | 30-day death AUROC | Death average precision | 30-day readmission AUROC | Readmission average precision |
|---|---:|---:|---:|---:|
| Assign everyone the training rate | .500 | .033 | .500 | .226 |
| Logistic regression, age only | .746 [.657, .823] | .210 | .490 [.455, .530] | .229 |
| Logistic regression, age and gender | .750 [.678, .811] | .107 | .465 [.436, .497] | .222 |
| Boosted trees, age and gender | .753 [.672, .824] | .159 | .475 [.439, .506] | .220 |
| Logistic regression, add days in hospital | .756 [.686, .822] | .164 | .512 [.480, .544] | .229 |
| Boosted trees, add days in hospital | .793 [.686, .875] | .323 | .537 [.497, .570] | .250 |

AUROC measures how often an operation with the outcome gets a higher score than one without it, with half credit for ties. Average precision emphasizes how many flagged operations actually have the outcome across thresholds. Its constant baseline is the test event rate. The intervals use 1,000 test month resamples with the fitted models held fixed. There were only 18 months to resample. [AUROC documentation](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html) · [Average precision documentation](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)

**Model complexity.** Age alone ranked deaths about as well and had a higher average precision than either model using age and gender. With both inputs, the boosted trees improved death AUROC by .0035 over logistic regression. The paired interval ran from −.061 to +.064. The boosted model predicted about 33 deaths in total and logistic about 32. We observed 38. For readmission they predicted 242 and 238 against 262 observed. The Brier score, the mean squared error of the predicted probabilities, was .0303 for the preoperative death trees and .0309 for logistic. Readmission Brier scores for both fitted models were worse than the constant .1755. Matching the total number of events alone would leave calibration at different risk levels unresolved.

**Who was missed by the averages.** For 2013, the two-input logistic model predicted about 150 readmissions and there were 154. For 2014, it predicted 88 and there were 108. Across both years, it predicted 36 readmissions among the 214 operations recorded as female and there were 60. Among the 944 recorded as male, it predicted 202 and there were 202. The mortality AUROC of the same model was .517 for the female subgroup and .821 for the male subgroup. With only ten deaths in the first subgroup and 28 in the second, these estimates call for a larger independent check.

**Timing.** After allowing the trees to see days in hospital, death average precision rose from .159 to .323. The feature can reflect events that occur after the intended prediction, including the outcome itself. The shift is a diagnostic for timing leakage. It does not establish that a live preoperative system could replicate the difference. Testing readmission at discharge would require a new cohort defined among survivors, an explicit start time and checks for competing death. These data do not include event order.

**Shuffled-label check.** In one repeat, logistic regression trained on randomly permuted death labels still scored .740 AUROC. A score that happens to increase with age can rank outcomes in a cohort where age already carries most of the signal. Ranking barely reflects the size of the coefficients. Across 250 shuffled fits, mortality AUROC ranged from .251 to .750 in the middle 95%. Seven of 250 shuffled fits matched or exceeded the actual logistic score. Check whether apparent improvements survive the simple age baseline and whether probabilities match event frequencies.

## Limits and next test

The package lists individual bypass operations and withholds the source for privacy. We could not verify hospital, population selection, whether the data were modified before release, or whether two rows come from the same person. The recorded gender field has two categories. The smallest displayed subgroup has ten events. Per-year and gender breakdowns in the CSV are descriptive. Hospital, urgency, heart function, procedure details and patient grouping are missing.

The STS operative mortality definition also includes deaths after 30 days during the same hospitalization. A direct STS comparison requires the same endpoint and eligible operations, along with recorded inputs for the clinical score. For the next cardiac study, use de-identified registry data from at least two hospitals. Fit on earlier cases, test on later patients at a second hospital, compare with a locked preoperative score, and use a separate set for any local recalibration. Report calibration by procedure and year without using postoperative data at the preoperative decision point. [STS adult database specifications](https://www.sts.org/sites/default/files/ACSD_DataSpecificationsV4.20.pdf#page=1039) · [Méderi cardiac surgery repository](https://zenodo.org/records/19153030)

The Méderi deposit describes 1,486 procedures with risk predictions from published tools. Its full CSV returned HTTP 403 from our network. The CABG exercise uses only the public qicharts2 dataset and should remain labelled as a teaching benchmark.

## Reproduce

[Run script](../research/cardiac_eval.py) · [Aggregate results](../data/cardiac_eval.csv) · [Pinned dataset source](https://github.com/anhoej/qicharts2/blob/7246a1026062fa2e44b68b341538bec2e4e275c5/data/cabg.rda)

The script verifies the source digest, loads the table in memory and writes only aggregate model metrics. With Python 3.11, install `numpy==2.4.6 pandas==3.1.2 scipy==1.17.1 scikit-learn==1.9.1 pyreadr==0.5.9` in a virtual environment. Run `python -B research/cardiac_eval.py` from the repository root. All model settings are fixed in the script. No case-level data or trained weights are included here.
