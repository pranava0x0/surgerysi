"""Build local bibliographic exports and citation links; no network access."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sources = []
for name in ['sources.jsonl', 'ecosystem_sources.jsonl']:
    path = ROOT / 'data' / name
    if path.exists():
        sources.extend(json.loads(line) for line in path.read_text().splitlines() if line.strip())
by_id = {s['id']: s for s in sources}
assert len(by_id) == len(sources), 'Duplicate source ID'
fields = ['id','title','authors_orgs','publication_date','evidence_type','reading_scope','access_status','supporting_locator','original_url','mirror_url','accessed_utc']
with (ROOT/'data/sources.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
    writer.writeheader()
    writer.writerows(sources)

lines=['# Source index', '', 'Generated from the canonical [core ledger](../data/sources.jsonl) and [ecosystem ledger](../data/ecosystem_sources.jsonl). These are source records, not independent-study counts. Claims and limitations remain in the JSONL records. Original links may be inaccessible; mirrors and reading limits are shown separately.', '']
for s in sources:
    lines += [f"## {s['id']}", '', f"[{s['title']}]({s['original_url']}) — {s.get('authors_orgs','Unverified')}. Date: {s.get('publication_date') or 'undated/unverified'}.", '', f"Evidence: `{s.get('evidence_type','unknown')}`. Reading: `{s.get('reading_scope','unknown')}`. Access: `{s.get('access_status','unknown')}`. Locator: {s.get('supporting_locator','unverified')}."]
    if s.get('mirror_url'): lines.append(f"Alternate reading: [authorized/author mirror]({s['mirror_url']}).")
    if s.get('resolved_url'): lines.append(f"Observed redirect: [destination]({s['resolved_url']}).")
    lines.append('')
(ROOT/'reports/sources.md').write_text('\n'.join(lines))

count=0
for p in (ROOT/'reports').glob('*.md'):
    if p.name == 'sources.md': continue
    original=p.read_text()
    def replace(match):
        global count
        sid=match.group(1)
        if sid not in by_id: return match.group(0)
        count+=1
        s=by_id[sid]
        return f"[{sid}]({s.get('mirror_url') or s['original_url']})"
    changed=re.sub(r'\[([SE]\d{3})\](?!\()',replace,original)
    if changed != original: p.write_text(changed)
print(json.dumps({'source_records':len(sources),'new_citation_links':count}))
