"""ME1. Offline receipt verification by default. --verify-source checks bounded public metadata."""
import argparse
from fractions import Fraction
import hashlib
import html
import json
from pathlib import Path
import re
import struct
from urllib.request import build_opener, HTTPRedirectHandler, Request

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT/'reports/motion-evidence-receipt.json'
RECEIPT_SHA256 = '706022742aec294a9423e11aea4f75daf95e3fe4fc4ace156618064b9c15f590'
MANIFEST = ROOT/'audit/sha256-manifest.json'
PLAN = ROOT/'reports/motion-evidence-plan.md'
BASE = 'https://zenodo.org/records/'
CARDIAC = '10818883'
LONG = ('vid_142050.avi', 'vid_142250.avi')
SHORT = 'VIDEO1.avi'
SCRIPTS = ('Fig7_PPG_plot_HSV.m', 'Fig8_Histogram_timeseries.m', 'Fig9-10_DRS_colour.m')
RELEASES = (CARDIAC, '10117609', '17598453')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Direct(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('Unexpected redirect')


def get(record, name=None, total=None):
    require(record in RELEASES, 'Unknown record')
    url = BASE+record
    headers = {'Accept-Encoding': 'identity'}
    limit = 300000
    prefix = name in (*LONG, SHORT)
    if name is not None:
        require(record == CARDIAC and (prefix or name in SCRIPTS), 'Unknown member')
        url += '/files/'+name+'?download=1'
        if prefix:
            headers['Range'] = 'bytes=0-191'
        else:
            require(0 < total <= 10000, 'Unexpected script size')
            limit = total
    with build_opener(Direct).open(Request(url, headers=headers), timeout=10) as res:
        require(res.headers.get('Content-Encoding','identity') == 'identity', 'Encoded response')
        if prefix:
            return read_prefix(res, total)
        require(res.status == 200, 'Incomplete metadata')
        data = res.read(limit+1)
        require(0 < len(data) <= limit, 'Metadata size')
        return data


def read_prefix(res, total):
    require(res.status == 206 and res.headers.get('Content-Range') == f'bytes 0-191/{total}',
            'Range unverified')
    require(int(res.headers.get('Content-Length', 192)) == 192, 'Wrong body size')
    data = res.read(192)
    require(len(data) == 192, 'Truncated prefix')
    return data


def catalog(record):
    # Canonicalize only public identity, license and member metadata. HTML varies.
    page = get(record).decode()
    match = re.search("data-record='(.*?)'", page)
    require(match, 'Missing embedded release')
    obj = json.loads(html.unescape(match[1]))
    doi = obj['pids']['doi']['identifier']
    require(str(obj['id']) == record and doi == '10.5281/zenodo.'+record, 'Release mismatch')
    rights = [item['id'] for item in obj['metadata']['rights']]
    require(rights == ['cc-by-4.0'] and obj['access']['files'] == 'public', 'Terms changed')
    entries = obj['files']['entries']
    require(len(entries) == obj['files']['count'] > 0, 'Missing members')
    files = {}
    for name, v in entries.items():
        require(name == v['key'] and v['size'] > 0 and
                re.fullmatch('md5:[0-9a-f]{32}',v['checksum']), 'Member metadata')
        files[name] = dict(bytes=v['size'], published_md5=v['checksum'][4:])
    return dict(doi=doi, rights=rights[0], published=obj['metadata']['publication_date'], files=files)


def parse(data, size):
    """Strictly the observed single-stream layout, never scan for a plausible chunk."""
    require(len(data) == 192, 'Header size')
    for offset, tag in [(0,b'RIFF'),(8,b'AVI LIST'),(20,b'hdrlavih'),(88,b'LIST'),
                        (96,b'strlstrh'),(108,b'vids'),(164,b'strf')]:
        require(data[offset:offset+len(tag)] == tag, 'Unexpected AVI layout')
    def word(offset):
        return struct.unpack_from('<I',data,offset)[0]
    require(word(28) == word(104) == 56 and word(56) == 1, 'Unexpected stream structure')
    # RIFF/LIST payload sizes include the type tag and padded children.
    # The prefix ends inside strf. Compare declared extents, never read on.
    riff_end = 8 + word(4)
    hdrl_end = 20 + word(16)
    strl_end = 96 + word(92)
    fmt_size = word(168)
    fmt_end = 172 + fmt_size + (fmt_size % 2)
    require(192 <= riff_end <= size, 'RIFF bounds')
    def fits_chunks(space):
        # Each additional chunk needs a tag, size and word-padded payload.
        return space == 0 or (space >= 8 and space % 2 == 0)

    # Reserve LIST, size and type for movi. Any remaining bytes must fit
    # chunks inside or alongside it. No unseen chunk is verified here.
    require(fits_chunks(riff_end - hdrl_end - 12),
            'Invalid RIFF extent for mandatory movi LIST')
    require(40 <= word(172) <= fmt_size, 'Bitmap header exceeds strf or is too small')
    for parent, child in ((hdrl_end, strl_end), (strl_end, fmt_end)):
        require(fits_chunks(parent - child), 'Invalid nested AVI chunk extent')
    scale, rate, start, length = struct.unpack_from('<4I',data,128)
    require(scale and rate and length and not start and word(32), 'Invalid timebase')
    require(word(48) in (length, 0xffffffff), 'Unexplained frame count')
    require(abs(1000000*scale/rate-word(32)) < 1, 'Period and stream rate disagree')
    return dict(prefix_sha256=sha(data), main_us=word(32), main_count=word(48),
                rate=rate, scale=scale, length=length, riff_bytes=riff_end,
                bytes_beyond_riff=size-riff_end, width=word(64), height=word(68))


def collect():
    catalogs = {record:catalog(record) for record in RELEASES}
    files = catalogs[CARDIAC]['files']
    require({k for k in files if k.lower().endswith('.avi')} == set(LONG)|{SHORT},
            'Changed AVI set')
    scripts = {}
    for name in SCRIPTS:
        size = files[name]['bytes']
        body = get(CARDIAC, name, size)
        require(len(body)==size and hashlib.md5(body).hexdigest()==files[name]['published_md5'],
                'Script did not match deposit')
        scripts[name] = body
    # Pin the code statements used below. No execution of downloaded MATLAB.
    for name, tokens in zip(SCRIPTS, [
            (*LONG,'frame_sec = 5578/120;', 'ind = 378:11156;'),
            (LONG[0], 'navg = 20;', 'tt_vec = (1:nfr)*navg/30;', '120/numframes'),
            ('occl_110917.csv',)]):
        require(all(t.encode() in scripts[name] for t in tokens), 'Source assumption changed')
    headers = {}
    for name in (*LONG, SHORT):
        size = files[name]['bytes']
        headers[name] = parse(get(CARDIAC, name, size), size)
    return dict(catalogs=catalogs, headers=headers, scripts={k:sha(v) for k,v in scripts.items()})


def calculate(source):
    headers = source['headers']
    require(set(headers) == set(LONG)|{SHORT}, 'Incomplete header inventory')
    timings = {}
    for name, h in headers.items():
        fps = Fraction(h['rate'], h['scale'])
        duration = h['length']/fps
        row = dict(playback_hz=float(fps), nominal_seconds=round(float(duration), 9))
        if name in LONG:
            require(h['length'] == 5578, 'Script sample count differs')
            row.update(delta_from_120_s=round(float(duration-120), 9),
                       beyond_one_step=abs(duration-120) > Fraction(120,5578))
        timings[name] = row
    # 180 twenty-frame steps between the endpoints of the histogram plotting range.
    span = 3600
    a, b = Fraction(span*120,5578), Fraction(span,30)
    return dict(members=timings, shared_steps=span, scaled_seconds=round(float(a),9),
                plot_seconds=float(b), difference_seconds=round(float(b-a),9),
                scaled_bin_ms=round(20000*120/5578,6), plot_bin_ms=round(20000/30,6))


def receipt(source):
    return dict(study='ME1', plan_sha256=sha(PLAN.read_bytes()),
                code_sha256=sha(Path(__file__).read_bytes()), source=source, results=calculate(source))


def verify_receipt(saved, source):
    # The original receipt identifies its producer. Pin the current verifier
    # separately so parser hardening never rewrites historical measurements.
    entries = json.loads(MANIFEST.read_text())['files']
    path = Path(__file__).resolve().relative_to(ROOT).as_posix()
    digests = [entry['sha256'] for entry in entries if entry['path'] == path]
    require(len(digests) == 1, 'Missing or duplicate verifier entry')
    require(receipt(source) == dict(saved, code_sha256=digests[0]),
            'Verifier or receipt mismatch. Review changes before reuse.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-source', action='store_true',
                        help='Recheck the three public release pages, three small scripts and three header prefixes')
    args = parser.parse_args()
    raw = RECEIPT.read_bytes()
    require(sha(raw) == RECEIPT_SHA256, 'Frozen receipt changed')
    saved = json.loads(raw)
    source = collect() if args.verify_source else saved['source']
    verify_receipt(saved, source)
    print('ME1 verified', 'live metadata' if args.verify_source else 'offline arithmetic')
    print(json.dumps(saved['results'], sort_keys=True))


if __name__ == '__main__':
    main()
