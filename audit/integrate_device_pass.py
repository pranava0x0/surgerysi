import csv,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
changes=[]
def read(n):
 with (R/n).open(newline='') as f:return list(csv.DictReader(f))
def write(n,d):
 with (R/n).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=d[0]);w.writeheader();w.writerows(d)
fda='[E041](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K261444) [E042](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261444.pdf)'
p=R/'reports/regulation-and-assurance.md';t=p.read_text()
old="The manufacturer's Hugo general-surgery announcement remains pending a matched FDA decision in this review [S016](https://news.medtronic.com/2026-11-17-Medtronic-announces-FDA-clearance-of-general-surgery-procedures-for-the-Hugo-TM-robotic-assisted-surgery-RAS-system)."
new='Phase B matched the Hugo expansion announcement to FDA K261444, decided November 13 2026. It adds specified adult general-surgery scope to the earlier urologic labeling; it does not establish a gynecologic indication or autonomous AI function. '+fda+'.'
assert old in t;t=t.replace(old,new)
t=t.replace('| Hugo K250725 |','| Hugo K261444 | November 13 2026 | General-surgery indication expansion; no gynecologic indication '+fda+' |\n| Hugo K250725 |');p.write_text(t)
changes.append(dict(id='Q11_narrative',before=old,after=new,reason='Matched official FDA database and PDF cover/label'))
p=R/'reports/gynecology.md';t=p.read_text();old="Hugo's verified initial US decision concerns urology, its later general-surgery expansion is still a manufacturer claim pending a matched FDA record here, and OTTAVA's verified order concerns upper-abdominal general surgery."
new="Hugo's initial US decision concerns urology; its general-surgery expansion is now verified by FDA K261444, decided November 13 2026, and OTTAVA's verified order concerns upper-abdominal general surgery. "+fda+'.'
assert old in t;t=t.replace(old,new);p.write_text(t)
p=R/'reports/open-questions-and-plan.md';t=p.read_text().replace('| Manufacturer claim separated from verified urologic decision |','| Resolved: FDA K261444 dated November 13 2026; adult general-surgery expansion, no gyn label. '+fda+' |');p.write_text(t)
p=R/'reports/phase2-assessment.md';t=p.read_text();needle='**Cardiac video evidence is better characterized, but reuse permission remains unresolved.**';t=t.replace(needle,'**The Hugo regulatory gap is resolved.** FDA K261444 matches the general-surgery expansion announcement. Its label remains indication-specific, and the clinical evidence evaluates a surgeon-controlled platform. See the [device crosswalk](clinical-device-evidence.md). '+fda+'\n\n'+needle);p.write_text(t)
d=read('data/regulation.csv')
for row in d:
 if row['regulation_id']=='R015':
  before=dict(row);row.update(category='device_announcement_matched',legal_or_evidence_status='vendor_announcement_matched_to_FDA',decision_or_version='K261444; see R040 for decision date',unresolved_scope='Matched in PhaseB; no gynecology inference',source_ids='S016;E041;E042');changes.append(dict(table='regulation',id='R015',before=before,after=row,reason='FDA match resolved'))
if not any(r['regulation_id']=='R040' for r in d):d.append(dict(zip(d[0],['R040','US','device_decision','Hugo general-surgery expansion','2026-11-13','FDA decision','510k_clearance','Adult specified general surgery; no gynecology or autonomous AI inference','K261444','No PCCP authorized in database; single-arm/registry evidence','E041;E042'])))
write('data/regulation.csv',d)
p=R/'data/sources.jsonl';ss=[json.loads(l) for l in p.read_text().splitlines()]
for s in ss:
 if s['id']=='S016':
  before=dict(s);s['limitations']='Manufacturer announcement; matched in PhaseB to FDA K261444 dated2026-11-13 via E041/E042. No gynecologic inference.';changes.append(dict(table='sources',id='S016',before=before,after=s,reason='Corresponding FDA decision now verified'))
p.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in ss))
d=read('data/source_relations.csv')
extra=[('SG007','E018;E047','same_document_deeper_reading','MIRA decision original and PhaseB clinical evidence extraction','confirmed_identical_url'),('SG008','E035;E048','same_document_deeper_reading','Dexter FDA record original and PhaseB RAVEN extraction','confirmed_identical_url'),('SG009','S078;E050','same_document_deeper_reading','IS5000 cardiac decision original and PhaseB evidence extraction','confirmed_identical_url'),('SG010','E043;E044;E051','same_publication_mirrors','ExpandURO primary publication abstract/index/publisher metadata','confirmed_DOI_and_title'),('SG011','E041;E042;E046','decision_and_registry_link','FDA decision plus clinical summary and umbrella registry access checkpoint','confirmed_link_not_full_registry_read')]
for vals in extra:
 if not any(x['relation_id']==vals[0] for x in d):d.append(dict(zip(d[0],vals)))
write('data/source_relations.csv',d)
with (R/'audit/source-corrections.jsonl').open('a') as f:
 for c in changes:f.write(json.dumps(dict(date='2026-12-25',phase='B',**c),ensure_ascii=False)+'\n')
with (R/'audit/claim_checks.csv').open('a',newline='') as f:csv.writer(f).writerows([
 ['C049','Hugo general-surgery announcement lacks FDA match','E041;E042','resolved','K261444 decision November13 2026; label does not add gynecology'],
 ['C050','Dexter RAVEN evidence is a gynecology cohort','E048','rejected','Ventral-hernia cohort; carried-forward label differs from cohort'],
 ['C051','MIRA zero related serious events means zero adverse events','E047','rejected','Nonserious clinically relevant events reported'],
 ['C052','Hominis100percent completion establishes absence of healing problems','E049','rejected','Delayed healing in7of30 reported'],
 ['C053','Cardiac IS5000 evidence is a prospective AI-specific trial','E050','rejected','Retrospective historical Premier cohorts plus literature/bridging'],
 ['C054','ExpandURO enrolled and treated totals are interchangeable','E043;E044','rejected','144enrolled versus137treated']])
print('Q11 resolved across current records; source histories retained')
