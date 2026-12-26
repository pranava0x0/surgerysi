"""VH1. Original marker phantom, blind stimulus export and independent-response scorer."""
import argparse
import csv
import hashlib
import json
import math
import random
import zipfile
from functools import lru_cache
from io import BytesIO
from itertools import product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

from PIL import Image, ImageDraw
from visual_occlusion import GRIDS, RATES

REGIMES = ("pulse", "scope")
SIZES = {"dev": 2, "eval": 8}  # per regime
FROZEN = {
    "dev": "22c861ca7b706392ada7bb9c7f1c05edc28df7c8f0371031f022d367a1353352",
    "eval": "4de16fb18a7d2a84a9365f2db78058bb3236df14a36d34b0be8c3ce45d68a07c",
}
VIEWS = {"four": GRIDS["four"], "five": GRIDS["five"], "regular4": GRIDS["regular4"],
         "full": tuple(range(13)), "unordered": tuple(range(13)), "single": (8,),
         "ends": (0, 12), "text": (), "choices": ()}
LETTERS = "ABCD"
QUESTION = ("Which way and how far did the bead marked in gold at tick 0 travel by tick 12? "
            "Five identical bright beads are equally spaced on an oval. They move together "
            "at constant angular speed relative to it. One slot is 72 degrees. Ignore field "
            "motion and changes in oval size. Read ticks left to right, then down. ")
FORMAT = ("Give a forced A-D choice even if unsure, abstain (1 if the evidence does not "
          "determine one answer, else 0), and probability that your forced choice is correct [0,1].")
W, H = 192, 168


def digest(text):
    return hashlib.sha256(("VH1/" + text).encode()).hexdigest()


class Trial(NamedTuple):
    id: str
    parent: str
    rate: int
    view: str
    order: tuple

    def prompt(self):
        stem = "" if self.view == "choices" else QUESTION
        if self.view == "unordered":
            stem += "Interior frames are shuffled. "
        options = [f"{letter}. {'Clockwise' if rate > 0 else 'Counterclockwise'}, {abs(rate)} slot(s)"
                   for letter, rate in zip(LETTERS, self.order)]
        return "\n".join([stem + FORMAT] + options)


def trials(split):
    rows = []
    for regime in REGIMES:
        for i in range(SIZES[split]):
            parent = f"{regime}/{split}/{i}"
            order = tuple(sorted(RATES, key=lambda r: digest(f"order/{parent}/{r}")))
            for view in VIEWS:
                for rate in RATES:
                    uid = digest(f"trial/{parent}/{view}/{rate}")[:24]
                    rows.append(Trial(uid, parent, rate, view, order))
    return sorted(rows)


@lru_cache(1000)
def frame(parent, offset, phase, start):
    """Only the visible offset, never bead identity, affects drawing order."""
    rng = random.Random(digest(parent))
    pulse = parent.startswith("pulse/")
    strength = rng.uniform(0.5, 0.7) if "/dev/" in parent else rng.uniform(0.8, 1)
    q = (1 - math.cos(phase * math.pi / 6)) * strength / 2
    angle, target = rng.random() * math.tau / 5, rng.randrange(5)
    x, y = (96, 84) if pulse else (88 + 17*q, 88 - 10*q)
    rx, ry = (63 - 10*q, 49 - 11*q) if pulse else (46 + 9*q, 43 + 6*q)
    image = Image.new("RGB", (W*2, H*2), "#091621")
    d = ImageDraw.Draw(image)

    def oval(a, b, u, v, **style):
        d.ellipse(tuple(round(2*p) for p in (a-u, b-v, a+u, b+v)), **style)

    if not pulse:
        oval(96, 84, 82, 82, fill="#123339", outline="#407673", width=3)
    for k in range(3):
        oval(x, y, rx+10-5*k, ry+10-5*k,
             outline=("#20424a", "#2b545d", "#50838a")[k], width=2)
    for i in range(16):
        a = i * math.tau / 16
        oval(x + (rx-17)*math.cos(a), y + (ry-16)*math.sin(a), 2, 2, fill="#38717b")
    for i in range(5):
        a = angle + (i + offset/12)*math.tau/5
        u, v = x + rx*math.cos(a), y + ry*math.sin(a)
        if start and i == target:
            oval(u, v, 13, 13, outline="#ffd065", width=5)
        oval(u, v, 8, 8, fill="#0b2633", outline="#71bebb", width=2)
        oval(u, v, 5, 5, fill="#a8fff2")
    return image.resize((W, H), Image.Resampling.LANCZOS)


def tile(parent, rate, tick):
    return frame(parent, rate*tick % 12, min(tick, 12-tick), tick == 0)


def sheet(row):
    ticks = VIEWS[row.view]
    if not ticks:
        return None
    cols = len(ticks) if len(ticks) <= 5 else 5
    image = Image.new("RGB", (W*cols, H*math.ceil(len(ticks)/cols)), "#091621")
    draw = ImageDraw.Draw(image)
    shuffled = row.view == "unordered"
    # Canonicalize the identical interior multiset of opposite paths before shuffling.
    order = sorted(range(1, 12), key=lambda t: digest(f"shuffle/{row.parent}/{t}"))
    for i, t in enumerate(ticks):
        x, y = W*(i % cols), H*(i // cols)
        if shuffled and 0 < t < 12:
            panel = tile(row.parent, abs(row.rate), order[t-1])
        else:
            panel = tile(row.parent, row.rate, t)
        image.paste(panel, (x, y))
        if not shuffled or t in (0, 12):
            draw.text((x+4, y+3), str(t), fill="#ffffff", font_size=15)
    return image


def export(split, archive=None):
    """Hash presentation order, prompts, dimensions and RGB, independent of ZIP timestamps."""
    h = hashlib.sha256()
    for row in trials(split):
        image = sheet(row)
        prompt = row.prompt().encode()
        h.update(json.dumps([row.id, prompt.decode(), image.size if image else None]).encode())
        if image:
            h.update(image.tobytes())
        if archive is not None:
            archive.writestr(row.id + ".txt", prompt)
            if image:
                buffer = BytesIO()
                image.save(buffer, "PNG")
                archive.writestr(row.id + ".png", buffer.getvalue())
    if h.hexdigest() != FROZEN[split]:
        raise ValueError("VH1 stimulus mismatch. Check renderer versions. Discard any archive.")
    return h.hexdigest()


def load_answers(stream, rows):
    reader = csv.reader(stream, strict=True)
    if next(reader, []) != ["trial_id", "choice", "abstain", "confidence"]:
        raise ValueError("unexpected header")
    answers = {}
    for uid, choice, abstain, confidence in reader:
        p = float(confidence)
        if (uid in answers or choice not in list(LETTERS) or abstain not in ("0", "1")
                or not 0 <= p <= 1):
            raise ValueError("duplicate or invalid response")
        answers[uid] = (choice, abstain == "1", p)
    if set(answers) != {row.id for row in rows}:
        raise ValueError("wrong, missing or extra IDs")
    return answers


def paired_interval(deltas):
    rng = random.Random(631)
    strata = [[v for k, v in deltas.items() if k.startswith(regime + "/")] for regime in REGIMES]
    samples = sorted(mean([x for group in strata for x in rng.choices(group, k=len(group))])
                     for _ in range(5000))
    return {"mean": mean(deltas.values()), "by_regime": dict(zip(REGIMES, map(mean, strata))),
            "percentile95": [samples[124], samples[4874]]}


@lru_cache(None)
def collisions(view):
    """Within a parent, group paths with the same observations. Tested against RGB."""
    groups = {}
    for rate in RATES:
        offsets = tuple(rate*t % 12 for t in VIEWS[view])
        if view == "unordered":
            # The shuffle canonicalizes direction but preserves travel magnitude.
            offsets = (abs(rate),)
        groups.setdefault(offsets, []).append(rate)
    return tuple(tuple(group) for group in groups.values())


def ceilings(view):
    """One deterministic choice per distinct observation, no access to trial IDs."""
    groups = collisions(view)
    # Choosing a member of each class always weakly dominates choosing outside it.
    both = max(mean(m in picks and -m in picks for m in (1, 2))
               for picks in product(*groups))
    return dict(forced=len(groups)/4, both=both, quartet=int(len(groups) == 4))


def score(rows, answers):
    result, pairs = {}, {}
    for view in VIEWS:
        hits, refused, brier, accepted = {}, [], [], []
        by_evidence = {"unique": [], "ambiguous": []}
        for row in rows:
            if row.view != view:
                continue
            choice, abstain, p = answers[row.id]
            hit = row.order[LETTERS.index(choice)] == row.rate
            hits.setdefault(row.parent, {})[row.rate] = hit
            brier.append((p - hit)**2)
            refused.append(abstain)
            unique = (row.rate,) in collisions(view)
            by_evidence["unique" if unique else "ambiguous"].append(abstain)
            if not abstain:
                accepted.append(hit)
        pairs[view] = {k: mean(v[m] and v[-m] for m in (1, 2)) for k, v in hits.items()}
        result[view] = dict(n=len(brier), both=mean(pairs[view].values()),
                            deterministic_ceiling=ceilings(view),
                            quartet=mean(all(v.values()) for v in hits.values()),
                            forced=mean(x for v in hits.values() for x in v.values()),
                            coverage=1-mean(refused), risk=1-mean(accepted) if accepted else None,
                            brier=mean(brier),
                            abstention={k: mean(v) for k, v in by_evidence.items() if v})
    for a, b in [("four", "five"), ("full", "unordered"), ("full", "text")]:
        result[a+"-"+b] = paired_interval({k: x-pairs[b][k] for k, x in pairs[a].items()})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SIZES)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--pack", type=Path)
    action.add_argument("--score", type=Path)
    action.add_argument("--demo", type=Path)
    args = parser.parse_args()
    if args.score:
        export(args.split)
        rows = trials(args.split)
        with args.score.open(newline="") as f:
            print(json.dumps(score(rows, load_answers(f, rows)), indent=2))
    elif args.pack:
        with zipfile.ZipFile(args.pack, "x") as archive:
            print(export(args.split, archive))
    elif args.demo:
        if args.split != "dev":
            parser.error("development only")
        demo = Image.new("RGB", (13*W, H))
        for t in range(13):
            demo.paste(tile("pulse/dev/0", 2, t), (t*W, 0))
        with args.demo.open("xb") as stream:
            demo.save(stream, "PNG")
    else:
        print(export(args.split))


if __name__ == "__main__":
    main()
