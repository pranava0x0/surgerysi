"""Local chronological evaluation of 30-day outcomes in a bypass surgery teaching dataset."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import numpy as np
import pandas as pd
import pyreadr
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

URL = (
    "https://raw.githubusercontent.com/anhoej/qicharts2/"
    "7246a1026062fa2e44b68b341538bec2e4e275c5/data/cabg.rda"
)
DIGEST = "02f4cc02a8bb7c415a7c6780831fb67ccacccc712e2d690039a2eed6de9c5640"
HOLDOUT_START = pd.Timestamp("2013-01-01")
TRAIN_END = HOLDOUT_START - pd.Timedelta(days=30)
BOOTSTRAPS = 1000
PERMUTATIONS = 250
SEED = 620
OUTCOMES = {"death_30d": "death", "readmission_30d": "readmission"}


def read_input(local):
    if local is None:
        with urlopen(URL, timeout=15) as response:
            raw = response.read()
    else:
        raw = local.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Input fails the pinned SHA-256 check")
    with TemporaryDirectory(prefix="cabg-eval-") as tmp:
        path = Path(tmp) / "cabg.rda"
        path.write_bytes(raw)
        frame = pyreadr.read_r(str(path))["cabg"]
    if frame.shape != (2205, 6) or frame.isna().to_numpy().any():
        raise ValueError("Unexpected shape or missing values")
    if set(frame["gender"]) != {"Female", "Male"}:
        raise ValueError("Unexpected recorded gender categories")
    frame["date"] = pd.to_datetime(frame["date"])
    frame["female"] = frame["gender"].eq("Female").astype(int)
    return frame


def bootstrap_indices(months):
    """Resample whole test months and reuse draws across model arms."""
    rng = np.random.default_rng(SEED)
    groups = [np.flatnonzero(months == month) for month in np.unique(months)]
    for _ in range(BOOTSTRAPS):
        chosen = rng.integers(0, len(groups), size=len(groups))
        yield np.concatenate([groups[i] for i in chosen])


def logistic():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=500))


def boosted_trees():
    return HistGradientBoostingClassifier(
        max_iter=100, learning_rate=0.05, max_leaf_nodes=7, min_samples_leaf=30,
        l2_regularization=1.0, early_stopping=False, random_state=SEED)


def fit_arms(train, test, column):
    outcome = train[column].astype(int).to_numpy()
    base = ["age", "female"]
    retrospective = [*base, "los"]
    all_arms = [
        ("train_rate", "preoperative", None, []),
        ("age_only", "preoperative", logistic(), ["age"]),
        ("logistic", "preoperative", logistic(), base),
        ("boosted_trees", "preoperative", boosted_trees(), base),
        ("logistic", "postoperative_control", logistic(), retrospective),
        ("boosted_trees", "postoperative_control", boosted_trees(), retrospective),
        ("permuted_logistic", "negative_control", logistic(), base),
    ]
    for name, timing, model, features in all_arms:
        if model is None:
            predicted = np.full(len(test), outcome.mean())
        else:
            labels = np.random.default_rng(SEED).permutation(outcome) if timing == "negative_control" else outcome
            model.fit(train[features], labels)
            predicted = model.predict_proba(test[features])[:, 1]
        yield name, timing, predicted


def score(actual, predicted):
    return {
        "auc": roc_auc_score(actual, predicted),
        "ap": average_precision_score(actual, predicted),
        "brier": np.mean((actual - predicted) ** 2),
        "expected_events": predicted.sum(),
        "oe": actual.sum() / predicted.sum(),
    }


def rank_auc(actual, predicted):
    positive = int(actual.sum())
    negative = len(actual) - positive
    ranks = rankdata(predicted)
    return (ranks[actual == 1].sum() - positive * (positive + 1) / 2) / (positive * negative)


def add_interval(row, actual, predicted, indices, baseline):
    aurocs = []
    deltas = []
    briers = []
    for index in indices:
        outcome = actual[index]
        if outcome.min() == outcome.max():
            continue
        value = rank_auc(outcome, predicted[index])
        aurocs.append(value)
        deltas.append(value - rank_auc(outcome, baseline[index]))
        briers.append(np.mean((outcome - predicted[index]) ** 2))
    for name, values in (("auc", aurocs), ("brier", briers), ("delta_auc_vs_logistic", deltas)):
        low, high = np.quantile(values, (0.025, 0.975))
        row[f"{name}_lo"] = low
        row[f"{name}_hi"] = high


def permutation_check(train, test, column, actual, reference):
    """Inspect how often random coefficients happen to rank held-out age correctly."""
    rng = np.random.default_rng(SEED)
    fields = ["age", "female"]
    label = train[column].astype(int).to_numpy()
    scores = []
    for _ in range(PERMUTATIONS):
        model = logistic().fit(train[fields], rng.permutation(label))
        scores.append(rank_auc(actual, model.predict_proba(test[fields])[:, 1]))
    low, median, high = np.quantile(scores, (0.025, 0.5, 0.975))
    return {
        "permutations": PERMUTATIONS,
        "null_auc_lo": low,
        "null_auc_median": median,
        "null_auc_hi": high,
        "null_auc_ge_logistic": int(np.sum(np.asarray(scores) >= rank_auc(actual, reference))),
    }


def evaluate(frame):
    train = frame[frame.date < TRAIN_END]
    test = frame[frame.date >= HOLDOUT_START]
    months = test.date.dt.to_period("M").astype(str).to_numpy()
    month_draws = list(bootstrap_indices(months))
    subgroups = {
        "2013_2014": np.ones(len(test), dtype=bool),
        "2013": test.date.dt.year.eq(2013).to_numpy(),
        "2014": test.date.dt.year.eq(2014).to_numpy(),
        "recorded_female": test["female"].eq(1).to_numpy(),
        "recorded_male": test["female"].eq(0).to_numpy(),
    }
    for outcome, column in OUTCOMES.items():
        actual = test[column].astype(int).to_numpy()
        arms = list(fit_arms(train, test, column))
        reference = next(p for name, timing, p in arms
                         if name == "logistic" and timing == "preoperative")
        for name, timing, predicted in arms:
            for subgroup, mask in subgroups.items():
                accepted_outcome = actual[mask]
                if min(accepted_outcome.sum(), len(accepted_outcome) - accepted_outcome.sum()) < 10:
                    continue
                baseline = reference[mask]
                p = predicted[mask]
                row = {
                    "outcome": outcome, "cohort": subgroup, "model": name,
                    "timing": timing, "train_n": len(train),
                    "train_events": int(train[column].sum()),
                    "gap_n": len(frame) - len(train) - len(test),
                    "test_n": int(mask.sum()), "test_events": int(accepted_outcome.sum()),
                    **score(accepted_outcome, p),
                    "delta_auc_vs_logistic": roc_auc_score(accepted_outcome, p)
                    - roc_auc_score(accepted_outcome, baseline),
                }
                if subgroup == "2013_2014":
                    add_interval(row, actual, predicted, month_draws, reference)
                    if name == "permuted_logistic":
                        row.update(permutation_check(train, test, column, actual, reference))
                yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Use the pinned R data file from local disk")
    parser.add_argument("--output", type=Path, default=Path("data/cardiac_eval.csv"))
    args = parser.parse_args()
    rows = list(evaluate(read_input(args.input)))
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(field for row in rows for field in row)), lineterminator="\n")
        writer.writeheader()
        writer.writerows({
            field: f"{value:.6f}" if isinstance(value, (float, np.floating)) else value
            for field, value in row.items()
        } for row in rows)


if __name__ == "__main__":
    main()
