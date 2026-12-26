"""MS1 structural, geometric and aggregate checks. No inference or network."""
from contextlib import redirect_stdout
import errno
import hashlib
import io
import math
from statistics import mean
from subprocess import CompletedProcess
import unittest
from unittest.mock import patch

from PIL import Image, PngImagePlugin

import motion_pixel_reader as reader
import motion_subset as ms
import visual_holdout as vh


def png(image, metadata=None):
    buf = io.BytesIO()
    image.save(buf, "PNG", pnginfo=metadata)
    return buf.getvalue()


class Protocol(unittest.TestCase):
    def test_reviewed_hashes(self):
        expected = {
            "reports/motion-subset-plan.md": ms.PLAN,
            "research/motion_pixel_reader.py": "8ccb0e4b65c6ed20182faa477dc1498d867c9ddaae3e38be459040e863e36e48",
            "research/motion_subset.py": "6cfd026eaa8bd7b1bf154465cb998966ca35b0405b69536747bc3e97ba0687ea",
        }
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256((ms.ROOT/name).read_bytes()).hexdigest(), digest)

    def test_complete_cross(self):
        for split in ("dev", "eval"):
            rows = ms.subset(split)
            self.assertEqual({(r.parent, r.view, r.rate) for r in rows},
                             {(f"{g}/{split}/{i}", v, k) for g in ("pulse", "scope")
                              for i in (0, 1) for k in (-2, -1, 1, 2) for v in ("four", "five", "ends")})
            self.assertEqual(len(rows), 48)
            self.assertEqual({vh.VIEWS[v] for v in ms.VIEWS}, set(reader.SCHEDULES))
            self.assertEqual(reader.RATES, ms.RATES)

    def test_launch_failure_never_proves_denial_or_falls_back(self):
        for failure in (CompletedProcess([], 1, b"", b"sandbox-exec: sandbox_apply: Operation not permitted\n"),
                        CompletedProcess([], 0, b"", b""),
                        CompletedProcess([], 1, b"reader-ready\n", b"")):
            with patch.object(ms, "sandbox", return_value=failure) as run, patch.object(reader, "read") as read:
                with self.assertRaisesRegex(RuntimeError, "launch check failed"):
                    ms.collect(ms.subset("dev"))
                run.assert_called_once()
                read.assert_not_called()

    def test_reject_unattributed_denial_after_successful_launch(self):
        ready = CompletedProcess([], 0, b"reader-ready\n", b"")
        for bad in (CompletedProcess([], 1, b"", b"sandbox-exec: Operation not permitted\n"),
                    CompletedProcess([], 0, b"denied wrong-path\n", b""),
                    CompletedProcess([], 0, b"", b""),
                    CompletedProcess([], 1, b"", b"unexpected read access\n")):
            with patch.object(ms, "sandbox", side_effect=[ready, bad]):
                with self.assertRaisesRegex(RuntimeError, "child did not confirm"):
                    ms.gate()

    def test_child_denial_receipts_for_each_path(self):
        def child(command):
            self.assertEqual(command[:len(ms.PYTHON)], ms.PYTHON)
            out = io.StringIO()
            with redirect_stdout(out), patch.object(ms.sys, "argv", ["-c", *command[len(ms.PYTHON)+1:]]):
                if command[-2] == ms.DENIAL_PROBE:
                    error = PermissionError(errno.EPERM, "denied", command[-1])
                    with patch("builtins.open", side_effect=error):
                        exec(ms.DENIAL_PROBE, {})
                else:
                    exec(command[-1], {})
            return CompletedProcess(command, 0, out.getvalue().encode(), b"")

        with patch.object(ms, "sandbox", side_effect=child) as run:
            ms.gate()
        self.assertEqual([c.args[0][-1] for c in run.call_args_list[1:]],
                         [str(ms.ROOT/p) for p in ("research/visual_holdout.py", ".git/HEAD",
                                                  "reports/motion-subset-plan.md")])

    def test_child_rejects_accessible_or_missing_file(self):
        with patch.object(ms.sys, "argv", ["-c", str(ms.ROOT/"reports/motion-subset-plan.md")]):
            with self.assertRaisesRegex(SystemExit, "unexpected read access"):
                exec(ms.DENIAL_PROBE, {})
            with patch("builtins.open", side_effect=FileNotFoundError), self.assertRaises(FileNotFoundError):
                exec(ms.DENIAL_PROBE, {})

    def test_explicit_in_process_replay(self):
        rows = ms.subset("eval")
        out = io.StringIO()
        with patch.object(ms, "sandbox") as sandbox, redirect_stdout(out):
            replies = ms.collect(rows, in_process=True)
        sandbox.assert_not_called()
        self.assertIn("in-process results (no transport) 48 distinct PNGs 32 losses 4800", out.getvalue())
        contrasts = ms.registration(rows, replies)
        for field, delta, control in (("pulse", 7.08378, -7.06600), ("scope", -7.41263, -5.82564)):
            _, differences, dots_minus_targets = contrasts[field, "mean_drop"]
            self.assertAlmostEqual(mean(differences), delta, places=5)
            self.assertAlmostEqual(dots_minus_targets, control, places=5)

    def test_incomplete_replies(self):
        with self.assertRaises(ValueError):
            ms.summarize(ms.subset("dev"), {})

    def test_invalid_replies(self):
        valid = {m: [dict(all=[0, 1, 2, 3])] for m in ms.METHODS}
        ms.validate(valid, False)
        with self.assertRaises(ValueError):
            ms.validate(valid, True)
        for bad in ([0]*3, [0]*5, [0, 1, 2, True], [0, 1, 2, -1], [0, 1, 2, float("nan")]):
            with self.assertRaises(ValueError):
                ms.validate(dict(valid, dots=[dict(all=bad)]), False)

    def test_invalid_sheets(self):
        im = Image.new("RGB", (384, 168))
        with self.assertRaisesRegex(ValueError, "expected 5"):
            reader.read([0, 12], png(im))
        with self.assertRaisesRegex(ValueError, "schedule"):
            reader.read([12, 0], png(im))
        info = PngImagePlugin.PngInfo()
        info.add_text("irrelevant", "metadata")
        with self.assertRaisesRegex(ValueError, "invalid sheet"):
            reader.read([0, 12], png(im, info))

    def test_occlusion_induces_false_shift(self):
        # A static regular pentagon of radius 40. Losing one target fabricates 10 px of motion.
        points = [(40*math.cos(i*math.tau/5), 40*math.sin(i*math.tau/5)) for i in range(5)]
        frames = {0: (points, (0, 0)), 6: (points, (0, 0))}
        for i in range(5):
            self.assertAlmostEqual(reader.losses(frames, "targets", i)["mid"][0], 100)
            for method in ("fixed", "dots"):
                self.assertAlmostEqual(reader.losses(frames, method, i)["mid"][0], 0)

    def test_ties_and_controls(self):
        self.assertEqual(ms.decision([0, 1, 1, 0]), (-2, True))
        self.assertEqual(ms.decision([1, 1, 0, 1]), (1, False))
        for view, expected in [("four", (1, 1)), ("five", (.75, .5)), ("ends", (.25, 0))]:
            bounds = vh.ceilings(view)
            self.assertEqual((bounds["forced"], bounds["both"]), expected)

    def test_primary_recalculation(self):
        # Share segmentation only. Rotate normalized vectors with complex multiplication
        # and pool the balanced residuals directly, without using the scorer.
        for regime, expected in [("pulse", [7.23899, 6.92856]), ("scope", [-7.57710, -7.24816])]:
            for index, target in enumerate(expected):
                differences = []
                for rate in reader.RATES:
                    parent = f"{regime}/eval/{index}"
                    start, _ = reader.detect(vh.tile(parent, rate, 0))
                    mid, _ = reader.detect(vh.tile(parent, rate, 6))
                    start = [complex(*p) for p in start]
                    mid = [complex(*p) for p in mid]
                    c = sum(start)/5
                    a = math.sqrt(sum((p-c).real**2 for p in start)*.4)
                    b = math.sqrt(sum((p-c).imag**2 for p in start)*.4)
                    rotation = complex(math.cos(math.pi/5), math.sin(math.pi/5)) if abs(rate)==1 else 1
                    template = []
                    for p in start:
                        z = complex((p-c).real/a, (p-c).imag/b)
                        u = rotation*z/abs(z)
                        template.append(c+complex(a*u.real, b*u.imag))
                    for lost in mid:
                        visible = [p for p in mid if p != lost]
                        def rms(delta):
                            return math.sqrt(sum(min(abs(p-q-delta) for q in template)**2
                                                 for p in visible)/4)
                        differences.append(rms(sum(visible)/4-c)-rms(0))
                self.assertAlmostEqual(mean(differences), target, places=5)
