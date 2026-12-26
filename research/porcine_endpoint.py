"""PE1. Explicit opt-in only. No full ZIP, media export, or model."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
import subprocess
import tempfile
import zlib

import numpy as np
from PIL import Image

URL = 'https://zenodo.org/records/20191078/files/STIRTest_2025.zip?download=1'
SIZE = 961956392
DIRECTORY = 'be70b5ba226ea5c8c88f3e9b5b8a37fed8494482e03e9921ea9abf5854090ca2'
PLAN = '2c560c62704b8dbf092b62c866fb326681c7b5d99f3179e450ed885aa5391c91'
HERE = Path(__file__).resolve()
PAIRS = [('01','03'), ('03','06'), ('07','04')]


class Ranges:
    def __init__(self):
        self.bytes = 0

    def get(self, start, length):
        if not (0 < length <= 7001000 and 0 <= start <= SIZE-length
                and self.bytes + length <= 12000000):
            raise ValueError("outside range budget")
        self.bytes += length
        interval = f'{start}-{start+length-1}'
        raw = subprocess.check_output(['curl','-q','-fsS','--max-time','45','--range',interval,
                                       '--max-filesize',str(length),'-D','-',URL])
        head = raw[:-length].lower()
        if (b'206 partial' not in head or not head.endswith(b'\r\n\r\n')
                or f'content-range: bytes {interval}/{SIZE}'.encode() not in head.splitlines()):
            raise ValueError("partial response mismatch")
        return raw[-length:]


def directory(fetch):
    raw = fetch(961879675, 76695)
    if hashlib.sha256(raw).hexdigest() != DIRECTORY:
        raise ValueError("unknown archive directory")
    entries = {}
    pos = 0
    while pos < len(raw):
        h = struct.unpack_from('<4s6H3I5H2I', raw, pos)
        name = raw[pos+46:pos+46+h[10]].decode()
        entries[name] = (h[-1], h[8], h[9], h[4], h[7])
        pos += 46 + sum(h[10:13])
    return entries


def member(fetch, entries, name):
    offset, packed, size, method, crc = entries[name]
    stop = min(h[0] for h in entries.values() if h[0] > offset)
    if not (0 < size <= 7000000 and packed <= stop-offset <= packed+512 and method == 8):
        raise ValueError("unexpected ZIP layout")
    raw = fetch(offset, stop-offset)
    h = struct.unpack_from('<4s5H3I2H', raw)
    if h[0] != b'PK\x03\x04' or raw[30:30+h[-2]] != name.encode() or h[3] != method:
        raise ValueError("unexpected local header")
    start = 30 + h[-2] + h[-1]
    decoder = zlib.decompressobj(-15)
    data = decoder.decompress(raw[start:start+packed], size+1)
    if not decoder.eof or len(data) != size or zlib.crc32(data) != crc:
        raise ValueError("ZIP member failed integrity check")
    return data


def decode(video):
    with tempfile.NamedTemporaryFile(suffix='.mp4') as f:
        f.write(video)
        f.flush()
        raw = subprocess.check_output(['swift','-suppress-warnings',
            str(HERE.with_name('porcine_frames.swift')), f.name], timeout=60)
    images = np.frombuffer(raw, np.uint8).reshape(2, 1024, 1280, 4)
    return images[:,:,:,:3].reshape(2,256,4,320,4,3).mean(axis=(2,4,5))


def center(data):
    with Image.open(io.BytesIO(data)) as im:
        if im.format != 'PNG' or im.size != (1280,1024):
            raise ValueError("mask dimensions")
        mask = np.asarray(im.convert("L"))
    if len(np.unique(mask)) > 2:
        raise ValueError("expected binary masks")
    y, x = np.nonzero(mask)
    return (float(x.mean()), float(y.mean())) if len(x) else None


def translation(first, last):
    if np.ptp(first) == 0 or np.ptp(last) == 0:
        return None
    window = np.outer(np.hanning(first.shape[0]), np.hanning(first.shape[1]))
    a, b = [np.fft.fft2((im-im.mean())*window) for im in (first,last)]
    spec = b * a.conj()
    corr = np.fft.ifft2(spec / np.maximum(np.abs(spec), 1e-12)).real
    if np.count_nonzero(corr == corr.max()) != 1:
        return None
    peak = np.unravel_index(corr.argmax(), corr.shape)
    return tuple(int(4*((i+n//2) % n - n//2)) for i,n in zip(peak, corr.shape))[::-1]


def predict(start, frames):
    delta = translation(*frames)
    moved = None if start is None or delta is None else tuple(a+b for a,b in zip(start,delta))
    return start, moved


def score(predictions, end):
    result = []
    for p in predictions:
        if p is None or end is None:
            result.append(None)
        else:
            error = math.dist(p,end)
            result.append([round(error,6),round(error*100/math.hypot(1280,1024),6)])
    return result


def run():
    plan = HERE.parents[1]/'reports/porcine-endpoint-plan.md'
    if hashlib.sha256(plan.read_bytes()).hexdigest() != PLAN:
        raise ValueError("plan mismatch")
    ranges = Ranges()
    entries = directory(ranges.get)
    selected = []
    for session in ('01','03','04','07'):
        candidates = [(v[1], k) for k,v in entries.items()
                      if k.startswith(f'STIRTest_2025/{session}/left/seq')
                      and k.endswith('-visible.mp4') and v[1]<7000000]
        if candidates:
            selected.append(min(candidates)[1])
    if [(k.split('/')[1],k.split('/')[3][3:]) for k in selected] != PAIRS:
        raise ValueError("selection differs from plan")
    hashes, predictions, results = {}, [], {}

    def read(name):
        data = member(ranges.get, entries, name)
        hashes[name] = hashlib.sha256(data).hexdigest()
        return data

    for name in selected:
        root = name.split('/frames/')[0]
        start = center(read(root+'/segmentation/icgstartseg.png'))
        frames = decode(read(name))
        predictions.append((root, predict(start,frames)))
        print('Predictions fixed for',root, file=sys.stderr)
    for root, pair in predictions:
        end = center(read(root+'/segmentation/icgendseg.png'))
        results[root] = score(pair,end)
    print(json.dumps(dict(plan_sha256=PLAN, directory_sha256=DIRECTORY, range_bytes=ranges.bytes,
                          member_sha256=hashes, errors_fixed_shift_px_pct=results),indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch-porcine-subset', required=True, action='store_true')
    parser.parse_args()
    run()
