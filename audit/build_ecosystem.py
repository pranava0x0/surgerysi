"""Derive local research graph and self-contained viewer; no network or telemetry."""
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def read(name):
    with (ROOT/'data'/name).open(newline='') as f: return list(csv.DictReader(f))
def write(name, rows):
    with (ROOT/'data'/name).open('w', newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

orgs=[x for x in read('institutions.csv') if x['name'].strip() != 'lender allocation unverified']; people=read('people.csv'); funds=read('funding.csv')
for f in funds:
    if f['funding_id']=='F005': f['overlap_parent_funding_id']=''
write('funding.csv', funds)

def merge(old,new): return ';'.join(dict.fromkeys(x for x in (old+';'+new).split(';') if x))
def org(name,kind,src,date='',fund='',geography='',role='Named funding participant',stage='funding_relationship'):
    found=next((x for x in orgs if x['name']==name),None)
    if found:
        found['source_ids']=merge(found['source_ids'],src)
        found['funding_reference']=merge(found['funding_reference'],fund)
        return found['institution_id']
    sid='I'+str(max(int(x['institution_id'][1:]) for x in orgs)+1).zfill(3)
    row=dict.fromkeys(orgs[0],'')
    row.update(institution_id=sid,name=name,organization_type=kind,geography=geography,role_and_specialty=role,evidence_stage=stage,evidence_date=date,funding_reference=fund,source_ids=src,snapshot_date='2026-12-25',open_question='Individual allocation/current portfolio not audited.')
    orgs.append(row);return sid

openh=org('Open-H-Embodiment collaboration','research_consortium','S045;S046','2026',role='Multi-institution medical robotics data collaboration',stage='preclinical_dataset_and_model_research',geography='International')
rwanda=org('Government of Rwanda','public_partner','S072','2023',role='IRCAD Africa institutional partner',stage='training_research_partnership',geography='Rwanda')
aliases={'NVentures':'I025','Stryker':'I005','Mayo Clinic':'I037','NIH':'I050','NSF':'I051','ANR':'I052','ARPA-H':'I049','Wellcome':'I053','EPSRC':'I054','Wellcome Leap':'I047','Intuitive Foundation':'I048','JJDC':'I003','Johnson & Johnson Innovation – JJDC':'I003','Fred Moll':'P003','Josh Makower':'P047'}
normalized={'Sofinnova MD Start':'Sofinnova Partners','British Patient Capital / Future Fund Breakthrough':'British Patient Capital','EQT Life Sciences / LSP Health Economics Fund 2':'EQT Life Sciences'}
individuals={'Yann Fleureau','Siddarth Satish','Sacha Loiseau','Richard Leparmentier','Neil Hunt','Ariel Cohen'}
ignored={'existing investors','inside investors','undisclosed strategic investor','Round syndicate in F004','lender allocation unverified'}
# Retain published identifiers when new grants are inserted before older relationships.
def identity(r):
    return tuple(r[k] for k in ('source_entity_id','target_entity_id','relation','funding_id'))
prior={identity(r):r['edge_id'] for r in read('ecosystem_edges.csv')}
next_id=max(int(i[1:]) for i in prior.values())+1
edges=[]
def edge(a,b,relation,date,status,src,fund='',description=''):
    if a==b:return
    key=(a,b,relation,fund,src)
    if any(x['_key']==key for x in edges):return
    edges.append(dict(edge_id='R'+str(len(edges)+1).zfill(3),source_entity_id=a,target_entity_id=b,relation=relation,date=date,status=status,funding_id=fund,description=description,source_ids=src,_key=key))

for f in funds:
    for raw in f['funder_names'].split(';'):
        raw=raw.strip()
        name=normalized.get(raw,raw)
        if name in ignored:continue
        sid=aliases.get(name)
        if not sid and name in individuals:
            p=next((p for p in people if p['name']==name),None)
            if not p:
                sid='P'+str(max(int(x['person_id'][1:]) for x in people)+1).zfill(3)
                p=dict(person_id=sid,name=name,organization_ids=f['recipient_id'],public_role_at_source_date='Named participating investor',why_relevant='Disclosed financing connection',role_date=f['announcement_date'],source_ids=f['source_ids'])
                people.append(p)
            sid=p['person_id']
        if not sid:
            sid=org(name,'investor_or_funder',f['source_ids'],f['announcement_date'],f['funding_id'])
        aliases[name]=sid
        relation='funding_relationship'
        if f['event_type']=='participant_contribution' or f['overlap_parent_funding_id']:relation='component_of_round'
        if f['event_type']=='program_award_ceiling':
            relation='individual_award_ceiling'
        if f['transaction_status']=='subject_to_closing_conditions':relation='conditional_investment'
        description=''
        if f['funding_id']=='F004':
            relation='announced_syndicate_unallocated'
            description='Participation in combined equity/debt announcement; component allocations unverified.'
        edge(sid,f['recipient_id'],relation,f['announcement_date'],f['transaction_status'],f['source_ids'],f['funding_id'],description)

manual=[
('I015','I149','first_human_study_investigator_site','2026-04-07','manufacturer_reported','E038'),
('I034','I150','cardiac_video_study_coauthorship','2025-07-21','publication','S033'),
('I034','I151','cardiac_video_study_coauthorship','2025-07-21','publication','S033'),
('I005','I004','US_commercial_agency','2026-10-12','announced','E002'),
('I005','I004','exclusive_acquisition_option','2026-10-12','option_not_acquisition','E002'),
('I025','I049','research_platform_collaboration','2026-12-01','vendor_reported','S098'),
('I003','I039','early_access_installation_agreement','2026-11-19','announced_future_installation','S100'),
('I016','I037','urology_gynecology_research_collaboration','2021-07-20','company_reported_financial_interest_disclosed','E030'),
('I020','I036','analytics_deployment','2025-02-02','provider_reported','E031'),
('I014','I042','clinical_development_collaboration','','provider_reported','E021'),
('I077','I014','industrial_development_partner','','provider_reported','E021'),
('I078','I014','industrial_development_partner','','provider_reported','E021'),
('I013','I041','investigational_study_partner','2026-10-28','manufacturer_reported','E020'),
('I012','I043','bridging_study_site','2026-08','issuer_reported','E008'),
('I008','I079','early_clinical_use','2022-07-05','manufacturer_reported','E034'),
('I008','I080','early_clinical_use','2022-07-05','manufacturer_reported','E034'),
('I010','I081','provider_customer_statement','','manufacturer_hosted','E037'),
('I045','I010','spin_off_origin','2012','company_reported','E037'),
('I030','I031','international_training_partnership','2023','institutional_report','S072'),
(rwanda,'I031','institutional_partnership','2023','institutional_report','S072'),
('I027','I028','study_coauthorship','2025','publication','S006'),
('I027','I069','dataset_coauthorship','2026','publication','S087'),
('I029','I061','representation_research_collaboration','2026','author_repository','S025'),
('I029','I062','representation_research_collaboration','2026','author_repository','S025'),
('I029','I063','representation_research_collaboration','2026','author_repository','S025'),
('I032','I033','dataset_clinical_collaboration','2022','author_dataset_page','S026'),
('I064','I065','study_coauthorship','2023','publication','S039'),
('I064','I066','study_coauthorship','2023','publication','S039'),
('I067','I068','study_coauthorship','2023','publication','S041'),
('I082','I064','acknowledged_research_support','2023-11-14','indexed_funding_correction','S084')
]
for x in manual:edge(*x)
for sid in ['I055','I056','I057','I058','I059','I060','I028']:
    edge('I049',sid,'AIR_performer_award','2026-08-06','milestone_conditional_program','S091','F019','Program ceiling is not per-performer allocation.')
for sid in ['I025','I027','I028','I004','I006','I009','I032','I071','I072','I073','I074','I075','I076']:
    edge(sid,openh,'Open_H_contributor','2026','dataset_card_attribution','S046')
for p in people:
    for oid in p['organization_ids'].split(';'):
        edge(p['person_id'],oid,'public_professional_involvement',p['role_date'],'role_at_source_date',p['source_ids'],description=p['public_role_at_source_date'])
edge('I157','I158','joint_development','','manufacturer_report','E052',description='SurVis-Hys development')
edge('I159','I158','study_sponsor_institutions','2026-12-07','registry','S135',description='UMIN000060173')
edge('I157','I159','study_cosponsor','2026-12-07','registry','S135',description='UMIN000060173')
edge('I160','I159','study_funding_source','2026-12-07','registry','S135',description='UMIN000060173 study funding. Allocation unknown.')
for e in edges:
    e.pop('_key')
    k=identity(e)
    if k not in prior:
        prior[k]=f'R{next_id:03d}'
        next_id+=1
    e['edge_id']=prior[k]
edges.sort(key=lambda r:int(r['edge_id'][1:]))
write('institutions.csv',orgs);write('people.csv',people);write('ecosystem_edges.csv',edges)

sources={}
for file in ['sources.jsonl','ecosystem_sources.jsonl']:
    for line in (ROOT/'data'/file).read_text().splitlines():
        s=json.loads(line);sources[s['id']]=dict(title=s['title'],url=s['original_url'],access=s['access_status'],scope=s['reading_scope'])
payload=dict(organizations=orgs,people=people,funding=funds,edges=edges,sources=sources)
(ROOT/'data/ecosystem_graph.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'organizations':len(orgs),'people':len(people),'funding_records':len(funds),'edges':len(edges),'ecosystem_sources':sum(1 for _ in (ROOT/'data/ecosystem_sources.jsonl').open())}))

template=(ROOT/"audit/ecosystem_viewer_template.html").read_text()
(ROOT/"reports/ecosystem-map.html").write_text(template.replace("__DATA__",json.dumps(payload,ensure_ascii=False).replace("<","\\u003c")))
