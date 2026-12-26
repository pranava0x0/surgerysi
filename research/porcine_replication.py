"""PE3. Offline by default. The explicit fetch flag runs one bounded replication."""
import argparse
import json
import math
from pathlib import Path
import struct
import sys
import zlib

import porcine_drift as pe2

pe1 = pe2.pe1
REPORTS = pe2.ROOT / 'reports'
PLAN = 'c0f9a9d4996970efaf3153da89eba7c44ca038c0453cde40d7ea76fbdc43fc34'
PRIOR = {
    'endpoint': 'c6a2051be515677b98cc1534512698a8cb868c0a6ebd48eebacc4a2792952c62',
    'drift': '8a0059be97d467df51989d9301a3ff8090baf4c4948cc9c9237c5667670268b3',
}
VIDEO = 'STIRChallenge_2024/11/left/seq01/frames/00157520ms-00178640ms-visible.mp4'
START = pe2.mask_name(VIDEO, 'start')
END = pe2.mask_name(VIDEO, 'end')
SCOUT = 122008  # directory already checked once, included in this pass's budget
LIMIT = 35000000


def history():
    if pe2.sha((REPORTS/'porcine-replication-plan.md').read_bytes()) != PLAN:
        raise ValueError('protocol changed')
    prior = {}
    for key, expected in PRIOR.items():
        raw = (REPORTS/f'porcine-{key}-receipt.json').read_bytes()
        if pe2.sha(raw) != expected:
            raise ValueError('prior receipt changed')
        prior[key] = json.loads(raw)
    hashes = {h for r in prior.values() for h in r['member_sha256'].values()}
    development = prior['drift']['estimates'][pe2.SELECTED[0]]['vectors']
    cutoff = max(gaps_squared(development))
    if cutoff != 160:
        raise ValueError('development cutoff changed')
    return hashes, cutoff


def select(entries):
    candidates = []
    for session in ('07', '08', '11'):
        size, name = min((v[1], k) for k, v in entries.items()
                         if k.startswith(f'STIRChallenge_2024/{session}/left/seq')
                         and k.endswith('-visible.mp4'))
        candidates.append((session == '07', size, name))
    total, chosen = 0, []
    for _, size, name in sorted(candidates):
        total += size
        if total > 34000000:
            break
        chosen.append(name)
    if chosen != [VIDEO]:
        raise ValueError('unexpected selection')


class Archive:
    def __init__(self, prior):
        self.used = SCOUT
        self.prior = prior
        self.hashes = {}
        self.entries = pe2.directory(self.fetch)
        select(self.entries)

    def fetch(self, offset, count):
        if count <= 0 or self.used + count >= LIMIT:
            raise ValueError('aggregate transfer limit')
        self.used += count
        # PE2 enforces the per-request cap and exact HTTP content range.
        return pe2.Ranges().get(offset, count)

    def read(self, name):
        if len(self.hashes) >= 3 or name != (START, VIDEO, END)[len(self.hashes)]:
            raise ValueError('unexpected member or order')
        offset, packed, size, method, crc = self.entries[name]
        stop = min(row[0] for row in self.entries.values() if row[0] > offset)
        if not (0 < size < 34000000 and packed <= stop-offset <= packed+512 and method == 8):
            raise ValueError('unexpected ZIP layout')
        raw = b''.join(self.fetch(i, min(3200000, stop-i)) for i in range(offset, stop, 3200000))
        h = struct.unpack_from('<4s5H3I2H', raw)
        if h[0] != b'PK\x03\x04' or h[3] != method or raw[30:30+h[-2]] != name.encode():
            raise ValueError('local header mismatch')
        start = 30+h[-2]+h[-1]
        decoder = zlib.decompressobj(-15)
        data = decoder.decompress(raw[start:start+packed], size+1)
        if not decoder.eof or decoder.unused_data or len(data) != size or zlib.crc32(data) != crc:
            raise ValueError('member integrity failure')
        digest = pe2.sha(data)
        if digest in self.prior:
            raise ValueError('duplicate of earlier input')
        self.hashes[name] = digest
        print('Verified member', len(self.hashes), 'total bytes', self.used, file=sys.stderr, flush=True)
        return data


def gaps_squared(vectors):
    return [None if a is None or b is None else (a[0]-b[0])**2 + (a[1]-b[1])**2
            for a, b in zip(vectors['direct'], vectors['chain'], strict=True)]


def gate(samples, vectors, cutoff):
    gaps = gaps_squared(vectors)
    for index, gap in zip(samples, gaps, strict=True):
        if gap is None or gap > cutoff:
            return index
    return None


def estimate(start, count, frames, cutoff):
    samples = pe2.indices(count)
    if len(samples) != len(frames):
        raise ValueError('sample count')
    vectors = pe2.motion(frames)
    predictions = pe2.predict(start, vectors)
    coarse = [i for i, frame in enumerate(samples) if frame % 10 == 0 or frame == count-1]
    steps = [pe1.translation(frames[i], frames[j]) for i, j in zip(coarse, coarse[1:])]
    path = pe2.accumulate(steps)
    predictions['ten'] = None if start is None or path[-1] is None else (
        start[0]+path[-1][0], start[1]+path[-1][1])
    breach = gate(samples, vectors, cutoff)
    predictions['guarded'] = predictions['chain'] if breach is None else None
    return dict(count=count, samples=samples, vectors=vectors, ten_samples=[samples[i] for i in coarse],
                ten_chain=path, cutoff_squared=cutoff, first_breach=breach, predictions=predictions)


def evaluate(read, cutoff, decode=pe2.decode):
    start = pe1.center(read(START))
    row = estimate(start, *decode(read(VIDEO)), cutoff)
    lock = pe2.digest(row)
    print('Pre-score digest', lock, file=sys.stderr, flush=True)
    end = pe1.center(read(END))
    if pe2.digest(row) != lock:
        raise ValueError('predictions changed')
    p = row['predictions']
    verdict = None if None in (p['chain'], p['direct'], end) else (
        math.dist(p['chain'], end) < math.dist(p['direct'], end))
    scores = dict(reference_available=end is not None, chain_wins=verdict,
                  px_pct=dict(zip(p, pe1.score(p.values(), end))))
    return dict(pre_score_sha256=lock, estimates={VIDEO: row}, scores={VIDEO: scores})


def run():
    prior, cutoff = history()
    archive = Archive(prior)
    receipt = evaluate(archive.read, cutoff)
    receipt.update(plan_sha256=PLAN, prior_sha256=PRIOR, directory_sha256=pe2.INDEX,
                   member_sha256=archive.hashes, range_bytes_including_scout=archive.used,
                   program_sha256={p.name: pe2.sha(p.read_bytes()) for p in
                                   (Path(__file__), Path(pe1.__file__), Path(pe2.__file__), pe2.DECODER)})
    print(json.dumps(receipt, allow_nan=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch-session-11', required=True, action='store_true')
    parser.parse_args()
    run()
