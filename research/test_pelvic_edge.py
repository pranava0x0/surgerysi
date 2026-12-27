"""PX1 controls, using no image files or external data."""
import hashlib
import json
import subprocess
import sys
import unittest
from fractions import Fraction
from math import isqrt

import pelvic_edge as px


class PelvicEdge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (px.ROOT/'reports/pelvic-edge-receipt.json').read_bytes()
        cls.result = json.loads(cls.raw)

    def test_receipt_replay(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         'bb47c9a58c65308bf2009147db950a12b0c8b70b75523a90d622b377842cab42')
        self.assertEqual(subprocess.check_output([sys.executable,'-B',px.__file__]),self.raw)

    def test_matched_areas_and_threshold(self):
        high = wide = 0
        for x,y in px.LAYOUTS:
            area = sum(
                1 + 2*(isqrt(y*y*(x*x-i*i))//x) for i in range(-x,x+1))
            base = px.ellipse(x,y)
            self.assertEqual(area,len(base))
            for w,h in px.TABS:
                expected = Fraction(2*area,2*area+w*h)
                for place in ('top','bottom','detached'):
                    self.assertEqual(px.dice(base,base|px.tab(y,w,h,place)),expected)
                if expected >= Fraction(99,100):
                    high += 2
                    wide += 2*(w >= 5)
        pairs = self.result['matched_zero_bias']
        self.assertEqual((high,wide),(220,16))
        self.assertEqual(pairs['edge']['high_dice_opposite'],high)
        self.assertEqual(pairs['fifth']['high_dice_opposite'],wide)

    def test_connected_and_detached(self):
        base = px.ellipse(28,18)
        for w,h in px.TABS:
            for side in ('top','bottom','detached'):
                joint = base | px.tab(18,w,h,side)
                self.assertEqual(px.largest(joint),base if side == 'detached' else joint)
        self.assertEqual(px.largest({(1,1),(1,2),(2,3)}),{(1,1),(1,2)})

    def test_invalid_input(self):
        for mask,ref in [(set(),{(1,0)}),({(1,0)},set()),({(1,0)},{(1,0)}),
                         ({(0,0),(1,0)},px.anchor(0)),({(0,0),(2,2)},px.anchor(0))]:
            with self.assertRaises(ValueError):
                px.measure(mask,ref)
        with self.assertRaises(ValueError):
            px.peak([0,1],[1,1])

    def test_reference_and_camera_translation(self):
        base = px.ellipse(28,18)
        before = px.measure(base,px.anchor(0))
        for pan in (-6,0,6):
            for bias in px.BIASES:
                measured = px.measure(px.move(base,pan-3),px.anchor(pan+bias))
                values = px.change(before,measured)
                self.assertEqual(values.pop('screen'),pan-3)
                self.assertEqual(set(values.values()),{-3-bias})
        by_bias = self.result['two_frame_by_reference_bias']
        self.assertEqual([by_bias[b]['clean']['edge']['wrong'] for b in ('-4','0','4')],[48,0,0])

    def test_identical_inputs_opposite_truth(self):
        base = px.ellipse(28,18)
        for w,h in px.TABS:
            plus = px.move(base|px.tab(18,w,h,'bottom'),3)
            artifact = px.move(base,3)|px.move(px.tab(18,w,h,'bottom'),3)
            self.assertEqual(plus,artifact)
            result = px.change(px.measure(base,px.anchor(0)),px.measure(plus,px.anchor(6)))
            self.assertEqual(result['edge'],h-3)
            self.assertEqual(result['guard'],None if w<5 else h-3)
            self.assertEqual(result['fifth'],-3 if w<5 else h-2)
        table = self.result['two_frame_by_reference_bias']['0']
        for name,pairs in self.result['matched_zero_bias'].items():
            self.assertEqual(pairs['twin_pairs_withheld']+pairs['twin_pairs_with_error'],576)
            self.assertEqual(table['bottom'][name]['wrong']+table['genuine'][name]['wrong'],
                             pairs['twin_pairs_with_error'])

    def test_coverage_and_denominators(self):
        for table in self.result['two_frame_by_reference_bias'].values():
            for case,rows in table.items():
                for name,c in rows.items():
                    self.assertEqual(c['n'],48 if case=='clean' else 576)
                    self.assertLessEqual(c['wrong']+c['withheld'],c['n'])
                    self.assertAlmostEqual(c['coverage'],1-c['withheld']/c['n'],places=6)
        guard = self.result['two_frame_by_reference_bias']['0']['bottom']['guard']
        self.assertEqual((guard['wrong'],guard['coverage']),(288,0.5))

    def test_temporal_endpoints_and_ties(self):
        self.assertEqual(px.smooth([5,0,6]),[5,5,6])
        self.assertEqual(px.peak(px.smooth(px.PATH),px.PATH),(-2,'tie'))
        for i in (2,6):
            observed = list(px.PATH)
            observed[i] += 10
            smooth = px.smooth(observed)
            self.assertEqual(px.peak(smooth,px.PATH),(0,'miss'))
            self.assertEqual(smooth.index(max(smooth)),3 if i==2 else 5)
            self.assertEqual(px.peak(smooth,observed),(-6,'miss'))

    def test_all_peak_positions(self):
        for case,readers in self.result['cine'].items():
            for c in readers.values():
                self.assertEqual(c['unique']+c['miss']+c['tie'],c['n'])
                self.assertEqual(c['n'],24 if case=='clean' else 576)
        med = self.result['cine']['bottom']['edge_median']
        self.assertEqual((med['mae'],med['miss']),(0,576))
        self.assertEqual(self.result['cine']['genuine']['edge_median']['mae'],6)
