"""Validate documentary integrity. No network, medical analysis or controller code."""
import csv
import hashlib
import json
import re
from collections import Counter
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]
# The index defines membership, while regeneration reads reviewed working bytes.
# --check-index additionally requires those bytes (including receipts) to be staged.
check_index='--check-index' in sys.argv[1:]
manifest=ROOT/'audit/sha256-manifest.json'
outputs={manifest,ROOT/'audit/validation.md',ROOT/'audit/validation.json'}
tracked={}
entries=subprocess.check_output(['git','ls-files','--stage','-z'],cwd=ROOT).decode().split('\0')
for entry in entries:
    if not entry: continue
    meta,name=entry.split('\t',1)
    mode,oid,stage=meta.split()
    path=ROOT/name
    if stage!='0' or mode not in ('100644','100755') or '.DS_Store' in path.parts:
        raise SystemExit(f'Unexpected tracked entry: {name}')
    if path.is_symlink() or (path not in outputs and not path.is_file()):
        raise SystemExit(f'Missing or nonregular tracked file: {name}')
    tracked[path]=oid
if not outputs.issubset(tracked):
    raise SystemExit('Validation receipts must be tracked')
paths=sorted(tracked)

def emit(path,text):
    if check_index:
        if path.read_bytes()!=text.encode():
            raise SystemExit(f'Stale receipt: {path.name}')
    else:
        path.write_text(text)

errors=[]
warnings=[]
tables={}
sources=[]
for p in paths:
    if p.parent!=ROOT/'data' or p.suffix!='.jsonl': continue
    parsed=[]
    for n,line in enumerate(p.read_text().splitlines(),1):
        if not line.strip(): continue
        try: parsed.append(json.loads(line))
        except json.JSONDecodeError as e: errors.append(f'{p.name}:{n}: {e}')
    if p.name in ['sources.jsonl','ecosystem_sources.jsonl']: sources+=parsed
ids=[s['id'] for s in sources]
known=set(ids)
if len(ids)!=len(known): errors.append('Duplicate source identifiers')
required={'id','title','original_url','authors_orgs','evidence_type','supporting_locator','reading_scope','access_status','supported_claim','limitations','accessed_utc'}
for s in sources:
    if missing:=required-set(s): errors.append(f"{s['id']}: missing source fields {sorted(missing)}")
    u=urlsplit(s['original_url'])
    if u.scheme not in ['https','http'] or not u.netloc: errors.append(f"{s['id']}: invalid original URL")

for p in paths:
    if p.parent!=ROOT/'data' or p.suffix!='.csv': continue
    with p.open(newline='') as f:
        reader=csv.DictReader(f); rows=list(reader); fields=reader.fieldnames or []
    tables[p.stem]=rows
    if not fields or len(fields)!=len(set(fields)): errors.append(f'{p.name}: invalid header')
    for n,row in enumerate(rows,2):
        if None in row or any(v is None for v in row.values()): errors.append(f'{p.name}:{n}: inconsistent field count')
        for key,value in row.items():
            if key and 'source_ids' in key:
                for sid in re.findall(r'\b[SE]\d{3}\b',value or ''):
                    if sid not in known: errors.append(f'{p.name}:{n}: unknown source {sid}')
    if fields and fields[0].endswith('_id'):
        keys=[r.get(fields[0]) for r in rows]
        if len(keys)!=len(set(keys)): errors.append(f'{p.name}: duplicate row keys')

def keys(table, field): return {r[field] for r in tables.get(table,[])}
if not tables.get('sources') or {r['id'] for r in tables['sources']} != known:
    errors.append('sources.csv index is stale relative to canonical ledgers; run build_index.py')
ledger={s['id']:s for s in sources}
for r in tables.get('sources',[]):
    if any(value!=str(ledger.get(r['id'],{}).get(field) or '') for field,value in r.items()):
        errors.append('Stale source metadata: '+r['id'])
institutions=keys('institutions','institution_id')
people=keys('people','person_id')
funding=keys('funding','funding_id')
datasets=keys('datasets','dataset_id')
for r in tables.get('funding',[]):
    if r['recipient_id'] not in institutions: errors.append(f"{r['funding_id']}: missing recipient")
    parent=r.get('overlap_parent_funding_id','')
    if parent and parent not in funding: errors.append(f"{r['funding_id']}: missing overlap parent")
    if r.get('amount'):
        try:
            if float(r['amount'])<0: errors.append(f"{r['funding_id']}: negative amount")
        except ValueError: errors.append(f"{r['funding_id']}: nonnumeric amount")
for r in tables.get('people',[]):
    for oid in r.get('organization_ids','').split(';'):
        if oid and oid not in institutions: errors.append(f"{r['person_id']}: missing organization {oid}")
for r in tables.get('ecosystem_edges',[]):
    for field in ['source_entity_id','target_entity_id']:
        if r[field] not in institutions|people: errors.append(f"{r['edge_id']}: unknown endpoint {r[field]}")
    if r.get('funding_id') and r['funding_id'] not in funding: errors.append(f"{r['edge_id']}: missing funding event")
for r in tables.get('models',[]):
    for did in re.findall(r'\bD\d{3}\b',r['training_data_reference']):
        if did not in datasets: errors.append(f"{r['model_id']}: missing dataset {did}")
for r in tables.get('dataset_relations',[]):
    for field in ['from_dataset','to_dataset']:
        if r[field] not in datasets: errors.append(f"{r['relation_id']}: unknown dataset")


# Frozen historical files have historical relative links; validate their bytes instead.
snapshot=ROOT/'audit/phase1-snapshot'
snapshot_checked=0
if snapshot/'snapshot-index.json' in tracked:
    frozen=json.loads((snapshot/'snapshot-index.json').read_text())
    for item in frozen['files']:
        path=snapshot/item['original_path']
        if path not in tracked or not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:
            errors.append('Frozen first-pass snapshot changed: '+item['original_path'])
        snapshot_checked+=1
for r in tables.get('annotation_audit',[]):
    for did in r['dataset_ids'].split(';'):
        if did not in datasets: errors.append(r['audit_id']+': unknown dataset '+did)
# Published CAMMA matrix must contain each split pair once, including explicit zeros.
for a,b in [('D007','D008'),('D009','D007'),('D009','D008')]:
    selected=[r for r in tables.get('dataset_relations',[]) if r['from_dataset']==a and r['to_dataset']==b and r['relation']=='shared_source_videos']
    if len(selected)!=9 or {(r['from_split'],r['to_split']) for r in selected}!={(x,y) for x in ['train','val','test'] for y in ['train','val','test']}:
        errors.append('Incomplete CAMMA split matrix: '+a+'/'+b)
    for r in selected:
        try:
            if int(r['documented_overlap_count'])<0: errors.append('Negative overlap count')
        except ValueError: errors.append('Noninteger documented overlap')


# Existing graph relationship IDs must retain their meaning across the second pass.
frozen_edges=snapshot/'data/ecosystem_edges.csv'
if frozen_edges in tracked:
    with frozen_edges.open(newline='') as f: prior_edges=list(csv.DictReader(f))
    current_edges={r['edge_id']:r for r in tables.get('ecosystem_edges',[])}
    for row in prior_edges:
        curr=current_edges.get(row['edge_id'],{})
        for field in ['source_entity_id','target_entity_id','relation']:
            if curr.get(field)!=row[field]: errors.append('Changed historical edge meaning: '+row['edge_id'])
# Repeated original URLs must have an explicit same-document relation.
url_groups={}
for source in sources: url_groups.setdefault(source['original_url'],set()).add(source['id'])
relation_groups=[set(r['source_ids'].split(';')) for r in tables.get('source_relations',[])]
for group in url_groups.values():
    if len(group)>1 and not any(group<=g for g in relation_groups):
        errors.append('Undocumented repeated source URL: '+','.join(sorted(group)))

with (ROOT/'audit/claim_checks.csv').open(newline='') as f:
    claim_checks=list(csv.DictReader(f))
for r in claim_checks:
    for sid in r['source_ids'].split(';'):
        if sid not in known: errors.append(f"{r['check_id']}: unknown claim-check source {sid}")

probes=[]
probe_file=ROOT/'audit/url_checks.jsonl'
if probe_file in tracked: probes=[json.loads(l) for l in probe_file.read_text().splitlines() if l.strip()]
# Check links in the generated footer, independent of any prior receipt.
footer=['', 'Checks include CSV/JSONL parsing, source identifiers, selected foreign keys, bibliographic-index freshness, local Markdown links, URL syntax and limited secret/privacy patterns. The [critical-claim table](claim_checks.csv) is a separate interpretive audit. [Coverage limits](coverage.md) explain access and evidence limitations.', '', f"Original-URL reader probes: {len(probes)}. Text returned by a probe is not treated as substantive claim verification. The [probe log](url_checks.jsonl) preserves failures and challenges. Authorized mirror readings are in the source ledger.", '', f'Frozen first-pass files verified against snapshot hashes: {snapshot_checked}. Historical snapshot links are not validated as current project links.', '', 'The [SHA-256 manifest](sha256-manifest.json) covers the working bytes of every Git-tracked path except the manifest itself. Run `python3 -B audit/validate.py --check-index` after staging to compare all bytes with the index. It does not authenticate uncaptured remote originals. No clinical data, model/controller implementation, external publication, commit or push is part of these checks.']
citations=set()
local_links=0
for p in paths:
    if p.suffix!='.md' or 'phase1-snapshot' in p.parts: continue
    text='\n'.join(footer) if p in outputs else p.read_text()
    for sid in re.findall(r'\[([SE]\d{3})\]',text):
        citations.add(sid)
        if sid not in known: errors.append(f'{p.relative_to(ROOT)}: missing cited source {sid}')
    for href in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
        if href.startswith(('https://','http://','mailto:','#')): continue
        raw=unquote(href.split('#')[0].strip('<>'))
        if not raw: continue
        target=(p.parent/raw).resolve()
        local_links+=1
        if target not in tracked:
            errors.append(f'{p.relative_to(ROOT)}: broken local link {href}')

patterns={
 'private_key':r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
 'api_key_like':r'\b(?:sk-[A-Za-z0-9_-]{24,}|ghp_[A-Za-z0-9]{30,}|AKIA[A-Z0-9]{16})\b',
 'signed_url':r'(?:X-Amz-Signature|X-Goog-Signature|access_token)=',
 'email_address':r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
}
flags=[]
for p in paths:
    if p in outputs or p.suffix not in ['.md','.csv','.json','.jsonl','.html','.svg','.py','.js','.cpp','.css']: continue
    text=p.read_text()
    for label,pattern in patterns.items():
        if re.search(pattern,text): flags.append({'file':str(p.relative_to(ROOT)),'pattern':label})
if flags: warnings.append('Potential sensitive-content patterns require manual review; values are not printed.')

result={
 'latest_source_access_utc':max(s['accessed_utc'] for s in sources),
 'tracked_paths':len(tracked),
 'scope':'Document integrity, references, limited secret/privacy heuristics; not clinical validation or scientific replication',
 'source_records':len(sources),
 'frozen_snapshot_files_verified':snapshot_checked,
 'distinct_original_urls':len({s['original_url'] for s in sources}),
 'source_access_status_counts':dict(Counter(s['access_status'] for s in sources)),
 'matrix_rows':{k:len(v) for k,v in tables.items()},
 'phase2_access_records':len((ROOT/'audit/phase2-access-checks.jsonl').read_text().splitlines()) if ROOT/'audit/phase2-access-checks.jsonl' in tracked else 0,
 'distinct_cited_sources_in_markdown':len(citations),
 'critical_claim_checks':len(claim_checks),
 'local_markdown_links_checked':local_links,
 'url_probes':len(probes),
 'url_probe_results':dict(Counter(p['reader_result'] for p in probes)),
 'sensitive_pattern_flags':flags,
 'errors':errors,'warnings':warnings,
 'passed':not errors and not flags
}
emit(ROOT/'audit/validation.json',json.dumps(result,indent=2)+'\n')
summary=['# Package validation', '', f"Latest source access (UTC) {result['latest_source_access_utc']} · {len(tracked)} tracked paths", '', f"Result: {'PASS' if result['passed'] else 'REQUIRES CORRECTION'} for documentary integrity checks. This is not clinical validation, a systematic-review quality score or independent scientific replication.", '', f"Sources: {len(sources)} records / {result['distinct_original_urls']} distinct original URLs. Local Markdown links checked: {local_links}. Sensitive-pattern flags: {len(flags)}.", '', '| Table | Rows |','|---|---:|']
summary += [f'| {name} | {len(rows)} |' for name,rows in tables.items()]
summary += footer
if errors: summary += ['', 'Errors:'] + [f'- {x}' for x in errors]
if warnings: summary += ['', 'Warnings:'] + [f'- {x}' for x in warnings]
emit(ROOT/'audit/validation.md','\n'.join(summary)+'\n')
if errors or flags:
    print(json.dumps(result,indent=2))
    raise SystemExit(1)

files=[]
for p in paths:
    if p==manifest: continue
    data=p.read_bytes()
    files.append({'path':str(p.relative_to(ROOT)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
inventory={'scope':'Git-tracked project bytes excluding this manifest. No original source captures.',
           'latest_source_access_utc':result['latest_source_access_utc'],'files':files}
emit(manifest,json.dumps(inventory,indent=2)+'\n')
if check_index:
    # Use Git's own object format without filters or writing objects.
    hashes=subprocess.check_output(['git','hash-object','--no-filters','--',
        *(str(p.relative_to(ROOT)) for p in paths)],cwd=ROOT,text=True).splitlines()
    mismatches=[str(p.relative_to(ROOT)) for p,h in zip(paths,hashes) if h!=tracked[p]]
    if len(hashes)!=len(paths) or mismatches:
        raise SystemExit('Working bytes differ from index: '+', '.join(mismatches))
    print(f'PASS {len(files)} inventory entries and manifest match index')
else:
    print(json.dumps(result,indent=2))
