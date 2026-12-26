"""Count answer-position and answer-length shortcuts in SurgAtlas (Bellos et al.).
Python 3.9+, stdlib only. Fetches four annotation files in memory and prints
aggregates. No media, prompts, answers or source identifiers are saved.
See reports/research-agenda.md for scope, terms and limitations.
"""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from urllib.request import urlopen

VERSION = "e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b"
BASE = f"https://huggingface.co/datasets/filbel/SurgAtlas/resolve/{VERSION}/"
EXPERT, FULL = "expert_validated", "test_vqa_full"
SHA256 = {
    (EXPERT, "mis"): "acaac2fb08b62ce2949741477d20e1728f34fe7ac2ddf76c9e6d9b056d871de5",
    (EXPERT, "open"): "5c0594cf8a9224f5ca4a4a86a9268f5a289152b5dc7a95fb3bc9c1e9728ed8cf",
    (FULL, "mis"): "e6969b9fba351189f65b60e948558e88bd5f61f2c2229823040fe2233d404a89",
    (FULL, "open"): "563720ba56ffc11a796e321b874722fd2ccc7ea54f2b28ae6999c0ebe677bf22",
}
LETTERS = "ABCD"


def load(release, partition):
    name = f"{release}_{partition}.jsonl"
    with urlopen(BASE + name, timeout=60) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA256[release, partition]:
        raise ValueError(f"Unexpected file digest for {name}")
    rows = 0
    questions = []
    for line in data.splitlines():
        if not line.strip():
            continue
        rows += 1
        row = json.loads(line)
        if row["format"] == "open":
            continue
        choices, key = row["choices"], row["correct_choice"]
        prompt, answer = (msg["value"] for msg in row["conversations"])
        if (row["format"] != "mcq" or len(choices) != 4 or len(set(choices)) != 4
                or type(key) is not int or not 0 <= key < 4
                or not answer.startswith(f"({LETTERS[key]})")
                or not all(f"({letter}) {text}" in prompt
                           for letter, text in zip(LETTERS, choices))):
            raise ValueError(f"Inconsistent question in {name}, row {rows}")
        item = (row["youtube_id"], row["start_sec"], row["end_sec"], prompt)
        questions.append((item, key, list(map(len, choices))))
    return rows, questions


def summarize(group, other):
    rows, questions = group
    items = {item for item, _, _ in questions}
    reference = {item for item, _, _ in other[1]}
    videos = {item[0] for item in items}
    keys = Counter(key for _, key, _ in questions)
    hits = ties = rotated = 0
    expected = Fraction(0)
    for _, key, lengths in questions:
        # Rotate left by each possible offset and remap the correct index.
        rotated += sum((key - shift) % 4 == 0 for shift in range(4))
        winners = [i for i, length in enumerate(lengths) if length == max(lengths)]
        ties += len(winners) > 1
        hits += len(winners) == 1 and key in winners
        expected += Fraction(int(key in winners), len(winners))
    n = len(questions)
    return [
        rows, n, len(videos), *(keys[i] for i in range(4)),
        f"{100 * keys[0] / n:.1f}", f"{100 * rotated / (4*n):.1f}",
        f"{float(100 * expected / n):.1f}", hits, ties,
        len(videos & {item[0] for item in reference}), len(items & reference),
    ]


def fixture():
    """Four distinct keys, one unique win, two partial wins, one tie miss."""
    example = (4, [
        (("one", 0, 1, "p"), 0, [1, 1, 1, 1]),
        (("one", 0, 2, "p"), 1, [1, 3, 1, 1]),
        (("two", 0, 3, "p"), 2, [1, 1, 2, 2]),
        (("two", 0, 4, "p"), 3, [2, 2, 2, 1]),
    ])
    other = (2, [example[1][0], example[1][0]])
    expected = [4, 4, 2, 1, 1, 1, 1, "25.0", "25.0", "43.8", 1, 3, 1, 1]
    if summarize(example, other) != expected:
        raise AssertionError("Unexpected choice totals")
    print("Choice audit fixture passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", action="store_true", help="run an offline check")
    if parser.parse_args().fixture:
        fixture()
        return
    groups = {k: load(*k) for k in SHA256}
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["release", "partition", "rows", "mcq", "source_videos",
                     *LETTERS, "always_a_pct", "rotated_a_pct", "longest_pct",
                     "unique_longest_hits", "tied_longest", "shared_source_videos",
                     "shared_items"])
    for release in (EXPERT, FULL):
        mis, opened = groups[release, "mis"], groups[release, "open"]
        groups[release, "pooled"] = (mis[0] + opened[0], mis[1] + opened[1])
    for release, other in ((EXPERT, FULL), (FULL, EXPERT)):
        for part in ("mis", "open", "pooled"):
            counts = summarize(groups[release, part], groups[other, part])
            writer.writerow([release, part, *counts])


if __name__ == "__main__":
    main()
