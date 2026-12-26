"""Offline AI Surgery join controls. No clinical inputs, training or output files."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple


# From the Air's 9203136 integrity inventory. Never refresh pins from audit inputs.
PINS = {
    "cardiac_eval": "65f3ba37905ebfa409347950a0326a82185246fe7c3b43ff3291ecc16d15ca41",
    "cardiac_shift": "cfdb7015afa02f896b4fe436c4bd3fef73c98fead8ce79caab57d97c978858dc",
    "gyn_eval": "28c47f553728ca69df88863a9f86cb8b1e5c445fa7b10c7ba29ecea427c3917b",
    "gyn_refresh": "276aa7a9e31c0055bbc856f924086e8129e66a3b4ed53983ee9cfb3c79d42027",
}

# 9203136: held-out boosted clock and the Clock only replay, indexed by phase.
# Columns are recordings, full seconds, then scored seconds at 5, 10 and 15 min.
PHASE_COUNTS = {
    "Preparation": (7, 2050, 2040, 2042, 2043),
    "Dividing Ligament and Peritoneum": (7, 7050, 7026, 7039, 7041),
    "Dividing Uterine Vessels and Ligament": (7, 5703, 5684, 5694, 5700),
    "Transecting the Vagina": (7, 3192, 3182, 3186, 3187),
    "Specimen Removal": (4, 263, 263, 263, 263),
    "Suturing": (7, 6693, 6670, 6682, 6685),
    "Washing": (7, 3109, 3097, 3103, 3106),
}
COMPARATORS = ("Clock only", "Keep last confirmation", "Clock and last confirmation")


def read_air(name):
    data = (Path(__file__).resolve().parents[1] / "data" / (name + ".csv")).read_bytes()
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError("Air snapshot changed: " + name)
    return list(csv.DictReader(data.decode("utf-8").splitlines()))


def air_counts():
    """Check aggregate margins only. Never infer hidden stream keys from these."""
    cardiac = [r for r in read_air("cardiac_eval") if r["cohort"] == "2013_2014"]
    shift = [r for r in read_air("cardiac_shift") if r["cohort"] == "all"]
    phases = [r for r in read_air("gyn_eval") if r["evaluation"] == "held_out_cases"
              and r["metric"] == "phase_recall" and r["model"] == "Elapsed clock gradient boosting"]
    refresh = read_air("gyn_refresh")
    if len(cardiac) != 14 or len(shift) != 4 or len(phases) != 7:
        raise ValueError("incomplete result groups")
    for r in cardiac:
        events = {"death_30d": 38, "readmission_30d": 262}[r["outcome"]]
        if tuple(int(r[k]) for k in ("train_n", "gap_n", "test_n", "test_events")) != (
                1000, 47, 1158, events):
            raise ValueError("cardiac partition")
    if any((r["test_n"], r["test_events"]) != ("1158", "262") for r in shift):
        raise ValueError("readmission replay")
    full = {r["phase"]: (int(r["cases"]), int(r["frames"])) for r in phases}
    if full != {name: counts[:2] for name, counts in PHASE_COUNTS.items()}:
        raise ValueError("held-out phase denominator")
    scored = []
    for column, minutes in enumerate(("5", "10", "15"), start=2):
        rows = [r for r in refresh if r["interval_min"] == minutes]
        totals = [r for r in rows if r["slice"] == "all" and r["metric"] == "case_macro_accuracy"]
        if Counter(r["model"] for r in totals) != Counter(COMPARATORS):
            raise ValueError("missing cadence comparator")
        # Compare multisets so duplicate cells cannot overwrite a missing phase.
        expected = Counter((model, phase, counts[0], counts[column])
                           for model in COMPARATORS for phase, counts in PHASE_COUNTS.items())
        observed = Counter((r["model"], r["slice"], int(r["cases"]), int(r["seconds"]))
                           for r in rows if r["metric"] == "phase_recall")
        count = sum(counts[column] for counts in PHASE_COUNTS.values())
        if observed != expected or any(int(r["seconds"]) != count or r["cases"] != "7"
                                       for r in totals):
            raise ValueError(f"phase denominator at {minutes} minutes")
        scored.append(count)
    return sum(seconds for _, seconds in full.values()), tuple(scored)


class Row(NamedTuple):
    stream: str
    tick: int
    parent: str
    role: str
    time_ms: int
    label_ref: str
    value: int


# Trusted synthetic acquisition plan and separately authored source-label ledger.
# Rows of the plan: stream, parent, role, start time in ms, ordered source references.
PLAN = (("dev", "op1", "development", 0, ("a", "b")),
        ("part1", "op2", "test", 0, ("c", "d")),
        ("part2", "op2", "test", 2000, ("e", "f")))
LABELS = (("a", 0), ("b", 1), ("c", 1), ("d", 2), ("e", 2), ("f", 0))

# Independent downstream transcription. Never generate PLAN or LABELS from this.
CLEAN = (Row("dev", 0, "op1", "development", 0, "a", 0),
         Row("dev", 1, "op1", "development", 1000, "b", 1),
         Row("part1", 0, "op2", "test", 0, "c", 1),
         Row("part1", 1, "op2", "test", 1000, "d", 2),
         Row("part2", 0, "op2", "test", 2000, "e", 2),
         Row("part2", 1, "op2", "test", 3000, "f", 0))


def audit(rows, plan=PLAN, ledger=LABELS):
    """Return only nonzero discrepancies. Exact 1 Hz synthetic clock, strict order."""
    expected = {}
    labels = dict(ledger)
    roles = defaultdict(set)
    sources = set()
    for stream, parent, role, start, refs in plan:
        if not isinstance(refs, (tuple, list)) or not refs:
            raise ValueError("declared stream needs ordered source references")
        roles[parent].add(role)
        for tick, ref in enumerate(refs):
            if type(ref) is not str or not ref or ref.strip() != ref:
                raise ValueError("invalid source reference")
            key = (stream, tick)
            if key in expected or ref in sources:
                raise ValueError("ambiguous source binding")
            sources.add(ref)
            expected[key] = (parent, role, start + tick * 1000, ref)
    if (not expected or sources != labels.keys() or len(labels) != len(ledger)
            or any(len(v) != 1 for v in roles.values())):
        raise ValueError("invalid reference inventory")

    # Count actual cross-role memberships separately from reference role mistakes.
    roles.clear()
    failures = Counter()
    seen = set()
    claimed = defaultdict(set)
    order = tuple(expected)
    for i, row in enumerate(rows):
        if (not isinstance(row, Row)
                or any(type(v) is not str or not v or v != v.strip()
                       for v in (row.stream, row.parent, row.role, row.label_ref))
                or any(type(v) is not int or v < 0 for v in (row.tick, row.time_ms, row.value))):
            raise ValueError("malformed synthetic row")
        key = row.stream, row.tick
        if key in seen:
            failures["duplicate"] += 1
        seen.add(key)
        # Even an unknown key can claim a parent already observed in another role.
        claimed[row.parent].add(row.role)
        if key not in expected:
            failures["unexpected"] += 1
            continue
        parent, role, stamp, ref = expected[key]
        roles[parent].add(row.role)
        for flag, mismatch in (("position", i >= len(order) or order[i] != key),
                               ("parent", row.parent != parent), ("role", row.role != role),
                               ("clock", row.time_ms != stamp), ("source", row.label_ref != ref),
                               ("label", row.value != labels[ref])):
            if mismatch:
                failures[flag] += 1
    failures["missing"] = len(expected.keys() - seen)
    failures["cross_role_parents"] = len({p for groups in (roles, claimed)
                                          for p, values in groups.items() if len(values) > 1})
    return dict(+failures)


def scenarios():
    a, b, c, d, e, f = CLEAN
    yield "aligned", CLEAN
    yield "stream_reorder", (a, b, e, f, c, d)
    yield "offset_250ms", (a, b, c, d, e._replace(time_ms=2250), f._replace(time_ms=3250))
    # Exchange parent assignments across roles while preserving role and parent counts.
    yield "cross_split", (a._replace(parent="op2"), b, c._replace(parent="op1"), d, e, f)
    yield "after_key_swap", (a, b, c._replace(value=d.value), d._replace(value=c.value), e, f)
    # Same value on different source rows. Value-only checks cannot see this.
    yield "equal_value_retag", (a, b, c, d._replace(label_ref="e"), e._replace(label_ref="d"), f)


def shaped_fixture(task):
    """Generate a synthetic reference first. Never inspect a joined row to set truth."""
    plan, ledger, rows = [], [], []
    if task == "gyn":
        # Arbitrary lengths chosen to match only the four overall denominators.
        lengths = (4300, 4300, 3800, 3800, 4020, 3920, 3920)
        for i, n in enumerate(lengths):
            refs = tuple(f"ref{i}.{j}" for j in range(n))
            plan.append((f"s{i}", f"op{i}", "test", 0, refs))
            # Independent source intervals. Downstream export uses a flat clock.
            for start in range(0, n, 100):
                ledger.extend((ref, (start // 100) % 7) for ref in refs[start:start+100])
        for i, n in enumerate(lengths):
            for tick in range(n):
                rows.append(Row(f"s{i}", tick, f"op{i}", "test", tick * 1000,
                                f"ref{i}.{tick}", (tick % 700) // 100))
    elif task == "cardiac":
        # Binary readmission shape only. One observation per invented operation.
        for i in range(1158):
            plan.append((f"s{i}", f"op{i}", "test", 0, (f"ref{i}",)))
        ledger = [(f"ref{i}", 1) for i in range(262)] + [
            (f"ref{i}", 0) for i in range(262, 1158)]
        rows = [Row(f"s{i}", 0, f"op{i}", "test", 0, f"ref{i}", int(i < 262))
                for i in range(1158)]
    else:
        raise ValueError("unknown synthetic task")
    return tuple(plan), tuple(ledger), tuple(rows)


def margins(rows, task):
    """Diagnostics only. Preserve class counts within every scoring mask."""
    steps = (0, 300, 600, 900) if task == "gyn" else (0,)
    return tuple(Counter(r.value for r in rows if not step or r.tick % step) for step in steps)


def check_shaped(task, counts):
    plan, ledger, rows = shaped_fixture(task)
    if audit(rows, plan, ledger):
        raise RuntimeError("aligned synthetic stream rejected")
    before = margins(rows, task)
    if task == "gyn":
        full, scored = counts
        if tuple(sum(c.values()) for c in before) != (full,) + scored:
            raise ValueError("synthetic phase denominators")
        i, j = 1, 101
    else:
        if before[0] != {1: 262, 0: 896}:
            raise ValueError("synthetic cardiac denominator")
        i, j = 0, 262
    damaged = list(rows)
    damaged[i] = rows[i]._replace(value=rows[j].value)
    damaged[j] = rows[j]._replace(value=rows[i].value)
    if before != margins(damaged, task) or audit(damaged, plan, ledger) != {"label": 2}:
        raise RuntimeError("count-preserving fault escaped")
    return len(rows)


def main():
    counts = air_counts()
    print("Air aggregate checks only: 4 pinned CSVs, cardiac 1158, gyn", *counts)
    print("Air parent / clock / upstream label verification: UNAVAILABLE")
    for task in ("cardiac", "gyn"):
        n = check_shaped(task, counts)
        print("synthetic", task, n, "aligned PASS, identical margins, label swap BLOCK 2")
    for name, rows in scenarios():
        failures = audit(rows)
        print("synthetic", name, "BLOCK" if failures else "PASS", failures)
        if bool(failures) != (name != "aligned"):
            raise RuntimeError("unexpected gate decision")


if __name__ == "__main__":
    main()
