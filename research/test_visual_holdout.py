"""VH1 specification and negative controls. No evaluator, source media or network."""
import hashlib
import io
import unittest
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import visual_holdout as vh
import visual_occlusion as oc

ROOT = Path(__file__).resolve().parents[1]


class Exposure(unittest.TestCase):
    def test_upstream_document_change_fails_closed(self):
        with patch.object(oc, "retrieve", return_value=b"unreviewed text"):
            with self.assertRaisesRegex(ValueError, "LICENSE"):
                oc.check_documents()

    def test_lock(self):
        self.assertEqual(hashlib.sha256((ROOT / "reports/visual-holdout.md").read_bytes()).hexdigest(),
                         "c3aa4e0228fcec3cc67abb839669b6acfbaedb21a9f7e1c621e9ab762676d393")

    def test_union_and_exclusions(self):
        def event(a, b, kind="i_o"):
            return dict(type=kind, start_frame=a, end_frame=b)
        self.assertEqual(oc.lengths([event(3, 4), event(1, 3), event(5, 5),
                                     event(8, 8), event(1, 9, "other")]), (4, [1, 5]))
        for a, b in [(2, 1), (False, 2), (0, 2.5), (-1, 1)]:
            with self.assertRaises(ValueError):
                oc.lengths([event(a, b)])

    def test_windows(self):
        for grid, expected in zip(oc.GRIDS.values(), (1, .5, 0, 1)):
            self.assertEqual(oc.exposure(grid, 0, 6), expected)
            self.assertEqual(oc.exposure(grid, 99, 6), 0)
        # Exactly two of the eleven one-frame placements erase a required view.
        self.assertAlmostEqual(oc.exposure(oc.GRIDS["four"], 1, 1), 9/11)

    def test_weighting(self):
        rows = [dict(prefix="a", lengths="1 1 1"), dict(prefix="a", lengths="11"),
                dict(prefix="b", lengths="1"), dict(prefix="c", lengths="")]
        scores, diffs, drops = oc.study(rows, 1)
        self.assertAlmostEqual(scores[0], 9/11 * .75)
        self.assertEqual(drops, diffs[::-1])

    def test_public_lengths(self):
        with self.assertRaisesRegex(ValueError, "one split"):
            oc.study(oc.read(), 6)
        rows = [r for r in oc.read() if r["split"] == "Test"]
        self.assertEqual(len(rows), 20)
        self.assertEqual({r["prefix"]+"_"+r["sequence"]: len(r["lengths"].split())
                          for r in rows if r["lengths"]}, {"3_1": 10, "4_1": 1, "5_3": 2, "5_4": 1})
        self.assertEqual(sum(int(r["events"]) for r in rows), 14)
        scores, diffs, drops = oc.study(rows, 6)
        self.assertEqual(len(diffs), 3)
        self.assertAlmostEqual(scores[0], .7733242, places=7)
        self.assertAlmostEqual(scores[1], .4952381, places=7)
        self.assertAlmostEqual(mean(diffs), .278086, places=6)
        self.assertGreater(min(drops), 0)
        self.assertEqual(scores[2:], [0, 1])
        self.assertLess(min(oc.study(rows, 3)[2]), 0)


class Blind(unittest.TestCase):
    def test_deterministic_ceilings(self):
        for view in vh.VIEWS:
            forced, both, quartet = {
                "four": (1, 1, 1), "full": (1, 1, 1), "five": (.75, .5, 0),
                "unordered": (.5, 0, 0), "regular4": (.5, .5, 0), "single": (.5, .5, 0),
            }.get(view, (.25, 0, 0))
            self.assertEqual(vh.ceilings(view), dict(forced=forced, both=both, quartet=quartet))

    def test_split_balance(self):
        dev, test = vh.trials("dev"), vh.trials("eval")
        self.assertEqual(len({r.id for r in dev + test}), 720)
        self.assertTrue({r.parent for r in dev}.isdisjoint(r.parent for r in test))
        start = lambda p: vh.tile(p, 1, 0).tobytes()
        self.assertEqual(len({start(r.parent) for r in dev + test}), 20)
        groups = defaultdict(list)
        for row in test:
            groups[row.parent, row.view].append(row)
        self.assertEqual(len(groups), 16*9)
        for group in groups.values():
            self.assertEqual(len({r.prompt() for r in group}), 1)
            self.assertEqual(sorted(r.order.index(r.rate) for r in group), list(range(4)))

    def test_pixel_collisions(self):
        # Independent check at the actual contact sheet, including tick labels.
        classes = defaultdict(dict)
        for row in vh.trials("dev") + vh.trials("eval"):
            image = vh.sheet(row)
            classes[row.parent, row.view][row.rate] = hashlib.sha256(image.tobytes() if image else b"").digest()
        for (parent, view), paths in classes.items():
            actual = {tuple(r for r in oc.RATES if paths[r] == key) for key in set(paths.values())}
            self.assertEqual(actual, set(vh.collisions(view)))
            counts = Counter(paths.values())
            expected = {"four": [1]*4, "full": [1]*4, "five": [1, 1, 2],
                        "single": [2, 2], "unordered": [2, 2], "regular4": [2, 2]}
            self.assertEqual(sorted(counts.values()), expected.get(view, [4]))
            if view in ("unordered", "five"):
                self.assertEqual(paths[-2], paths[2])
            if view == "unordered":
                self.assertEqual(paths[-1], paths[1])
            if view == "full":
                for t in range(1, 12):
                    for r in oc.RATES:
                        self.assertEqual(vh.tile(parent, r, t), vh.tile(parent, -r, 12-t))

    def test_blind_pack(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            vh.export("eval", archive)
        with zipfile.ZipFile(data) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            unique_images = set()
            self.assertEqual(len(names), 576 + 448)
            for row in vh.trials("eval"):
                self.assertEqual(archive.read(row.id+".txt"), row.prompt().encode())
                if vh.VIEWS[row.view]:
                    with vh.Image.open(io.BytesIO(archive.read(row.id+".png"))) as image:
                        self.assertFalse(image.info)
                        expected = vh.sheet(row)
                        self.assertEqual((image.mode, image.size), (expected.mode, expected.size))
                        self.assertEqual(image.tobytes(), expected.tobytes())
                        unique_images.add((image.size, hashlib.sha256(image.tobytes()).digest()))
                else:
                    self.assertNotIn(row.id+".png", names)
            self.assertEqual(len(unique_images), 288)
        vh.export("dev")

    def test_demo(self):
        with vh.Image.open(ROOT/"docs/visual-demo.png") as demo:
            for t in range(13):
                self.assertEqual(demo.crop((vh.W*t, 0, vh.W*(t+1), vh.H)), vh.tile("pulse/dev/0", 2, t))

    def test_export_guard(self):
        rows = vh.trials("dev")[:1]
        header = "trial_id,choice,abstain,confidence\n"
        valid = rows[0].id + ",A,0,.25\n"
        for body in ("", valid*2, "wrong,A,0,1", valid.replace("A", "AB"), valid.replace("0,", "2,"),
                     valid.replace(".25", "nan"), valid.replace(".25", "1.1"), valid.strip()+",extra"):
            with self.assertRaises(ValueError):
                vh.load_answers(io.StringIO(header+body), rows)

    def test_fixed_letter_fixture(self):
        rows = vh.trials("dev")
        result = vh.score(rows, {r.id: ("A", True, .25) for r in rows})
        for view in vh.VIEWS:
            self.assertEqual(result[view]["forced"], .25)
            self.assertEqual(result[view]["both"], 0)
            self.assertEqual(result[view]["brier"], .1875)
            self.assertIsNone(result[view]["risk"])
        self.assertEqual(result["full-text"]["percentile95"], [0, 0])

    def test_scoring_on_handwritten_responses(self):
        # Hand-defined key A,B,C,D = -2,-1,+1,+2. In five, D is mistaken for A.
        rows, answers = [], {}
        for regime in vh.REGIMES:
            for view in vh.VIEWS:
                for rate, choice in zip((-2, -1, 1, 2), "ABCA" if view == "five" else "ABCD"):
                    uid = str(len(rows))
                    rows.append(vh.Trial(uid, regime+"/fixture", rate, view, (-2, -1, 1, 2)))
                    answers[uid] = choice, view == "five" and abs(rate) == 2, .5
        scores = vh.score(rows, answers)
        self.assertEqual(scores["five"]["abstention"], {"ambiguous": 1, "unique": 0})
        self.assertEqual(scores["five"]["risk"], 0)
        self.assertEqual(scores["five"]["quartet"], 0)
        self.assertEqual(scores["four"]["quartet"], 1)
        self.assertEqual(scores["four-five"]["percentile95"], [.5, .5])


if __name__ == "__main__":
    unittest.main()
