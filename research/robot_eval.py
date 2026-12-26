"""Measure fixed-prefix failure classification on two tabletop Open-H collections."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen

import numpy as np
import pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from peg_audit import OUTCOMES, PIN, parse

REPOSITORY = "datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment"
HOST = "https://huggingface.co"
FPS = 30
SEED = 620
# Left and right instrument tip position and jaw angle, in published state order.
CHANNELS = ["psm1_pose.position.x", "psm1_pose.position.y", "psm1_pose.position.z",
            "psm1_jaw", "psm2_pose.position.x", "psm2_pose.position.y",
            "psm2_pose.position.z", "psm2_jaw"]


def download(cache):
    jobs = []
    for collection in (1, 2):
        prefix = f"Surgical/obuda/pegtransfer_{collection}/"
        url = f"{HOST}/api/{REPOSITORY}/tree/{PIN}/{prefix}data?recursive=true&limit=1000"
        with urlopen(url, timeout=30) as response:
            entries = json.load(response)
        local = cache / str(collection)
        local.mkdir(parents=True, exist_ok=True)
        for filename in ("info.json", "episodes.jsonl"):
            with urlopen(f"{HOST}/{REPOSITORY}/resolve/{PIN}/{prefix}meta/{filename}", timeout=30) as response:
                (local / filename).write_bytes(response.read(100_000))
        files = [entry for entry in entries if entry["type"] == "file"]
        assert len(files) == {1: 216, 2: 184}[collection]
        for item in files:
            assert re.fullmatch(re.escape(prefix) + r"data/chunk-\d{3}/episode_\d{6}\.parquet", item["path"])
            jobs.append((local, item))
    assert sum(item["size"] for _, item in jobs) < 150_000_000

    def check_file(job):
        local, entry = job
        path = local / Path(entry["path"]).name
        if path.exists():
            payload = path.read_bytes()
        else:
            url = f"{HOST}/{REPOSITORY}/resolve/{PIN}/{entry['path']}"
            with urlopen(url, timeout=30) as response:
                payload = response.read(entry["size"] + 1)
        if len(payload) != entry["size"] or sha256(payload).hexdigest() != entry["lfs"]["oid"]:
            raise ValueError(f"File hash mismatch: {entry['path']}")
        if not path.exists():
            path.write_bytes(payload)

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(check_file, jobs))


def motion_summary(values):
    # Subtract the opening pose to remove absolute setup coordinates.
    motion = values - values[0]
    change = np.abs(np.diff(motion, axis=0))
    return np.concatenate([motion[-1], motion.mean(axis=0), motion.std(axis=0),
                           np.ptp(motion, axis=0), change.mean(axis=0),
                           np.quantile(change, 0.90, axis=0)])


def load(cache):
    samples = []
    for collection in (1, 2):
        local = cache / str(collection)
        info = json.loads((local / "info.json").read_text())
        episodes = [json.loads(line) for line in (local / "episodes.jsonl").read_text().splitlines()]
        assert info["fps"] == FPS
        n = info["total_episodes"]
        assert len(episodes) == n
        assert sum(episode["length"] for episode in episodes) == info["total_frames"]
        names, = info["features"]["observation.state"]["names"]
        channels = [names.index(name) for name in CHANNELS]
        labels = {i: outcome for outcome in OUTCOMES for i in parse(info["splits"][outcome], n)}
        assert set(labels) == set(range(n))
        for i, episode in enumerate(episodes):
            assert i == episode["episode_index"]
            path = local / f"episode_{i:06d}.parquet"
            pq_file = pq.ParquetFile(path)
            assert pq_file.metadata.num_rows == episode["length"]
            frame = next(pq_file.iter_batches(batch_size=300,
                                              columns=["observation.state", "frame_index", "timestamp"],
                                              use_threads=False))
            assert np.array_equal(np.arange(frame.num_rows), frame.column("frame_index").to_numpy())
            timestamp = frame.column("timestamp").to_numpy()
            assert np.all(np.diff(timestamp) > 0)
            assert np.allclose(timestamp - timestamp[0], np.arange(frame.num_rows) / FPS, atol=0.05), (collection, i)
            state = np.array(frame.column("observation.state").to_pylist())[:, channels]
            assert np.isfinite(state).all()
            row = {"collection": collection, "outcome": labels[i],
                   "frames": episode["length"], "pose": state[0]}
            for seconds in (5, 10):
                frames = seconds * FPS
                if len(state) >= frames:
                    row[seconds] = motion_summary(state[:frames])
            samples.append(row)
    return samples


def logistic():
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=500))


def trees():
    return HistGradientBoostingClassifier(max_iter=120, max_leaf_nodes=7, min_samples_leaf=15,
                                         learning_rate=0.05, l2_regularization=1, random_state=SEED)


def inputs(rows, mode, seconds):
    if mode == "motion":
        return np.array([row[seconds] for row in rows])
    if mode == "start_pose":
        return np.array([row["pose"] for row in rows])
    return np.array([[row["frames"] / FPS] for row in rows])


def evaluation(samples):
    rng = np.random.default_rng(SEED)
    for seconds in (5, 10):
        for held_out in (1, 2):
            eligible = [r for r in samples if seconds in r]
            train = [r for r in eligible if r["collection"] != held_out]
            test = [r for r in eligible if r["collection"] == held_out]
            y_train = np.array([r["outcome"] == "failure" for r in train])
            outcome = np.array([r["outcome"] for r in test])
            y_test = outcome == "failure"
            for model_name, mode in [("constant", "rate"), ("logistic", "motion"),
                                     ("boosted_trees", "motion"), ("logistic", "start_pose"),
                                     ("logistic", "final_duration")]:
                if mode == "rate":
                    scores = np.full(len(test), y_train.mean())
                    threshold = np.inf
                else:
                    estimator = logistic() if model_name == "logistic" else trees()
                    x_train, x_test = inputs(train, mode, seconds), inputs(test, mode, seconds)
                    folds = StratifiedKFold(n_splits=4, shuffle=True, random_state=SEED)
                    val_scores = cross_val_predict(estimator, x_train, y_train, cv=folds,
                                                  method="predict_proba", n_jobs=1)[:, 1]
                    threshold = np.quantile(val_scores[~y_train], 0.90, method="higher")
                    scores = estimator.fit(x_train, y_train).predict_proba(x_test)[:, 1]
                alarm = scores > threshold
                counts = {name: int(sum(outcome == name)) for name in OUTCOMES}
                # Stratified test-episode bootstrap. Does not model shared-operator dependence.
                groups = [np.flatnonzero(outcome == name) for name in OUTCOMES]
                bounds = []
                for _ in range(1000):
                    indices = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])
                    bounds.append(roc_auc_score(y_test[indices], scores[indices]))
                lo, hi = np.quantile(bounds, [0.025, 0.975])
                yield {
                    "seconds": seconds, "held_out_collection": held_out, "model": model_name,
                    "features": mode, "train_episodes": len(train), "train_failures": int(y_train.sum()),
                    **{f"test_{name}": counts[name] for name in OUTCOMES},
                    "test_excluded": sum(r["collection"] == held_out and seconds not in r for r in samples),
                    "auroc": roc_auc_score(y_test, scores), "auroc_lower": lo, "auroc_upper": hi,
                    "average_precision": average_precision_score(y_test, scores),
                    **{f"flags_{name}": int(sum(alarm & (outcome == name))) for name in OUTCOMES},
                }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.download:
        download(args.cache)
    results = list(evaluation(load(args.cache)))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()} for row in results)
