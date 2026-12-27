"""PM1 engineering checks. Use the documented NumPy interpreter for exact replay."""
import json
import sys
import unittest

try:
    import numpy as np
except ImportError:
    np = None
else:
    import phantom_memory as pm
    import phantom_probe as probe


@unittest.skipIf(np is None, "PM1 needs NumPy")
class TestMemory(unittest.TestCase):
    def test_replay(self):
        path = pm.ROOT / "reports/phantom-memory-receipt.json"
        result, weights = pm.artifacts()
        record = json.loads(result)
        saved = json.loads(path.read_text())
        if record["numpy"] == saved["numpy"] and sys.version.split()[0] == saved["python"]:
            self.assertEqual(result, path.read_text())
            self.assertEqual(weights, (pm.ROOT/"docs/phantom-weights.js").read_text())
        for k in ("films", "unique", "delta", "interval", "primary", "transfer",
                  "script", "plan", "ordinary", "stress"):
            self.assertEqual(record[k], saved[k], k)
        self.assertFalse(record["primary"])
        self.assertFalse(record["transfer"])

    def test_partitions_and_paths(self):
        self.assertEqual(len(set().union(*pm.PARTS.values())), 896)
        for seed in pm.PARTS["test"]:
            for stress in (False, True):
                *_, angle, excursion = pm.pose(seed, stress)
                self.assertLess(abs(angle)+excursion, 90)
                self.assertGreater(excursion, 0)
                film = pm.frames(pm.pose(seed, stress), stress)
                left, right = [pm.present(film, d, 1) for d in (-1, 1)]
                np.testing.assert_array_equal(left, right[[1, 0, 2]])
                self.assertFalse(np.array_equal(left[0], left[1]))

    def test_interventions_match_rerender(self):
        for seed in pm.PARTS["cal"][:15]:
            film = pm.frames(pm.pose(seed))
            z = [pm.features(pm.present(film, *pair)) for pair in pm.PAIRS]
            np.testing.assert_allclose(pm.intervene(z[0]), z[1:])

    def test_no_signal(self):
        self.assertIsNone(pm.features(np.zeros((3, 64, 64))))
        self.assertEqual(pm.decide(None, "guard", {}), (None, False, None))
        self.assertFalse(pm.passes(dict(n=100, answered=0, wrong=0)))
        self.assertTrue(pm.passes(dict(n=100, answered=80, wrong=4)))
        self.assertFalse(pm.passes(dict(n=100, answered=80, wrong=5)))

    def test_geometric_rule_known_axes(self):
        for angle in (-40, 0, 40):
            stack = pm.frames((32, 32, 17, 3, angle, 10))
            for d, lamp in pm.PAIRS:
                z = pm.features(pm.present(stack, d, lamp))
                self.assertEqual(pm.decide(z, "geometry", {})[0], d == 1)

    def test_hidden_twins_and_denominators(self):
        record = json.loads((pm.ROOT/"reports/phantom-memory-receipt.json").read_text())
        for stats in record["ordinary"].values():
            h = stats["hidden_turn"]
            self.assertEqual(h["answered"], 2*stats["all"]["answered"])
            self.assertEqual(h["wrong"]*2, h["answered"])
            self.assertEqual(h["hits"]*2, h["n"])
        for scene in ("ordinary", "stress"):
            for r in record[scene].values():
                for key in ("answered", "hits", "wrong", "n", "withheld"):
                    self.assertEqual(r["aligned"][key]+r["opposed"][key], r["all"][key])
                self.assertEqual(r["all"]["answered"]+r["all"]["withheld"], 1024)
        self.assertIsNone(record["stress"]["paired"]["all"]["error"])
        self.assertEqual(record["ordinary"]["last"]["all"]["hits"], 512)

    def test_probe_packets(self):
        films = [pm.present(pm.frames(pm.pose(7321000)), d, 1) for d in (-1, 1)]
        for mode in ("end", "blank", "moments", "film", "reverse"):
            a, b = [probe.packet(f, mode) for f in films]
            if mode in ("moments", "blank"):
                self.assertIsNone(a[1])
            else:
                self.assertEqual(a[1].shape, (192, 600))
            if mode != "moments":
                self.assertEqual(a[0], b[0])
            if mode in ("blank", "end"):
                np.testing.assert_array_equal(a[1], b[1])
        np.testing.assert_array_equal(probe.packet(films[0], "reverse")[1],
                                      probe.packet(films[1], "film")[1])

    def test_probe_failures(self):
        for reply, key, expected in [("ABOVE", "correct", 4), ("UNSURE", "unsure", 8),
                                     ("ABOVE BELOW", "invalid", 8), (None, "invalid", 8)]:
            result = probe.probe(lambda text, image: reply)
            for row in result["counts"].values():
                self.assertEqual(row[key], expected)
                self.assertEqual(sum(row.values()), 8)
