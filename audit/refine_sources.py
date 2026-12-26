"""One-time, local-only evidence-ledger refinement. No network or patient data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / 'data/sources.jsonl'
records = [json.loads(line) for line in path.read_text().splitlines()]
changes = []
def update(sid, **fields):
    item = next(x for x in records if x['id'] == sid)
    for key, value in fields.items():
        if item.get(key) != value:
            changes.append({'source_id': sid, 'field': key, 'before': item.get(key), 'after': value, 'date': '2026-12-25', 'reason': 'Final source-access and version audit'})
            item[key] = value

update('S009', publication_date='2025-08-18', supporting_locator='Guidance PDF cover; overview', limitations='Original issue 2024-12-04; current PDF 2025-08-18. Not blanket adaptation permission.', mirror_url='https://www.fda.gov/media/166704/download')
update('S010', resolved_url='https://www.fda.gov/medical-devices/super-intelligence-enabled-medical-devices/list-super-intelligence-enabled-medical-devices', limitations='Redirect/title terminology changed. Tool returned a rewritten summary; individual device decisions remain authoritative.', reading_scope='tool_rendered_summary', access_status='summary_only')
update('S012', publication_date='2026-02-02')
update('S015', publication_date='2025-12-04', supporting_locator='Corrected administrative cover; indications; clinical evaluation', access_status='read', supported_claim='Adult urologic indication; corrected cover and database have different December decision dates.', limitations='Database December 3; corrected cover says December 4. Summary prepared December 2 is not decision date. No new scientific review stated.')
update('S018', reading_scope='indexed_primary_excerpt', access_status='empty_shell_index_read', limitations='Direct retrieval returned an empty shell. Access terms read in primary index; registration not performed. Operator confounding needs audit.')
update('S008', reading_scope='indexed_primary_abstract', access_status='open_failed_index_read')
update('S022', reading_scope='indexed_primary_sections', access_status='open_failed_index_read')
update('S025', access_status='read', limitations='SURGE-B/H version comparison is author-reported. Repository license checked separately in S076; corpus rights remain distinct.')
update('S027', supported_claim='GLENDA version history distinguishes original images from v1.5 contents.', limitations='Original overview counts must not be assigned to v1.5 downloads. Scientific noncommercial restriction; image counts are not unique patients.')
update('S033', publication_date='2025-07-21', limitations='Online July 21; October 2025 issue. Author repository S083 links release; separate dataset license and hospital count unverified.')
update('S039', publication_date='2023-06-01', limitations='PubMed citation issue date June 1; online day not verified. Retrospective analysis, not deployment trial; funding correction S084.')
update('S045', supporting_locator='arXiv abstract and version history, v3 June 4 2026', limitations='Current abstract 50+ institutions; older indexed text 49+. Author-reported preclinical results, not independent replication.')
update('S059', access_status='partial_metadata_only', reading_scope='organizer_metadata', limitations='Organizers inspected; guessed dataset-detail URL failed. Exact cohort and permission unverified.')
update('S048', limitations='FAQ timelines differ from original Article 113 in S097. Amending/consolidated law not verified; unresolved legal-date discrepancy.')
update('S085', limitations='Sampled images, not unique patients. Case linkage and scientific-use restriction require confirmation before data reuse.')

fields = ['id','title','original_url','publication_date','authors_orgs','evidence_type','supporting_locator','reading_scope','access_status','supported_claim','limitations']
new = [
['S087','ImitateCholec paper','https://www.nature.com/articles/s41597-025-06526-z','2026-01-16','Hansen; Kim; Goldenberg; Chen; Li; Deguet; White; Tsai; Cha; Jopling; Scheikl; Krieger','peer_reviewed_dataset','Abstract; Data Records; Limitations; Usage Notes; Acknowledgements','selected_sections_via_pmc','mirror_read','34 ex vivo porcine samples; segmented multi-view demonstrations; synchronization and capture limitations disclosed.','Publisher open failed; authorized PMC mirror read. DOI year is not publication year.'],
['S088','ImitateCholec repository','https://github.com/phnib/ImitateCholec',None,'ImitateCholec authors','author_repository','README; license indicator','selected_sections','read','Companion repository provides dataset documentation and MIT-licensed code.','No controller or training code downloaded or executed.'],
['S089','ImitateCholec data record','https://archive.data.jhu.edu/dataset.xhtml?persistentId=doi:10.7281/T1PF3FYK','2025-11-20','Johns Hopkins Research Data Repository; Hansen et al.','dataset_primary','Version 1; description; license','indexed_primary_excerpt','open_failed_index_read','Data deposit lists CC BY 4.0 and versioned release.','Landing page failed; license corroborated in S087. No data downloaded.'],
['S090','Health AI evaluation framework announcement','https://blog.google/innovation-and-ai/technology/health/evaluating-health-ai-at-scale/','2026-11-04','Sarah Montgomery-Taylor; Google for Health','developer_methodology','Accuracy/safety/usefulness paragraph','selected_sections','read','Developer framework combines benchmark questions, autoraters and expert review.','Not an independent validation of medical or surgical products.'],
['S091','ARPA-H AIR awards','https://arpa-h.gov/news-and-events/arpa-h-funded-teams-transform-life-saving-stroke-interventions-autonomous-robotic','2026-08-06','ARPA-H; Ileana Hancu','government_funding_announcement','Performer teams; milestones; funding paragraph','selected_sections','read','AIR awards target endovascular and microbot research; milestones remain preclinical.','Funding ceilings and future milestones are not achieved outcomes. Stroke intervention is adjacent to cardiac surgery.'],
['S092','AI Risk Management Framework 1.0','https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10','2023-01-26','Elham Tabassi; NIST','voluntary_framework','Abstract; publication metadata','metadata_and_abstract','read','AI RMF is voluntary and sector-agnostic.','Does not substitute for device regulation or clinical evaluation.'],
['S093','GDPR','https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng','2016-04-27','European Parliament and Council','legislation','Articles 6; 9; 89','selected_sections','read','Health-data processing requires an applicable legal basis and safeguards.','Original legal text; national research rules and current implementation need separate review.'],
['S094','Mandatory device adverse-event reporting','https://www.fda.gov/medical-devices/postmarket-requirements-devices/mandatory-reporting-requirements-manufacturers-importers-and-device-user-facilities',None,'FDA','regulator_overview','Mandatory Medical Device Reporting','selected_sections','read','21 CFR 803 reporting duties vary by responsible entity and event.','Reports are surveillance signals, not an unbiased comparative incident denominator.'],
['S095','Premarket Approval','https://www.fda.gov/medical-devices/premarket-submissions-selecting-and-preparing-correct-submission/premarket-approval-pma',None,'FDA','regulator_overview','When a PMA is Required','selected_sections','read','Classification and intended use determine applicable premarket pathway.','PMA, 510(k) and De Novo are distinct; AI alone does not select a pathway.'],
['S096','Usability engineering standard','https://www.iso.org/standard/63179.html','2015-02-25','IEC; ISO metadata','standard_metadata','Abstract; lifecycle; amendments','metadata','read','IEC 62366-1:2015 addresses safety-related usability engineering.','2020 amendment and 2016 corrigendum listed; normative clauses not accessed.'],
['S097','EU AI Act original text','https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng','2024-06-13','European Parliament and Council','legislation_original','Article 113; Article 6(1)','selected_sections','read','Original Article 113 gives August 2 2027 for Article 6(1) obligations.','Current Commission FAQ differs. No consolidated amendment verified; not a current definitive deadline.']
]
new.extend([
['S098','NVIDIA ARPA-H collaboration announcement','https://nvidianews.nvidia.com/news/nvidia-accelerates-us-leadership-with-infrastructure-across-energy-robotics-healthcare-and-quantum-research','2026-12-01','NVIDIA','vendor_partnership_announcement','Advancing Biomedical Research and Medical Robotics','selected_sections','read','Vendor announces Isaac for Healthcare access and expert support for AIR teams.','No new funding amount or achieved clinical outcome stated.'],
['S099','OTTAVA De Novo order DEN250068','https://www.accessdata.fda.gov/cdrh_docs/pdf25/DEN250068.pdf','2026-07-21','FDA; Auris Health / Johnson & Johnson MedTech','regulatory_decision','PDF pages 1-4: indication; classification; special controls','selected_sections','read','Class II adult upper-abdominal general laparoscopic assistance with specified controls.','No gynecologic, cardiac or autonomous-operation inference.'],
['S100','OTTAVA Memorial Hermann early-access announcement','https://investor.jnj.com/investor-news/news-details/2026/Johnson--Johnson-Announces-First-Commercial-Installation-of-the-OTTAVA-Robotic-Surgical-System-at-Memorial-Hermann-Health-System/default.aspx','2026-11-19','Johnson & Johnson; Memorial Hermann; UTHealth Houston','vendor_clinical_partnership_announcement','Opening; early-access program; Erik Wilson attribution','selected_sections','read','Announces first planned commercial installation and clinical collaboration.','Future wording does not establish completed installation or comparative benefit.'],
['S101','Robotically-Assisted Surgical Devices premarket submissions draft','https://www.fda.gov/regulatory-information/search-fda-guidance-documents/robotically-assisted-surgical-devices-premarket-submissions','2026-09','FDA','draft_guidance','Status; overview; scope','selected_sections','read','Draft covers nonclinical testing, clinical data and labeling for teleoperated RAS devices.','Not for implementation; September 25 notice date separately recorded in S102.'],
['S102','RASD draft availability notice','https://www.federalregister.gov/documents/2026/09/25/2026-19704/robotically-assisted-surgical-devices-premarket-submissions-draft-guidance-for-industry-and-food-and','2026-09-25','FDA; Federal Register','guidance_availability_notice','91 FR 60967; summary and dates','selected_sections','read','Notice announces draft availability under FDA-2026-N-9505.','Notice is not final guidance; official PDF not separately archived.']
])
for values in new:
    if not any(x['id'] == values[0] for x in records):
        records.append(dict(zip(fields, values), accessed_utc='2026-12-25'))
update('S087', mirror_url='https://pmc.ncbi.nlm.nih.gov/articles/PMC12891575/')
update('S003', access_status='read_then_recheck_failed', limitations='Primary selected sections read earlier; final direct URL probe failed. No independent replication; unmatched human comparator; version identifiers unverified.')
update('S022', mirror_url='https://pubmed.ncbi.nlm.nih.gov/41639385/', reading_scope='pubmed_abstract_and_indexed_primary_sections', access_status='abstract_mirror_read', limitations='Private corpus components limit reproduction. S023 correction resolved as author omission; this does not independently validate performance.')
update('S023', mirror_url='https://pmc.ncbi.nlm.nih.gov/articles/PMC13272677/', related_url='https://researchportal.hkust.edu.hk/en/publications/author-correction-large-scale-self-supervised-video-foundation-mo/', reading_scope='correction_notice_and_institutional_abstract', access_status='mirror_read', supporting_locator='Correction notice; institutional abstract', supported_claim='Correction adds omitted author Ömer Sümer.', limitations='No performance correction stated in the inspected notice; this is not independent validation of original results.')
update('S032', mirror_url='https://ai.stanford.edu/~bryanhe/publications/echonet_trial.pdf', access_status='mirror_read', supporting_locator='Author-hosted PDF pages 1-2: cohort; primary outcome', supported_claim='Randomized interpretation trial prospectively re-evaluated archived 2019 echocardiograms.', limitations='3495 studies from 3035 patients; not a new-acquisition or cardiac-surgery outcome trial.')
update('S033', mirror_url='https://pubmed.ncbi.nlm.nih.gov/40737812/', access_status='abstract_mirror_read', supporting_locator='PubMed abstract; affiliations; Epub date', authors_orgs='Meng Lan; Weixin Si; Xinjian Yan; Xiaomeng Li; HKUST; SIAT CAS; Guangdong Provincial Peoples Hospital / Southern Medical University')
update('S093', access_status='read_then_recheck_challenged', limitations='Original text read earlier; later direct probe returned JavaScript challenge. National research rules and current implementation require separate review.')
update('S035', publication_date='2024-03-14', supporting_locator='PDF cover; indications page 3')
update('S101', publication_date='2026-09-25', mirror_url='https://www.fda.gov/media/194987/download', supporting_locator='FDA page; draft PDF cover', limitations='Not for implementation; issue date verified on draft cover.')

for item in records:
    access = item['access_status']
    if 'index' in access or access in ['challenge_page','indexed_primary']:
        item['claim_support_status'] = 'provisional_primary_index_only'
    elif access == 'inaccessible':
        item['claim_support_status'] = 'unverified_content'
    elif access in ['summary_only','partial_metadata_only']:
        item['claim_support_status'] = 'limited_scope_only'
    else:
        item['claim_support_status'] = 'supported_within_recorded_reading_scope'
    item['independently_replicated'] = None
    item['archived_original_bytes'] = False
path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
log = ROOT / 'audit/source-corrections.jsonl'
with log.open('a') as f:
    for c in changes: f.write(json.dumps(c,ensure_ascii=False)+'\n')
print(f'{len(records)} source records; {len(changes)} field refinements logged')
