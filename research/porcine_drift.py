"""PE2: STIRC2024. Only --fetch-porcine-2024 initiates bounded network access."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

import numpy as np
import porcine_endpoint as pe1

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://zenodo.org/records/14803158/files/STIRChallenge_2024.zip?download=1'
SIZE = 1415700810
INDEX = '29e1709f7333d29799802f39fe116218dfe142ae34617abe80942b45a2b929d4'
PLAN = '50ce1acb823586892bc0a9d1682b7471ae11c8ff24c1eda3e28fdc32c04b67e2'
SESSIONS = ('03','04','07','08','11')
SELECTED = ('STIRChallenge_2024/03/left/seq00/frames/00417960ms-00420680ms-visible.mp4',
            'STIRChallenge_2024/04/left/seq07/frames/01053360ms-01067880ms-visible.mp4')
DECODER = Path(__file__).with_name('porcine_drift_frames.swift')


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Ranges:
    def __init__(self):
        self.used = 0

    def get(self, start, n):
        if not (0 <= start <= SIZE-n and 0 < n <= 3200000 and self.used+n <= 21500000):
            raise ValueError("outside transfer budget")
        self.used += n
        interval = f'{start}-{start+n-1}'
        raw = subprocess.check_output(['curl','-q','-fsS','--max-time','100','--range',interval,
                                       '--max-filesize',str(n),'-D','-',URL])
        head = raw[:-n].lower()
        if (not head.endswith(b'\r\n\r\n') or head.split()[1:2] != [b'206']
                or f'content-range: bytes {interval}/{SIZE}'.encode() not in head.splitlines()):
            raise ValueError("range not honored")
        return raw[-n:]


def directory(fetch):
    raw = fetch(1415578780,122008)
    if sha(raw) != INDEX:
        raise ValueError("unexpected release")
    pos, entries = 0, {}
    while pos < len(raw):
        h = struct.unpack_from('<4s6H3I5H2I',raw,pos)
        name = raw[pos+46:pos+46+h[10]].decode()
        entries[name] = (h[-1], h[8], h[9], h[4], h[7])
        pos += 46+sum(h[10:13])
    return entries


def selection(entries):
    candidates = []
    for session in SESSIONS:
        candidates.append(min((v[1],k) for k,v in entries.items()
                              if k.startswith(f'STIRChallenge_2024/{session}/left/seq')
                              and k.endswith('-visible.mp4')))
    names, size = [], 0
    for n, k in sorted(candidates):
        size += n
        if size > 21000000:
            break
        names.append(k)
    if tuple(names) != SELECTED:
        raise ValueError("selection mismatch")
    return names


def mask_name(video, which):
    return video.split('/frames/')[0]+'/segmentation/icg'+which+'seg.png'


def member(fetch, entries, name):
    allowed = set(SELECTED) | {mask_name(k,w) for k in SELECTED for w in ('start','end')}
    if name not in allowed:
        raise ValueError("outside porcine subset")
    offset, packed, size, method, crc = entries[name]
    stop = min(h[0] for h in entries.values() if h[0] > offset)
    if not (0 < size < 18000000 and packed <= stop-offset <= packed+512 and method == 8):
        raise ValueError("unexpected ZIP layout")
    raw = b''.join(fetch(i,min(3200000,stop-i)) for i in range(offset,stop,3200000))
    h = struct.unpack_from('<4s5H3I2H',raw)
    if h[0] != b'PK\x03\x04' or raw[30:30+h[-2]] != name.encode() or h[3] != method:
        raise ValueError("unexpected local header")
    start = 30+h[-2]+h[-1]
    decoder = zlib.decompressobj(-15)
    data = decoder.decompress(raw[start:start+packed],size+1)
    if not decoder.eof or len(data) != size or zlib.crc32(data) != crc:
        raise ValueError("ZIP member failed integrity check")
    return data


def indices(count):
    if not 2 <= count <= 600:
        raise ValueError("invalid count")
    return list(range(0,count-1,5)) + [count-1]


def decode(video):
    with tempfile.NamedTemporaryFile(suffix='.mp4') as f:
        f.write(video)
        f.flush()
        raw = subprocess.check_output(['swift','-O','-suppress-warnings',str(DECODER),f.name],timeout=90)
    count, = struct.unpack('<I',raw[-4:])
    frames = np.frombuffer(raw[:-4],'<u2').reshape(len(indices(count)),256,320)/48.
    return count, frames


def swap_order(n):
    order = list(range(n))
    for i in range(1,n-2,2):
        order[i], order[i+1] = order[i+1], order[i]
    return order


def accumulate(steps):
    path = [(0,0)]
    for step in steps:
        prev = path[-1]
        path.append(None if prev is None or step is None else
                    (prev[0]+step[0],prev[1]+step[1]))
    return path


def motion(frames):
    def steps(order):
        return [pe1.translation(frames[a],frames[b]) for a,b in zip(order,order[1:])]
    increments = steps(range(len(frames)))
    chain = accumulate(increments)
    direct = [(0,0)] + [pe1.translation(frames[0],f) for f in frames[1:]]
    shuffled = accumulate(steps(swap_order(len(frames))))[-1]
    travel = None if None in increments else sum(math.hypot(*s) for s in increments)
    return dict(direct=direct, chain=chain, swapped=shuffled, travel_px=travel)


def predict(start, vectors):
    offsets = dict(fixed=(0,0), direct=vectors['direct'][-1],
                   chain=vectors['chain'][-1], swapped=vectors['swapped'])
    return {k: None if d is None or start is None else (start[0]+d[0],start[1]+d[1])
            for k,d in offsets.items()}


def digest(predictions):
    return sha(json.dumps(predictions, sort_keys=True, allow_nan=False).encode())


def evaluate(read, decode_video=decode):
    samples = {}
    for video in SELECTED:
        start = pe1.center(read(mask_name(video,'start')))
        count, frames = decode_video(read(video))
        vectors = motion(frames)
        samples[video] = dict(count=count, samples=indices(count), vectors=vectors,
                              predictions=predict(start,vectors))
    lock = digest(samples)
    print("Pre-score digest",lock,file=sys.stderr,flush=True)
    scores = {}
    for video in SELECTED:
        end = pe1.center(read(mask_name(video,'end')))
        values = samples[video]['predictions']
        scores[video] = dict(reference_available=end is not None,
                             px_pct=dict(zip(values,pe1.score(values.values(),end))))
    if digest(samples) != lock:
        raise ValueError("predictions changed")
    return dict(pre_score_sha256=lock, estimates=samples, scores=scores)


def run():
    if sha((ROOT/'reports/porcine-drift-plan.md').read_bytes()) != PLAN:
        raise ValueError("plan mismatch")
    prior = json.loads((ROOT/'reports/porcine-endpoint-receipt.json').read_text())
    ranges = Ranges()
    entries = directory(ranges.get)
    selection(entries)
    hashes = {}

    def read(name):
        data = member(ranges.get,entries,name)
        hashes[name] = sha(data)
        if hashes[name] in prior['member_sha256'].values():
            raise ValueError("exact PE1 duplicate")
        print("Verified member",len(hashes),"range bytes",ranges.used,file=sys.stderr,flush=True)
        return data

    receipt = evaluate(read)
    receipt.update(plan_sha256=PLAN, directory_sha256=INDEX, member_sha256=hashes,
                   range_bytes=ranges.used, program_sha256=sha(Path(__file__).read_bytes()),
                   decoder_sha256=sha(DECODER.read_bytes()), baseline_sha256=sha(Path(pe1.__file__).read_bytes()))
    print(json.dumps(receipt,allow_nan=False,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch-porcine-2024',required=True,action='store_true')
    parser.parse_args()
    run()
