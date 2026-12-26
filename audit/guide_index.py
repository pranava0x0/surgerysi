"""Build the public reading list and organization directory. No local file links or raw reports."""
import csv
import json
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parents[1]
def rows(table):
    with (root / 'data' / (table+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))

def group(kind):
    if 'company' in kind: return 'Companies'
    if 'funder' in kind or kind=='public_partner': return 'Funders'
    if 'healthcare' in kind: return 'Hospitals & partners'
    return 'Research & education'

sources={}
for r in rows('sources'):
    url=r['original_url']
    u=urlsplit(url)
    assert u.scheme=='https' and u.hostname and not u.username
    domain=u.hostname.removeprefix('www.')
    if r['evidence_type'].startswith('preprint') or domain in ['arxiv.org','medrxiv.org','biorxiv.org']: t='Preprints'
    elif 'gov' in domain and domain not in ['pmc.ncbi.nlm.nih.gov','pubmed.ncbi.nlm.nih.gov'] or 'umin.ac.jp' in domain or 'europa.eu' in domain: t='Public agencies'
    elif domain in ['github.com','huggingface.co']: t='Code & data'
    elif r['id'][0]=='E' or r['evidence_type'].startswith(('vendor','developer')): t='Organizations'
    else: t='Other references'
    sources[r['id']]=[r['title'],url,domain,r['publication_date'],r['access_status'],t]
plain_roles={
    'I001':'Makes robotic surgical systems and software for reviewing operations.',
    'I002':'Makes surgical robots and software for reviewing video.',
    'I003':'Develops surgical robots and invests in new technology.',
    'I004':'Makes a system with separate robotic arms.',
    'I005':'Announced an agreement with CMR Surgical to help sell its robot.',
    'I006':'Makes a system that helps hold and position surgical tools.',
    'I007':'Builds tools for operations on very small structures.',
    'I008':'Builds robots for gynecologic operations.',
    'I009':'Develops small robots for surgery.',
    'I010':'Makes a surgical robot for hospitals and outpatient centers.',
    'I011':'Combines treatment planning and robotic tools for prostate procedures.',
    'I012':'Makes a surgical robot controlled by a surgeon.',
    'I027':'Studies how robots can learn tasks from surgical demonstrations.',
    'I029':'Builds shared collections of surgical videos and tests for AI.',
    'I157':'Develops software that highlights organs during surgery.'
}
orgs=[]
for r in rows('institutions'):
    ids=r['source_ids'].split(';')
    assert all(k in sources for k in ids)
    orgs.append([r['name'],group(r['organization_type']),r['geography'],plain_roles.get(r['institution_id'],r['role_and_specialty']),r['project_or_product'],ids])
# Each value counts exposure only across the five distinct CholecT50 test folds.
experiment={}
for r in rows('overlap_stress'):
    if r['variant']=='fixed' or r['test_dataset']!='D008': continue
    counts=experiment.setdefault(r['scenario'],[0,0])
    counts[0]+=int(r['shared_dev'])
    counts[1]+=int(r['test_n'])
assert all(n==50 for v,n in experiment.values())
target=root/'docs'/'index-data.js'
target.write_text('const guideData = '+json.dumps(dict(sources=sources,orgs=orgs,experiment=experiment),ensure_ascii=False,separators=(',',':'))+';\n')
