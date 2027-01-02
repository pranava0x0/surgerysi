"""Replay the comparison and check the masks against independent ray tests."""
import json
import unittest

import numpy as np

import phantom_side as p


class PhantomSide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = json.loads((p.REPORT/'phantom-side.json').read_text())

    def test_replay(self):
        rerun = p.run()
        self.assertEqual(self.saved['plan'], rerun['plan'])
        for kind, data in rerun['shapes'].items():
            original = self.saved['shapes'][kind]
            for ref, trial in zip(original['records'], data['records']):
                self.assertEqual(ref, trial)
            self.assertEqual(original['scores'], data['scores'])
        # PNG compression may vary by zlib, so compare the numeric export separately.
        def numeric(js):
            result = json.loads(js.split('=', 1)[1].rstrip(';\n'))
            for shape in result.values():
                del shape['src']
                for image in shape['examples'].values():
                    del image['dst']
            return result
        self.assertEqual(numeric(p.display(rerun)), numeric((p.ROOT/'docs/phantom-side-data.js').read_text()))

    def test_fixed_budget(self):
        for data in self.saved['shapes'].values():
            for case in p.CASES:
                for limit, rows in data['scores'][case].items():
                    self.assertEqual(len({r['issued'] for r in rows.values()}), 1)
                    for name, row in rows.items():
                        self.assertEqual(sum(row[k] for k in ('hits', 'miss', 'occluded', 'outside')), row['issued'])
                        self.assertEqual(row['issued']+row['held']+row['invalid'], p.N*32)
                        self.assertEqual(sum(row['active_win_tie_loss']), p.N)
                        if limit == 'all':
                            self.assertEqual(row['held'], 0)
                            self.assertEqual(row, rows[name.split('_')[0]])
                        else:
                            self.assertEqual(row['issued'], p.N*int(limit))

    def test_reference_rays(self):
        for kind, data in self.saved['shapes'].items():
            for record in data['records']:
                q, d, _, _, src, _, _ = p.setup(kind, record['seed'])
                eligible = set(np.flatnonzero(src[q[1], q[0]]))
                self.assertEqual(sorted(eligible), sorted(record['thin']))
                for case, views in record['cases'].items():
                    for key, v in views.items():
                        sign = int(key)
                        self.assertEqual(sorted(eligible), sorted(v['screen']))
                        strip = record['center']+(0 if case == 'sensor' else sign*24)
                        shift = 3 if case == 'offset' else 0
                        for i, (x, y) in enumerate(record['q']):
                            u = x+sign*(d[y, x]+shift)
                            self.assertEqual(u, v['u'][i])
                            other = np.arange(d.shape[1])+sign*(d[y]+shift)
                            blocked = np.any((other == u) & (d[y] > d[y, x]))
                            expected = ('I' if i not in eligible else 'X' if not 19 <= u <= 92 else
                                        'O' if blocked or abs(u-strip) <= 5 else 'V')
                            self.assertEqual(expected, v['status'][i])
                            self.assertTrue(19 <= x+sign*v['pred'][i] <= 92)

    def test_source_only(self):
        for kind, data in self.saved['shapes'].items():
            self.assertEqual([r['seed'] for r in data['records']], list(range(p.START[kind], p.START[kind]+p.N)))
            for r in data['records']:
                q, _, _, _, src, coin, _ = p.setup(kind, r['seed'])
                side, center = p.select(src, q)
                self.assertEqual(r['policy'], dict(active=side, random=coin, fixed=-1))
                self.assertEqual(center, r['center'])
                self.assertEqual(p.select(np.where(src > 0, 100, 0), q), (side, center))
                self.assertEqual(r['cases']['strip'][str(side)]['u'], r['cases']['sensor'][str(side)]['u'])


if __name__ == '__main__':
    unittest.main()
