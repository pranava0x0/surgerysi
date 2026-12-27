"""FP1 public source replay. Read selected in-memory RAR5 member prefixes only."""
import ctypes as ct
from ctypes.util import find_library
from hashlib import sha256
import io
import struct
from urllib.request import Request, urlopen
import wave
import zlib

URL = "https://ndownloader.figshare.com/files/55094771"
SIZE = 1351866760
HEAD = 29
TAIL = 32768
PREFIX = 1050000
DEV = (1, 50)
TEST = tuple(range(5, 50, 5))
DEVICES = {"phone": ("Phone", 48000), "oppo": ("Oppo", 44100)}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(b):
    return sha256(b).hexdigest()


def vint(b, i):
    value = 0
    for n in range(10):
        require(0 <= i < len(b), "short vint")
        value |= (b[i] & 127) << (7*n)
        i += 1
        if b[i-1] < 128:
            return value, i
    raise ValueError("invalid vint")


def checked(b, start):
    n, pos = vint(b, start+4)
    end = pos+n
    require(0 <= start < pos < end <= len(b) and zlib.crc32(b[start+4:end]) ==
            int.from_bytes(b[start:start+4], "little"), "record extent or CRC")
    return pos, end


def member(header):
    pos, end = checked(header, 0)
    require(end == len(header) and header[pos:pos+2] == bytes([2, 3]), "file header")
    extra, pos = vint(header, pos+2)
    size, pos = vint(header, pos)
    flags, pos = vint(header, pos)
    raw, pos = vint(header, pos)
    _, pos = vint(header, pos)
    require(flags == 4 and raw > 0, "file flags")
    compression, pos = vint(header, pos+4)
    _, pos = vint(header, pos)
    n, pos = vint(header, pos)
    require(not compression & 64 and pos+n+extra == end, "solid file or name extent")
    return header[pos:pos+n].decode("ascii"), size, raw


def directory(head, tail):
    require(len(head) == HEAD and head[:8] == b"Rar!\x1a\x07\x01\x00" and
            len(tail) == TAIL, "archive version or length")
    pos, end = checked(head, 8)
    require(end == HEAD and head[pos:pos+7] == bytes([1, 5, 12, 0, 11, 1, 1]), "locator")
    base, _ = vint(head, pos+7)
    index = base+8-(SIZE-TAIL)
    pos, cursor = checked(tail, index)
    require(tail[pos:pos+2] == b"\x03\x06" and tail[cursor-3:cursor] == b"\x02QO", "quick open")
    length, _ = vint(tail, pos+2)
    limit = cursor+length
    require(limit == TAIL-8, "directory span")
    records = {}
    last = HEAD-1
    while cursor < limit:
        p, cursor = checked(tail, cursor)
        flags, p = vint(tail, p)
        back, p = vint(tail, p)
        count, p = vint(tail, p)
        offset = base+8-back
        require(flags == 0 and p+count == cursor and last < offset, "index ordering")
        header = tail[p:cursor]
        name, packed, raw = member(header)
        require(name not in records and offset+count+packed <= base+8, "file bounds")
        records[name] = (offset, header, packed, raw)
        last = offset
    require(cursor == limit and len(records) == 153, "entry count")
    return records


def decode(head, data, header, name, raw, hz):
    # libarchive streams a prefix and closes before EOF. No filesystem extraction.
    require(data.startswith(header) and raw == 44+60*hz*2, "member mismatch")
    lib = ct.CDLL(find_library("archive"))
    ptr = ct.c_void_p

    def bind(suffix, result, *types):
        fn = getattr(lib, "archive_read_"+suffix)
        fn.restype, fn.argtypes = result, types
        return fn

    ctx = bind("new", ptr)()
    require(ctx, "archive allocation")
    buf = ct.create_string_buffer(head+data)
    needed = 44+8*hz*2
    dst = ct.create_string_buffer(needed)
    try:
        require(bind("support_format_rar5", ct.c_int, ptr)(ctx) == 0, "RAR5 unavailable")
        require(bind("open_memory", ct.c_int, ptr, ptr, ct.c_size_t)(
            ctx, buf, len(head)+len(data)) == 0, "open prefix")
        entry = ptr()
        require(bind("next_header", ct.c_int, ptr, ct.POINTER(ptr))(
            ctx, ct.byref(entry)) == 0 and entry.value, "missing entry")
        path = lib.archive_entry_pathname
        path.argtypes, path.restype = [ptr], ct.c_char_p
        require(path(entry) == name.encode("ascii"), "decoder path")
        got = bind("data", ct.c_ssize_t, ptr, ptr, ct.c_size_t)(ctx, dst, needed)
        require(got == needed, f"short decode {got} / {needed}")
    finally:
        bind("free", ct.c_int, ptr)(ctx)
    b = dst.raw
    require(b[:4] == b'RIFF' and struct.unpack_from("<I", b, 4)[0] == raw-8 and
            b[8:16] == b'WAVEfmt ' and b[36:40] == b'data' and
            struct.unpack_from("<I", b, 40)[0] == raw-44, "WAV extent")
    with wave.open(io.BytesIO(b)) as w:
        require(w.getparams()[:5] == (1, 2, hz, 60*hz, "NONE"), "PCM schema")
        require(len(w.readframes(hz*8)) == needed-44, "sample count")
    return b[44:]


class Source:
    def __init__(self):
        self.total = 0
        self.head = self.read(0, HEAD)
        tail = self.read(SIZE-TAIL, TAIL)
        self.entries = directory(self.head, tail)
        self.info = dict(head=digest(self.head), tail=digest(tail), files={})

    def read(self, offset, n):
        self.total += n
        require(0 <= offset and 0 < n <= PREFIX and offset+n <= SIZE and
                self.total <= 25000000, "byte budget")
        span = f"{offset}-{offset+n-1}"
        with urlopen(Request(URL, headers={"Range": "bytes="+span}), timeout=30) as r:
            require(r.status == 206 and r.headers.get("Content-Range") ==
                    f"bytes {span}/{SIZE}" and not r.headers.get("Content-Encoding"), "range")
            b = r.read(n+1)
        require(len(b) == n, "incomplete range")
        return b

    def get(self, device, rate):
        require(rate in DEV+TEST, "outside selection")
        folder, hz = DEVICES[device]
        name = f"Audio_FlowDataset/{folder}_1min/{device}_f_{rate}_60s.wav"
        start, header, size, raw = self.entries[name]
        require(size > PREFIX and name not in self.info["files"], "size or repeat")
        data = self.read(start, PREFIX)
        pcm = decode(self.head, data, header, name, raw, hz)
        self.info["files"][name] = dict(offset=start, length=PREFIX, prefix=digest(data),
                                        pcm=digest(pcm), hz=hz, header=digest(header))
        return pcm, hz
