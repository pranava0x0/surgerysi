"""Offline checks for the porcine diagnostic. Never access the network or load media."""
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
import porcine_endpoint as pe


def png(points):
    buf = io.BytesIO()
    im = pe.Image.new("L", (1280, 1024))
    for p in points:
        im.putpixel(p, 255)
    im.save(buf,format="PNG")
    return buf.getvalue()


class Controls(unittest.TestCase):
    def test_direction_and_scale(self):
        a = pe.np.random.default_rng(8).normal(size=(256,320))
        b = pe.np.roll(a,(4,-3),(0,1))
        self.assertEqual(pe.translation(a,a),(0,0))
        self.assertEqual(pe.predict((50,50),(a,b)),((50,50),(38,66)))
        self.assertEqual(pe.translation(b,a),(12,-16))
        self.assertIsNone(pe.translation(a,a*0))
        self.assertEqual(pe.score(((50,50),(38,66)),(38,66))[0][0],20)

    def test_mask_and_collision(self):
        self.assertIsNone(pe.center(png([])))
        self.assertEqual(pe.score(((1,2),None),None),[None,None])
        # Two disjoint sets can have identical centers.
        self.assertEqual(pe.center(png([(0,5),(10,5)])),pe.center(png([(5,0),(5,10)])))

    def test_fail_closed(self):
        fetch = pe.Ranges()
        with patch.object(pe.subprocess,'check_output',return_value=b'HTTP/1.1 200 OK\r\n\r\nxx') as request:
            with self.assertRaises(ValueError):
                fetch.get(0,2)
            with self.assertRaises(ValueError):
                fetch.get(0,pe.SIZE)
            fetch.bytes = 12000000
            with self.assertRaises(ValueError):
                fetch.get(0,1)
            request.assert_called_once()
        with self.assertRaises(ValueError):
            pe.directory(lambda *_: b'corrupt')

    def test_receipt(self):
        receipt = json.loads((ROOT/'reports/porcine-endpoint-receipt.json').read_text())
        self.assertEqual(receipt['directory_sha256'],pe.DIRECTORY)
        self.assertEqual(pe.PLAN,receipt['plan_sha256'])
        self.assertEqual(pe.PLAN,hashlib.sha256((ROOT/'reports/porcine-endpoint-plan.md').read_bytes()).hexdigest())
        self.assertLess(receipt['range_bytes'],12000000)
        names = receipt['member_sha256']
        self.assertEqual(len(names),9)
        results = receipt['errors_fixed_shift_px_pct']
        self.assertEqual(set(results),{f'STIRTest_2025/{s}/left/seq{q}' for s,q in pe.PAIRS})
        for root, scores in results.items():
            self.assertEqual(sum(k.startswith(root+'/') for k in names),3)
            for px,pct in scores:
                self.assertAlmostEqual(px*100/math.hypot(1280,1024),pct,places=5)
        for j, expected in enumerate((18.77431,11.1666)):
            mean = sum(results[f'STIRTest_2025/{s}/left/seq{q}'][j][0] for s,q in pe.PAIRS[1:])/2
            self.assertAlmostEqual(mean,expected,places=4)


if __name__ == '__main__':
    unittest.main()
