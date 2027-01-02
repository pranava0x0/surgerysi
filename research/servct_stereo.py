"""Sparse stereo evaluation for the local SERV-CT protocol. No network or training."""
import json
from statistics import mean

import numpy as np
from PIL import Image

X, Y = (a.ravel() for a in np.meshgrid(np.arange(160, 560, 20), np.arange(16, 560, 20)))
MASKS = ("visible", "no_surface", "outside_overlap", "occluded")


class InvalidGeometry(ValueError):
    pass


def read(path, mode="RGB", grayscale=False):
    with Image.open(path, formats=["PNG"]) as image:
        if image.size != (720, 576) or image.mode != mode:
            raise InvalidGeometry("Unexpected image shape or encoding")
        if mode == "I;16":
            return np.asarray(image)[Y, X].astype(float) / 256
        if not grayscale:
            return np.asarray(image)[Y, X]
        return np.asarray(image.convert("L"), dtype=np.int16)


def mask_codes(rgb):
    codes = np.zeros(len(rgb), dtype=int)
    for color, code in [((0, 0, 255), 1), ((255, 255, 0), 2),
                        ((255, 0, 0), 3), ((0, 255, 0), 3)]:
        codes[(rgb == color).all(axis=1)] = code
    return codes


def check_geometry(calib, x, y, disparity, depth):
    if not len(x) or (disparity <= 0).any() or (depth <= 0).any():
        raise InvalidGeometry("Empty or invalid visible reference")
    p1, p2, q = (np.asarray(calib[key], dtype=float) for key in ("P1", "P2", "Q"))
    if p1.shape != (3, 4) or p2.shape != (3, 4) or q.shape != (4, 4):
        raise InvalidGeometry("Unexpected P1/P2/Q shape")
    with np.errstate(divide="raise", invalid="raise", over="raise"):
        coords = np.vstack((x, y, disparity, np.ones_like(x)))
        points = np.einsum("ij,jk->ik", q, coords)
        points /= points[3]
        if not np.isfinite(points).all() or (points[2] <= 0).any():
            raise InvalidGeometry("Invalid back-projection")
        for projection, u in [(p1, x), (p2, x - disparity)]:
            uvw = np.einsum("ij,jk->ik", projection, points)
            delta = uvw[:2] / uvw[2] - np.vstack((u, y))
            if not np.isfinite(delta).all() or np.abs(delta).max() > 0.1:
                raise InvalidGeometry("Rectification check failed")
        discrepancy = float(np.median(np.abs(points[2] - depth)))
        if discrepancy > 1:
            raise InvalidGeometry("Depth scale check failed")
        return discrepancy


def match(left, right):
    """All candidate patches and both reverse extrema fit within the fixed grid."""
    def search(first, second, x, sign):
        candidates = x[:, None] + sign * np.arange(1, 145)
        cost = np.zeros(candidates.shape, dtype=np.int32)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                patch = first[Y + dy, x + dx]
                cost += np.abs(patch[:, None] - second[Y[:, None] + dy, candidates + dx])
        return cost.argmin(axis=1) + 1, cost.min(axis=1)

    d, sad = search(left, right, X, -1)
    reverse, _ = search(right, left, X - d, 1)
    return d, sad, np.abs(d - reverse)


def errors(d, ct, rgb=None):
    """One vector per endpoint. The excess is outside the reference bracket."""
    a = np.abs(d - ct)
    values = {"ct_mae_px": a, "ct_bad3": a > 3}
    if rgb is not None:
        b = np.abs(d - rgb)
        gap = np.abs(ct - rgb)
        values.update(rgb_mae_px=b, rgb_bad3=b > 3, half_gap_px=gap / 2,
                      excess_px=(a + b - gap) / 2, both_pass=(a <= 3) & (b <= 3),
                      ct_only=(a <= 3) & (b > 3), rgb_only=(a > 3) & (b <= 3),
                      neither_pass=(a > 3) & (b > 3))
    return values


def compare(d, keep, refs):
    """Compute expected random retention at the screen's counts in each stratum."""
    visible = np.logical_and.reduce([mask == 0 for _, mask in refs.values()])
    n = int(visible.sum())
    if not n:
        raise InvalidGeometry("No common support")
    selected = keep[visible]
    counts = {}
    for ref, (_, mask) in refs.items():
        counts[ref] = {name: [int((mask == k).sum()), int(((mask == k) & keep).sum())]
                       for k, name in enumerate(MASKS)}
    stat = {"grid": len(d), "accepted": int(keep.sum()), "acceptance": float(keep.mean()),
            "mask_counts_all_kept": counts, "visible": n, "kept_visible": int(selected.sum()),
            "coverage": float(selected.mean()), "unsupported": int((~visible & keep).sum()),
            "grid_unsupported_rate": float((~visible).mean()),
            "accepted_unsupported_rate": float((~visible[keep]).mean()) if keep.any() else None}
    ct, cmask = refs["CT"]
    rgb = None
    strata = {"all": np.ones(n, dtype=bool)}
    if "RGB" in refs:
        rgb, rmask = refs["RGB"]
        stat["mask_disagreements"] = int((cmask != rmask).sum())
        gap = np.abs(ct[visible] - rgb[visible])
        strata = {"le3": gap <= 3, "gt3_le6": (gap > 3) & (gap <= 6), "gt6": gap > 6}
    values = errors(d[visible], ct[visible], None if rgb is None else rgb[visible])
    stat["gap_counts_all_kept"] = {k: [int(m.sum()), int(selected[m].sum())]
                                   for k, m in strata.items()}
    stat["full"] = {k: float(v.mean()) for k, v in values.items()}
    if rgb is not None:
        for group, subset in (("full", slice(None)), ("screen", selected)):
            stat[group + "_counts"] = {k: int(values[k][subset].sum())
                                       for k in ("both_pass", "ct_only", "rgb_only", "neither_pass")}
    if not selected.any():
        stat.update(screen=None, matched=None)
        return stat
    stat["screen"] = {k: float(v[selected].mean()) for k, v in values.items()}
    stat["matched"] = {
        k: sum(float(v[m].mean()) * int(selected[m].sum()) for m in strata.values() if m.any())
        / stat["kept_visible"] for k, v in values.items()}
    return stat


def summarize(views):
    # Never drop a failed view from the specimen mean.
    summary = {group: None if any(v[group] is None for v in views) else
            {k: mean(v[group][k] for v in views) for k in views[0][group]}
            for group in ("full", "screen", "matched")}
    for key in ("acceptance", "coverage", "grid_unsupported_rate", "accepted_unsupported_rate"):
        summary[key] = (None if any(v[key] is None for v in views)
                        else mean(v[key] for v in views))
    return summary


def verdict(views):
    if [v["pair"] for v in views] != list(range(9, 17)):
        raise InvalidGeometry("Incomplete holdout")
    failures = [f"support or retention {v['pair']:03d}" for v in views
                if v["visible"] < 100 or v["kept_visible"] < 50 or v["coverage"] < 0.25]
    means = summarize(views)
    if means["screen"] is None:
        return failures + ["undefined retained risk"]
    screen, control = means["screen"], means["matched"]
    for key in ("excess_px", "ct_bad3", "rgb_bad3"):
        if screen[key] >= control[key] - 1e-12:
            failures.append("no decrease in " + key)
    for key in ("ct_mae_px", "rgb_mae_px"):
        if screen[key] > control[key] + 1e-12:
            failures.append("increase in " + key)
    if sum(v["screen"]["excess_px"] < v["matched"]["excess_px"] - 1e-12 for v in views) < 6:
        failures.append("fewer than six excess wins")
    if mean(v["accepted_unsupported_rate"] - v["grid_unsupported_rate"] for v in views) > 1e-12:
        failures.append("increased unsupported fraction")
    return failures


def measure(root, pair, locations, refs):
    left, right, calibration, *_ = locations
    prediction = match(read(root / left, grayscale=True), read(root / right, grayscale=True))
    calib = json.loads((root / calibration).read_text(encoding="utf-8"))
    data, checks = {}, {}
    for ref in refs:
        base = root / left.parent.parent / ("Ground_truth_" + ref)
        disparity = read(base / "Disparity" / left.name, "I;16")
        depth = read(base / "DepthL" / left.name, "I;16")
        codes = mask_codes(read(base / "OcclusionL" / left.name))
        ok = codes == 0
        checks[ref] = check_geometry(calib, X[ok], Y[ok], disparity[ok], depth[ok])
        data[ref] = (disparity, codes)
    return pair, prediction, data, checks


def evaluate(root, development, holdout, paths, sources):
    def load(pair):
        return measure(root, pair, paths(pair), sources(pair))

    dev = [load(pair) for pair in development]
    cutoff = float(np.median(np.concatenate([pred[1] for _, pred, _, _ in dev])))

    def score(record):
        pair, (d, cost, reverse_error), refs, checks = record
        keep = (cost <= cutoff) & (reverse_error <= 1)
        result = compare(d, keep, refs)
        result.update(pair=pair, median_depth_check_mm=checks)
        return result

    first = [score(record) for record in dev]
    second = [score(load(pair)) for pair in holdout]
    failures = verdict(second)
    return {"protocol": "SERV-CT sparse v1", "development_sad_cutoff": cutoff,
            "development": {"views": first, "equal_view": summarize(first)},
            "holdout": {"views": second, "equal_view": summarize(second)},
            "criteria_met": not failures, "failed_criteria": failures}
