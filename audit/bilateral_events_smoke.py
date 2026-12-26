"""BE1 offline regressions and post hoc matched-motion audit."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import bilateral_events as b
import annular_points as ap
import phantom_margin as pe7

np = b.np
raw = (ROOT/'reports/bilateral-events-receipt.json').read_bytes()
receipt = json.loads(raw)


class Bilateral(unittest.TestCase):
    def test_lock_and_receipt(self):
        self.assertEqual(b.digest(raw), '26640c5918e61c6b403c4b92c3a78ba8f54714eb5614f4ceebaa005f8d5507ea')
        for k, p in [('plan', ROOT/'reports/bilateral-events-plan.md'), ('script', Path(b.__file__))]:
            self.assertEqual(receipt['meta'][k], b.digest(p.read_bytes()))

    def test_layout_isolation(self):
        ids = set(b.CHECK)|set(b.DEV)|set(b.TEST)
        self.assertEqual(len(ids), 40)
        for p in (ap, pe7.pe4, pe7.pe5, pe7.pe6, pe7):
            self.assertTrue(ids.isdisjoint(set(p.CHECK)|set(p.DEV)|set(p.TEST)))
        hashes = receipt['initial_sha256']
        self.assertEqual(set(map(int, hashes)), set(b.DEV)|set(b.TEST))
        self.assertEqual(len(set(hashes.values())), 36)
        starts = [b.script(i, 'AA', 'clear')[0].centers for i in b.TEST]
        self.assertEqual(sum(a[0] < c[0] for a, c in starts), 12)

    def test_truth_and_masks(self):
        for seed in b.CHECK:
            control = b.script(seed, 'motion', 'obscured')
            self.assertFalse(b.windows(control))
            self.assertEqual(sum(t.blank for t in control), 16 if seed % 2 == 0 else 0)
            for pattern in b.PATTERNS[:-1]:
                ticks = b.script(seed, pattern, 'obscured')
                self.assertEqual([t.centers for t in ticks], [t.centers for t in control])
                first, second = b.windows(ticks)
                self.assertEqual(first[1]+second[1], pattern)
                self.assertEqual(first[2], 'VVVVVV')
                self.assertIn(second[2][:2], ('HH','UU'))

    def test_temporal_debounce(self):
        stream = [(x,'AAA') for x in [95,95,95,0,95,95,0,0,95,95,0]]
        self.assertEqual(list(b.triggers(stream, 95)), [(1,'AAA'),(9,'AAA')])

    def test_rotation_and_identity_permutation(self):
        seed = b.CHECK[0]
        ticks = b.script(seed,'AA','turn')
        def read(start):
            return list(b.features(start, b.frames(seed, ticks)))
        a = read(ticks[0].centers)
        c = read(ticks[0].centers[::-1])
        for (x, ids), (y, swapped) in zip(a, c):
            self.assertEqual(x, y)
            self.assertEqual(ids.translate(str.maketrans('AB','BA')), swapped)
        self.assertTrue(any(ids[0] != ids[1] for _, ids in a[50:]))
        self.assertIsNone(b.link([(-1,0),(1,0)], [(0,1),(0,-1)]))

    def test_track_recovers_after_assignment_tie_but_guard_stays_silent(self):
        def pair(dx, dy):
            image = np.zeros((2, 80, 96), dtype=np.uint8)
            for sign in (1, -1):
                x, y = 48 + sign*dx, 40 + sign*dy
                image[0, y-2:y+3, x-2:x+3] = 200
                if sign == 1:
                    image[1, y-2:y+3, x-2:x+3] = 220
            return image

        initial = ((28, 40), (68, 40))
        # The perpendicular second pair ties. On return the last reliable
        # assignment favors A, while resetting to the initial pair favors B.
        moved, tied, back = pair(-12, -16), pair(16, -12), pair(12, -20)
        stream = b.features(initial, [moved, tied, back, back])
        self.assertEqual([ids for _, ids in stream], ['AAA', 'B--', 'BA-', 'BA-'])

    def test_guard_horizon(self):
        seed = b.CHECK[0]
        z = b.script(seed, 'AB','clear')
        img = next(b.frames(seed,[z[0]]))
        img[1, 20:60, :48] = 244
        for gap in (3,4):
            _, ids = list(b.features(z[0].centers, [img]+[np.zeros_like(img)]*gap+[img]))[-1]
            self.assertNotEqual(ids[1], '-')
            self.assertEqual(ids[2]=='-', gap==4)

    def test_incidental_verdict(self):
        truth = [(10,'A','VVVVVV'),(50,'B','VVVVVV')]
        counts = b.evaluate(truth, [(2,'AAA'),(51,'BBB')], 'track')
        self.assertEqual((counts['both'], counts['supported'], counts['miss'], counts['extras']), (1,0,1,1))
        row = b.evaluate(truth, [(11,'AAA'),(14,'BBB'),(51,'BBB')], 'track')
        self.assertEqual((row['matched'],row['extras'],row['supported']), (2,1,0))
        self.assertEqual(b.evaluate(truth, [(11,'AAA'),(51,'BB-')], 'guard')['abstain'], 1)

    def test_grid_and_summaries(self):
        grid = {int(c): d for c, d in receipt['development'].items()}
        self.assertEqual(set(grid), set(b.CUTS))
        self.assertEqual(b.choose(grid), receipt['threshold'])
        self.assertEqual(b.choose({95:grid[95],110:grid[95]}),110)
        records = receipt['records']
        self.assertEqual(len(records),360)
        self.assertEqual({tuple(row[:3]) for row in records},
                         {(s,p,v) for s in b.TEST for p in b.PATTERNS for v in b.VIEWS})
        for k, v in b.analyze(records).items():
            self.assertEqual(receipt[k], v)

    def test_accounting(self):
        for k, row in receipt['groups'].items():
            def total(*keys):
                return sum(row.get(x, 0) for x in keys)
            self.assertEqual(total('abstain','both','repeat'),row['clips'])
            self.assertEqual(total('matched','extras'), row['calls'])
            self.assertEqual(total('matched','miss'), row['events'])
            if not k.endswith('/count'):
                self.assertEqual(total('correct','wrong','unknown'), total('matched'))
            self.assertEqual(total('at_H','at_U','at_V'), total('matched'))
        self.assertEqual([r for r,g in receipt['gates'].items() if g['passes']], ['guard'])

    def test_independent_clip_decisions(self):
        records = receipt['records']
        for i, rule in enumerate(b.RULES):
            for group, patterns in [('repeat', ('AA','BB')), ('both', ('AB','BA')), ('motion', ('motion',))]:
                rows = [c for _,p,_,_,c in records if p in patterns]
                decisions = [c for c in rows if len(c)>=2 and
                             (not i or all(z[1][i-1]!='-' for z in c[:2]))]
                both = sum(not i or c[0][1][i-1]!=c[1][1][i-1] for c in decisions)
                group_row = receipt['groups'][f'all/{group}/{rule}']
                self.assertEqual(both, group_row['both'])
                self.assertEqual(len(rows)-len(decisions),group_row['abstain'])

    def test_hidden_matches_are_also_in_motion_control(self):
        # Post hoc diagnostic. No scoring or rule changes.
        controls = {s:c for s,p,v,_,c in receipt['records'] if p=='motion' and v=='obscured'}
        n = track = guard = gap = 0
        for seed,p,v,truth,c in receipt['records']:
            if p not in ('AB','BA') or v!='obscured' or len(c)!=2:
                continue
            start, side, mask = truth[1]
            tick, ids = c[1]
            if mask[tick-start]!='H':
                continue
            n += 1
            self.assertIn(c[1], controls[seed])
            # Every raster from second onset through the trigger is identical.
            def stream(pattern):
                return b.frames(seed, b.script(seed,pattern,v))
            for t, (x,y) in enumerate(zip(stream(p),stream('motion'))):
                if start <= t <= tick:
                    np.testing.assert_array_equal(x,y)
            track += ids[1]==side
            guard += ids[2]==side
            gap += seed%2==0 and ids[1]==side
        self.assertEqual((n,track,guard,gap), (14,7,3,4))


if __name__ == '__main__':
    unittest.main()
