"""FP1 offline score, format and acoustic-reader controls. No device access."""
import json
import unittest
from unittest.mock import patch

import flow_pairing as f
import flow_prefix as fp

try:
    import numpy as np
except ImportError:
    np = None


class FlowPair(unittest.TestCase):
    def test_inventory(self):
        data = f.INPUT.read_bytes()
        self.assertEqual(f.receipt(data), f.OUTPUT.read_bytes())
        self.assertFalse(set(fp.DEV) & set(fp.TEST))
        values = json.loads(data)
        self.assertEqual(len(values['provenance']['files']), 22)
        self.assertLess(values['transferred'], 25_000_000)
        files = values['provenance']['files']
        ids = list(files)
        files[ids[0]]['pcm'] = files[ids[-1]]['pcm']
        with self.assertRaises(ValueError):
            f.receipt(f.encode(values))

    def test_rejection(self):
        for x in ([1, 1-5e-11], [0., float('nan')], [None, 1.], []):
            self.assertIsNone(f.best(x))
        self.assertEqual(f.best([1-2e-10, 1]), 1)
        matrix = json.loads(f.INPUT.read_bytes())['test']
        with self.assertRaises(ValueError):
            f.summarize(matrix[:-1], fp.TEST)
        matrix[1][0]['scores']['carry'] = None
        self.assertIsNone(f.choose(matrix, 'carry')[1])
        matrix[1][0]['lag'] = 101
        with self.assertRaises(ValueError):
            f.summarize(matrix, fp.TEST)

    def test_exact_null(self):
        self.assertEqual(f.distribution([0,1,2]), {0:2, 1:3, 3:1})
        self.assertEqual(f.distribution([0,0,0]), {1:6})
        self.assertEqual(f.distribution([0,None,2]), {0:3, 1:2, 2:1})

    def test_reorder_and_delete(self):
        values = [[.1,.9,.2],[.3,.8,.4],[.2,.1,.7]]
        m = [[{'scores':{'carry':v}} for v in row] for row in values]
        self.assertEqual(f.choose(m, 'carry'), [1,1,2])
        self.assertEqual(f.choose(m, 'carry', 1), [1,1])
        self.assertEqual(f.choose([row[::-1] for row in m], 'carry'), [1,1,0])

    def test_bad_headers(self):
        with self.assertRaises(ValueError):
            fp.vint(bytes([128]*11), 0)
        with self.assertRaises(ValueError):
            fp.checked(bytes([0]*4+[3, 1]), 0)
        with self.assertRaises(ValueError):
            fp.checked(bytes([0]*4+[1, 1]), 0)
        with self.assertRaises(ValueError):
            fp.decode(b'', b'x', b'y', 'x', 0, 48000)
        with self.assertRaises(ValueError):
            fp.directory(bytes(29), bytes(fp.TAIL))

    def test_reject_whole_download(self):
        s = fp.Source.__new__(fp.Source)
        s.total = 0
        with patch.object(fp, 'urlopen') as call:
            res = call.return_value.__enter__.return_value
            for status in (200, 206):
                res.status = status
                res.headers = {'Content-Range':'bytes 0-0/5'}
                with self.assertRaises(ValueError):
                    s.read(0, 1)
            res.read.assert_not_called()
            s.total = 25000000
            with self.assertRaises(ValueError):
                s.read(0, 1)
            self.assertEqual(call.call_count, 2)


@unittest.skipUnless(np is not None, 'NumPy needed for acoustic controls')
class Signal(unittest.TestCase):
    def test_pcm(self):
        hz = 200
        test = np.tile(np.array([32767, -32768], dtype='<i2'), 800)
        x = f.envelope(test.tobytes(), hz)
        np.testing.assert_allclose(x, np.log1p(65535.**2))
        with self.assertRaises(ValueError):
            f.envelope(test.tobytes()[:-1], hz)

    def test_shift_and_level(self):
        x = np.random.default_rng(133).normal(size=800)
        for k in (-100, -35, 0, 50, 100):
            d = f.compare(x, 4*np.roll(x,k)+8)
            self.assertEqual((d['lag'], d['late']), (k,k))
            self.assertEqual(d['scores']['carry'], 1.)
        self.assertIsNone(f.compare(x, np.zeros(800))['lag'])

    def test_no_late_selection(self):
        x = np.random.default_rng(974).normal(size=800)
        y = np.roll(x, 16)
        y[400:] = np.roll(x, -41)[400:]
        d = f.compare(x,y)
        self.assertEqual((d['lag'], d['late']), (16,-41))
        self.assertLess(d['scores']['carry'], .2)
        self.assertEqual(d['scores']['retuned'], 1.)
