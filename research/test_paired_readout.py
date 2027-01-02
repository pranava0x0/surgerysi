import cmath
import json
import unittest
from unittest.mock import patch

import paired_readout as pr


def tables(data):
    main, follow = [], []

    def fmt(vals):
        return '%.3f [%.3f, %.3f]' % tuple(vals)

    for kind in pr.BASES:
        name = 'ring' if kind == 'ring' else 'inlet'
        for side in 'AB':
            effects = data['results'][kind]['effects']
            cells = [fmt(effects[f'{side}/{c}/{m}/{a}-{b}']) for c, m, a, b in pr.CONTRASTS]
            main.append('| ' + ' | '.join([name, side, *cells]) + ' |')
            g = data['followup'][kind]
            for case in ('inner', 'outer'):
                key = side+'/'+case
                cell = g['table'][key]
                pairs = [' / '.join(str(cell[m][field]) for m in ('across', 'within'))
                         for field in ('direction', 'hits')]
                diffs = [fmt(g['effects'][key+'/'+d]) for d in ('time/across-within', 'hits/within-across')]
                follow.append('| ' + ' | '.join([name, side, case, *pairs, *diffs]) + ' |')
    return main, follow


class Readout(unittest.TestCase):
    def test_reproduce(self):
        raw = (pr.ROOT/'reports/paired-readout.json').read_text().strip()
        self.assertEqual(json.loads(raw), pr.run())
        self.assertEqual((pr.ROOT/'docs/paired-readout-data.js').read_text(), 'const readoutStudy = '+raw+';\n')

    def test_tables(self):
        data = json.loads((pr.ROOT/'reports/paired-readout.json').read_text())
        report = (pr.ROOT/'reports/paired-readout.md').read_text()
        first, second = tables(data)
        self.assertEqual(first+second, [r for r in report.splitlines() if r.startswith(('| ring', '| inlet'))])

    def test_gap_boundary(self):
        for v in (1.6, -1.6):
            slope = v/pr.scan.MID
            for gap in (41, 49):
                rows = [0, 1, gap+1, gap+2]
                across, within = pr.slopes([(r, cmath.rect(170, pr.pp.OMEGA*slope*r)) for r in rows])
                self.assertAlmostEqual(within, slope)
                self.assertEqual(across*v > 0, gap == 41)

    def test_visibility(self):
        for case, expected in [('top', range(16)), ('middle', range(20, 36)),
                               ('split', [*range(8), *range(48, 56)]),
                               ('inner', [*range(4, 8), *range(48, 52)]),
                               ('outer', [*range(4), *range(52, 56)])]:
            mask = pr.visible(bytes([190, 60, 70, 140])*56, case)
            self.assertEqual([y for y, _ in pr.signals(mask)], list(expected))

    def test_paired_images(self):
        for kind, base in pr.BASES.items():
            frames = pr.render(kind, base, pr.scans(base))
            clean = pr.prepare(frames, base, 'clear')
            for case in ('inner', 'outer', 'fast', 'shared', 'split'):
                for a, b in zip(clean, pr.prepare(frames, base, case)):
                    self.assertEqual(a[:3], b[:3])
                    self.assertEqual(a[3], [a[1]])
                    self.assertIn(a[1], b[3])
                    self.assertEqual(b[3][1]-b[3][0], 6)

    def test_deadlines(self):
        seed = pr.BASES['ports']
        speed = pr.scans(seed)
        inputs = pr.prepare(pr.render('ports', seed, speed), seed, 'warped_step')
        weights = pr.pb.pg.pd.pf.weights()
        with patch.object(pr.pb.pr, 'decide', wraps=pr.pb.pr.decide) as spy:
            pr.evaluate(inputs, speed, seed, 'warped_step', 1, weights)
        for call in spy.call_args_list:
            events = call.args[0]
            calls = pr.pb.pr.decide(*call.args)
            self.assertEqual(len(calls), 5)
            for i, e in enumerate(events):
                if 'peaks' in e:
                    self.assertNotIn('x', e)
                    subset = pr.pb.pr.decide(events[:i+1], *call.args[1:])
                    self.assertEqual(calls[:len(subset)], subset)
                    self.assertTrue(all(r['delivered'] <= e['delivered'] for r in events[:i]))

    def test_examples(self):
        data = json.loads((pr.ROOT/'reports/paired-readout.json').read_text())
        for kind, examples in data['examples'].items():
            base = pr.BASES[kind]
            for key, e in examples.items():
                side, case = key.split('/')
                first = next(i for i in range(base, base+96) if abs(pr.scans(i)['AB'.index(side)]) == 1.6)
                self.assertEqual(e['seed'], base+100000 if case in ('inner', 'outer') else first)
                self.assertEqual(len(e['pixels']), 224)
                self.assertEqual(abs(e['actual']), 1.6)
