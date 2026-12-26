"""Structural verification of the local, source-backed ecosystem deliverables."""
import csv,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def rows(name):return list(csv.DictReader((ROOT/'data'/name).open()))
org=rows('institutions.csv');people=rows('people.csv');funds=rows('funding.csv');edges=rows('ecosystem_edges.csv')
sources={s['id']:s for fn in ['sources.jsonl','ecosystem_sources.jsonl'] for s in map(json.loads,(ROOT/'data'/fn).read_text().splitlines())}
def ids(rs,key):
    vals=[r[key] for r in rs];assert len(vals)==len(set(vals)),key;return set(vals)
oids=ids(org,'institution_id');pids=ids(people,'person_id');fids=ids(funds,'funding_id');ids(edges,'edge_id')
for rs in [org,people,funds,edges]:
    for r in rs:
        assert all(s in sources for s in r['source_ids'].split(';')),r
for r in org:
    assert r['name'].strip() and 'allocation unverified' not in r['name']
    assert all(x in fids for x in r['funding_reference'].split(';') if x),r
    assert all(x in pids for x in r['people_reference'].split(';') if x),r
for r in people:assert all(x in oids for x in r['organization_ids'].split(';')),r
for r in funds:
    assert r['recipient_id'] in oids
    if r['amount']:assert float(r['amount'])>0 and r['currency'] in ['USD','EUR','GBP'],r
    assert not r['overlap_parent_funding_id'] or r['overlap_parent_funding_id'] in fids
for r in edges:
    assert r['source_entity_id'] in oids|pids and r['target_entity_id'] in oids|pids,r
    assert not r['funding_id'] or r['funding_id'] in fids
html=(ROOT/'reports/ecosystem-map.html').read_text()
assert '__DATA__' not in html
assert not re.search(r'<script[^>]+src\s*=',html,re.I)
assert not re.search(r'\b(fetch|XMLHttpRequest|WebSocket)\s*\(',html)
script=re.search(r'<script>(.*?)</script>',html,re.S).group(1)
subprocess.run(['node','--check'],input=script,text=True,check=True,cwd=ROOT)
stub="class Element {constructor(){this.value='';this.textContent='';} setAttribute(){} appendChild(){} replaceChildren(){} } const elements=new Map(); const document={getElementById(id){if(!elements.has(id))elements.set(id,new Element());return elements.get(id)},createElement(){return new Element()},createElementNS(){return new Element()}}; document.getElementById('category').value='all';\n"
subprocess.run(['node'],input=stub+script+"\nfor(const id of nodes.keys())select(id); console.log('All '+nodes.size+' entity views rendered under a DOM stub.');",text=True,check=True,cwd=ROOT)
graph=json.loads((ROOT/'data/ecosystem_graph.json').read_text())
assert graph['organizations']==org and graph['people']==people and graph['funding']==funds and graph['edges']==edges
assert graph['sources']=={sid:dict(title=s['title'],url=s['original_url'],access=s['access_status'],scope=s['reading_scope']) for sid,s in sources.items()}
summary=(ROOT/'audit/ecosystem-validation.md').read_text()
for count,label in [(len(org),'organizations'),(len(people),'people'),(len(funds),'financing/grant records'),
                    (len(edges),'edges'),(len(org)+len(people),'entity selections'),
                    (sum(k.startswith('E') for k in sources),'E-prefixed sources')]:
    assert f'{count} {label}' in summary,'Stale ecosystem validation narrative: '+label
for fn in ['ecosystem.md','ecosystem-map.md']:
    text=(ROOT/'reports'/fn).read_text()
    for sid in re.findall(r'\[([SE]\d{3})\]',text):assert sid in sources,(fn,sid)
print(json.dumps(dict(status='PASS',organizations=len(org),people=len(people),funding_records=len(funds),relationships=len(edges),ecosystem_sources=sum(1 for _ in (ROOT/'data/ecosystem_sources.jsonl').open())),indent=2))
