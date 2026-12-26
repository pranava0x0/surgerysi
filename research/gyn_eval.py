"""Reproduce metadata-only surgical phase baselines on the published AutoLaparo split.

Usage: python research/gyn_eval.py --cache /tmp/ss-gyn > data/gyn_eval.csv
The cache contains two public SurgMLLMBench annotation exports. No frames are fetched.
Requires NumPy and scikit-learn. See reports/gyn-eval.md for versions and methods.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer


REVISION = "e1e6bb2372ab7d0fc92012c5cc1bd26d2e0b9893"
BASE = f"https://huggingface.co/datasets/KIST-HARILAB/SurgMLLMBench/resolve/{REVISION}/SurgMLLMBench/AutoLaparo/"
ANNOTATIONS = {
    "train": (
        "train/autolaparo_phase_train.json",
        "6c49d2c81b97ebd2f0280754bdfdb7c8fa5819eaedcf4aab924765fdf8a55091",
    ),
    "test": (
        "test/autolaparo_phase_test_answer.jsonl",
        "36626f1c2a17326587ea8055df669b65ea6c78270ecab1feec2b84d0491ce7d5",
    ),
}
PHASES = (
    "Preparation",
    "Dividing Ligament and Peritoneum",
    "Dividing Uterine Vessels and Ligament",
    "Transecting the Vagina",
    "Specimen Removal",
    "Suturing",
    "Washing",
)
SEED = 620
SCHEMA = ("evaluation", "model", "metric", "phase", "estimate", "lower", "upper", "cases", "frames")


def annotation_bytes(which, cache):
    path, digest = ANNOTATIONS[which]
    cache_file = None if cache is None else cache / ("train.json" if which == "train" else "test.jsonl")
    if cache_file and cache_file.is_file():
        payload = cache_file.read_bytes()
    else:
        with urlopen(BASE + path, timeout=60) as response:
            payload = response.read(26_000_001)
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError(f"Unexpected digest for {path}")
    if cache_file and not cache_file.exists():
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_bytes(payload)
    return payload


def parse(data, which):
    labels = {}
    records = json.loads(data) if which == "train" else map(json.loads, data.splitlines())
    for record in records:
        match = re.fullmatch(r"(\d+)/\1_frame(\d+)\.jpg", record["image"])
        if match is None:
            raise ValueError("Unexpected annotation path")
        case, frame = map(int, match.groups())
        label = record["conversations"][-1]["value"] if which == "train" else record["answer"]
        video = labels.setdefault(case, {})
        if frame in video:
            raise ValueError("Duplicate frame")
        video[frame] = PHASES.index(label)
    if len(labels) != (14 if which == "train" else 7):
        raise ValueError("Unexpected number of recordings")
    for video in labels.values():
        if sorted(video) != list(range(1, len(video) + 1)):
            raise ValueError("Recording has missing or noncontiguous labels")
    t, fraction, truth, groups = [], [], [], []
    for case, video in sorted(labels.items()):
        first = np.arange(len(video))
        t.extend(first / 60)  # Each indexed frame represents one second.
        fraction.extend(first / (len(video) - 1))
        truth.extend(video[frame] for frame in range(1, len(video) + 1))
        groups.extend([case] * len(video))
    return tuple(map(np.array, (t, fraction, truth, groups)))


def logit():
    return make_pipeline(
        SplineTransformer(n_knots=8, degree=3, knots="uniform", extrapolation="constant"),
        LogisticRegression(C=1, max_iter=500, tol=1e-5, random_state=SEED),
    )


def boosted():
    return HistGradientBoostingClassifier(
        max_iter=75, max_leaf_nodes=15, min_samples_leaf=150, l2_regularization=1,
        early_stopping=False, random_state=SEED,
    )


def bootstrap_case_mean(values):
    scores = np.asarray(values)
    resampled = np.random.default_rng(SEED).choice(scores, size=(10_000, len(scores)))
    return tuple(np.quantile(resampled.mean(axis=1), [0.025, 0.975]))


def nearest_labels(time, truth, group, eval_mask):
    """Invalid control. Read labels from neighboring frames of the very same recording."""
    guesses = np.full(len(truth), -1)
    for case in np.unique(group):
        known = np.where((group == case) & ~eval_mask)[0]
        query = np.where((group == case) & eval_mask)[0]
        right = np.searchsorted(time[known], time[query])
        a = known[np.clip(right - 1, 0, len(known) - 1)]
        b = known[np.clip(right, 0, len(known) - 1)]
        closest = np.where(time[query] - time[a] <= time[b] - time[query], a, b)
        guesses[query] = truth[closest]
    return guesses


def evaluate(development, held_out):
    train_t, train_frac, y_train, group_train = development
    time, fraction, truth, group = held_out
    if set(group_train) & set(group):
        raise ValueError("Recordings overlap across development and test")
    majority = DummyClassifier(strategy="most_frequent").fit(train_t[:, None], y_train)
    spline = logit().fit(train_t[:, None], y_train)
    gb = boosted().fit(train_t[:, None], y_train)
    hindsight = logit().fit(train_frac[:, None], y_train)
    models = {
        "Majority phase": majority.predict(time[:, None]),
        "Elapsed clock logistic regression": spline.predict(time[:, None]),
        "Elapsed clock gradient boosting": gb.predict(time[:, None]),
        "Final-length fraction logistic regression": hindsight.predict(fraction[:, None]),
    }
    good_case = np.unique(group)
    boundary = np.zeros(len(truth), dtype=bool)
    for case in good_case:
        local = np.flatnonzero(group == case)
        positions = np.arange(len(local))
        transitions = np.flatnonzero(np.diff(truth[local])) + 1
        boundary[local] = (abs(positions[:, None] - transitions).min(axis=1) <= 60)
    rng = np.random.default_rng(SEED)
    same_frame_mask = rng.random(len(truth)) < 0.2

    def measures(ev, model, guesses, mask, all_metrics=False):
        correct = guesses == truth
        counts = len(np.unique(group[mask]))
        case_scores = [correct[mask & (group == case)].mean() for case in np.unique(group[mask])]
        lo, hi = bootstrap_case_mean(case_scores)
        yield ev, model, "case_macro_accuracy", "", np.mean(case_scores), lo, hi, counts, mask.sum()
        if not all_metrics:
            return
        yield ev, model, "frame_accuracy", "", correct[mask].mean(), "", "", counts, mask.sum()
        phase_recall = []
        for code, phase in enumerate(PHASES):
            selected = mask & (truth == code)
            recall = correct[selected].mean()
            phase_recall.append(recall)
            yield ev, model, "phase_recall", phase, recall, "", "", len(np.unique(group[selected])), selected.sum()
        yield ev, model, "balanced_accuracy", "", np.mean(phase_recall), "", "", counts, mask.sum()

    for model, predictions in models.items():
        evaluation = "hindsight" if model.startswith("Final") else "held_out_cases"
        yield from measures(evaluation, model, predictions, np.ones(len(truth), dtype=bool), True)
        if evaluation == "held_out_cases":
            yield from measures("phase_boundary_60s", model, predictions, boundary)
            yield from measures("away_from_boundary", model, predictions, ~boundary)
            yield from measures("matched_frames_held_out", model, predictions, same_frame_mask)
    yield from measures(
        "invalid_same_case", "Nearest labeled frame", nearest_labels(time, truth, group, same_frame_mask),
        same_frame_mask,
    )
    for speed in [0.8, 1.2]:
        for model, estimator in [("Elapsed clock logistic regression", spline), ("Elapsed clock gradient boosting", gb)]:
            yield from measures(
                f"clock_scaled_{int(speed * 100)}pct", model, estimator.predict((time * speed)[:, None]),
                np.ones(len(truth), dtype=bool),
            )
    fitted = models["Elapsed clock logistic regression"] == truth
    reference = models["Majority phase"] == truth
    gain = [fitted[group == case].mean() - reference[group == case].mean() for case in good_case]
    lo, hi = bootstrap_case_mean(gain)
    yield ("held_out_cases", "Elapsed clock logistic regression", "gain_vs_majority", "",
           np.mean(gain), lo, hi, len(good_case), len(truth))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    cache = parser.parse_args().cache
    train = parse(annotation_bytes("train", cache), "train")
    test = parse(annotation_bytes("test", cache), "test")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(SCHEMA)
    for result in evaluate(train, test):
        writer.writerow([f"{x:.6f}" if isinstance(x, (float, np.floating)) else x for x in result])


if __name__ == "__main__":
    main()
