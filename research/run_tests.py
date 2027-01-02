"""Parallel test runner for research/ unit tests (Python 3.9+ stdlib only).

Eliminates sequential CI timeout risk by running test modules concurrently
across available CPU cores and partitioning pure-stdlib tests from optional
NumPy and Pillow tests.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / 'research'

# Includes indirect imports through motion_subset and visual_holdout.
PILLOW_TESTS = {'test_motion_factorial.py', 'test_motion_subset.py',
                'test_specialty_checks.py', 'test_visual_holdout.py'}
NUMPY_IMPORT_RE = re.compile(r'^\s*(?:import|from)\s+numpy\b', re.MULTILINE)


def uses_numpy(test_path):
    """Detect whether a test file or its same-stem target module imports numpy."""
    text = test_path.read_text(encoding='utf-8')
    if NUMPY_IMPORT_RE.search(text):
        return True
    stem = test_path.stem
    if stem.startswith('test_'):
        target = RESEARCH / f'{stem[5:]}.py'
        if target.is_file() and NUMPY_IMPORT_RE.search(target.read_text(encoding='utf-8')):
            return True
    return False


def discover_tests(suite, patterns=None):
    all_tests = sorted(RESEARCH.glob('test_*.py'))
    if patterns:
        wanted = {p.strip() for p in patterns.split(',') if p.strip()}
        return [p for p in all_tests if p.name in wanted]
    if suite == 'paired':
        return [p for p in all_tests if p.name.startswith('test_paired_')]
    if suite == 'pillow':
        return [p for p in all_tests if p.name in PILLOW_TESTS]
    if suite == 'stdlib':
        return [p for p in all_tests if p.name not in PILLOW_TESTS and not uses_numpy(p)]
    if suite == 'numpy':
        return [p for p in all_tests if uses_numpy(p)]
    return all_tests


def run_one(test_name):
    start = time.monotonic()
    cmd = [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'research', '-p', test_name]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    elapsed = time.monotonic() - start
    return test_name, proc.returncode, elapsed, proc.stdout, proc.stderr


def main():
    parser = argparse.ArgumentParser(description='Run research/ unit tests in parallel.')
    parser.add_argument('--suite', choices=('paired', 'stdlib', 'numpy', 'pillow', 'all'), default='paired')
    parser.add_argument('--only', help='Comma-separated list of test filenames to run.')
    parser.add_argument('--workers', type=int, default=max(1, min(8, os.cpu_count() or 2)))
    args = parser.parse_args()

    tests = discover_tests(args.suite, args.only)
    if not tests:
        print(f'No tests matched suite={args.suite!r} only={args.only!r}', file=sys.stderr)
        return 1

    print(f'Running {len(tests)} test module(s) with {args.workers} worker(s) [suite={args.suite}]...')
    t0 = time.monotonic()
    failures = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_one, p.name): p.name for p in tests}
        for fut in as_completed(futures):
            name, rc, elapsed, out, err = fut.result()
            status = 'PASS' if rc == 0 else 'FAIL'
            print(f'  [{status}] {name:38s} ({elapsed:5.1f}s)', flush=True)
            if rc != 0:
                failures.append((name, rc, out, err))

    wall = time.monotonic() - t0
    print(f'Completed {len(tests)} module(s) in {wall:.1f}s ({len(failures)} failed).')
    if failures:
        for name, rc, out, err in failures:
            print(f'\n--- FAIL {name} (exit {rc}) ---', file=sys.stderr)
            if out:
                print(out, file=sys.stderr)
            if err:
                print(err, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
