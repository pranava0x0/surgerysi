"""Audit a local SERV-CT sparse v1 export. Rates are fractions unless marked pp."""
from math import isfinite
from statistics import mean

import servct_dual as dual
import servct_stereo as stereo

EPS = 1e-12


def numeric(x, maximum=1):
    if type(x) not in (int, float) or not isfinite(x) or not 0 <= x <= maximum:
        raise ValueError("Invalid measurement")
    return x


def validate(view, pair):
    if type(view["pair"]) is not int or view["pair"] != pair:
        raise ValueError("Unexpected view order")
    grid, visible, kept, accepted, unsupported = (
        view[k] for k in ("grid", "visible", "kept_visible", "accepted", "unsupported"))
    if (any(type(n) is not int for n in (grid, visible, kept, accepted, unsupported))
            or grid != len(stereo.X) or not 0 < visible <= grid or not 0 <= kept <= visible
            or not 0 <= unsupported <= grid - visible or accepted != kept + unsupported):
        raise ValueError("Inconsistent site counts")
    ratios = {"coverage": kept / visible, "acceptance": accepted / grid,
              "grid_unsupported_rate": 1 - visible / grid}
    if accepted:
        ratios["accepted_unsupported_rate"] = unsupported / accepted
    elif view["accepted_unsupported_rate"] is not None:
        raise ValueError("Undefined rate")
    if any(abs(numeric(view[k]) - value) > EPS for k, value in ratios.items()):
        raise ValueError("Inconsistent observed coverage")
    refs = dual.sources(pair)
    if set(view["median_depth_check_mm"]) != set(refs):
        raise ValueError("Missing calibration check")
    for ref in refs:
        numeric(view["median_depth_check_mm"][ref])
    for group in ("full", "screen", "matched"):
        scores = view[group]
        if group != "full" and not kept:
            if scores is not None:
                raise ValueError("Risk without answers")
            continue
        for ref in refs:
            numeric(scores[ref.lower() + "_bad3"])
            numeric(scores[ref.lower() + "_mae_px"], 256)
        if "RGB" in refs:
            numeric(scores["excess_px"], 256)


def envelope(views, gain):
    """Adversarial choice is paired within a view. Never mix references within a gain."""
    keys = [name.lower() + "_bad3" for name in dual.sources(views[0]["pair"])]
    rows = {}
    for view in views:
        rows[view["pair"]] = {
            k: view["matched"][k] - view["screen"][k] if gain else view["screen"][k]
            for k in keys}
    means = {k: mean(row[k] for row in rows.values()) for k in keys}

    def extreme(choose):
        choices = {pair: choose(row, key=row.get) for pair, row in rows.items()}
        values = {pair: rows[pair][k] for pair, k in choices.items()}
        by_drop = {omit: mean(x for pair, x in values.items() if pair != omit)
                   for omit in [None, *values]}
        worst = choose(by_drop, key=by_drop.get)
        return {"all_views": by_drop[None], "bound": by_drop[worst], "omit": worst,
                "use_rgb": [p for p, k in choices.items() if p != worst and k == "rgb_bad3"]}

    return {"fixed_reference": means, "lower": extreme(min), "upper": extreme(max)}


def assess(result):
    if result["protocol"] != "SERV-CT sparse v1":
        raise ValueError("Unknown protocol")
    cutoff = numeric(result["development_sad_cutoff"], 255 * 25)
    dev, test = (result[name]["views"] for name in ("development", "holdout"))
    for views, pairs in ((dev, dual.DEVELOPMENT), (test, dual.HOLDOUT)):
        if len(views) != len(pairs):
            raise ValueError("Incomplete specimen")
        for view, pair in zip(views, pairs):
            validate(view, pair)
    failures = stereo.verdict(test)
    if (result["criteria_met"] is not (not failures) or result["failed_criteria"] != failures):
        raise ValueError("Conflicting original verdict")
    gates = list(failures)
    gates.extend(f"development support or retention {v['pair']:03d}" for v in dev
                 if v["visible"] < 100 or v["kept_visible"] < 50 or v["coverage"] < 0.25)
    coverage = [mean(v["coverage"] for v in views) for views in (dev, test)]
    drift = 100 * (coverage[1] - coverage[0])
    if abs(drift) > 10 + EPS:
        gates.append("coverage drift above 10 pp")
    out = {"development_sad_cutoff": cutoff, "coverage": coverage, "drift_pp": drift,
           "original_failures": failures, "blocking_checks": gates, "ranking_pass": False,
           "risk_change_bounds": None, "risk_direction": "withhold"}
    if any(not v["kept_visible"] for v in dev + test):
        return out

    shift = []
    for name, views in (("development", dev), ("holdout", test)):
        gain = envelope(views, gain=True)
        risk = envelope(views, gain=False)
        out[name] = {"matched_minus_screen": gain, "screen": risk}
        shift.append([risk[end]["bound"] for end in ("lower", "upper")])
        if gain["lower"]["bound"] <= EPS:
            gates.append(name + " gain can vanish")
    if not gates:
        out["ranking_pass"] = True
        low, high = shift[1][0] - shift[0][1], shift[1][1] - shift[0][0]
        out["risk_change_bounds"] = [low, high]
        out["risk_direction"] = "higher" if low > EPS else "lower" if high < -EPS else "unresolved"
    return out
