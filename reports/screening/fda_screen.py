"""Public FDA report retrieval experiment. No clinical prediction or record-level narratives saved.
Run with Python 3.9+. Compare stdout with fda-counts.csv. Live FDA records can be revised.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

TOPICS = {'heart':'("mitral" OR "coronary" OR "CABG" OR "cardiac")', 'gyn':'"hysterectomy"'}
PROC = re.compile(r'\b(?P<stage>during|after|prior to (?:the start of|starting)|before (?:the start of|starting)) (?:an? )?da vinci[- ]assisted (?P<op>[^.,]{0,105}?) (?:surgical )?procedure\b')
CONTAINS = {'heart':r'\b(cardiac|mitral|coronary|cabg)\b','gyn':r'\bhysterectomy\b'}
# Review of event descriptions ONLY. Unknown means no usable timing statement.
AUDIT = {
    'earlier symptom': {'23468573'},
    'negative error statement': {'21135357','22583880','22611413','22912033','23528883'},
    'unknown': {'21088979','21171981','21361648','23344762','23761289','23775278'},
}

def retrieve(group,dates="20250101 TO 20251231"):
    query='device.manufacturer_d_name:"intuitive" AND date_received:['+dates+'] AND mdr_text.text:'+TOPICS[group]
    seen={}
    for skip in range(0,25000,100):
        params=dict(search=query,limit=100,skip=skip,sort='date_received:desc')
        with urlopen('https://api.fda.gov/device/event.json?'+urlencode(params),timeout=90) as stream:
            data=json.load(stream)
        for item in data['results']:
            seen[item['mdr_report_key']]=dict(key=item['mdr_report_key'],type=item.get('event_type'),
                problems=sorted(set(item.get('product_problems',[]))),
                desc=' '.join(x['text'] for x in item['mdr_text'] if x['text_type_code']=='Description of Event or Problem'))
        n=data['meta']['results']['total']
        if skip+100>=n: break
    if len(seen)!=n: raise RuntimeError('Pagination changed or incomplete')
    return list(seen.values())

def identify(group,row):
    for m in PROC.finditer(row['desc'].lower()):
        if re.search(CONTAINS[group],m['op']):
            return 'pre' if m['stage'].startswith(('before','prior')) else m['stage']
    return 'unmatched'

def analyze(group,hits,writer):
    assert len({r['key'] for r in hits})==len(hits)
    mal=[r for r in hits if r['type']=='Malfunction']
    stages=Counter(identify(group,r) for r in mal)
    study=[r for r in mal if identify(group,r)!='unmatched']
    fingerprint=hashlib.sha256('\n'.join(sorted(r['key'] for r in study)).encode()).hexdigest()
    print(group,fingerprint,file=sys.stderr)
    for label,n in [('search',len(hits)),('malfunction',len(mal)),('strict',len(study))]:
        writer.writerow([group,'reports',label,n])
    for label in ['pre','during','after','unmatched']:
        writer.writerow([group,'wording',label,stages[label]])
    for label,n in sorted(Counter(p for r in study for p in set(r['problems'])).items()):
        writer.writerow([group,'problem',label,n])
    if group=='gyn':
        seal=[r for r in study if 'Failure to Seal' in r['problems']]
        if {r['key'] for r in seal}!=set.union(*AUDIT.values()):
            raise ValueError('Report set has changed. Review before repeating manual labels.')
        for label,keys in AUDIT.items():
            writer.writerow([group,'manual seal review',label,len(keys)])
        for label,subset in [('all',seal),('negative', [r for r in seal if r['key'] in AUDIT['negative error statement']])]:
            n=sum(bool(re.search(r'\b(?:errors?|faults?|faulted)\b',r['desc'],re.I)) for r in subset)
            writer.writerow([group,'error or fault keyword',label,n])

if __name__=='__main__':
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['group','unit','label','n'])
    for group in TOPICS:
        analyze(group,retrieve(group),writer)
