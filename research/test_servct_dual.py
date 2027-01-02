"""Offline controls only. No SERV-CT images or external downloads."""
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

import servct_dual as cli
import servct_stereo as stereo


class DualReference(unittest.TestCase):
    def test_published(self):
        paper = cli.published()
        for policy, shift in (("without", "1.24"), ("with", "1.11")):
            contrast = paper["ct_to_rgb_" + policy]
            self.assertEqual(contrast["median_abs_pp"], shift)
            self.assertEqual(contrast["reversals"], [
                ["DispNetC(KITTI)", "HSM(level3)"], ["DispNetC(SceneFlow)", "HSM(level3)"]])
        self.assertEqual(paper["specimen_change_without"]["direction_reversals"], [])
        self.assertEqual(paper["specimen_change_with"]["direction_reversals"], ["HSM(level2)"])
        for ref in ("ct", "rgb"):
            self.assertEqual(paper["include_occlusions_" + ref]["reversals"], [])

    def test_inventory_and_missing_input(self):
        first = {p for i in cli.DEVELOPMENT for p in cli.paths(i)}
        second = {p for i in cli.HOLDOUT for p in cli.paths(i)}
        self.assertEqual((len(first), len(second), len(first & second)), (64, 104, 0))
        self.assertTrue(all("Ground_truth_RGB" not in p.parts for p in first))
        self.assertEqual(sum("Ground_truth_RGB" in p.parts for p in second), 40)
        with patch("sys.argv", ["servct_dual.py", "score", "absent-fixture"]), \
                patch("sys.stderr", new_callable=io.StringIO) as err, self.assertRaises(SystemExit):
            cli.main()
        self.assertIn("Missing or empty core files", err.getvalue())

    def test_metadata_requires_complete_record(self):
        # Arbitrary mock assignments and sizes, never a source of archive metadata.
        record = {"version": 1, "doi": "10.5522/04/26352199.v1", "files": [
            dict(id=identifier, name=name, size=30_000_000, computed_md5="0" * 32)
            for identifier, name in zip((47857471, 47855530), ("SERV-CT.zip", "SERV-CT-ALL.zip"))]}
        self.assertFalse(cli.metadata(record)["SERV-CT-ALL.zip"]["within_scope"])
        self.assertTrue(cli.metadata(record)["SERV-CT.zip"]["within_scope"])
        record["files"][0]["size"] += 1
        self.assertFalse(cli.metadata(record)["SERV-CT.zip"]["within_scope"])
        record["files"][0].pop("computed_md5")
        with self.assertRaises(ValueError):
            cli.metadata(record)

    def test_interval_boundaries_and_shared_bias(self):
        ct = np.full(6, 10.)
        rgb = np.array([16, 17, 17, 18, 5, 10])
        result = stereo.errors(np.array([13, 10, 17, 14, 3, 10]), ct, rgb)
        np.testing.assert_equal(result["excess_px"], [0, 0, 0, 0, 2, 0])
        np.testing.assert_equal(result["both_pass"], [True, False, False, False, False, True])
        np.testing.assert_equal(result["neither_pass"], [False, False, False, True, False, False])
        np.testing.assert_equal(result["half_gap_px"] + result["excess_px"],
                                (result["ct_mae_px"] + result["rgb_mae_px"]) / 2)
        # Both endpoints and prediction can coincide while missing physical depth.
        self.assertEqual(result["half_gap_px"][-1], 0)
        self.assertGreater(abs(ct[-1] - 15), 3)

    def test_masks_and_exact_matched_control(self):
        colors = np.array([[0, 0, 0]] * 4 + [[255, 0, 0], [0, 255, 0], [255, 255, 0], [0, 0, 255]])
        cm = stereo.mask_codes(colors)
        np.testing.assert_equal(cm, [0, 0, 0, 0, 3, 3, 2, 1])
        rm = np.zeros(8, int)
        rm[3] = 1
        refs = {"CT": (np.full(8, 10.), cm), "RGB": (np.array([10, 10, 20, 1, 1, 1, 1, 1]), rm)}
        result = stereo.compare(np.array([10, 14, 30, 1, 1, 1, 1, 1]),
                                np.array([1, 0, 1, 1, 1, 0, 0, 0], bool), refs)
        self.assertEqual(result["visible"], 3)
        self.assertEqual(result["unsupported"], 2)
        self.assertEqual(result["mask_disagreements"], 5)
        self.assertEqual(result["gap_counts_all_kept"]["gt6"], [1, 1])
        self.assertEqual(result["full"]["excess_px"], 14 / 3)
        self.assertEqual(result["matched"]["excess_px"], 6)
        self.assertEqual(result["screen"]["excess_px"], 5)

    def test_decision_requires_both_references_and_support(self):
        d = np.tile([10., 20.], 60)
        refs = {ref: (np.full(120, 10.), np.zeros(120, int)) for ref in ("CT", "RGB")}
        views = [dict(pair=i, **stereo.compare(d, d == 10, refs)) for i in cli.HOLDOUT]
        self.assertEqual(stereo.verdict(views), [])
        with self.assertRaises(stereo.InvalidGeometry):
            stereo.verdict(views[:-1])
        for view in views:
            view["screen"]["rgb_bad3"] = view["matched"]["rgb_bad3"]
        self.assertIn("no decrease in rgb_bad3", stereo.verdict(views))
        views[0] = dict(pair=9, **stereo.compare(d, d == 0, refs))
        self.assertIsNone(stereo.summarize(views)["screen"])
        self.assertIn("support or retention 009", stereo.verdict(views))

    def test_entry_point_known_shift_in_memory(self):
        # Replace only disk I/O. Use real PNG decoding, matching, calibration and split.
        def png(array):
            f = io.BytesIO()
            Image.fromarray(array).save(f, "PNG")
            return f.getvalue()

        shape = (576, 720)
        pixels = np.random.default_rng(81).integers(0, 128, shape, dtype=np.uint8)
        left = np.repeat(pixels[:, :, None], 3, axis=2)
        right = np.roll(left, -10, axis=1)
        images = {"Left_rectified": png(left), "Right_rectified": png(right),
                  "OcclusionL": png(np.zeros_like(left)),
                  "Disparity": png(np.full(shape, 10 * 256, np.uint16)),
                  "DepthL": png(np.full(shape, 100 * 256, np.uint16))}
        # Larger unseen costs must not relax the cutoff.
        changed = png(right + 1)
        open_png = Image.open

        def open_image(path, **kwargs):
            key = path.parent.name
            payload = changed if key == "Right_rectified" and int(path.stem) >= 9 else images[key]
            return open_png(io.BytesIO(payload), **kwargs)

        calib = {"P1": [[100, 0, 0, 0], [0, 100, 0, 0], [0, 0, 1, 0]],
                 "P2": [[100, 0, 0, -1000], [0, 100, 0, 0], [0, 0, 1, 0]],
                 "Q": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 100], [0, 0, 0.1, 0]]}
        with patch.object(Image, "open", open_image), patch.object(Path, "read_text", return_value=json.dumps(calib)), \
                patch.object(cli, "inventory", return_value={"missing_or_empty": 0}), \
                patch("sys.argv", ["servct_dual.py", "score", "fixture"]), \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            cli.main()
        report = json.loads(output.getvalue())
        self.assertEqual(report["development_sad_cutoff"], 0)
        self.assertEqual(report["development"]["equal_view"]["full"]["ct_mae_px"], 0)
        self.assertEqual(report["holdout"]["views"][0]["grid"], 560)
        self.assertIsNone(report["holdout"]["equal_view"]["screen"])
        self.assertFalse(report["criteria_met"])
        calib["P2"][0][3] = 1000
        with self.assertRaises(stereo.InvalidGeometry):
            stereo.check_geometry(calib, *[np.array([x]) for x in (100, 100, 10, 100)])


if __name__ == "__main__":
    unittest.main()
