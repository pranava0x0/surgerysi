"""Fetch only selected public trial metadata. Write candidates to stdout for review."""
import csv
import json
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

API = 'https://clinicaltrials.gov/api/v2/'
QUERY = ('("artificial intelligence" OR "deep learning" OR "computer vision") AND '
         '("laparoscopic" OR "robotic surgery" OR "cardiac surgery" OR hysterectomy)')
FOLLOW = {'NCT07043556','NCT06528236','NCT07583290','NCT05696444','NCT01524276'}
FIELDS = ('NCTId,BriefTitle,LeadSponsorName,OverallStatus,LastUpdatePostDate,'
          'StudyType,EnrollmentInfo,HasResults,PrimaryOutcomeMeasure')

def fetch(path, **params):
    with urlopen(API + path + '?' + urlencode(params), timeout=30) as response:
        return json.load(response)

def extract(record, cohort, vintage):
    p = record['protocolSection']
    status = p['statusModule']
    design = p['designModule']
    enrollment = design.get('enrollmentInfo', {})
    ident = p['identificationModule']
    nct = ident['nctId']
    return dict(registry_id=nct, cohort=cohort, title=ident['briefTitle'],
                sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name'],
                design=design['studyType'], status=status['overallStatus'],
                updated=status['lastUpdatePostDateStruct']['date'],
                enrollment=enrollment.get('count',''), kind=enrollment.get('type',''),
                results=record.get('hasResults',''),
                primary=' | '.join(o['measure'] for o in p.get('outcomesModule',{}).get('primaryOutcomes',[])),
                data_timestamp=vintage, url='https://clinicaltrials.gov/study/'+nct)

def collect():
    vintage = fetch('version')['dataTimestamp']
    params = {'query.term': QUERY, 'fields':FIELDS, 'pageSize':100, 'countTotal':'true'}
    rows = {}
    while True:
        page = fetch('studies', **params)
        if 'pageToken' not in params:
            total = page['totalCount']
        for study in page['studies']:
            row = extract(study, 'query', vintage)
            rows[row['registry_id']] = row
        if not page.get('nextPageToken'):
            break
        params['pageToken'] = page['nextPageToken']
    if len(rows) != total:
        raise ValueError('Incomplete or drifting registry search')
    for nct in sorted(FOLLOW - rows.keys()):
        rows[nct] = extract(fetch('studies/'+nct,fields=FIELDS),'follow_up',vintage)
    if fetch('version')['dataTimestamp'] != vintage:
        raise ValueError('Registry updated during fetch')
    return [rows[k] for k in sorted(rows)]

if __name__ == '__main__':
    rows = collect()
    writer = csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
