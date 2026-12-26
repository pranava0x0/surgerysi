"""MS1 Mini broker and aggregate scorer. Offline. The reader receives no labels or IDs."""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys

import visual_holdout as vh

ROOT = Path(__file__).resolve().parents[1]
READER = (ROOT / "research/motion_pixel_reader.py").read_text()
PLAN = "1f0e9e614ac25cb52352712a439473305e94b7b5ce4d243ae5285b2320d01a31"
METHODS = ("fixed", "targets", "dots")
VIEWS = ("four", "five", "ends")
RATES = (-2, -1, 1, 2)
PYTHON = [sys.executable, "-B", "-E", "-c"]

# Only a child that actually caught a permissions error for this file emits the receipt.
DENIAL_PROBE = """
import errno, sys
path = sys.argv[1]
try:
    with open(path, "rb") as stream:
        stream.read(1)
except PermissionError as exc:
    if exc.filename != path or exc.errno not in (errno.EACCES, errno.EPERM):
        raise
    print("denied", path)
else:
    sys.exit("unexpected read access")
"""


def subset(split):
    parents = {f"{regime}/{split}/{n}" for regime in vh.REGIMES for n in (0, 1)}
    rows = [row for row in vh.trials(split) if row.view in VIEWS and row.parent in parents]
    keys = {(r.parent, r.view, r.rate) for r in rows}
    if len(keys) != 48 or len(rows) != 48 or len({r.id for r in rows}) != 48:
        raise ValueError("incomplete or duplicate subset")
    return rows


def sandbox(command, data=b""):
    # Launch the fixed reader code from memory outside the project. No fallback on failure.
    rules = ('(version 1)(allow default)(deny network*)(deny file-read* file-write* '
             f'(subpath {json.dumps(str(ROOT))}) '
             f'(subpath {json.dumps(str(Path.home()/".codex"))}))')
    return subprocess.run(["/usr/bin/sandbox-exec", "-p", rules, *command],
                          cwd="/private/tmp", env={"HOME": str(Path.home()), "PATH": "/usr/bin:/bin"},
                          input=data, capture_output=True, timeout=20)


def check_plan():
    plan = ROOT / "reports/motion-subset-plan.md"
    if hashlib.sha256(plan.read_bytes()).hexdigest() != PLAN:
        raise ValueError("plan mismatch")
    return plan


def gate():
    plan = check_plan()
    allowed = sandbox([*PYTHON, 'print("reader-ready")'])
    if allowed.returncode != 0 or allowed.stdout != b"reader-ready\n" or allowed.stderr:
        raise RuntimeError("sandbox launch check failed. No file denial established.")
    for path in (ROOT / "research/visual_holdout.py", ROOT / ".git/HEAD", plan):
        # First confirm that the broker can actually read this file.
        with path.open("rb") as stream:
            if not stream.read(1):
                raise ValueError("expected nonempty checkout file")
        probe = sandbox([*PYTHON, DENIAL_PROBE, str(path)])
        if probe.returncode != 0 or probe.stdout != f"denied {path}\n".encode() or probe.stderr:
            raise RuntimeError(f"child did not confirm file denial for {path.name}")


def validate(result, mid):
    if set(result) != set(METHODS):
        raise ValueError("method mismatch")
    for outputs in result.values():
        if not isinstance(outputs, list) or len(outputs) != (6 if mid else 1):
            raise ValueError("mask count mismatch")
        for output in outputs:
            if set(output) != ({"all", "mid"} if mid else {"all"}):
                raise ValueError("missing or unexpected panel")
            for values in output.values():
                if (not isinstance(values, list) or len(values) != 4 or
                        any(type(x) not in (float, int) or not math.isfinite(x) or x < 0 for x in values)):
                    raise ValueError("invalid loss vector")


def collect(rows, *, in_process=False):
    if in_process:
        check_plan()
        from motion_pixel_reader import read
    else:
        gate()
    replies = {}
    images = set()
    for row in rows:
        buf = io.BytesIO()
        vh.sheet(row).save(buf, format="PNG")
        png = buf.getvalue()
        images.add(hashlib.sha256(png).digest())
        ticks = vh.VIEWS[row.view]
        if in_process:
            result = read(ticks, png)
        else:
            request = json.dumps(ticks).encode() + b"\n" + png
            process = sandbox([*PYTHON, READER], request)
            if process.returncode or process.stderr:
                raise RuntimeError(f"reader failed after {len(replies)} validated replies")
            result = json.loads(process.stdout)
        validate(result, row.view != "ends")
        if row.id in replies:
            raise ValueError("duplicate trial")
        replies[row.id] = result
    count = sum(len(vector) for result in replies.values() for masks in result.values()
                for output in masks for vector in output.values())
    payload = json.dumps(list(replies.values()), sort_keys=True, separators=(",", ":"), allow_nan=False)
    mode = "in-process results (no transport)" if in_process else "sandboxed reader replies"
    print(mode, len(replies), "distinct PNGs", len(images), "losses", count,
          "SHA-256", hashlib.sha256(payload.encode()).hexdigest())
    return replies


def registration(rows, replies):
    # Only one of the two schedules containing tick 6 enters the primary analysis.
    output = {}
    for regime in vh.REGIMES:
        selected = [r for r in rows if r.view == "four" and r.parent.startswith(regime+"/")]
        parents = sorted({r.parent for r in selected})
        for mode in ("clean", "mean_drop", "worst_drop"):
            values = {}
            for method in METHODS:
                def residual(row):
                    rms = [math.sqrt(o["mid"][RATES.index(row.rate)]) for o in replies[row.id][method]]
                    if mode == "clean":
                        return rms[0]
                    return (mean if mode == "mean_drop" else max)(rms[1:])
                values[method] = [mean(residual(r) for r in selected if r.parent == p) for p in parents]
            diffs = [b-a for a, b in zip(values["fixed"], values["targets"])]
            output[regime, mode] = (list(map(mean, values.values())), diffs,
                                   mean(values["dots"])-mean(values["targets"]))
    return output


def decision(loss):
    best = min(loss)
    return RATES[loss.index(best)], loss.count(best) > 1


def decode(rows, replies, view, method, drop):
    hits, abstentions = {}, []
    for r in rows:
        if r.view != view:
            continue
        outputs = replies[r.id][method]
        for index, out in enumerate(outputs[1:] if drop else outputs[:1]):
            pred, abstain = decision(out["all"])
            hits[r.parent, index, r.rate] = pred == r.rate
            abstentions.append(abstain)
    pairs = [ok and hits[p, i, -rate] for (p, i, rate), ok in hits.items() if rate > 0]
    if len(hits) != (80 if drop else 16) or len(pairs)*2 != len(hits):
        raise ValueError("missing or duplicate trial")
    return sum(hits.values()), len(hits), sum(pairs), len(pairs), sum(abstentions)


def summarize(rows, replies):
    if set(replies) != {r.id for r in rows}:
        raise ValueError("incomplete replies")
    print("regime condition | fixed targets dots | targets-fixed by parent | dots-targets")
    for key, (values, diffs, contrast) in registration(rows, replies).items():
        print(*key, *[f"{x:.5f}" for x in values+diffs+[contrast]])
    print("view correction condition | hits n pairs n_pairs abstentions")
    for v in VIEWS:
        for method in METHODS:
            for drop in ((False,) if v == "ends" else (False, True)):
                print(v, method, "drop" if drop else "clean", *decode(rows, replies, v, method, drop))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "eval"))
    parser.add_argument("--in-process", action="store_true",
                        help="numerical replay only, without sandbox or transport checks")
    args = parser.parse_args()
    print("frozen stimulus digest", vh.export(args.split), flush=True)
    rows = subset(args.split)
    replies = collect(rows, in_process=args.in_process)
    summarize(rows, replies)
