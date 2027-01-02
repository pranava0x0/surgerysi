"""Check independent splits, matching inputs, selective output and replay."""
import json
import unittest

import numpy as np

import section_envelope as e
import section_fusion as f
import section_spacing as s


class SectionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result, cls.lab = f.run()
        cls.spacing = s.run()

    def test_split(self):
        used = set()
        for kind, first in zip(f.SHAPES, (874000, 884000)):
            for group in [f.parents(kind, k) for k in f.SPLIT]+[range(first, first+100)]:
                self.assertTrue(used.isdisjoint(group))
                used.update(group)

    def test_derivative(self):
        pts = f.volume('ring', 871001, False)/4
        b = f.patch(pts, 12)
        state = np.array([1., -4., .12, -2.7])
        analytic = f.jacobian(pts, b, state)
        for i, d in enumerate(np.eye(4)*1e-6):
            delta = f.transform(pts, b, state+d)-f.transform(pts, b, state-d)
            np.testing.assert_allclose(analytic[:, i], delta.ravel()/2e-6, atol=1e-7)

    def test_saved_runs(self):
        for report, output in [('section-fusion', self.result), ('section-spacing', self.spacing)]:
            saved = json.loads((f.REPORT/(report+'.json')).read_text())
            self.assertEqual(output['protocol'], saved['protocol'])
            for kind, d in output['scenes'].items():
                ref = saved['scenes'][kind]
                for case, stats in d['stats'].items():
                    for method, values in stats.items():
                        for field, value in values.items():
                            original = ref['stats'][case][method][field]
                            if isinstance(value, float):
                                self.assertAlmostEqual(value, original, delta=.00011)
                            else:
                                self.assertEqual(value, original)
                if 'weights' in d:
                    np.testing.assert_allclose(ref['weights'], d['weights'], atol=1e-8)
                    self.assertAlmostEqual(ref['multiplier'], d['multiplier'], places=7)
                    self.assertEqual(ref['twins'], d['twins'])
                    for case, rows in d['trials'].items():
                        for row, old in zip(rows, ref['trials'][case]):
                            np.testing.assert_allclose(row['error'], old['error'], atol=2e-6)
                            self.assertEqual((row['fit'], row['keep']), (old['fit'], old['keep']))
                else:
                    self.assertEqual(ref['disjoint'], d['disjoint'])

    def test_site_data(self):
        docs = f.ROOT/'docs'
        saved = json.loads((f.REPORT/'section-fusion.json').read_text())
        examples = {k: dict(stats=d['stats'], examples={c: rows[:4] for c, rows in d['trials'].items()})
                    for k, d in saved['scenes'].items()}
        self.assertEqual((docs/'section-fusion-data.js').read_text(),
                         'window.sectionFusion='+f.encode(examples)+';\n')
        spacing = json.loads((f.REPORT/'section-spacing.json').read_text())
        self.assertEqual((docs/'section-spacing-data.js').read_text(), s.display(spacing))

    def test_observable_equivalence(self):
        for d in self.result['scenes'].values():
            for case in ('covered', 'cross'):
                self.assertEqual(d['twins'][case], dict(equal=120, disjoint=120))
                self.assertEqual(d['stats'][case]['keep']['issued'], 0)
                self.assertEqual(d['stats'][case]['fit']['missed'], 120)
            self.assertEqual(d['twins']['deep']['equal'], 0)
            self.assertEqual(d['twins']['shallow']['equal'], 120)
            self.assertGreater(d['twins']['shallow']['disjoint'], 0)
            for x, y in zip(d['trials']['shallow'], d['trials']['reverse']):
                for field in ('section', 'camera', 'guesses', 'radius', 'keep'):
                    self.assertEqual(x.get(field), y.get(field))
                self.assertNotEqual(x['truth'], y['truth'])

    def test_gates_and_depth(self):
        for d in self.result['scenes'].values():
            stats = d['stats']
            sh = stats['shallow']
            self.assertGreaterEqual(sh['keep']['issued'], 96)
            self.assertLessEqual(sh['keep']['missed'], .1*sh['keep']['issued'])
            for method in ('rigid', 'warp'):
                self.assertLess(sh['ridge']['missed'], sh[method]['missed'])
            self.assertEqual(stats['lens']['keep']['issued'], 0)
            self.assertEqual(stats['slip']['keep']['missed'], 120)
            rev, direct = (stats[k]['keep'] for k in ('reverse', 'reverse_deep'))
            self.assertLessEqual(abs(rev['issued']-direct['issued']), 12)
            self.assertLess(direct['missed'], rev['missed'])
            for c in ('deep', 'reverse_deep'):
                for r in d['trials'][c]:
                    self.assertEqual(*r['error'][2:])

    def test_inverse(self):
        for dx in (-.42, 0., .26):
            for amp in (-3., 3.):
                x, keep = s.read(s.samples(amp, np.zeros(2), dx, 1, True), 'invert')
                self.assertTrue(keep)
                self.assertAlmostEqual(x, amp)
        for values in ([1, -1], [0, 0], [.1, .4]):
            self.assertFalse(s.read(np.array(values), 'invert')[1])

    def test_two_world_screen(self):
        saved = json.loads((f.REPORT/'section-envelope.json').read_text())
        run = e.run()
        self.assertEqual(saved['protocol'], run['protocol'])
        self.assertEqual((f.ROOT/'docs'/'section-envelope-data.js').read_text(), e.display(saved))
        for kind, d in run['scenes'].items():
            self.assertEqual(d['stats'], saved['scenes'][kind]['stats'])
            self.assertAlmostEqual(d['margin'], saved['scenes'][kind]['margin'], places=7)
            for fault, rows in d['trials'].items():
                self.assertEqual(len(rows), 120)
                for r in rows:
                    if r['envelope']:
                        self.assertTrue(r['strong'] and r['original'] and r['radius'] <= 2)
            self.assertEqual(d['stats']['aligned']['envelope']['disjoint_issued'], 0)
            self.assertEqual(d['stats']['outside']['envelope']['issued'], 0)
            self.assertGreater(d['stats']['half']['envelope']['disjoint_issued'], 0)
            seed = 876000+10000*f.SHAPES.index(kind)
            data, truth = e.paired(kind, seed, True, 'aligned')
            for fault in ('half', 'outside'):
                other, target = e.paired(kind, seed, True, fault)
                np.testing.assert_array_equal(target, truth)
                np.testing.assert_array_equal(other[3], data[3])
                self.assertNotEqual(other[-1], data[-1])

    def test_equal_budget(self):
        for d in self.spacing['scenes'].values():
            a = d['stats']
            self.assertEqual(len(d['rows']), 100)
            for r in d['rows']:
                self.assertEqual(r['outside']['readings'], r['stationary']['readings'])
            for rule in ('pair', 'invert'):
                self.assertGreaterEqual(a['aligned'][rule]['issued'], 90)
                self.assertLessEqual(a['aligned'][rule]['missed'], .1*a['aligned'][rule]['issued'])
                self.assertLess(a['shift'][rule]['missed'], a['shift']['repeat']['missed'])
                self.assertGreater(a['narrow'][rule]['missed'], 0)
            self.assertEqual(a['outside']['pair']['missed'], 100)
            self.assertEqual(a['stationary']['invert']['withheld_good'], 100)


if __name__ == '__main__':
    unittest.main()
