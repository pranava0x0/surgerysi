"""Extract only motion features from two bounded CRCD slices. Optional online step."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import argparse
import subprocess

import numpy as np

REV = 'f597d230356f4e6d46516b83c2baa4f52c923358'
FILES = {'A': (3, 375511562), 'B': (4, 382385836)}
LIMIT = 260_000_000
COLUMNS = ['frame_n', 'timestamp', 'frame_left', 'frame_right',
           '/PSM1/measured_js', '/PSM2/measured_js']


def fetch(url, start, stop, ledger):
    size = stop-start
    if size <= 0 or size + sum(r[1] for r in ledger) > LIMIT:
        raise ValueError('range budget exceeded')
    data = subprocess.check_output([
        'curl', '-q', '--proto', '=https', '--proto-redir', '=https', '-fsSL',
        '--max-time', '30', '--max-filesize', str(size), '--range', f'{start}-{stop-1}',
        '--write-out', '%{http_code}', url])
    if len(data) != size+3 or data[-3:] != b'206':
        raise ValueError('partial response required')
    data = data[:-3]
    ledger.append([start, size, sha256(data).hexdigest()])
    return data


def change(frames):
    from PIL import Image
    images = []
    for frame in frames:
        with Image.open(BytesIO(frame['bytes'])) as image:
            if image.width != 1280 or image.height > 1080:
                raise ValueError('unexpected dimensions')
            images.append(np.asarray(image.convert('L').resize((160, 90), Image.Resampling.BOX),
                                     dtype=np.int16))
    return np.abs(np.diff(images, axis=0)).mean(axis=(1, 2))


def extract(key, ledger):
    import pyarrow.parquet as pq
    shards, size = FILES[key]
    url = (f'https://huggingface.co/datasets/SITL-Eng/CRCD/resolve/{REV}/'
           f'data/{key}_1/train-00000-of-{shards:05d}.parquet')
    footer = fetch(url, size-350000, size, ledger)
    meta = pq.ParquetFile(BytesIO(footer)).metadata
    if any(meta.row_group(i).num_rows != 100 for i in range(20)):
        raise ValueError('unexpected row boundaries')

    def start(i):
        col = meta.row_group(i).column(0)
        return col.dictionary_page_offset or col.data_page_offset

    windows = []
    last = None
    for i in range(10, 20):
        # Present the single contiguous group to Arrow at its original offsets.
        block = fetch(url, start(i), start(i+1), ledger)
        with BytesIO() as buf:
            buf.seek(start(i))
            buf.write(block)
            group = pq.ParquetFile(buf, metadata=meta).read_row_group(
                i, columns=COLUMNS, use_threads=False).to_pydict()
        ids = group['frame_n']
        t = group['timestamp']
        if last is not None:
            ids = [last[0]]+ids
            t = [last[1]]+t
        if not (np.all(np.diff(ids) == 1) and np.all(np.diff(t) > 0)):
            raise ValueError('discontinuous rows')
        last = ids[-1], t[-1]
        eyes = [change(group[name]) for name in COLUMNS[2:4]]
        joints = np.abs(np.diff(np.column_stack([group[c] for c in COLUMNS[4:]]), axis=0))
        if joints.shape != (99, 12) or not np.isfinite(joints).all():
            raise ValueError('unexpected joint observations')
        windows.append(dict(ms=round(float(np.median(np.diff(t))*1000), 4),
                            eyes=np.column_stack(eyes).round(5).tolist(),
                            joints=joints.round(9).tolist()))
        print(key, i, 'checked', flush=True)
    return windows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new local feature file outside the repository')
    target = parser.parse_args().output.resolve()
    if target.exists() or Path(__file__).resolve().parents[1] in target.parents:
        parser.error('choose an unused scratch file outside the repository')
    ranges = []
    slices = {key: extract(key, ranges) for key in FILES}
    out = dict(revision=REV, ranges=ranges, windows=slices)
    print('Range bytes', sum(r[1] for r in ranges))
    with target.open('x') as stream:
        json.dump(out, stream, allow_nan=False)
