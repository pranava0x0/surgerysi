import json
import math
import unittest

import paired_patch as pp


class PatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((pp.ROOT/'reports/paired-patch.json').read_text())
        cls.clean = pp.render_patch(12, 0, 1, [[0]*4]*pp.H)

    def test_regeneration(self):
        self.assertEqual(pp.run(), self.data)
        script = (pp.ROOT/'docs/paired-patch-data.js').read_text()
        self.assertEqual(script, 'const patchStudy = '+json.dumps(self.data, separators=(',', ':'))+';\n')

    def test_integration(self):
        for side in range(2):
            for rate in (1, .92, 1.08):
                patch = pp.render_patch(12, side, rate, [[0]*4]*pp.H)
                for y in (0, 14, 31, 55):
                    t = 12+(1-2*side)*1.2*(y-27.5)/27.5
                    for i, fn in enumerate((math.cos, math.sin)):
                        samples = [fn((t-.3+(j+.5)*.0006)*rate*math.tau/5) for j in range(1000)]
                        avg = round(90*sum(samples)/len(samples))
                        self.assertEqual(list(patch[4*y+i*2:4*y+i*2+2]), [128+avg, 128-avg])

    def test_masks_and_row_calibration(self):
        for n in (0, 7, 8, 16, 56):
            patch = self.clean[:4*n]+bytes(4*(56-n))
            p, r = pp.residuals(patch, 12, 0)
            if n < 8:
                self.assertEqual((p, r), (None, None))
            else:
                self.assertAlmostEqual(math.remainder(r, 5), 0, delta=.01)
                if n == 16:
                    self.assertGreater(math.remainder(p, 5), .8)
        self.assertEqual(pp.mask(self.clean, 'glare', 5)[48:176], bytes([255])*128)
        self.assertEqual(pp.mask(self.clean, 'cover', 5)[64:], bytes(160))
        self.assertEqual(pp.mask(self.clean, 'missing', 6), bytes(224))

    def test_other_camera_not_last_warmup(self):
        def packet(side, center):
            return dict(side=side, center=center, slot=2,
                        patch=pp.render_patch(12, side, 1, [[0]*4]*56))
        q = [packet(0, 12), packet(1, 13), dict(packet(1, 13.6), peaks=[4, 10], slot=3)]
        rel = pp.measure(q)['relative'][0]
        self.assertAlmostEqual(rel, 1.6, delta=.01)
        self.assertEqual(pp.measure(q+[packet(0, 14)])['relative'], [rel])
        q[0]['patch'] = bytes(224)
        self.assertIsNone(pp.measure(q)['relative'][0])

    def test_deadlines_and_shared_shifts(self):
        seed = 34105000
        frames = pp.pb.render('ring', seed, pp.pb.design(seed)[0])[False]
        patches = [pp.render_patch(f['stamp'], f['side'], 1, [[0]*4]*56) for f in frames]
        w = pp.pb.pg.pd.pf.weights()
        for side in (0, 1):
            events, labels, _ = pp.pb.pg.pd.prepare(frames, None, side, 'fixed', 1)
            q = [r for r in pp.pb.pg.queue(events, seed, 'jitter') if r['slot'] < 8 or r['side'] != side]
            packets, truth = pp.instrument(q, frames, patches, 'shared', side, 4, -1.6)
            self.assertEqual(truth, [0]+[-1.6]*4)
            for a, b in zip(q, packets):
                self.assertEqual(a['delivered'], b['delivered'])
                self.assertAlmostEqual(a['row']-b['row'], 1.6 if a['slot'] >= 4 else 0)
            estimates = pp.measure(packets)
            for i, r in enumerate(packets):
                if 'peaks' in r:
                    n = r['slot']-2
                    for m, v in pp.measure(packets[:i+1]).items():
                        self.assertEqual(v, estimates[m][:n])
                        full = pp.pb.pr.decide(packets, estimates[m], [], w)
                        self.assertEqual(pp.pb.pr.decide(packets[:i+1], v, [], w), full[:n])
            joint = pp.paired_scores(packets, labels, w)
            first = pp.score(packets, truth, labels, 1, w)
            self.assertEqual(joint['target'], first['rotate']['hits'])
            self.assertEqual(joint['neither'], first['raw']['hits'])

    def test_accounting_and_examples(self):
        for kind, d in self.data['results'].items():
            for key, r in d['table'].items():
                demo = self.data['examples'][kind][key]
                for name in ('target', 'reference'):
                    self.assertEqual(len(bytes(demo[name])), 224)
                for m in pp.METHODS:
                    self.assertLessEqual(r[m]['post'], min(r['n'], r[m]['hits']))
                    self.assertLessEqual(r[m]['misses'], r['n'])
                    if key.endswith('/clear'):
                        self.assertEqual(r[m]['hits'], 480)
                    if m != 'raw' and key.endswith('/missing'):
                        self.assertLess(r[m]['used'], r['n'])
                        self.assertIsNone(demo['estimates'][m])
                    else:
                        self.assertEqual(r[m]['used'], r['n'])
            for joint in self.data['followup'][kind].values():
                self.assertAlmostEqual(joint['effect'][0], (joint['both']-joint['target'])/4.8)

    def test_report(self):
        text = (pp.ROOT/'reports/paired-patch.md').read_text()
        rows = [[v.strip() for v in s.split('|')[1:-1]] for s in text.splitlines()
                if s.startswith(('| ring', '| ports'))]
        self.assertEqual(len(rows), 72)
        for group in (rows[:16], rows[20:]):
            self.assertEqual(len(group), len({tuple(r[:3]) for r in group}))
        for i, (kind, side, *cells) in enumerate(rows):
            d = self.data['results'][kind]
            if i < 16:
                r = self.data['followup'][kind][side+'/'+cells.pop(0)]
                expected = [str(r[k]) for k in ('neither', 'target', 'other', 'both')]
                expected.append('%.2f [%.2f, %.2f]' % tuple(r['effect']))
            elif i < 20:
                expected = [('%.2f [%.2f, %.2f]' if k.endswith('hits') else '%.3f [%.3f, %.3f]') % tuple(v)
                            for k, v in d['effects'].items() if k.startswith(side+'/')]
            else:
                r = d['table'][side+'/'+cells.pop(0)]
                expected = [str(r['n'])]+['%.3f / %d' % (r[m]['mae'], r[m]['hits']) for m in pp.METHODS]
            self.assertEqual(cells, expected)
