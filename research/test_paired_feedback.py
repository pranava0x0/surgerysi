"""PV11. Replay locked coefficients, packet histories and memory interventions."""
import hashlib
import json
import unittest

import paired_feedback as pf
import paired_memory as pm


class FeedbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((pf.ROOT/'reports/paired-feedback.json').read_text())
        cls.follow = json.loads((pf.ROOT/'reports/paired-memory.json').read_text())
        text = (pf.ROOT/'docs/paired-feedback-data.js').read_text()
        cls.browser = json.loads(text.split(' = ', 1)[1].strip().rstrip(';'))
        cls.w = pf.weights()

    def test_protocol_and_splits(self):
        seen = set()
        for base in pf.pa.BASES.values():
            seen.update(range(base, base+pf.pa.FIT))
            seen.update(range(base+1000, base+1000+pf.pa.N))
        for name, study in [('feedback', pf), ('memory', pm)]:
            plan = (pf.ROOT/f'reports/paired-{name}-plan.md').read_bytes()
            self.assertEqual(hashlib.sha256(plan).hexdigest(), study.PLAN)
            for base in study.BASES.values():
                paths = set(range(base, base+study.N)) | set(range(base+1000, base+1005))
                self.assertFalse(seen & paths)
                seen.update(paths)
        self.assertEqual(self.report['model_sha256'], self.follow['model_sha256'])

    def test_regeneration(self):
        report, demos = pf.run()
        self.assertEqual(report, self.report)
        self.assertEqual(self.browser, dict(**report, demos=demos))
        self.assertEqual(pm.run(), self.follow)

    def test_delivery_and_cutoff(self):
        for kind, base in pf.BASES.items():
            obs, truth = pf.observations(pf.pa.packets(kind, base+1000), 'fixed', 1)
            late = pf.deliver(obs, 'late')
            self.assertEqual(late, pf.deliver(obs, 'reordered'))
            self.assertEqual([r['side'] for r in late], [0, 1]*3+[1, 0]*6)
            self.assertEqual([r['side'] for r in pf.deliver(obs, 'missing')], [0, 1]*3+[1]*6)
            self.assertEqual([r['side'] for r in pf.deliver(obs, 'prompt')], [0, 1]*9)
            for schedule in pf.SCHEDULES:
                queue = pf.deliver(obs, schedule)
                for m in ('fit', 'nearest', 'stamp', 'row'):
                    full = pf.track(queue, schedule == 'reordered', m, self.w)
                    for i, r in enumerate(queue):
                        if 'peaks' in r:
                            prefix = pf.track(queue[:i+1], schedule == 'reordered', m, self.w)
                            self.assertEqual(prefix, full[:r['slot']-2])
                self.assertEqual(len(full), len(truth))

    def test_isolated_changes(self):
        for kind, base in pf.BASES.items():
            for seed in range(base+1000, base+1005):
                frames = pf.pa.packets(kind, seed)
                for sign in (-1, 1):
                    raw, labels = pf.observations(frames, 'fixed', sign)
                    for case in ('alternate', 'clear', 'jump', 'copied'):
                        data, truth = pf.observations(frames, case, sign)
                        self.assertEqual(labels, truth)
                        for a, b in zip(raw, data):
                            if 'peaks' not in a:
                                self.assertEqual(a, b)
                                continue
                            j = b['slot']-3
                            step = 2 if j and case in ('jump', 'copied') else 0
                            self.assertEqual(b['stamp']-a['stamp'], step)
                            self.assertEqual(b['delivered'], a['delivered'])
                            self.assertAlmostEqual(b['row']-a['row'], step if case == 'copied' else 0)
                            expected = [truth[j]]
                            if case != 'clear' or j != 2:
                                expected.append(truth[j]+sign*(-6 if case == 'alternate' and j % 2 else 6))
                            self.assertEqual(b['peaks'], sorted(expected))

    def test_score_accounting(self):
        for kind, g in self.report['results'].items():
            for key, row in g['table'].items():
                p = row['paired']
                self.assertEqual(sum(p['first_return']), pf.N)
                self.assertEqual(p['first_return'][0], row['copy']['first'])
                self.assertLessEqual(p['relapse'], pf.N-p['first_return'][-1])
                self.assertEqual(p['final_differ'], p['final_loss']+p['final_win'])
                self.assertLessEqual(p['final_differ'], p['differ'])
                self.assertEqual(row['original']['last']-row['copy']['last'], p['final_loss']-p['final_win'])
                self.assertEqual(row['fit']['first'], row['oracle']['first'])
                self.assertEqual(row['fit']['all'], row['oracle']['all'])
                for m in pf.READERS+pf.STARTS:
                    self.assertLessEqual(row[m]['all'], min(row[m]['first'], row[m]['last']))
                if key.endswith('/jump'):
                    for m in pf.READERS+pf.STARTS:
                        if m != 'stamp':
                            self.assertEqual(row[m], g['table'][key.replace('/jump', '/fixed')][m])
                if key.endswith('/clear'):
                    self.assertEqual(p['first_return'][-1], 0)

    def test_seed_counterfactual(self):
        for examples in self.browser['demos'].values():
            for cell in examples.values():
                truth, calls = cell['labels'], cell['calls']
                self.assertEqual(calls['original'][0], truth[0])
                self.assertNotEqual(calls['copy'][0], truth[0])
                for seq in calls.values():
                    for choice, options in zip(seq, cell['choices']):
                        self.assertIn(choice, options)
                natural = 'original' if calls['fit'][0] == truth[0] else 'copy'
                self.assertEqual(calls['fit'], calls[natural])
                self.assertEqual(calls['original'][1], calls['oracle'][1])

    def test_followup_and_copy(self):
        script = (pf.ROOT/'docs/paired-feedback.js').read_text()
        for kind, records in self.follow['results'].items():
            for group in records.values():
                ref = group['table']['clean']['correct']
                for r in group['table'].values():
                    self.assertAlmostEqual(r['correct'], ref+r['gained']-r['lost'])
            shift = [records[mode]['table'][source]['shift'] for mode, source in
                     [('late', 'A'), ('late', 'B'), ('reordered', 'B')]]
            self.assertIn(kind+':['+','.join("'%.2f'" % abs(v) for v in shift)+']', script)
            self.assertTrue(shift[0] > 0 and shift[1] < 0 and shift[2] > 0)

    def test_report_tables(self):
        text = (pf.ROOT/'reports/paired-feedback.md').read_text()
        rows = [[c.strip() for c in line.strip('|').split('|')]
                for line in text.splitlines() if line.startswith('| ')]
        self.assertEqual(len(rows), 81)
        kinds = {'Ring': 'ring', 'Inlet': 'ports'}
        orders = {'On time': 'prompt', 'Delivery order': 'late', 'Capture order': 'reordered',
                  'Missing A': 'missing'}
        cases = {'Persistent': 'fixed', 'Alternating': 'alternate', 'Clear sixth': 'clear',
                 'Recorder jump': 'jump', 'Copied jump': 'copied', 'Distortion': 'warp',
                 'Distortion + copied jump': 'both'}
        data, memory = self.report['results'], self.follow['results']

        def fmt(v):
            return ('%.3f' % v).replace('-0.000', '0.000')

        def interval(v, scale=1):
            return '{} [{}, {}]'.format(*(fmt(x*scale) for x in v))

        for start in (1, 10, 19, 28):
            group = rows[start:start+(14 if start == 28 else 8)]
            self.assertEqual(len({tuple(r[:2]) for r in group}), len(group))
            for name, condition, *values in group:
                key = 'reordered/'+cases[condition] if start == 28 else orders[condition]+'/fixed'
                r = data[kinds[name]]['table'][key]
                p = r['paired']
                if start == 1:
                    expected = [r[m]['last'] for m in ('nearest', 'stamp', 'row')]
                    expected.extend(r['fit'][metric] for metric in ('first', 'last', 'all', 'errors'))
                    expected.append(r['oracle']['last'])
                elif start == 10:
                    expected = [r['original']['errors'], r['copy']['errors'], p['differ'],
                                r['original']['last'], r['copy']['last'], p['final_loss'], p['final_win']]
                elif start == 19:
                    expected = p['first_return']+[p['relapse']]
                else:
                    expected = [r[m]['last'] for m in ('stamp', 'fit', 'original', 'copy')]
                    expected.extend([p['first_return'][-1], p['relapse']])
                self.assertEqual(list(map(int, values)), expected)
        self.assertEqual(len({tuple(r[:3]) for r in rows[43:55]}), 12)
        for name, order, entry, *values in rows[43:55]:
            key = {'Neither': 'clean', 'A4': 'A', 'B4': 'B'}[entry]
            r = memory[kinds[name]][orders[order]]['table'][key]
            self.assertEqual(values, [fmt(r['shift'])]+[fmt(100*r[m]) for m in ('correct', 'lost', 'gained')])
        keys = [s+'_'+m for s in pf.SCHEDULES for m in ('extra', 'oracle', 'nearest')]
        keys += ['prompt_late', 'reordered_late', 'reordered_missing', 'alternate', 'clear',
                 'clear_final', 'warp', 'copied', 'jump']
        for row, key in zip(rows[56:77], keys):
            self.assertEqual(row[1:], [interval(data[k]['effects'][key]) for k in ('ring', 'ports')])
        for row, (order, metric) in zip(rows[77:], [(s, m) for s in pm.ORDERS for m in ('shift', 'lost')]):
            self.assertEqual(row[1:], [interval(memory[k][order]['effects'][metric], 100 if metric == 'lost' else 1)
                                       for k in ('ring', 'ports')])
