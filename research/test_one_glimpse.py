"""PM2. Offline regressions for the information and scoring boundaries."""
import inspect
import json
import unittest

import one_glimpse as pm


class GlimpseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = pm.build()

    def test_locked_replay(self):
        saved = (pm.ROOT/'reports/one-glimpse-receipt.json').read_text()
        self.assertEqual(saved, json.dumps(self.result, sort_keys=True, indent=2)+'\n')
        self.assertEqual((pm.ROOT/'docs/glimpse-data.js').read_text(), pm.demo(self.result)+'\n')
        self.assertTrue(self.result['primary'])
        self.assertFalse(self.result['stress'])

    def test_identity_boundary(self):
        self.assertEqual(list(inspect.signature(pm.choose).parameters), ['preview', 'rates'])
        for seed in pm.PART['test']:
            rails, program, mount = pm.world(seed)
            for rail in rails:
                self.assertTrue(all(sum(row)==1 for row in rail))
            for t in (0,8):
                self.assertEqual(pm.render(program,mount,t,1), pm.render(program,mount,t,-1))
        self.assertEqual(len(set().union(*pm.PART.values())), 1152)
        self.assertTrue(all(r['earlier_movies']==0 for r in self.result['collisions'].values()))

    def test_blank_and_confident_collision(self):
        # Identical high-tilt images may induce two calls but cannot recover a pair.
        raw = bytearray(pm.BLANK)
        raw[0] = raw[65] = 1
        for image, calls in [(pm.BLANK,0), (bytes(raw),2)]:
            score = pm.observe([image,image],[.99]*7)
            self.assertEqual(score['recovered'], 0)
            self.assertEqual(score['identical_calls'], calls)
            self.assertEqual(score['wrong'], calls//2)
        self.assertEqual(pm.read(0,[.99]*7), (.5, False))
        self.assertEqual(pm.read(-1,[.95]*7)[1], True)
        self.assertEqual(pm.read(1,[.949]*7)[1], False)

    def test_timing_and_blind_ties(self):
        rail = tuple(bytes(int(i==x) for i in range(128)) for x in (69,75))
        self.assertEqual(pm.crossing(rail), 3.5)
        values = {(i,j):.5 for i in range(5) for j in range(4)}
        self.assertEqual(pm.choose((rail, rail), values), 3)
        values[pm.cell((rail,rail), 5)] = .8
        self.assertEqual(pm.choose((rail, rail), values), 2)

    def test_budget_and_counts(self):
        for group in self.result['results'].values():
            for k, row in group.items():
                self.assertEqual(row['calls']+row['withheld'], 768)
                self.assertEqual(row['hits']+row['wrong'], row['calls'])
                self.assertEqual(sum(row['times']), 0 if k in ('withheld','blackout','endpoint') else 384)
                self.assertLessEqual(row['recovered'], group['oracle']['recovered'])
            self.assertEqual(group['withheld']['brier'], .25)
            self.assertEqual(group['endpoint']['recovered'], 0)
            self.assertEqual(group['blackout']['calls'], 0)
        self.assertEqual(sum(n for _,n in self.result['training']),512*7)
        self.assertEqual(sum(n for _,n in self.result['calibration']),256*14)
