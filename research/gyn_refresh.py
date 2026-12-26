"""Replay perfect periodic phase confirmations on held-out AutoLaparo recordings.

Requires the two verified annotation files in the gyn_eval cache.
"""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from gyn_eval import PHASES, annotation_bytes, boosted, bootstrap_case_mean, parse

INTERVALS = (5, 10, 15)
FIELDS = ("interval_min", "model", "metric", "slice", "estimate", "lower", "upper", "cases", "seconds")


def confirmation_features(times, truth, groups, interval):
    # Build each recording independently. No value depends on its final length.
    elapsed = np.rint(times * 60).astype(int)
    age = elapsed % interval
    latest = np.empty_like(truth)
    previous_60 = np.full(len(truth), False)
    for case in np.unique(groups):
        idx = np.flatnonzero(groups == case)
        if not np.array_equal(elapsed[idx], np.arange(len(idx))):
            raise ValueError("Noncontiguous recording clock")
        latest[idx] = truth[idx[elapsed[idx] - age[idx]]]
        transitions = np.flatnonzero(np.diff(truth[idx])) + 1
        for tick in transitions:
            previous_60[idx[tick:tick + 60]] = True
    one_hot = np.eye(len(PHASES), dtype=np.int8)[latest]
    inputs = np.column_stack((times, age / 60, one_hot))
    return inputs, latest, age > 0, previous_60


def case_mean(values, group, keep):
    by_case = [values[(group == case) & keep].mean() for case in np.unique(group[keep])]
    lo, hi = bootstrap_case_mean(by_case)
    return np.mean(by_case), lo, hi, len(by_case), keep.sum()


def evaluate(train, test):
    train_time, _, train_truth, train_groups = train
    time, _, truth, groups = test
    if set(train_groups) & set(groups):
        raise ValueError("Development and test recordings overlap")
    clock = boosted().fit(train_time[:, None], train_truth)
    clock_preds = clock.predict(time[:, None])

    for minutes in INTERVALS:
        interval = minutes * 60
        train_x, _, train_mask, _ = confirmation_features(train_time, train_truth, train_groups, interval)
        x, latest, known_future, after_change = confirmation_features(time, truth, groups, interval)
        refresh = boosted().fit(train_x[train_mask], train_truth[train_mask])
        models = {
            "Clock only": clock_preds,
            "Keep last confirmation": latest,
            "Clock and last confirmation": refresh.predict(x),
        }
        scores = {name: (preds == truth).astype(float) for name, preds in models.items()}
        slices = {
            "all": known_future,
            "first_minute_after_change": known_future & after_change,
            "phase_differs_from_confirmation": known_future & (truth != latest),
        }
        for name, correct in scores.items():
            for slice_name, mask in slices.items():
                if mask.any():
                    yield (minutes, name, "case_macro_accuracy", slice_name,
                           *case_mean(correct, groups, mask))
            for phase, phase_name in enumerate(PHASES):
                mask = known_future & (truth == phase)
                if mask.any():
                    yield (minutes, name, "phase_recall", phase_name, correct[mask].mean(),
                           "", "", len(np.unique(groups[mask])), mask.sum())
        delta = scores["Clock and last confirmation"] - scores["Keep last confirmation"]
        for slice_name, mask in slices.items():
            if mask.any():
                yield (minutes, "Clock and last confirmation", "gain_vs_keep_last", slice_name,
                       *case_mean(delta, groups, mask))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    cache = parser.parse_args().cache
    if not (cache / "train.json").is_file() or not (cache / "test.jsonl").is_file():
        raise SystemExit("Populate the annotation cache with gyn_eval.py first")
    train = parse(annotation_bytes("train", cache), "train")
    test = parse(annotation_bytes("test", cache), "test")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    for row in evaluate(train, test):
        writer.writerow([f"{value:.6f}" if isinstance(value, (np.floating, float)) else value
                         for value in row])


if __name__ == "__main__":
    main()
