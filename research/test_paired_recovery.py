"""PV5. Check image controls, timed assignment and per-frame accounting."""
import hashlib
import json
import math
import unittest

import paired_recovery as pr


class RecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pr.ROOT/'reports/paired-recovery.json').read_text())
        script = (pr.ROOT/'docs/paired-recovery-data.js').read_text()
        cls.browser = json.loads(script.split(' = ', 1)[1].strip().rstrip(';'))

    def test_exact_rebuild(self):
        plan = (pr.ROOT/'reports/paired-recovery-plan.md').read_bytes()
        self.assertEqual(hashlib.sha256(plan).hexdigest(), pr.PLAN)
        receipt, demos = pr.run()
        self.assertEqual(receipt, self.report)
        self.assertEqual(self.browser, dict(**receipt, demos=demos))

    def test_matched_images_and_clocks(self):
        for kind, base in pr.BASES.items():
            for seed in range(base+1000, base+1005):
                times, jitter = pr.timing(seed)
                clocks = [pr.clocks(times, jitter, c) for c in pr.CLOCKS]
                independent, shared, accurate = clocks
                self.assertEqual(independent['recorded'], shared['recorded'])
                self.assertEqual(independent['log'], accurate['log'])
                for i in range(13):
                    self.assertEqual(shared['log'][i]-accurate['log'][i], 6 if i >= 8 else 0)
                    self.assertIn(independent['log'][i]-times[i], (-1, 0, 1))
                for motion in pr.MOTIONS:
                    images = {}
                    for cover in pr.COVERS:
                        for scene in pr.SCENES:
                            frames, labels = pr.render(kind, seed, times, motion, cover, scene)
                            images[cover, scene] = frames
                            for i, (a, b) in enumerate(labels):
                                self.assertEqual(a is None, cover == 'gap' and i in (5, 6, 7))
                                centers = [j for j, x in enumerate(frames[i]) if x == 210]
                                self.assertEqual(set(centers), {p[0]+80*p[1] for p in (a, b) if p})
                                self.assertEqual(255 in frames[i], scene == 'glare' and i == 8)
                        self.assertEqual(images[cover, 'bend'][::12], images[cover, 'clean'][::12])
                        self.assertEqual([i for i in range(13) if images[cover, 'glare'][i]
                                          != images[cover, 'clean'][i]], [8])
                    for scene in pr.SCENES:
                        self.assertEqual([i for i in range(13) if images['gap', scene][i]
                                          != images['visible', scene][i]], [5, 6, 7])

    def test_time_tie_falls_back(self):
        points = [[(0, 0), (4, 0)], [(1, 1), (3, -1)], [(2, -2), (2, 2)]]
        self.assertEqual(pr.track(points, points[0][0], [2, 2, 7]), pr.track(points, points[0][0]))

    def test_error_and_skip_are_distinct(self):
        a, b = (1, 2), (2, 1)
        labels = [[a, b]]*13
        for point, wrong in [(None, 0), (b, 1), ((9, 9), 1)]:
            path = [a]*13
            path[8] = point
            _, s = pr.score(path, labels)
            self.assertEqual((s['first'], s['continuous'], s['final']), (0, 0, 1))
            self.assertEqual((s['temporary'], s['recovered'], s['first_kept']), (wrong,)*3)

    def test_independent_browser_assignment(self):
        # Read only the pixels, supplied first A and timestamps to recover each path.
        for demo in self.browser['demos'].values():
            for movie in demo['movies'].values():
                observations = []
                for raster in movie['pixels']:
                    chosen = []
                    for index, _ in sorted(raster, key=lambda x: -x[1]):
                        p = (index % 80, index//80)
                        if all(math.dist(p, q) > 2 for q in chosen):
                            chosen.append(p)
                        if len(chosen) == 2:
                            break
                    observations.append(sorted(chosen))
                for trial in movie['trials'].values():
                    for method in ('nearest', 'recorded', 'log', 'known'):
                        ts = trial['channels'].get(method)
                        history, answer = [], []
                        for i, pair in enumerate(observations):
                            if len(pair) < 2:
                                answer.append(None)
                                continue
                            (x, y), (u, v) = pair
                            angle = math.atan2(y-v, x-u)
                            if not history:
                                pick = pair.index(tuple(movie['labels'][0][0]))
                            else:
                                j, old = history[-1]
                                pred = old
                                if ts and len(history) > 1:
                                    k, earlier = history[-2]
                                    if ts[j] > ts[k]:
                                        change = math.remainder(old-earlier, 2*math.pi)
                                        pred += change*(ts[i]-ts[j])/(ts[j]-ts[k])
                                cosine = math.cos(pred-angle)
                                pick = int(cosine < -1e-12)
                            answer.append(list(pair[pick]))
                            history.append((i, angle+math.pi*pick))
                        self.assertEqual(answer, trial['paths'][method])
                    paths = trial['paths']
                    self.assertEqual(paths['agree'], [x if x == y else None
                                                      for x, y in zip(paths['recorded'], paths['log'])])

    def test_counts_and_invariants(self):
        for result in self.report['results'].values():
            for key, rows in result['tables'].items():
                prefix = key.rsplit('/', 1)[0]
                accurate = result['tables'][prefix+'/accurate']
                self.assertEqual(rows['nearest'], accurate['nearest'])
                self.assertEqual(rows['known'], accurate['known'])
                if key.endswith('/step'):
                    self.assertEqual(rows['log'], accurate['log'])
                if key.endswith('/accurate'):
                    self.assertEqual(rows['recorded'], rows['known'])
                for method, row in rows.items():
                    self.assertEqual(row['visible'], pr.N*(9 if '/gap/' in key else 12))
                    self.assertLessEqual(row['first'], row['first_kept'])
                    self.assertLessEqual(row['recovered'], row['temporary'])
                    self.assertLessEqual(row['recovered'], row['first_kept']-row['first'])
                    self.assertLessEqual(row['continuous']+row['temporary'], row['final'])
                    if method != 'agree':
                        self.assertEqual(row['kept'], row['visible'])
                        self.assertEqual(row['first_kept'], pr.N)
                        self.assertEqual(row['continuous']+row['temporary'], row['final'])

    def test_report_tables(self):
        text = (pr.ROOT/'reports/paired-recovery.md').read_text()
        tables = text.split('\n|---')
        self.assertEqual(len(tables), 4)

        def rows(table):
            body = table.split('\n', 1)[1].split('\n\n', 1)[0]
            return [[v.strip().replace('−', '-') for v in line.split('|')[1:-1]]
                    for line in body.splitlines()]

        conditions = {'Continued turn': 'turn/gap/clean/step', 'No clock jump': 'turn/gap/clean/accurate',
                      'Both clocks jump': 'turn/gap/clean/shared', 'A stays visible': 'turn/visible/clean/step',
                      'Hidden reversal': 'reverse/gap/clean/step', 'Glare': 'turn/gap/glare/step',
                      'Distortion': 'turn/gap/bend/step'}
        results = self.report['results']
        for i, size in [(1, 14), (2, 8)]:
            entries = rows(tables[i])
            self.assertEqual(len(entries), size)
            self.assertEqual(len({tuple(row[:2]) for row in entries}), size)
            for geo, label, *cells in entries:
                data = results[{'Ring': 'ring', 'Inlets': 'ports'}[geo]]['tables'][conditions[label]]
                if i == 1:
                    values = [str(data[k]['first']) for k in ('nearest', 'recorded', 'log', 'known')]
                    kept = data['agree']['first_kept']
                    values.append(f"{kept-data['agree']['first']} / {kept}")
                else:
                    keys = ('final', 'continuous', 'temporary', 'recovered', 'other', 'glare')
                    values = [str(data['log'][k]) for k in keys]
                self.assertEqual(cells, values)
        effects = rows(tables[3])
        self.assertEqual(len(effects), 6)
        for row, key in zip(effects, ('turn', 'reverse', 'nearest', 'shared', 'glare', 'bend')):
            self.assertEqual(row[1:], ['%.2f [%.2f, %.2f]' % tuple(results[k]['effects'][key])
                                       for k in ('ring', 'ports')])
