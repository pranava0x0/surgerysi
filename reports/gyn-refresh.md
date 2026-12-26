# Does learning help between phase confirmations?

An idealized phase confirmation every five minutes made a simple copy rule much stronger than a model given only the clock. Copying the confirmed phase reached **74.5%** mean accuracy across seven held-out hysterectomy recordings. Boosting with the same phase labels reached **76.3%**. The **1.8-point** gain has a case-bootstrap interval from **−2.3 to +5.8 points**. When the phase had already changed, the confirmation-fed model was less accurate than the clock alone at this cadence.

[Results](../data/gyn_refresh.csv) · [Code](../research/gyn_refresh.py) · [Clock-only study](gyn-eval.md)

## Replay design

Each recording begins with a perfect reference phase from its existing annotation. The replay reveals another reference label every 5, 10 or 15 minutes, measured from the beginning of the preprocessed recording. The label exactly at a confirmation time is excluded from scoring. For each subsequent second, a model can use the current clock, time since confirmation and the last confirmed phase. It cannot use the rest of the recording, its final length or any more recent label. The same seconds are evaluated for all three methods within each cadence. The seven recordings are held out as complete units. [AutoLaparo](https://autolaparo.github.io/) · [Pinned annotation export](https://huggingface.co/datasets/KIST-HARILAB/SurgMLLMBench/tree/e1e6bb2372ab7d0fc92012c5cc1bd26d2e0b9893/SurgMLLMBench/AutoLaparo)

The clock-only gradient booster reuses the original settings and 14 development recordings. The confirmation-fed model uses identical boosting settings and one-hot encoding of the latest phase. It is fit once per cadence on the development recordings, omitting the confirmation seconds. The copy rule carries forward the latest label. Main accuracy gives each test recording equal weight. Paired intervals resample the same seven recordings 10,000 times with fitted models fixed.

## Correct phase between confirmations

| Confirmation interval | Confirmations across 7 test recordings | Scored seconds | Clock only | Copy confirmed phase | Clock + confirmed phase | Gain over copying (95% interval) |
|---|---:|---:|---:|---:|---:|---:|
| 5 minutes | 98 | 27,962 | 47.6% | 74.5% | 76.3% | +1.8 points (−2.3 to +5.8) |
| 10 minutes | 51 | 28,009 | 47.6% | 56.6% | 65.3% | +8.6 points (−1.9 to +17.5) |
| 15 minutes | 35 | 28,025 | 47.6% | 44.3% | 62.6% | +18.3 points (+9.5 to +27.3) |

Copying stays useful when updates are frequent. With longer gaps, the clock and confirmed phase together predict more changes than copying does. At 15 minutes, the stronger model still scores 13.7 points below its five-minute result.

## When the last confirmation is stale

| Slice and cadence | Clock only | Copy confirmed phase | Clock + confirmed phase |
|---|---:|---:|---:|
| First minute after annotated phase change, 5 minutes | 28.6% | 17.5% | 27.1% |
| First minute after annotated phase change, 10 minutes | 28.6% | 7.4% | 25.9% |
| First minute after annotated phase change, 15 minutes | 28.6% | 8.0% | 31.1% |
| Phase differs from confirmation, 5 minutes | 34.5% | 0.0% | 22.2% |
| Phase differs from confirmation, 10 minutes | 46.0% | 0.0% | 41.1% |
| Phase differs from confirmation, 15 minutes | 51.3% | 0.0% | 50.2% |

The stale-confirmation slice is defined using reference labels after scoring. It includes 7,052 seconds at five minutes, 12,172 at ten and 15,329 at fifteen. The copy rule is always wrong in this slice by definition. Higher average accuracy between confirmations can coexist with worse performance after the phase has moved on.

No scheduled test confirmation fell in specimen removal at any cadence. That phase occupied 263 labeled seconds in four recordings. The clock and copy rule missed every one. The confirmation-fed model recognized 0, 21 and 18 of those seconds at the 5-, 10- and 15-minute cadences. Recall therefore stayed below 8% even under perfect confirmations.

## Next check

A future permitted video model should be compared with **both** the clock and the copy rule. Score unchanged and changed phases separately. Replay with shifted confirmation schedules and report coverage of short phases. Test how delays and incorrect confirmations change the results before drawing conclusions about collecting confirmations from a person. This single-hospital simulation assumes perfect labels at fixed times. It measures no observer, workload or patient outcome.

## Reproduce

Use the same Python and library versions as the [clock-only evaluation](gyn-eval.md). Populate the verified annotation cache with that script first. This replay reads only the cached files and writes aggregate results. Its feature checks confirmed that truncating a recording leaves its retained prefix unchanged, and modifying nonconfirmation labels leaves all model inputs unchanged.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  python -B research/gyn_refresh.py --cache /tmp/ss-gyn | diff -u data/gyn_refresh.csv -
```
