"""Generate a synthetic crossed reader/case schedule. Never supply real identifiers."""
import csv
from collections import Counter
import random
import sys

def design(seed=260026, readers=16, cases=32):
    """Pair readers within experience strata, balance assistance within period and case.

    Each case pair represents one source stratum. Mirrored assignments preserve
    per-case balance. A reader sees one presentation per case, never its counterpart.
    """
    if readers % 4 or cases % 4 or min(readers,cases)<4:
        raise ValueError('Need positive multiples of four')
    rng=random.Random(seed)
    rows=[]
    for group in ('less_experienced','experienced'):
        roster=list(range(readers//2))
        rng.shuffle(roster)
        for pos in range(0,len(roster),2):
            pairs=list(range(cases//2))
            rng.shuffle(pairs)
            choices={k:rng.randrange(2) for k in pairs}
            for member in (0,1):
                reader=group[0]+str(roster[pos+member]+1).zfill(2)
                for period in (1,2):
                    block=[]
                    for pair in pairs[(period-1)*cases//4:period*cases//4]:
                        for side in (0,1):
                            aided=choices[pair]^member^side
                            block.append((pair,side,aided))
                    rng.shuffle(block)
                    for order,(pair,side,aided) in enumerate(block,1):
                        rows.append(dict(reader=reader,experience=group,period=period,order=order,
                                         pair=pair+1,case='C%03d'%(2*pair+side+1),
                                         condition='aided' if aided else 'unaided'))
    return rows

def verify(rows,readers=16,cases=32):
    assert len(rows)==len({(r['reader'],r['case']) for r in rows})==readers*cases
    for fields,expected,levels in [(('reader','period','condition'),cases//4,readers*4),
                                   (('case','experience','condition'),readers//4,cases*4),
                                   (('reader','pair','condition'),1,readers*cases),
                                   (('reader','period','order'),1,readers*cases)]:
        counts=Counter(tuple(r[f] for f in fields) for r in rows)
        assert len(counts)==levels and set(counts.values())=={expected}

if __name__=='__main__':
    rows=design()
    verify(rows)
    writer=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
