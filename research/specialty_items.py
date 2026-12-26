"""Load reproducible heart and gynecology multiple-choice cohorts from SurgAtlas.

Text-only inputs for local experiment runs. The command-line summary prints counts
only. No patient footage or medical decision-making is involved.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
from urllib.request import urlopen

if __package__:
    from .choice_audit import BASE, LETTERS, SHA256
else:
    from choice_audit import BASE, LETTERS, SHA256

DISJOINT = "source_video_disjoint_split/test_vqa"
RELEASES = {"expert": "expert_validated", "generated": "test_vqa_full", "disjoint": DISJOINT}
DIGESTS = {
    **SHA256,
    (DISJOINT, "mis"): "f4c02cb2ac2781266af0394cf594882796176e67e234a356e97e24fbdcf179e2",
    (DISJOINT, "open"): "925ed88e8a5ac8935083a31d59c02b3c3bbf4c931b0e40b641e399cbd952b98d",
}

HEART = re.compile(
    r"\b(?:mitral|tricuspid|aortic valve|aortic root|coronary|cabg|midcab|"
    r"heart transplant|artificial heart|septal my(?:om)?ectomy|left ventricular apical|"
    r"cardiac (?:foreign body|metastasectomy|paraganglioma|tumor)|"
    r"(?:left|right) atrial (?:myxoma|appendage)|atrial septal defect|"
    r"atrial fibrillation ablation|ventricular (?:aneurysm|assist device|myxoma)|"
    r"norwood|fontan|tetralogy of fallot|ross procedure|"
    r"aortopulmonary window|subaortic stenosis|postinfarction vsd)\b",
    re.I,
)
GYN = re.compile(
    r"\b(?:hysterectomy|ovarian cystectomy|endometriosis|sacrocolpopexy|"
    r"paravaginal repair|uterine suspension|myomectomy)\b",
    re.I,
)
VISIBLE_TASKS = frozenset({
    "entity_existence", "entity_state", "spatial_relation", "operative_action",
    "instrument_tissue_interaction", "risk_anatomy_identification",
})


def classify(procedure):
    """Use procedure labels only. Ignore answer text and key during selection."""
    if HEART.search(procedure):
        return "heart"
    if GYN.search(procedure):
        return "gyn"
    return None


def pinned_file(release_name, split, cache_dir):
    name = f"{release_name}_{split}.jsonl"
    cached = Path(cache_dir) / Path(name).name if cache_dir else None
    if cached and cached.is_file():
        blob = cached.read_bytes()
    else:
        with urlopen(BASE + name, timeout=90) as response:
            blob = response.read()
    if hashlib.sha256(blob).hexdigest() != DIGESTS[release_name, split]:
        raise ValueError(f"Unexpected digest for {name}")
    if cached and not cached.is_file():
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(blob)
    return blob


def read_split(release, split, cache_dir):
    seen = {}
    for line in pinned_file(RELEASES[release], split, cache_dir).splitlines():
        row = json.loads(line)
        if row["format"] != "mcq":
            continue
        group = classify(row["surgery_type"])
        if group is None:
            continue
        choices = tuple(row["choices"])
        key = row["correct_choice"]
        prompt, answer = (msg["value"] for msg in row["conversations"])
        if (len(choices) != 4 or len(set(choices)) != 4 or type(key) is not int
                or not 0 <= key < 4 or not answer.startswith(f"({LETTERS[key]})")):
            raise ValueError(f"Inconsistent key in {release}/{split}")
        suffix = r"\s*".join(
            re.escape(f"({letter}) {choice}") for letter, choice in zip(LETTERS, choices)
        )
        match = re.fullmatch(r"<video>\s*(.*?)(?:\s*Options:\s*" + suffix + r"){1,2}\s*",
                             prompt, flags=re.S)
        if match is None:
            raise ValueError(f"Inconsistent displayed options in {release}/{split}")
        stem = match[1]
        # A repeated wrapper must never carry the original option labels forward.
        if re.search(r"(?m)^\s*\([A-D]\)\s", stem):
            raise ValueError(f"Repeated options in {release}/{split}")
        source = row["youtube_id"]
        signature = (source, row["start_sec"], row["end_sec"], stem, choices)
        if signature in seen:
            if key != seen[signature]:
                raise ValueError(f"Conflicting key in {release}/{split}")
            continue
        seen[signature] = key
        opaque = hashlib.sha256(json.dumps(signature, ensure_ascii=False).encode()).hexdigest()
        yield {
            "item_id": opaque[:24],
            "group": group,
            "stem": stem,
            "choices": choices,
            "key": key,
            "source_group": hashlib.sha256(source.encode()).hexdigest()[:24],
            "split": split,
            "release": release,
            "procedure": row["surgery_type"],
            "category": row["category"],
            "visible_task": row["category"] in VISIBLE_TASKS,
        }


def load_items(release="disjoint", cache_dir=None, visible_only=False):
    """Return approved procedure categories with keys for local scoring."""
    if release not in RELEASES:
        raise ValueError(f"Unknown release {release!r}")
    with ThreadPoolExecutor(max_workers=2) as pool:
        parts = list(pool.map(lambda split: list(read_split(release, split, cache_dir)),
                              ("mis", "open")))
    unique = {}
    for part in parts:
        for item in part:
            existing = unique.setdefault(item["item_id"], item)
            if item["key"] != existing["key"]:
                raise ValueError("Conflicting keys across release partitions")
    return [item for item in unique.values() if not visible_only or item["visible_task"]]


def summary(items):
    for group in ("heart", "gyn"):
        rows = [item for item in items if item["group"] == group]
        keys = Counter(item["key"] for item in rows)
        expected_longest = Fraction(0)
        for item in rows:
            lengths = [len(choice) for choice in item["choices"]]
            longest = max(lengths)
            expected_longest += Fraction(int(lengths[item["key"]] == longest),
                                         lengths.count(longest))
        longest_pct = f"{float(expected_longest) * 100 / len(rows):.1f}%" if rows else "n/a"
        print(group, len(rows), "items",
              len({item["source_group"] for item in rows}), "sources",
              "MIS/open", sum(item["split"] == "mis" for item in rows),
              sum(item["split"] == "open" for item in rows),
              "keys", [keys[k] for k in range(4)], "longest", longest_pct,
              "visible", sum(item["visible_task"] for item in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", choices=RELEASES, default="disjoint")
    parser.add_argument("--cache-dir", type=Path)
    parser.add_argument("--visible-only", action="store_true")
    args = parser.parse_args()
    summary(load_items(args.release, args.cache_dir, args.visible_only))
