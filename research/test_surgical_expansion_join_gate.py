"""Offline checks for the synthetic join controls and pinned aggregate bridge."""
import unittest
from collections import Counter
from unittest.mock import patch

import surgical_expansion_join_gate as gate


class GateTests(unittest.TestCase):
    def test_all_42_single_field_mutations(self):
        # Use well-formed replacements so schema rejection cannot mask a missed join.
        trials = 0
        for i, row in enumerate(gate.CLEAN):
            changes = dict(stream="other", tick=row.tick + 10, parent="other",
                           role="test" if row.role == "development" else "development",
                           time_ms=row.time_ms + 1, label_ref="other", value=(row.value + 1) % 3)
            self.assertEqual(set(changes), set(gate.Row._fields))
            for field, replacement in changes.items():
                with self.subTest(index=i, field=field):
                    rows = list(gate.CLEAN)
                    rows[i] = row._replace(**{field: replacement})
                    self.assertNotEqual(row, rows[i])
                    self.assertTrue(gate.audit(rows))
                    trials += 1
        self.assertEqual(trials, 42)

    def test_declared_child_needs_references(self):
        for refs in ((), [], None, "", "ab", ("  ",)):
            with self.subTest(refs=refs), self.assertRaisesRegex(ValueError, "reference"):
                gate.audit(gate.CLEAN, plan=gate.PLAN + (("extra", "op2", "test", 4000, refs),))

    def test_unknown_key_still_counts_claimed_parent(self):
        extra = gate.Row("extra", 0, "op2", "development", 0, "x", 0)
        for rows in (gate.CLEAN + (extra,), (extra,) + gate.CLEAN):
            result = gate.audit(rows)
            self.assertEqual(result["unexpected"], 1)
            self.assertEqual(result["cross_role_parents"], 1)
        self.assertEqual(gate.audit(gate.CLEAN + (extra._replace(role="test"),)),
                         {"unexpected": 1})

    def test_overlapping_child_reference_outside_contract(self):
        # Even if each key and payload matches, this fixture requires unique sources.
        plan = gate.PLAN + (("overlap", "op2", "test", 1000, ("d",)),)
        rows = gate.CLEAN + (gate.CLEAN[3]._replace(stream="overlap", tick=0),)
        with self.assertRaisesRegex(ValueError, "ambiguous source binding"):
            gate.audit(rows, plan=plan)

    def test_exact_fault_counts_and_unchanged_margins(self):
        expected = {
            "aligned": {},
            "stream_reorder": {"position": 4},
            "offset_250ms": {"clock": 2},
            "cross_split": {"parent": 2, "cross_role_parents": 2},
            "after_key_swap": {"label": 2},
            "equal_value_retag": {"source": 2},
        }
        for name, rows in gate.scenarios():
            with self.subTest(name=name):
                for field in ("value", "role", "parent", "label_ref"):
                    self.assertEqual(Counter(getattr(r, field) for r in rows),
                                     Counter(getattr(r, field) for r in gate.CLEAN))
                self.assertEqual(gate.audit(rows), expected.pop(name))
        self.assertFalse(expected)

    def test_realign_by_trusted_positions(self):
        rows = dict(gate.scenarios())["stream_reorder"]
        rank = {s: i for i, (s, *_) in enumerate(gate.PLAN)}
        aligned = sorted(rows, key=lambda r: (rank[r.stream], r.tick))
        self.assertEqual(gate.audit(aligned), {})

    def test_reparenting_cannot_hide_role_change(self):
        rows = list(gate.CLEAN)
        rows[-1] = rows[-1]._replace(parent="new", role="development")
        self.assertEqual(gate.audit(rows), {"parent": 1, "role": 1, "cross_role_parents": 1})

    def test_label_and_reference_moved_together(self):
        a, b, *rest = gate.CLEAN
        rows = [a._replace(value=b.value, label_ref=b.label_ref),
                b._replace(value=a.value, label_ref=a.label_ref)] + rest
        self.assertEqual(gate.audit(rows), {"label": 2, "source": 2})

    def test_missing_duplicate_unexpected(self):
        rows = gate.CLEAN
        self.assertEqual(gate.audit([]), {"missing": 6})
        self.assertEqual(gate.audit(rows[:-1] + (rows[0],)),
                         {"duplicate": 1, "missing": 1, "position": 1})
        self.assertEqual(gate.audit(rows[:-1] + (rows[-1]._replace(tick=9),)),
                         {"unexpected": 1, "missing": 1})

    def test_invalid_input(self):
        for row in ("bare", gate.CLEAN[0]._replace(stream=" "),
                    gate.CLEAN[0]._replace(time_ms=True), gate.CLEAN[0]._replace(value=1.0)):
            with self.assertRaises(ValueError):
                gate.audit([row])
        for ledger in (gate.LABELS[1:], gate.LABELS + gate.LABELS[:1]):
            with self.assertRaises(ValueError):
                gate.audit(gate.CLEAN, ledger=ledger)
        with self.assertRaises(ValueError):
            gate.audit(gate.CLEAN, plan=gate.PLAN * 2)
        with self.assertRaises(ValueError):
            gate.audit(gate.CLEAN, plan=gate.PLAN[:2] + (
                ("part2", "op2", "development", 2000, ("e", "f")),))

    def test_snapshot_and_full_denominator_controls(self):
        counts = gate.air_counts()
        self.assertEqual(counts, (28060, (27962, 28009, 28025)))
        self.assertEqual(gate.check_shaped("gyn", counts), 28060)
        self.assertEqual(gate.check_shaped("cardiac", counts), 1158)

    def test_refuse_changed_air_bytes(self):
        with patch.object(gate.Path, "read_bytes", return_value=b"changed"):
            with self.assertRaisesRegex(ValueError, "snapshot changed"):
                gate.air_counts()

    def test_preserved_totals_do_not_hide_phase_changes(self):
        # Substitute parsed rows only. Exercise each model alone and all together.
        tables = {name: gate.read_air(name) for name in gate.PINS}
        for minutes in ("5", "10", "15"):
            for model in (*gate.COMPARATORS, None):
                with self.subTest(minutes=minutes, model=model):
                    refresh = [r.copy() for r in tables["gyn_refresh"]]
                    for r in refresh:
                        if (r["interval_min"] == minutes and r["metric"] == "phase_recall"
                                and (model is None or r["model"] == model)):
                            delta = {"Preparation": 1, "Washing": -1}.get(r["slice"], 0)
                            r["seconds"] = str(int(r["seconds"]) + delta)
                    changed = dict(tables, gyn_refresh=refresh)
                    with patch.object(gate, "read_air", side_effect=changed.__getitem__):
                        with self.assertRaisesRegex(ValueError, f"phase denominator at {minutes} "):
                            gate.air_counts()

    def test_phase_cell_identity_and_recording_count(self):
        tables = {name: gate.read_air(name) for name in gate.PINS}
        for field, value in (("slice", "Washing"), ("cases", "6")):
            refresh = [r.copy() for r in tables["gyn_refresh"]]
            cell = next(r for r in refresh if r["metric"] == "phase_recall"
                        and r["slice"] == "Preparation")
            cell[field] = value
            changed = dict(tables, gyn_refresh=refresh)
            with self.subTest(field=field), patch.object(gate, "read_air", side_effect=changed.__getitem__):
                with self.assertRaisesRegex(ValueError, "phase denominator"):
                    gate.air_counts()

    def test_trust_boundary(self):
        # If both the external source and downstream values are changed in
        # concert, the row check cannot discover the corruption.
        corrupted = dict(gate.scenarios())["after_key_swap"]
        changed = dict(gate.LABELS)
        changed["c"], changed["d"] = changed["d"], changed["c"]
        self.assertEqual(gate.audit(corrupted, ledger=tuple(changed.items())), {})


if __name__ == "__main__":
    unittest.main()
