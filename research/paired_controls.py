"""Generate and score an offline paired motion-order benchmark (Python 3.9+)."""
import argparse
import csv
import json
import random
import struct
import zlib
from collections import Counter, defaultdict
from pathlib import Path

LETTERS = "ABCD"
PALETTE = {
    "Blue": (55, 111, 231),
    "Gold": (248, 187, 53),
    "Teal": (46, 194, 169),
    "Rose": (233, 96, 132),
}
CONDITIONS = ("choices", "question", "endpoints", "shuffled", "full")
QUESTION = "Which colored shape moved first?"
WIDTH, HEIGHT = 104, 56
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
STEPS = (3, 6, 9, 12, 9, 6, 3)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def opaque_id(rng):
    return f"{rng.getrandbits(96):024x}"


def png_chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)))


def render(colors, bg, positions, moving=None, offset=0):
    rows = [bytearray(bytes(bg) * WIDTH) for _ in range(HEIGHT)]
    size = 5
    for shape, (color, (x, y)) in enumerate(zip(colors, positions)):
        if color == moving:
            y -= offset
        rgb = bytes(PALETTE[color])
        for dy in range(-size, size + 1):
            extents = (size, int((size**2 - dy**2)**0.5), size - abs(dy), (dy + size) // 2)
            half_width = extents[shape]
            start = 3 * (x - half_width)
            rows[y + dy][start:start + 3 * (2 * half_width + 1)] = rgb * (2 * half_width + 1)
    pixels = b"".join(b"\0" + row for row in rows)
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (PNG_MAGIC + png_chunk(b"IHDR", header)
            + png_chunk(b"IDAT", zlib.compress(pixels)) + png_chunk(b"IEND", b""))


def generate(folder, seed):
    rng = random.Random(seed)
    folder.mkdir()
    (folder / "frames").mkdir()
    trials, key = [], []
    for session in range(8):
        bg = tuple(rng.randint(18, 73) for _ in range(3))
        for _ in range(5):
            pair = opaque_id(rng)
            colors = rng.sample(list(PALETTE), 4)
            first, second = rng.sample(colors, 2)
            positions = [(16 + 24 * slot + rng.randint(-3, 3), rng.randint(29, 43))
                         for slot in range(4)]
            frames = {}
            for moving, offset in [(None, 0), *((color, step) for color in (first, second)
                                                 for step in sorted(set(STEPS)))]:
                path = f"frames/{opaque_id(rng)}.png"
                (folder / path).write_bytes(render(colors, bg, positions, moving, offset))
                frames[moving, offset] = path
            rest = frames[None, 0]
            excursions = {color: [frames[color, step] for step in STEPS] + [rest]
                          for color in (first, second)}
            shuffled = [rest] + excursions[first] + excursions[second]
            rng.shuffle(shuffled)
            choices = rng.sample(colors, 4)
            for twin, (earlier, later) in enumerate(((first, second), (second, first))):
                inputs = {
                    "choices": [],
                    "question": [],
                    "endpoints": [rest, rest],
                    "shuffled": shuffled,
                    "full": [rest] + excursions[earlier] + excursions[later],
                }
                for rotation in range(4):
                    rotated = choices[rotation:] + choices[:rotation]
                    options = dict(zip(LETTERS, rotated))
                    for name, paths in inputs.items():
                        trial_id = opaque_id(rng)
                        trials.append(dict(trial_id=trial_id,
                                           question=None if name == "choices" else QUESTION,
                                           choices=options, frames=paths))
                        key.append(dict(trial_id=trial_id, pair=pair, twin=twin,
                                        session=session + 1,
                                        split="development" if session < 4 else "heldout",
                                        condition=name, rotation=rotation,
                                        answer=LETTERS[rotated.index(earlier)]))
    rng.shuffle(trials)
    with (folder / "trials.jsonl").open("w") as stream:
        for trial in trials:
            stream.write(json.dumps(trial) + "\n")
    with (folder / "answer-key.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=key[0])
        writer.writeheader()
        writer.writerows(key)
    print(f"{len(trials)} trials, 40 pairs, 8 sessions in {folder}")


def load_key(folder):
    with (folder / "answer-key.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def score_rows(key, predictions):
    expected = {row["trial_id"] for row in key}
    require(len(expected) == len(key), "Duplicate trial ID in answer key")
    require(set(predictions) == expected,
            f"Prediction IDs differ: {len(expected - predictions.keys())} missing, "
            f"{len(predictions.keys() - expected)} extra")
    groups = defaultdict(list)
    for row in key:
        group = (row["split"], row["session"], row["condition"], row["pair"], row["rotation"])
        groups[group].append((row["twin"], predictions[row["trial_id"]] == row["answer"]))
    scores = defaultdict(Counter)
    for (split, session, condition, pair, rotation), results in groups.items():
        require(sorted(twin for twin, _ in results) == ["0", "1"],
                f"Expected both twins for {pair}, rotation {rotation}")
        hits = [hit for _, hit in results]
        for scope in (split, f"{split}/session-{session}", "all"):
            count = scores[scope, condition]
            count.update(clips_correct=sum(hits), clips=2, pairs_correct=int(all(hits)), pairs=1)
    return scores


def print_scores(scores):
    print("scope,condition,clips_correct,clips,pair_rotations_correct,pair_rotations")
    for (scope, condition), count in sorted(scores.items()):
        print(scope, condition, count["clips_correct"], count["clips"],
              count["pairs_correct"], count["pairs"], sep=",")


def read_predictions(path):
    result = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            trial_id, answer = row["trial_id"], row["answer"].strip().upper()
            require(trial_id not in result, f"Duplicate prediction for {trial_id}")
            require(answer in set(LETTERS), f"Expected A–D for {trial_id}")
            result[trial_id] = answer
    return result


def color_masks(png):
    """Read the filter-zero RGB PNGs written by render()."""
    size, chunk = struct.unpack_from(">I4s", png, 33)
    require(png.startswith(PNG_MAGIC) and chunk == b"IDAT", "Unexpected frame encoding")
    image = zlib.decompress(png[41:41 + size])
    row_size = 1 + 3 * WIDTH
    pixels = (image[y + x:y + x + 3] for y in range(0, len(image), row_size)
              for x in range(1, row_size, 3))
    colors = {bytes(color): name for name, color in PALETTE.items()}
    masks = defaultdict(set)
    for index, value in enumerate(pixels):
        if value in colors:
            masks[colors[value]].add(index)
    return masks


def pixel_guess(trial, masks):
    paths = trial["frames"]
    if paths:
        initial = masks[paths[0]]
        for path in paths[1:]:
            for color in PALETTE:
                if masks[path][color] != initial[color]:
                    return next(letter for letter, option in trial["choices"].items()
                                if option == color)
    return "A"


def verify(folder):
    key = load_key(folder)
    trials = {}
    with (folder / "trials.jsonl").open() as stream:
        for line in stream:
            trial = json.loads(line)
            trial_id = trial["trial_id"]
            require(trial_id not in trials, "Duplicate trial ID in manifest")
            require(set(trial) == {"trial_id", "question", "choices", "frames"}, "Unexpected trial fields")
            require(set(trial["choices"]) == set(LETTERS)
                    and set(trial["choices"].values()) == set(PALETTE), "Unexpected trial choices")
            trials[trial_id] = trial
    pairs = defaultdict(dict)
    rotations = defaultdict(Counter)
    sessions = defaultdict(set)
    for row in key:
        trial = trials[row["trial_id"]]
        label = (row["pair"], row["rotation"], row["twin"])
        require(row["condition"] not in pairs[label], "Duplicate trial condition")
        pairs[label][row["condition"]] = trial
        rotations[row["pair"], row["twin"], row["condition"]][row["answer"]] += 1
        sessions[row["split"], row["session"]].add(row["pair"])
    require(len(trials) == len(key) == 1600 and len(pairs) == 320, "Unexpected trial count")
    require(len(sessions) == 8 and all(len(group) == 5 for group in sessions.values())
            and len(set().union(*sessions.values())) == 40, "Pairs cross sessions")
    require(Counter(split for split, _ in sessions) == {"development": 4, "heldout": 4},
            "Expected four sessions per split")
    require(all(count == Counter(LETTERS) for count in rotations.values()), "Unbalanced answers")
    require(all(set(conditions) == set(CONDITIONS) for conditions in pairs.values()),
            "Missing condition")
    for pair, rotation, twin in pairs:
        controls = pairs[pair, rotation, twin]
        other = pairs[pair, rotation, "1" if twin == "0" else "0"]
        full = controls["full"]["frames"]
        opposite = other["full"]["frames"]
        require(len(full) == 17 and full != opposite and Counter(full) == Counter(opposite),
                "Twin frames differ beyond order")
        require(controls["endpoints"]["frames"] == [full[0], full[-1]]
                == other["endpoints"]["frames"], "Endpoints differ")
        require(controls["shuffled"]["frames"] == other["shuffled"]["frames"]
                and Counter(controls["shuffled"]["frames"]) == Counter(full), "Shuffle differs")
        require(all(controls[name]["choices"] == other[name]["choices"] == controls["full"]["choices"]
                    for name in CONDITIONS), "Options differ across twins or conditions")
        require(all(controls[name]["question"] == (None if name == "choices" else QUESTION)
                    for name in CONDITIONS), "Unexpected question")
        require(not controls["choices"]["frames"] and not controls["question"]["frames"],
                "Text trial contains an image")
    paths = {path for trial in trials.values() for path in trial["frames"]}
    masks = {path: color_masks((folder / path).read_bytes()) for path in paths}
    strategies = [
        ("fixed A", {trial_id: "A" for trial_id in trials}),
        ("longest (ties to A)", {
            trial_id: max(LETTERS, key=lambda letter: len(trial["choices"][letter]))
            for trial_id, trial in trials.items()
        }),
        ("first changed color", {
            trial_id: pixel_guess(trial, masks) for trial_id, trial in trials.items()
        }),
    ]
    print("strategy,condition,clips_correct,clips,pair_rotations_correct,pair_rotations")
    for name, predictions in strategies:
        scores = score_rows(key, predictions)
        for condition in CONDITIONS:
            count = scores["all", condition]
            expected_clips = count["clips"] // 4
            expected_pairs = 0
            if name == "first changed color" and condition == "full":
                expected_clips = count["clips"]
                expected_pairs = count["pairs"]
            if name == "first changed color" and condition == "shuffled":
                expected_clips = count["clips"] // 2
            require(count["pairs_correct"] == expected_pairs
                    and count["clips_correct"] == expected_clips,
                    f"Unexpected control score for {name} / {condition}")
            print(name, condition, count["clips_correct"], count["clips"],
                  count["pairs_correct"], count["pairs"], sep=",")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("generate")
    create.add_argument("folder", type=Path, help="new output directory")
    create.add_argument("--seed", type=int, default=620)
    commands.add_parser("verify").add_argument("folder", type=Path)
    score = commands.add_parser("score")
    score.add_argument("folder", type=Path)
    score.add_argument("predictions", type=Path, help="CSV with trial_id and answer columns")
    args = parser.parse_args()
    if args.command == "generate":
        generate(args.folder, args.seed)
    elif args.command == "verify":
        verify(args.folder)
    else:
        print_scores(score_rows(load_key(args.folder), read_predictions(args.predictions)))


if __name__ == "__main__":
    main()
