"""Offline MG1 checks, including an independent small dense block calculation."""
import io
import json
import math
from pathlib import Path
import unittest

try:
    import mask_grid as mg
    import numpy as np
    from PIL import Image
except ModuleNotFoundError as e:
    if e.name not in ('numpy', 'PIL'):
        raise
    raise unittest.SkipTest('Requires NumPy and Pillow') from e


class MaskGrid(unittest.TestCase):
    def test_dense_reference(self):
        a, b = np.zeros((2, 16, 16))
        a[1:9, 1:6] = 1
        b[4:12, 5:9] = 1
        b[15, 15] = 1
        def center(m):
            return np.array([(m*g).sum()/m.sum() for g in np.indices(m.shape)])
        native = center(b)-center(a)
        small = [im.reshape(4, 4, 4, 4).sum(axis=(1, 3)) for im in (a, b)]
        estimate = 4*(center(small[1])-center(small[0]))
        r = mg.change([np.argwhere(im) for im in (a, b)], 4)
        self.assertAlmostEqual(r['block'], math.dist(native, estimate), places=5)
        self.assertEqual(r['empty'], 0)

    def test_no_common_origin(self):
        result = mg.change([np.array([[0, 0]]), np.array([[1, 1]])], 4)
        self.assertEqual(result['empty'], 16)
        self.assertIsNone(result['median'])
        self.assertIsNone(result['maximum'])

    def test_palette(self):
        f = io.BytesIO()
        im = Image.new('L', (1280, 1024))
        im.putpixel((1, 1), 254)
        im.putpixel((2, 3), 255)
        im.save(f, format='PNG')
        with self.assertRaises(ValueError):
            mg.coordinates(f.getvalue(), [0, 255])
        self.assertEqual(mg.coordinates(f.getvalue(), [0, 254, 255], 255).tolist(), [[3, 2]])

    def test_pinned_masks(self):
        root = Path(__file__).resolve().parents[1]/'reports'
        old = json.loads((root/'porcine-endpoint-receipt.json').read_text())
        new = json.loads((root/'mask-grid.json').read_text())
        self.assertEqual(new['directory'], old['directory_sha256'])
        self.assertLess(new['body_bytes'], 1_000_000)
        self.assertEqual(len(new['cases']), 6)
        hashes = {h for name, h in old['member_sha256'].items() if name.endswith('.png')}
        self.assertEqual(hashes, {h for v in new['cases'].values() if v['previous'] for h in v['hashes']})
        binary = [v for v in new['cases'].values() if len(v['end_levels']) == 2]
        self.assertEqual(len(binary), 5)
        for size, peak, block in [('4', 8.91, .056), ('8', 47.59, .197)]:
            rows = [v['grids'][size] for v in binary]
            self.assertEqual(round(max(v['maximum'] for v in rows), 2), peak)
            self.assertEqual(round(max(v['block'] for v in rows), 3), block)
