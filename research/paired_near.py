"""PV9 follow-up. Move a distractor toward the clean peak."""
import hashlib
import json
import math
import random
from statistics import mean

import paired_bracket as pb

PLAN = '036f1e901bb582a1c4192ff24c44ec387a00de5fbdd6b46ce8acd915c6caf2f9'
BASES = dict(ring=27600000, ports=27610000)
N = 64
DISTANCES = (0, 4, 8, 12)


def distract(image, distance):
    if not distance:
        return image
    y, x = divmod(image.index(max(image)), pb.scan.W)
    field = bytearray(image)
    dx = distance if x < pb.scan.W/2 else -distance
    pb.scan.pv.spot(field, (x+dx, y), 240, 1)
    return bytes(field)


def layout(kind, seed):
    data = pb.acquisition(kind, seed, pb.OFFSETS['early'])('clean')
    truth = [pb.scan.pv.shape(kind, seed, t)[0] for t in pb.TARGETS]
    result = {}
    for d in DISTANCES:
        obs = [[dict(stamp=t, **pb.scan.detect(distract(img, d) if s and i == 4 else img, strip))
                for i, (t, img, strip) in enumerate(stream)] for s, stream in enumerate(data)]
        paths, drops = pb.read(obs)
        errors = {m: mean(math.dist(p, q) for p, q in zip(paths[m], truth)) for m in ('pool', 'check')}
        hit = int(drops[1] == 4)
        result[d] = dict(**errors, gain=errors['pool']-errors['check'], fifth=hit,
                         other=sum(slot is not None for slot in drops)-hit)
    return result


def run():
    rng = random.Random(976)
    draws = [rng.choices(range(N), k=N) for _ in range(2000)]

    def interval(values):
        boot = sorted(sum(values[i] for i in draw)/N for draw in draws)
        return [mean(values), boot[49], boot[1949]]

    results = {}
    for kind, base in BASES.items():
        rows = [layout(kind, base+i) for i in range(N)]
        out = results[kind] = {}
        for d in DISTANCES:
            out[str(d)] = dict(pool=mean(r[d]['pool'] for r in rows),
                               check=mean(r[d]['check'] for r in rows),
                               fifth=sum(r[d]['fifth'] for r in rows),
                               other=sum(r[d]['other'] for r in rows),
                               gain=interval([r[d]['gain'] for r in rows]),
                               change=interval([r[d]['gain']-r[0]['gain'] for r in rows]))
    return pb.scan.pv.rounded(dict(plan_sha256=PLAN, n=N, results=results))


if __name__ == '__main__':
    if hashlib.sha256((pb.ROOT/'reports/paired-near-plan.md').read_bytes()).hexdigest() != PLAN:
        raise SystemExit('Nearby glare design changed')
    (pb.ROOT/'reports/paired-near.json').write_text(json.dumps(run(), indent=2)+'\n')
