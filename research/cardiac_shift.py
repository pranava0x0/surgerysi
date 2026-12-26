"""Replay monthly readmission recalibration using 30-day outcomes available at the time."""
import argparse
import csv
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit
from sklearn.metrics import log_loss

from cardiac_eval import (
    HOLDOUT_START, TRAIN_END, bootstrap_indices, logistic, read_input, score,
)

FEATURES = ["age", "female"]
FOLLOW_UP_DAYS = 30
WINDOW_DAYS = 180


def replay(frame):
    train = frame[frame.date < TRAIN_END]
    evaluation = frame[frame.date >= HOLDOUT_START].copy()
    model = logistic().fit(train[FEATURES], train.readmission.astype(int))
    log_odds = pd.Series(model.decision_function(frame[FEATURES]), index=frame.index)
    evaluation["locked_rate"] = train.readmission.mean()
    evaluation["locked_logistic"] = expit(log_odds.loc[evaluation.index])
    evaluation["month"] = evaluation.date.dt.to_period("M")
    window_sizes = []
    for month in sorted(evaluation.month.unique()):
        cut = month.start_time - pd.Timedelta(days=FOLLOW_UP_DAYS)
        start = cut - pd.Timedelta(days=WINDOW_DAYS)
        history = frame[(frame.date >= start) & (frame.date < cut)]
        event_rate = history.readmission.mean()
        if not 0 < event_rate < 1:
            raise ValueError("Rolling window must contain both outcomes")
        past_score = log_odds.loc[history.index].to_numpy()
        intercept_delta = brentq(lambda offset: expit(past_score + offset).mean() - event_rate, -30, 30)
        mask = evaluation.month.eq(month)
        evaluation.loc[mask, "recent_rate"] = event_rate
        evaluation.loc[mask, "updated_intercept"] = expit(log_odds.loc[evaluation.index[mask]] + intercept_delta)
        window_sizes.append(len(history))
    return evaluation, min(window_sizes), max(window_sizes)


def aggregate(evaluation, minimum_history, maximum_history):
    arms = ["locked_rate", "locked_logistic", "recent_rate", "updated_intercept"]
    cohorts = {
        "all": np.ones(len(evaluation), dtype=bool),
        **{str(year): evaluation.date.dt.year.eq(year) for year in (2013, 2014)},
        **{str(period): evaluation.date.dt.to_period("Q").eq(period)
           for period in sorted(evaluation.date.dt.to_period("Q").unique())},
        "recorded_female": evaluation.gender.eq("Female"),
        "recorded_male": evaluation.gender.eq("Male"),
    }
    month_samples = list(bootstrap_indices(evaluation.month.astype(str).to_numpy()))
    for cohort, mask in cohorts.items():
        subset = evaluation[mask]
        actual = subset.readmission.astype(int).to_numpy()
        locked_errors = {name: (actual - subset[name].to_numpy()) ** 2
                         for name in ("locked_logistic", "locked_rate")}
        for arm in arms:
            prediction = subset[arm].to_numpy()
            error = (actual - prediction) ** 2
            row = {
                "cohort": cohort, "model": arm, "test_n": len(subset),
                "test_events": actual.sum(), "window_min_n": minimum_history,
                "window_max_n": maximum_history, **score(actual, prediction),
                "log_loss": log_loss(actual, prediction),
            }
            for reference, locked_error in locked_errors.items():
                delta = error - locked_error
                name = "brier_delta_vs_" + reference
                row[name] = delta.mean()
                low, high = "", ""
                if cohort == "all":
                    low, high = np.quantile([delta[indices].mean() for indices in month_samples], [.025, .975])
                row[name + "_lo"] = low
                row[name + "_hi"] = high
            yield row


def verify_cutoff(frame, predictions):
    """Flipping all labels on or after one cutoff must leave that month's forecasts unchanged."""
    lag = pd.Timedelta(days=FOLLOW_UP_DAYS)
    dates = set(frame.date)
    month = next(m for m in sorted(predictions.month.unique())
                 if m.start_time - lag in dates and m.start_time - lag >= HOLDOUT_START)
    cutoff = month.start_time - lag
    changed = frame.copy()
    mask = changed.date >= cutoff
    changed.loc[mask, "readmission"] = ~changed.loc[mask, "readmission"]
    altered, _, _ = replay(changed)
    select = predictions.month <= month
    cols = ["locked_rate", "locked_logistic", "recent_rate", "updated_intercept"]
    np.testing.assert_array_equal(predictions.loc[select, cols], altered.loc[select, cols])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Use the pinned R data file from local disk")
    parser.add_argument("--output", type=Path, default=Path("data/cardiac_shift.csv"))
    args = parser.parse_args()
    frame = read_input(args.input)
    evaluation, minimum, maximum = replay(frame)
    verify_cutoff(frame, evaluation)
    rows = list(aggregate(evaluation, minimum, maximum))
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows({
            k: f"{v:.6f}" if isinstance(v, (float, np.floating)) else v
            for k, v in row.items()
        } for row in rows)


if __name__ == "__main__":
    main()
