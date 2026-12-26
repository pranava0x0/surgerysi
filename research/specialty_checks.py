"""Aggregate-only specialty checks. Local metadata and frozen MF1 arithmetic, no network."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import motion_factorial as mf
import specialty_items as items
import visual_occlusion as oc


def metadata():
    rows = oc.read()
    key = lambda r: (r["prefix"], r["sequence"])
    safe = {(oc.REV, r["split"], key(r)) for r in rows}
    counts = Counter(map(key, rows))
    splits = {}
    for name in ("Validation", "Test"):
        group = [r for r in rows if r["split"] == name]
        lengths = [int(x) for r in group for x in r["lengths"].split()]
        splits[name] = (len(group), sum(bool(r["lengths"]) for r in group), len(lengths), sum(lengths))
    bad = {key(r): r for r in reversed(rows)}  # Validation overwrites Test
    overwritten = sum(len(bad[key(r)]["lengths"].split()) for r in rows if r["split"] == "Test")
    return splits, len(safe), sum(n*n for n in counts.values()), overwritten


def overlap(directory):
    # Digest check before parsing. Never fetch a missing file or write a cache.
    groups = {}
    for label in ("expert", "disjoint"):
        release = items.RELEASES[label]
        groups[label] = []
        for split in ("mis", "open"):
            raw = (directory/f"{release.split('/')[-1]}_{split}.jsonl").read_bytes()
            if hashlib.sha256(raw).hexdigest() != items.DIGESTS[release, split]:
                raise ValueError("annotation hash mismatch")
            for line in raw.splitlines():
                row = json.loads(line)
                group = items.classify(row["surgery_type"])
                if group:
                    groups[label].append((group, row["youtube_id"], row["start_sec"], row["end_sec"],
                                          row["id"], row["format"] == "mcq" and
                                          row["category"] in items.VISIBLE_TASKS))
    output = {}
    for group in ("heart", "gyn"):
        expert, test = [[r for r in rows if r[0] == group] for rows in groups.values()]
        shared = [len({r[k] for r in expert} & {r[k] for r in test}) for k in (1, slice(1,4), 4)]
        sources = {r[1] for r in groups["expert"]}
        scenes = [r for r in test if r[5]]
        output[group] = (*shared, sum(r[1] in sources for r in scenes), len(scenes))
    return sum(map(len, groups.values())), output


def next_tie(columns):
    """Proposed next version only. Absolute tolerance on mean squared pixels."""
    means = [math.fsum(column)/len(column) for column in columns]
    if not means or not all(math.isfinite(v) and v >= 0 for v in means):
        raise ValueError("invalid errors")
    best = min(means)
    ties = [i for i, x in enumerate(means) if x-best <= 1e-9]
    return ties[0], len(ties) > 1


def sensitivity():
    # Revisit only simultaneous leading loss. No modifications to the archived decoder.
    count = Counter()
    for seed in mf.SEEDS["eval"]:
        first, bank, trials = mf.generate(mf.parameters("eval", seed))
        reader = mf.fr.Reader(first)
        results = {}
        for (bits, target, ref, rep, rate), (panels, truth) in trials.items():
            if target != "leading" or ref != "leading":
                continue
            count["n"] += 1
            for j in panels.values():
                if j not in results:
                    results[j] = reader.measure(*bank[j])
            for method in ("fixed", "symmetry", "outer"):
                for view in ("four", "five"):
                    columns = list(zip(*(results[panels[t]][method][0] for t in mf.GRIDS[view])))
                    choices = dict(original=mf.decode([sum(v) for v in columns]),
                                   fsum=mf.decode([math.fsum(v) for v in columns]),
                                   next=next_tie(columns))
                    for name, (pred, tied) in choices.items():
                        count[method, view, name, "tie"] += int(tied)
                        count[method, view, name, "hit"] += int(mf.RATES[pred] == rate)
                    if method == "outer" and view == "four":
                        links = results[panels[6]][method][1]
                        for name, index in (("forced", choices["original"][0]), ("oracle", mf.RATES.index(rate))):
                            count[name] += int(set(links[index]) != set(truth))
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations", type=Path)
    parser.add_argument("--sensitivity", action="store_true")
    args = parser.parse_args()
    print("SurgT split summaries, qualified/naive matches, overwritten runs", metadata())
    if args.annotations:
        print("SurgAtlas rows, shared sources/intervals/IDs and affected scenes", overlap(args.annotations))
    if args.sensitivity:
        c = sensitivity()
        print("Outer unmatched slot, forced / oracle / n", c["forced"], c["oracle"], c["n"])
        for m in ("fixed", "symmetry"):
            for rule in ("original", "fsum", "next"):
                print(m, rule, "ties / hits", c[m, "five", rule, "tie"], c[m, "five", rule, "hit"])
