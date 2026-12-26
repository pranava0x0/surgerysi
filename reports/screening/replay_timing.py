"""Offline timing audit for paired bench replays. No model, patient data, or device access."""
import csv
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

FIELDS = ('session', 'opportunity', 'reference', 'request_s', 'existing_alert_s',
          'end_s', 'method', 'last_input_s', 'delivered_s', 'result')

def time(value):
    if value == '': return None
    t = float(value)
    if not math.isfinite(t) or t < 0: raise ValueError('invalid time')
    return t

def score(rows):
    common, methods = {}, {}
    for row in rows:
        if set(row) != set(FIELDS) or None in row.values(): raise ValueError('schema')
        key = row['session'], row['opportunity']
        name = row['method']
        if not all((*key, name)): raise ValueError('missing identifier')
        truth, answer = row['reference'], row['result']
        if truth not in ('fault','normal','unverified'): raise ValueError('unknown reference')
        req, alarm, end, last, delivered = map(time, (row[k] for k in
            ('request_s','existing_alert_s','end_s','last_input_s','delivered_s')))
        if end is None or any(t is not None and t > end for t in (req,alarm)):
            raise ValueError('outside observation window')
        fixed = truth, req, alarm, end
        if common.setdefault(key, fixed) != fixed: raise ValueError('unpaired evidence')
        if answer in ('no_request','no_result'):
            if (req is None)!=(answer=='no_request') or last is not None or delivered is not None:
                raise ValueError('inconsistent missing result')
        else:
            if answer not in ('flag','clear','unsure') or None in (last,req,delivered):
                raise ValueError('unknown result or missing time')
            if last > req: raise ValueError('post-request evidence')
            if delivered < req: raise ValueError('response before request')
        entries = methods.setdefault(name,{})
        if key in entries: raise ValueError('duplicate')
        entries[key] = answer,delivered
    if not common: raise ValueError('no observations')
    output = {}
    for name, entries in methods.items():
        if entries.keys()!=common.keys(): raise ValueError('missing comparison')
        counts = Counter(faults=0, normal=0, unverified=0, unrequested_faults=0,
                         early=0, timely_without_alarm=0, false_flags=0, false_clear=0,
                         no_result=0, unsure=0, late=0)
        leads, elapsed = [], []
        for key,(answer,delivery) in entries.items():
            truth,req,alarm,end = common[key]
            counts['faults' if truth=='fault' else truth] += 1
            if req is None:
                counts['unrequested_faults'] += truth=='fault'
                continue
            if delivery is None:
                counts['no_result'] += 1
                continue
            elapsed.append(delivery-req)
            counts['unsure'] += answer=='unsure'
            counts['false_flags'] += truth=='normal' and answer=='flag'
            counts['false_clear'] += truth=='fault' and answer=='clear'
            if delivery >= end:
                counts['late'] += 1
                continue
            if truth=='fault' and answer=='flag':
                if alarm is None:
                    counts['timely_without_alarm'] += 1
                elif delivery < alarm:
                    counts['early'] += 1
                    leads.append(alarm-delivery)
        output[name] = dict(counts, median_lead_s=statistics.median(leads) if leads else None,
                            p95_response_s=sorted(elapsed)[math.ceil(.95*len(elapsed))-1] if elapsed else None)
    return output

def check():
    def sample(key, truth, req, alarm, last, delivered, result):
        return dict(zip(FIELDS,('test',key,truth,req,alarm,20,'example',last,delivered,result)))
    fixture = [sample('a','fault',4,12,4,6,'flag'),
               sample('b','fault',4,6,3,6,'flag'),
               sample('c','fault','','','','','no_request'),
               sample('d','fault',5,'',4,6,'flag'),
               sample('e','fault',5,10,3,6,'clear'),
               sample('f','normal',4,'',4,6,'flag'),
               sample('g','unverified',2,'',2,21,'unsure'),
               sample('h','normal',1,'','','','no_result')]
    out = score(fixture)['example']
    assert out == dict(faults=5,normal=2,unverified=1,unrequested_faults=1,early=1,
                       timely_without_alarm=1,false_flags=1,false_clear=1,no_result=1,
                       unsure=1,late=1,median_lead_s=6,p95_response_s=19)
    assert len(score(fixture+[dict(row,method='two') for row in fixture]))==2
    for extra in ([dict(fixture[0], opportunity='new', last_input_s=4.1)],
                  [dict(fixture[0], method='two')], [fixture[0]],
                  [dict(fixture[0], method='two', request_s=5)],
                  [dict(fixture[0], opportunity='new', delivered_s=3)],
                  [dict(fixture[0], opportunity='new', end_s='nan')]):
        try: score(fixture+extra)
        except ValueError: continue
        raise AssertionError(extra)
    print('Synthetic timing checks passed')

if __name__=='__main__':
    if sys.argv[1:]==['--test']: check()
    else:
        with Path(sys.argv[1]).open(newline='') as stream:
            print(json.dumps(score(csv.DictReader(stream)),indent=2))
