"""Shared pure-stdlib utilities for the paired-view imaging studies.

Provides Python 3.9+ compatible helpers for bitwise popcount, bounded byte
encoding, ordinary least squares, plan SHA-256 verification, cached JSON
loading, and deterministic percentile bootstrapping.
"""

from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]


def clamp_byte(value):
    """Clamp an integer pixel value into the valid unsigned byte range [0, 255]."""
    return 0 if value < 0 else 255 if value > 255 else int(value)


def popcount(value):
    """Return the number of set bits in a non-negative integer (Python 3.9+)."""
    return bin(int(value)).count('1')


def sigmoid(z, limit=40.0):
    """Numerically stable logistic sigmoid with overflow clamping."""
    clamped = -limit if z < -limit else limit if z > limit else z
    return 1.0 / (1.0 + math.exp(-clamped))


def ols_slope_intercept(xs, ys):
    """Compute ordinary least squares (slope, intercept) without Python 3.10+ deps."""
    n = len(xs)
    if n == 0 or n != len(ys):
        raise ValueError('xs and ys must be non-empty sequences of equal length')
    mx = sum(xs) / n
    my = sum(ys) / n
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0:
        return 0.0, my
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom
    return slope, my - slope * mx


def verify_plan(rel_path, expected_sha):
    """Verify the SHA-256 digest of a study plan file under the repository root."""
    path = ROOT / rel_path
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected_sha:
        raise ValueError(f'Plan hash mismatch for {rel_path}: {digest} != {expected_sha}')
    return digest


@lru_cache(maxsize=64)
def load_json_verified(rel_path, expected_sha=None):
    """Load a JSON report under ROOT with optional SHA-256 verification (cached)."""
    path = ROOT / rel_path
    raw = path.read_bytes()
    if expected_sha is not None:
        digest = hashlib.sha256(raw).hexdigest()
        if digest != expected_sha:
            raise ValueError(f'JSON hash mismatch for {rel_path}: {digest} != {expected_sha}')
    return json.loads(raw.decode('utf-8'))


def bootstrap_ci(deltas, seed, reps=2000):
    """Compute 95% percentile bootstrap interval [lo, hi] for the mean of deltas."""
    n = len(deltas)
    if n == 0:
        raise ValueError('deltas must be non-empty')
    rng = random.Random(seed)
    means = []
    for _ in range(reps):
        means.append(sum(deltas[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    lo_idx = max(0, int(0.025 * reps) - 1)
    hi_idx = min(reps - 1, int(0.975 * reps) - 1)
    return [means[lo_idx], means[hi_idx]]
