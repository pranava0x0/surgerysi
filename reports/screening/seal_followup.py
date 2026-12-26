"""Check the two fields behind the manual audit. No raw reports are saved."""
import csv
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

here = Path(__file__).resolve().parent
with (here / 'seal-followup.csv').open() as fp:
    rows = list(csv.DictReader(fp))
labels = {r['key']: r['description'] for r in rows}
with (here / 'alarm-vignettes.csv').open() as fp:
    assert labels == {r['report']: r['label'] for r in csv.DictReader(fp) if r['specialty']=='gyn'}
assert len(labels) == len(rows) == 12
query = 'mdr_report_key:(' + ' OR '.join(sorted(labels)) + ')'
url = 'https://api.fda.gov/device/event.json?' + urlencode(dict(search=query, limit=60))
with urlopen(url, timeout=45) as stream:
    records = json.load(stream)['results']
fields = ('Description of Event or Problem', 'Additional Manufacturer Narrative')
data = {r['mdr_report_key']: {
    field: ' '.join(m['text'] for m in r['mdr_text'] if m['text_type_code']==field)
    for field in fields} for r in records}
assert data.keys() == labels.keys()
digest = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
if digest != 'cc7fbf1153ee102506b3b49e9f268a1115576f86e5d122ef0b75569f2478d349':
    raise ValueError('FDA narratives changed. Reassess the manual table before using it.')
# Retrospective string checks for three manually identified findings, not a predictive rule.
markers = {'22583880':'25913','22611413':'HIGH INITIAL STARTING IMPEDANCE ERROR','23528883':'25913'}
for key, term in markers.items():
    assert labels[key] == 'negative'
    assert term in data[key][fields[1]] and term not in data[key][fields[0]]
print('Verified 12 field pairs,', list(labels.values()).count('negative'),
      'negative statements,', len(markers), 'additional generator findings.')
