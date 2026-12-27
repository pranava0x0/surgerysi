"""AF1. Offline replay by default. --source reads only selected public bench ranges."""
import argparse
import ast
from collections import defaultdict
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import struct
from urllib.parse import quote
from urllib.request import Request, urlopen
import zipfile
import zlib

REPORTS = Path(__file__).resolve().parents[1] / "reports"
PLAN = REPORTS / "aortic-phase-plan.md"
INPUT = REPORTS / "aortic-phase-input.json"
DEV = REPORTS / "aortic-phase-development.json"
OUTPUT = REPORTS / "aortic-phase-receipt.json"
LOCK = "fb48ab0ff902b6596faaf4eafb44d3f6ef5661eb00a3fe300ab9fe2801b3b6f9"
FILES = {
    "M": ("medium (M) aoritc root.zip", 2567575188, "85e58a64d9324da603fabea9f6af6bad"),
    "S": ("small (S) aortic root.zip", 2286022236, "09db0a7512348ad88167dd2fae8ef68a"),
    "L": ("large (L) aortic root.zip", 2887227536, "6630760f75647fb8911878be895f0291"),
    "NS": ("non-sinus (NS) aortic root.zip", 2482444653, "3249f153c861520f888a4b3ce4aa2700"),
}
TEST = ("S", "L", "NS")
LABELS = ("012", "027")
INDICES = (1, 6, 11, 16)
SIZES = {"volume": 27, "narrow": 27, "projected": 18, "slab": 18,
         "pooled": 3, "support": 9, "speed": 1}
TAIL = 65536


def require(test, msg):
    if not test:
        raise ValueError(msg)


def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def digest(blob):
    return sha256(blob).hexdigest()


class Ranges:
    def __init__(self):
        self.total = 0

    def read(self, key, start, count):
        name, length, _ = FILES[key]
        end = start+count-1
        require(0 <= start <= end < length and count <= 850000, "range extent")
        self.total += count
        require(self.total <= 20000000, "transfer ceiling")
        url = "https://zenodo.org/records/1163562/files/"+quote(name)+"?download=1"
        span = f"{start}-{end}"
        with urlopen(Request(url, headers={"Range": "bytes="+span}), timeout=30) as r:
            require(r.status == 206 and r.headers.get("Content-Range") ==
                    f"bytes {span}/{length}" and not r.headers.get("Content-Encoding"),
                    "range unavailable")
            data = r.read(count+1)
        require(len(data) == count, "truncated range")
        return data


def directory(tail, size):
    require(len(tail) == TAIL, "tail length")
    tag, disk, offset_disk, entries, n, length, offset, comment = struct.unpack_from(
        "<4s4H2IH", tail, TAIL-22)
    require(tag == b"PK\x05\x06" and not (disk or offset_disk or comment) and entries == n == 447
            and length <= TAIL-22 and offset+length+22 == size, "unexpected directory")
    with zipfile.ZipFile(io.BytesIO(tail)) as z:
        items = {x.filename: x for x in z.infolist()}
    require(len(items) == n, "duplicate or missing entry")
    return items


def unpack(data, info):
    tag, _, flags, kind, _, _, crc, packed, raw, ns, extra = struct.unpack_from("<4s5H3I2H", data)
    start = 30+ns+extra
    require(tag == b"PK\x03\x04" and flags == info.flag_bits == 0 and kind == info.compress_type == 8
            and (crc, packed, raw) == (info.CRC, info.compress_size, info.file_size)
            and 0 < raw < 2000000 and 0 < packed <= len(data)-start
            and data[30:30+ns] == info.filename.encode("ascii"), "member header")
    decoder = zlib.decompressobj(-15)
    blob = decoder.decompress(data[start:start+packed], raw+1)
    require(decoder.eof and not decoder.unused_data and len(blob) == raw
            and zlib.crc32(blob) == crc, "member integrity")
    return blob


def vectors(blob):
    require(blob[:8] == b"\x93NUMPY\x01\x00", "array version")
    end = 10+struct.unpack_from("<H", blob, 8)[0]
    require(10 < end < 512, "header length")
    header = ast.literal_eval(blob[10:end].decode("ascii"))
    n, cols = header["shape"]
    require(header["descr"] == "<f8" and header["fortran_order"] is False and
            cols == 6 and 0 < n <= 41000 and len(blob) == end+48*n, "array shape/type")
    return list(struct.iter_unpack("<6d", blob[end:]))


def mean(items):
    return math.fsum(items)/len(items) if items else 0.


def reduce_field(rows):
    coords = [set(a) for a in zip(*(r[:3] for r in rows))]
    require(len(coords) == 3 and all(len(a) > 1 and all(map(math.isfinite, a)) for a in coords)
            and math.prod(map(len, coords)) == len(rows) == len({r[:3] for r in rows}), "grid")
    limits = [(min(a), max(a)-min(a)) for a in coords]
    counts = [0]*9
    full, thin = [[] for _ in counts], [[] for _ in counts]
    for r in rows:
        x, y, z = [(val-lo)/span for val, (lo, span) in zip(r[:3], limits)]
        k = 3*min(2, int(3*y))+min(2, int(3*z))
        counts[k] += 1
        if all(map(math.isfinite, r[3:])):
            full[k].append(r[3:])
            if .4 <= x <= .6:
                thin[k].append(r[3:])
    valid = [v for cell in full for v in cell]

    def components(cells, first=0):
        return [mean([v[i] for v in cell]) for cell in cells for i in range(first, 3)]

    features = dict(volume=components(full), narrow=components(thin),
                    projected=components(full, 1), slab=components(thin, 1),
                    pooled=components([valid]), support=[len(c)/n for c, n in zip(full, counts)],
                    speed=[mean([math.sqrt(math.fsum(x*x for x in v)) for v in valid])])
    return dict(shape=list(map(len, coords)), valid=[len(c) for c in full],
                slab_valid=[len(c) for c in thin],
                features={k: [round(x, 10) for x in v] for k, v in features.items()})


def acquire(key, client):
    name, size, md5 = FILES[key]
    tail = client.read(key, size-TAIL, TAIL)
    entries = directory(tail, size)
    fields = []
    for label in LABELS:
        for i in INDICES:
            path = f"{name[:-4]}/SOV/t{label}/B{i:05d}.npy"
            info = entries[path]
            # zipfile gives offsets relative to this tail buffer.
            pos = size-TAIL + info.header_offset
            length = info.compress_size+256
            data = client.read(key, pos, length)
            blob = unpack(data, info)
            fields.append(dict(phase=label, index=i, path=path, offset=pos, length=length,
                               range_sha256=digest(data), npy_sha256=digest(blob),
                               **reduce_field(vectors(blob))))
    return dict(name=name, size=size, listed_md5=md5, tail_sha256=digest(tail), fields=fields)


def check(key, record):
    fields = record["fields"]
    require((record["name"], record["size"], record["listed_md5"]) == FILES[key], "source")
    require(sorted((x["phase"], x["index"]) for x in fields) ==
            [(t, i) for t in LABELS for i in INDICES], "incomplete group")
    for x in fields:
        expected = f"{record['name'][:-4]}/SOV/t{x['phase']}/B{x['index']:05d}.npy"
        f = x["features"]
        require(x["path"] == expected and f.keys() == SIZES.keys() and
                all(len(f[k]) == n and all(map(math.isfinite, f[k])) for k, n in SIZES.items()),
                "field schema")


def unit(vec):
    norm = math.sqrt(math.fsum(x*x for x in vec))
    return [v/norm for v in vec] if norm else [0.]*len(vec)


def develop(record):
    require(digest(PLAN.read_bytes()) == LOCK, "design lock")
    check("M", record)
    templates = {}
    for key in SIZES:
        templates[key] = []
        for label in LABELS:
            data = [x["features"][key] for x in record["fields"] if x["phase"] == label]
            if key == "speed":
                center = [mean([v[0] for v in data])]
            else:
                center = unit([mean(col) for col in zip(*(unit(v) for v in data))])
            require(any(center), "zero development template")
            templates[key].append(center)
        # Equal phase templates are a failed reader. Preserve both and
        # let the frozen score tie rule withhold every decision.
    return encode(dict(plan=LOCK, source=record, templates=templates,
                       collapsed=[k for k, (a, b) in templates.items() if a == b],
                       code=digest(Path(__file__).read_bytes())))


def rotate(vec):
    pairs = list(zip(vec[::2], vec[1::2]))
    return [-v for pair in reversed(pairs) for v in pair]


def predict(vec, centers, speed=False):
    # No filenames, labels, other queries or geometry indicators.
    if not any(vec):
        return None, 0.
    if speed:
        a, b = [-abs(vec[0]-c[0]) for c in centers]
    else:
        x = unit(vec)
        a, b = [math.fsum(i*j for i, j in zip(x, c)) for c in centers]
    return (None if abs(a-b) <= 1e-9 else int(b > a)), b-a


def evaluate(dev, records):
    require(develop(dev["source"]) == encode(dev), "development replay")
    require(set(records) == set(TEST), "geometry split")
    seen = {x["npy_sha256"] for x in dev["source"]["fields"]}
    results = {}
    for root in TEST:
        check(root, records[root])
        fields = records[root]["fields"]
        for x in fields:
            require(x["npy_sha256"] not in seen, "duplicate payload")
            seen.add(x["npy_sha256"])
        result = {}
        for key in (*SIZES, "rotated"):
            base = "slab" if key == "rotated" else key
            centers = dev["templates"][base]
            by_class = defaultdict(list)
            decisions = []
            for x in fields:
                vec = x["features"][base]
                if key == "rotated":
                    vec = rotate(vec)
                ans, gap = predict(vec, centers, key == "speed")
                gold = LABELS.index(x["phase"])
                swapped = predict(vec, centers[::-1], key == "speed")[0]
                require(swapped == (None if ans is None else 1-ans), "label swap")
                if key != "speed":
                    require(predict([3*v for v in vec], centers)[0] == ans, "scale control")
                by_class[gold].append(gap if gold else -gap)
                decisions.append(dict(index=x["index"], label=gold, prediction=ans,
                                      late_minus_early=round(gap, 10)))
            hits = [sum(d["prediction"] == d["label"] == j for d in decisions) for j in (0, 1)]
            withheld = sum(d["prediction"] is None for d in decisions)
            result[key] = dict(correct=sum(hits), hits=hits, withheld=withheld,
                               wrong=8-sum(hits)-withheld, swapped_correct=8-sum(hits)-withheld,
                               mean_signed_margin=[round(mean(by_class[j]), 10) for j in (0, 1)],
                               decisions=decisions)
        v, s, mask = (result[m]["correct"] for m in ("volume", "slab", "support"))
        pairs = defaultdict(int)
        for a, b in zip(result["volume"]["decisions"], result["slab"]["decisions"]):
            pairs[("V" if a["prediction"] == a["label"] else "-")+
                  ("S" if b["prediction"] == b["label"] else "-")] += 1
        results[root] = dict(readers=result, pairs=pairs,
                             passed=min(v, s) >= 7 and abs(s-v) <= 1 and min(v, s) > mask)
    loo = {key: {r: sum(results[g]["readers"][key]["correct"] for g in TEST if g != r)
                 for r in TEST} for key in (*SIZES, "rotated")}
    return encode(dict(development=digest(encode(dev)), inputs=digest(encode(records)),
                       primary=all(results[g]["passed"] for g in ("S", "L")),
                       stress=results["NS"]["passed"], results=results, omit_correct_of_16=loo))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="store_true", help="replay selected Zenodo ranges")
    args = parser.parse_args()
    dev, records = json.loads(DEV.read_bytes()), json.loads(INPUT.read_bytes())
    if args.source:
        client = Ranges()
        require(develop(acquire("M", client)) == DEV.read_bytes(), "development source changed")
        for key in TEST:
            require(acquire(key, client) == records[key], "test source changed")
        print(client.total, "range bytes verified")
    require(evaluate(dev, records) == OUTPUT.read_bytes(), "receipt mismatch")
    print("AF1 replay passed", digest(OUTPUT.read_bytes()))
