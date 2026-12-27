"""TB1 controls, analytical counts and byte replay. Standard library only."""
import hashlib
import json
import subprocess
import sys
import unittest

import thoracic_boundaries as tb


class ThoracicBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (tb.ROOT/'reports/thoracic-boundaries-receipt.json').read_bytes()
        cls.results = json.loads(cls.raw)['results']

    def test_cli_bytes(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         '71951560e7fbbf4390ad87a8b06df541a83dfc963ce98b4740939edd0a2465c4')
        self.assertEqual(subprocess.check_output([sys.executable, '-B', tb.__file__]), self.raw)

    def test_input_grid(self):
        grid = {(w,q):(ref,raw) for family,w,q,ref,raw in tb.traces() if family == 'missing'}
        self.assertEqual(len(grid), 90)
        self.assertEqual(sum(q*2 < w for w,q in grid), 42)
        self.assertEqual(sum(q*2 == w for w,q in grid), 6)
        swap = str.maketrans('AC','CA')
        for (w,q),(ref,raw) in grid.items():
            self.assertNotIn('B', raw)
            self.assertEqual(sum(x != y for x,y in zip(ref,raw)), w)
            self.assertEqual(grid[w,w-q], (ref, raw[::-1].translate(swap)))

    def test_closed_form_waivers(self):
        for radius, group in self.results.items():
            k = int(radius)
            for w in range(1,13):
                for q in range(w+1):
                    early = min(q,k)
                    late = min(w-q,k)
                    left_only = min(early,max(0,w-k))
                    for name, count in [('strict',0), ('anchored',0), ('ordered',left_only+late),
                                        ('union',early+late)]:
                        row = group[name]['credited_by_width_then_q'][str(w)]
                        self.assertEqual(row[q], count, (name,k,w,q))
                        if w >= 2*k or name != 'ordered':
                            self.assertEqual(row[q], row[w-q])

    def test_aggregate_identities(self):
        for r, group in self.results.items():
            k = int(r)
            self.assertEqual(group['ordered']['unequal_pairs'], k*k)
            self.assertEqual(group['ordered']['largest_gap'], k)
            self.assertEqual(group['ordered']['exact'], 2*k)
            self.assertEqual(group['union']['exact'], (k+1)**2-1)
            for name,m in group.items():
                self.assertEqual((m['traces'],m['distinct_pairs']), (90,42))
                if name != 'ordered':
                    self.assertEqual(m['unequal_pairs'],0)
                if name in ('strict','anchored'):
                    self.assertEqual(m['exact'],0)
                self.assertEqual(m['control_exact']['perfect'],12)
                self.assertEqual(m['control_exact']['alien'],0)
                self.assertEqual(m['control_exact']['return'],2*k if name in ('union','ordered') else 0)
                self.assertEqual(m['exact_at_radius_and_one_beyond'], [not k or name != 'strict',False])

    def test_mirror_scores_at_default(self):
        for _,w,q,ref,raw in tb.traces():
            if w != 4 or q not in (0,4):
                continue
            self.assertEqual(tb.metrics(ref,raw), dict(adc='1/3',f1_at_50='4/5',errors=4))
            scored = tb.score_trace(ref,raw,5,'ordered')
            self.assertEqual(scored, ref if q == 0 else raw)
            self.assertEqual(tb.score_trace(ref[::-1],raw[::-1],5,'ordered')[::-1],
                             raw if q == 0 else ref)

    def test_f1_and_exact_diverge(self):
        m = self.results['5']['ordered']
        self.assertEqual((m['full_f1_at_50'],m['exact']), (16,10))
        # At q=2 the last two B positions are credited. IoU is exactly half.
        ref, raw = 'A'*12+'BBBB'+'C'*12, 'A'*14+'C'*14
        scored = tb.score_trace(ref,raw,5,'ordered')
        self.assertEqual(tb.metrics(ref,scored), dict(adc='1/3',f1_at_50='1',errors=2))

    def test_anchor_uses_only_raw_evidence_in_same_run(self):
        self.assertEqual(tb.score_trace('ABABA','ABAAA',1,'anchored'), 'ABAAA')
        self.assertEqual(tb.score_trace('ABABA','ABAAA',1,'union'), 'ABABA')
        ref,raw = 'A'+'B'*11+'C', 'A'*6+'B'+'C'*6
        self.assertEqual(tb.score_trace(ref,raw,5,'anchored'),ref)
        self.assertEqual(self.results['5']['anchored']['control_exact']['one_hit'],11)

    def test_unrelated_label_and_zero_tolerance(self):
        for family,w,q,ref,raw in tb.traces():
            for mode in tb.POLICIES:
                self.assertEqual(tb.score_trace(ref,raw,0,mode),raw)
                if family == 'alien':
                    self.assertEqual(tb.score_trace(ref,raw,5,mode),raw)

    def test_reject_invalid(self):
        for args in [('', '', 1, 'union'), ('AB', 'A', 1, 'strict'), ('A','A',-1,'ordered'),
                     ('A','A',True,'union'), ('A','A',1,'unknown')]:
            with self.assertRaises(ValueError):
                tb.score_trace(*args)
