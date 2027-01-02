"""Recalculate the decision criteria offline without the CRCD extracts."""
import hashlib
import json
import unittest

import numpy as np

import stereo_match as m
import stereo_sequence as s
import stereo_shear as shear
import stereo_witness as witness
import stereo_light as light


def report(name):
    path = m.ROOT/'reports'/('stereo-'+name)
    data = json.loads(path.with_suffix('.json').read_text())
    digest = hashlib.sha256(path.with_name(path.name+'-plan.md').read_bytes()).hexdigest()
    if data['protocol'] != digest:
        raise AssertionError('Design changed')
    return data


class MatchTests(unittest.TestCase):
    def test_lag_sign_and_bad_inputs(self):
        x = np.random.default_rng(177).random((99, 12))
        model = (np.zeros(12), np.ones(12), np.ones(12), 0)
        y = x.sum(1)
        for d in m.SHIFTS:
            r = m.compare(x, y, model, d)
            self.assertEqual((r['lag'], r['correlation']), (d, d))
        for z in [y*0, np.where(np.arange(len(y)) == 60, np.nan, y)]:
            self.assertIsNone(m.compare(x, z, model, 0))
        self.assertIsNone(m.compare(x*0, y, model, 0))

    def test_ambiguous_traces_and_thresholds(self):
        for kind, seed in m.START.items():
            for i in range(64):
                delay = m.observations(kind, seed+i, 'delay')
                mimic = m.observations(kind, seed+i, 'mimic')
                self.assertEqual((abs(delay[0]), mimic[0]), (4, 0))
                np.testing.assert_array_equal(delay[1:3], mimic[1:3])
                self.assertFalse(np.array_equal(delay[4], mimic[4]))
        self.assertIsNone(m.decide(np.array([.4, .5])))
        self.assertIsNone(m.decide(np.array([.81, 2.0])))
        self.assertIsNone(m.profile(np.zeros(112), np.full(112, np.nan))[0])

    def test_regenerate_and_compare(self):
        result = report('match')
        self.assertEqual((m.ROOT/'docs/stereo-match-data.js').read_text(), m.browser(result))
        for kind, group in result['surfaces'].items():
            self.assertEqual(m.geometry(kind), group)
            for case, counts in group['counts'].items():
                gate = counts['gate']
                if case in ('delay', 'mimic', 'drift', 'glare'):
                    self.assertEqual(gate['exact'], 64)
                else:
                    self.assertEqual(gate['issued'], 0)

    def test_robot_decisions(self):
        r = report('match')['motion']
        self.assertEqual(len(r['calibration']), 20)
        threshold = max(r['calibration'])
        self.assertEqual(r['threshold'], threshold)
        for k in ('ridge', 'gate', 'correlation'):
            def apply(v):
                if k == 'gate' and v['score'] <= threshold:
                    return None
                return v['correlation' if k == 'correlation' else 'lag']
            grids = [[[apply(v) for v in row] for row in a] for a in r['tests']]
            self.assertEqual(m.summary(grids), r['counts'][k])
        g = r['counts']['gate']
        self.assertEqual([g[k] for k in ('native','false','wrong','paired','hits')], [2,13,50,8,8])

    def test_assignment_controls(self):
        self.assertEqual(s.WRONG.sum(), 44)
        seq = np.random.default_rng(473).normal(size=(5, 99))
        for d in m.SHIFTS:
            r = s.rank_orders(seq, seq, d)
            self.assertEqual((r['lag'], r['rank']), (d, 1))
        self.assertEqual(s.rank_orders(seq*0+seq[0], seq, 0)['rank'], 120)
        issued = hits = plain = 0
        for rows in report('sequence')['halves']:
            for row in rows:
                for k in ('order','opposite','reverse'):
                    r = row[k]
                    rank = sum(v >= r['scores'][0] for v in r['scores'])
                    self.assertEqual(rank, r['rank'])
                    if k != 'order':
                        self.assertGreater(rank, 6)
                self.assertEqual(row['order']['false'], 0)
                d = row['shift']
                if d:
                    plain += abs(row['plain']-rows[2]['plain']-d) <= 1
                    if max(row['order']['rank'], rows[2]['order']['rank']) <= 6:
                        issued += 1
                        hits += abs(row['order']['lag']-rows[2]['order']['lag']-d) <= 1
        self.assertEqual((issued, hits, plain), (1, 0, 7))


    def test_spatial_and_light_controls(self):
        for key, module in [('shear', shear), ('witness', witness), ('light', light)]:
            result = report(key)
            fresh = module.run()
            for kind, groups in fresh['surfaces'].items():
                for case, r in groups.items():
                    saved = result['surfaces'][kind][case]
                    self.assertEqual(saved['counts'], r['counts'])
                    for actual, expected in zip(r['rows'], saved['rows']):
                        for field in expected:
                            if field == 'check':
                                self.assertAlmostEqual(actual[field], expected[field], delta=1e-6)
                            else:
                                self.assertEqual(actual[field], expected[field])
                    self.assertEqual(len(r['rows']), 64)
                    for counts in r['counts'].values():
                        self.assertEqual(sum(counts.values()), 64)
            if key != 'shear':
                path = m.ROOT/('docs/stereo-'+key+'-data.js')
                self.assertEqual(path.read_text(), module.browser(result))
        for kind in m.START:
            for campaign, case, outcome in [
                    ('witness','target','withheld'), ('witness','shared','wrong'),
                    ('light','clean','exact'), ('light','geometry','withheld'),
                    ('light','both','wrong'), ('light','unrelated','withheld')]:
                counts = report(campaign)['surfaces'][kind][case]['counts']['joint']
                self.assertEqual(counts[outcome], 64)

    def test_signal_loss_rules(self):
        self.assertIsNone(witness.agree(None, None))
        self.assertIsNone(witness.agree(4, -4))
        self.assertEqual(witness.agree(0, 0), 0)
        self.assertEqual(light.read(np.zeros(112), np.ones(112)), (None, None))
        for shift in [-4, 4]:
            a, b = light.observe(731, shift, 'clean')
            self.assertEqual(light.read(a, b)[0], shift)
            b[10:90] = np.nan
            self.assertEqual(light.read(a, b), (None, None))


if __name__ == '__main__':
    unittest.main()
