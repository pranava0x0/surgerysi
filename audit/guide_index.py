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
    'I005':'Became the exclusive US sales agent for CMR Surgical’s Versius robots.',
    'I006':'Makes a system that helps hold and position surgical tools.',
    'I007':'Builds tools for operations on very small structures.',
    'I008':'Builds robots for gynecologic operations.',
    'I009':'Develops small robots for surgery.',
    'I010':'Makes a surgical robot for hospitals and outpatient centers.',
    'I011':'Combines treatment planning and robotic tools for prostate procedures.',
    'I012':'Makes a surgical robot controlled by a surgeon.',
    'I013':'Develops robots surgeons can control from a distance.',
    'I014':'Makes a robot that surgeons operate from a console.',
    'I015':'Develops robots for eye surgery.',
    'I016':'Records and indexes surgical video so teams can find clips for teaching.',
    'I017':'Developed tools to analyze operating room data from different equipment makers.',
    'I018':'Acquired tools to analyze data from operations. The announcement didn’t name the seller.',
    'I019':'Connects operating rooms so teams can work together remotely.',
    'I020':'Records operating room activity for teams to review.',
    'I021':'Uses virtual reality to teach and assess surgical skills.',
    'I022':'Makes simulators that let trainees feel resistance as they move tools.',
    'I023':'Makes training equipment and tests AI systems in simulated operations.',
    'I024':'Worked on surgical robots before assigning assets for the benefit of creditors.',
    'I025':'Develops robotics models and simulators and invests in medical technology.',
    'I026':'Builds medical AI models and studies how to test them.',
    'I027':'Studies how robots learn tasks from surgical demonstrations.',
    'I028':'Studies surgical robots, heart imaging and access to surgery.',
    'I029':'Builds shared collections of surgical videos and tests for AI.',
    'I030':'Runs training centers and conducts surgical research.',
    'I031':'Trains surgeons in Kigali and conducts ultrasound research.',
    'I032':'Studies how robots move and how software interprets surgical video.',
    'I033':'Provided gynecologic surgery videos for research.',
    'I034':'Studies how AI can recognize the steps of a heart operation.',
    'I035':'Publishes collections of images and videos from gynecologic surgery.',
    'I036':'Records operations to review the quality of care.',
    'I037':'Invested in Theator and worked with it on surgical video analysis.',
    'I038':'Studied how AI helps clinicians read ultrasound images of the heart.',
    'I039':'Announced plans to install a surgical robot.',
    'I040':'Studies how surgeons use the OTTAVA robot.',
    'I041':'Studies robots used in surgery, including gynecologic procedures.',
    'I042':'Worked with Medicaroid to develop a surgical robot.',
    'I043':'Participated in a clinical study of the SSi Mantra robot.',
    'I044':'Studies how images and sensors help surgeons locate structures.',
    'I045':'Distalmotion traces its origins to this university lab.',
    'I046':'Collects heart surgery records and develops models that estimate risk.',
    'I047':'Supports research on surgical staffing and skills.',
    'I048':'Offers grants for clinical research on robot-assisted surgery.',
    'I049':'Funds research on medical robots and how to test them.',
    'I050':'Supported research on teaching a robot from surgical demonstrations.',
    'I051':'Supported research on how robots learn from demonstrations.',
    'I052':'Supported research on how AI interprets surgical videos.',
    'I053':'Helped fund a research center for surgical imaging and guidance.',
    'I054':'Helped fund a research center for surgical imaging and guidance.',
    'I055':'Studies robots for procedures involving blood vessels in the brain.',
    'I056':'Studies robots designed to reach surgical sites through the nose.',
    'I057':'Develops simulations to test medical robots.',
    'I058':'Studies robots designed to work inside blood vessels.',
    'I059':'Studies robots designed to work inside blood vessels.',
    'I060':'Studies flexible robots that use magnets to move inside blood vessels.',
    'I061':'Studies how models learn to interpret surgical videos.',
    'I062':'Contributed to a research project on surgical video.',
    'I063':'Contributed to a research project on surgical video.',
    'I064':'Compared models that estimate the risk of death after heart surgery.',
    'I065':'Helped compare risk estimates using UK heart surgery records.',
    'I066':'Helped compare risk estimates using UK heart surgery records.',
    'I067':'Studied how MRI scans could help plan procedures inside the uterus.',
    'I068':'Contributed engineering work to a study of surgical planning with MRI.',
    'I069':'Builds datasets and studies how models interpret surgical videos.',
    'I070':'Contributed to research on AI for surgical video.',
    **{f'I{n:03}':'Contributed data to a shared collection for medical robotics research.'
       for n in range(71,77)},
    'I077':'Contributed industrial robotics expertise to Medicaroid.',
    'I078':'Worked with Medicaroid on medical technology.',
    'I079':'One of the first hospitals reported to use Anovo in gynecologic surgery.',
    'I080':'One of the first hospitals reported to use Anovo in gynecologic surgery.',
    'I081':'Described using a surgical robot in outpatient care.',
    'I082':'Supported a study of risk estimates after heart surgery.',
    'I083':'Brings together medical robotics data from multiple institutions.',
    'I084':'Partnered with IRCAD Africa on surgical training.',
    'I149':'A researcher at this institute participated in a study of an eye surgery robot.',
    'I150':'Helped study how AI identifies the stages of heart surgery in video.',
    'I151':'Helped study how AI identifies the stages of heart surgery in video.',
    'I152':'Studies how AI interprets videos of gynecologic surgery.',
    'I153':'Worked on a collection of images of the arteries that supply the heart.',
    'I154':'Worked on a collection of images of the arteries that supply the heart.',
    'I155':'Reviewed studies of models that estimate risk in heart surgery.',
    'I156':'Studies video from gynecologic surgery.',
    'I157':'Develops software that highlights the bladder and ureter during surgery.',
    'I158':'Helped develop and study software that highlights the bladder and ureter.',
    'I159':'Sponsors a study of injuries during operations to remove the uterus.',
    'I160':'Funds a study of injuries during operations to remove the uterus.'
}
# Shorten internal project notes while keeping product and dataset names searchable.
projects={
    'I017':'ORI and ORION', 'I018':'ORI and ORION', 'I024':'', 'I031':'',
    'I045':'', 'I050':'SRT-H', 'I051':'ImitateCholec', 'I052':'SURGE',
    'I055':'AIR', 'I056':'FLEX-AIR', 'I057':'TAIR', 'I058':'ARIES', 'I059':'A-RISE',
    'I082':'UK heart surgery registry study'
}
orgs=[]
institutions=rows('institutions')
names={r['institution_id']:r['name'].split(' (historical')[0] for r in institutions}
funding={r['funding_id']:r for r in rows('funding')}
for r in institutions:
    ids=r['source_ids'].split(';')
    assert all(k in sources for k in ids)
    key=r['institution_id']
    role=plain_roles.get(key,r['role_and_specialty'])
    if r['organization_type']=='investor_or_funder':
        event=funding[r['funding_reference']]
        year=event['announcement_date'][:4]
        recipient=names[event['recipient_id']]
        role=f'{year} funding announcement · {recipient}'
    project=projects.get(key,r['project_or_product']).replace('; ', ' · ')
    place=r['geography'].replace('Geography unverified','').replace('; ', ' · ')
    orgs.append([r['name'],group(r['organization_type']),place,role,project,ids])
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
