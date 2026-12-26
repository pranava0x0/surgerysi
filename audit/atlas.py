"""Build the public charts from the dated ledgers and reviewed plain-language captions."""
import math
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    with (ROOT/'data'/(name+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


# A paper, tool or benchmark can have several participating groups. A shared
# citation by itself is insufficient to establish that an institution built it.
# Short name | task | evidence group | what was tested | limits | selected orgs
CAPTIONS = """Veridien benchmark|Robotics|Simulation|Two general AI systems attempted simulated operations.|None of the ten attempts met all the developer’s rules. The simulator also had faults.|023
MedGemma|Imaging|Software|A family of models for interpreting medical images and text.|The developer’s tests do not establish how it would perform in surgery.|026
SurgVLP|Video|Recordings|Matches surgical footage with words from lectures.|Narration can give away which step comes next.|029 061
HecVL|Video|Recordings|Links short actions in a video to longer steps in an operation.|We could not verify which recordings were kept out of training.|029
PeskaVLP|Video|Recordings|Uses descriptions of procedures to interpret surgical footage.|Related procedures may share visual clues.|029
SURGE|Video|Recordings|Recognizes tools, actions and stages across several collections of video.|Some collections reuse recordings. Check the split for each test.|029 061 062 063
SurgVISTA|Video|Recordings|Researchers tested video recognition on 13 datasets.|Some data are private, which limits independent checks.|034 069 070
LemonFM|Video|Recordings|Learns visual features from surgical video for reuse on other tasks.|Several videos can come from a single operation.|
Endo-FM|Video|Recordings|Interprets video from cameras that look inside the body.|The view during surgery can differ from the footage used for training.|032
Surgical-DINO|Video|Recordings|Estimates how far tissue is from the camera.|Different cameras can change the estimate.|
SurgicalSAM|Video|Recordings|Outlines instruments in an image.|Accuracy depends in part on the hints the model receives.|
SurgSAM2|Video|Recordings|Follows an outline from one frame to the next.|Processing speed depends on the computer used.|
SurgFormer|Video|Recordings|Identifies the current stage of heart surgery and predicts what comes next.|The study includes 57 cases. Performance at a new hospital remains uncertain.|034 150 151
EchoNet|Imaging|People|Clinicians reviewed estimates of how much blood the heart pumps with each beat.|The trial measured revisions to estimates. It did not track surgical recovery.|028 038
STS risk calculator|Risk & planning|Clinical tools|Estimates risks for patients considering heart surgery.|The estimates may fit some patient populations better than others.|046
Heart registry models|Risk & planning|Recordings|Use records of past operations to estimate the risk of death.|A comparison on existing records cannot show how the estimates affect decisions.|064 065 066
MRI planning study|Risk & planning|People|Researchers tested whether MRI scans could help plan a procedure inside the uterus.|The pilot was small. The effect on patient outcomes remains unclear.|067 068
Surgical Robot Transformer|Robotics|Lab|Learns specific movements from demonstrations.|The tests cover selected tasks.|
SRT-H|Robotics|Lab|A robot performed a sequence of steps using tissue outside the body.|The team evaluated eight specimens. A living patient adds movement and other challenges.|027 028
STAR|Robotics|Lab|A supervised robot joined sections of intestine in animal research.|A person supervised the task.|
GR00T-H|Robotics|Lab|Uses visual information and instructions to predict robot actions.|Tests with different robots leave open how it would perform in patient care.|025 083
Cosmos-H|Robotics|Simulation|Predicts how a scene might change after a robot moves.|A convincing image can still show the wrong physical response.|025 083
SurRoL|Robotics|Simulation|A practice environment for testing robot movements in simulation and on the bench.|Simulated material can behave differently from tissue.|032
Isaac for Healthcare|Robotics|Software|Tools for building simulated environments and generating training examples.|Each simulation needs its own checks against physical measurements.|025
HYDROS / FirstAssist|Risk & planning|Clinical tools|Helps plan treatment for a prostate condition.|The device review covers a particular use under clinician control.|011
GynSurg actions|Video|Recordings|Recognizes events in gynecologic surgery clips.|Clips from one procedure can look nearly identical.|035 152 156
GynSurg outlines|Video|Recordings|Outlines instruments and anatomy in gynecologic surgery.|Some tests supply a point inside the correct outline. A live system would need to find that point.|035 152 156
RTMDet|Video|Recordings|Locates tools in recordings of gynecologic surgery.|Tracking tools alone cannot establish whether coaching improves performance.|
OMLC-RS|Imaging|Recordings|Classifies ovarian tumors using images taken before surgery.|Results varied across centers.|
Xception|Video|Recordings|Identifies the stage of an operation to remove the uterus.|The paper reports 200 training cases. The full path from eligible cases to evaluation remains unclear.|
EchoCLIP|Imaging|Recordings|Finds related heart ultrasound images and text.|These tests concern heart scans taken outside the surgical task.|038
SharpSurg|Robotics|Lab|A robot tried to recover when a task went wrong in three pigs.|The 41 events came from three animals. The robot requested help five times.|
SurgVerse|Robotics|Simulation|Predicts what a robot action will look like on video.|In one test the model showed success for 18 of 24 failed grasps.|
Surg-R1|Video|Recordings|Answers questions about surgical images.|Testing on six outside datasets still leaves room for clues in the wording.|
FoMo-FD|Robotics|Lab|Flags robot failures in simulation and on a test bench.|How often would an operator hear a false alarm over an hour?|
Open-heart SAM 2 + YOLO|Video|Recordings|Tracks the outline of moving heart structures.|The final test used six clips from three operations.|
SurgMotion|Video|Recordings|Tests a fixed video encoder with trained attention probes.|Check whether evaluation cases were seen during pretraining.|
Mitral stereo vision|Video|Recordings|Combines leaflet outlines, instrument classes and stereo geometry.|Average overlap rose while posterior leaflet overlap fell.|
CL-VE tracker|Video|Recordings|Uses camera motion and tissue appearance to find a region again.|Long occlusions were mainly simulated.|
LungSurg|Video|Recordings|Outlines structures and classifies lobectomy phases.|Bidirectional phase processing needs a separate past-only test.|
Sacrocolpopexy phases|Video|Recordings|Compares sequence models on prolapse reconstruction videos.|Fourteen successful operations from one surgeon cannot demonstrate generalization.|
Mitral suture points|Video|Recordings|Locates suture marks with a shared heatmap in operative and simulator images.|Two nearby points can blend into one. The study shares the AdaptOR split.|"""

relations = """first_human_study_investigator_site|First human study
cardiac_video_study_coauthorship|Heart video study
US_commercial_agency|US sales agreement
exclusive_acquisition_option|Option to buy
research_platform_collaboration|Research platform
early_access_installation_agreement|Planned installation
urology_gynecology_research_collaboration|Research partner
analytics_deployment|Video analysis
clinical_development_collaboration|Clinical development
industrial_development_partner|Development partner
investigational_study_partner|Study partner
bridging_study_site|Study site
early_clinical_use|Early use
provider_customer_statement|Customer account
spin_off_origin|Company origin
international_training_partnership|Training partner
institutional_partnership|Institutional partner
study_coauthorship|Study coauthor
dataset_coauthorship|Dataset coauthor
representation_research_collaboration|SURGE research
dataset_clinical_collaboration|Clinical data partner
acknowledged_research_support|Research support
Open_H_contributor|Open-H contributor
joint_development|Joint development
study_sponsor_institutions|Study sponsor
study_cosponsor|Study co-sponsor
study_funding_source|Study funding"""
labels = dict(s.split('|') for s in relations.splitlines())
orgs = {o['institution_id']:o for o in read('institutions')}
models = {}
assert len(read('models')) == len(CAPTIONS.splitlines())
for n, (row, caption) in enumerate(zip(read('models'), CAPTIONS.splitlines()), 1):
    assert row['model_id'] == f'M{n:03}'
    name, task, kind, goal, limit, groups = caption.split('|')
    ids = ['I'+x for x in groups.split()]
    refs = row['source_ids'].split(';')
    assert all(set(refs).intersection(orgs[i]['source_ids'].split(';')) for i in ids)
    models[row['model_id']] = dict(name=name, task=task, kind=kind, goal=goal, limit=limit,
                                   groups=ids, refs=refs, title=row['model_or_family'])
assert list(models)==[f'M{i:03}' for i in range(1,43)]
funds = {}
for r in read('funding'):
    funds[r['funding_id']] = dict(org=r['recipient_id'], date=r['announcement_date'],
        amount=int(r['amount']) if r['amount'] else None, currency=r['currency'],
        parent=r['overlap_parent_funding_id'], names=r['funder_names'].split(';'),
        refs=r['source_ids'].split(';'))
edges = []
for r in read('ecosystem_edges'):
    a,b = r['source_entity_id'],r['target_entity_id']
    if a not in orgs or b not in orgs or r['relation']=='AIR_performer_award':
        continue  # AIR individual award entries carry the specific ceiling.
    fid = r['funding_id']
    if fid:
        assert funds[fid]['org']==b
    edges.append([a,b,fid or labels[r['relation']],r['source_ids'].split(';')])
choices = {r['partition']:{k:float(r[k]) for k in ('A','B','C','D','mcq','longest_pct')}
           for r in read('choice_audit') if r['release']=='expert_validated'}
pegs = read('peg_audit')
robots = {key:[sum(int(r[k]) for r in pegs if key=='all' or r['split']==key)
               for k in ['perfect','recovery','failure']] for key in ['test','outside','all']}
slots = [[int(r[k]) for k in ['original_t50_train','purged_t50_train','swapped_t50_train']]
         for r in read('split_tradeoff')]
assert choices['pooled']['A']==185 and robots['test']==[150,37,0] and robots['outside']==[0,0,194]
assert [sum(col) for col in zip(*slots)]==[175,89,109]
deals = read('guide_deals')
assert all(d['source'].startswith('https://') and int(d['usd'])>0 for d in deals)
# Only derived separation and endpoint scores reach the guide.
drift = {}
for study in ('drift', 'replication'):
    receipt = json.loads((ROOT/f'reports/porcine-{study}-receipt.json').read_text())
    for name,row in receipt['estimates'].items():
        session = name.split('/')[1]
        vectors = row['vectors']
        gap = [round(math.dist(a,b),2) for a,b in zip(vectors['direct'],vectors['chain'])]
        assert len(gap)==len(row['samples']) and session not in drift
        errors = receipt['scores'][name]['px_pct']
        rules = ['fixed','direct','chain','swapped']
        if study == 'replication':
            rules.insert(3,'ten')
            assert errors['guarded'] is None and row['first_breach'] in row['samples']
        drift[session] = dict(samples=row['samples'], gap=gap, breach=row.get('first_breach'),
                              errors=[round(errors[k][0],2) for k in rules])
assert set(drift)=={'03','04','11'}
# PE4 uses synthetic layouts only. Preserve the denominator and undefined errors.
experiment = json.loads((ROOT/'reports/phantom-duration-receipt.json').read_text())
phantom = {}
for n,arm,period,state,rule,obs,calls,_,error,_ in experiment['cells']:
    entry = phantom.setdefault(n,{}).setdefault(rule,{})
    if arm=='open' and period=='end':
        entry['open'] = [calls,obs,None if error is None else round(error,2)]
    if state in ('hidden','out'):
        counts = entry.setdefault(state,[0,0])
        counts[0] += calls
        counts[1] += obs
assert set(phantom)=={68,528}
for rules in phantom.values():
    assert len(rules)==7 and all(set(r)=={'open','hidden','out'} for r in rules.values())
# PE5. Aggregate only numerical outcomes. Recompute pooled rates from counts.
study = json.loads((ROOT/'reports/phantom-appearance-receipt.json').read_text())
appearance = {}
for variant,rule,group,n,calls,outside,error,hit,decoy,missing,affected in study['cells']:
    for key in (variant,'all'):
        values = appearance.setdefault(key,{}).setdefault(rule,dict(
            decoy=0, visible=[0,0,0.], hidden=[0,0], out=[0,0], prompt=[0,0]))
        if group in ('hidden','out'):
            values[group][0] += calls
            values[group][1] += n
        else:
            values['visible'][0] += calls
            values['visible'][1] += n
            values['visible'][2] += error
            values['decoy'] += decoy
for variant,rule,calls,delay,hit,prompt,correct,correct_delay in study['returns']:
    for key in (variant,'all'):
        appearance[key][rule]['prompt'][0] += prompt
        appearance[key][rule]['prompt'][1] += 64
assert len(appearance)==5
for rules in appearance.values():
    assert len(rules)==6
    for values in rules.values():
        calls,n,total = values['visible']
        values['visible'][2] = round(total/calls,2) if calls else None
        assert all(values[k][1]>0 for k in ('visible','hidden','out','prompt'))
# PE6. Recompute counts directly from the per-layout summaries.
radius = {}
study = json.loads((ROOT/'reports/phantom-radius-receipt.json').read_text())
for factor,geometry in study['geometry'].items():
    group = radius[factor] = dict(inside=geometry['inside'],total=geometry['total'],
                                   target=geometry['target_inside'],visible=geometry['visible'])
    for rule in ('hybrid','local','guarded'):
        totals = [sum(c) for c in zip(*(row[factor][rule] for row in study['layouts']))]
        n,c,_,e,_,d,h,f,_,x,g,_,a,_,wrong,right,prompt = totals
        assert n+h+x==3840 and a==1280 and c>0
        group[rule] = dict(visible=[c,n],error=round(e/c,2),decoy=[d,c],
                           hidden=[f,h],out=[g,x],open=[wrong,a],prompt=[prompt,64])
assert len(radius)==4
# PE7. Aggregate counts before taking rates, keeping the paired primary subset.
study = json.loads((ROOT/'reports/phantom-margin-receipt.json').read_text())
margin = {}
for condition in ['primary',*study['geometry']]:
    members = (['ambiguous-near-aligned','ambiguous-near-biased']
               if condition=='primary' else [condition])
    group = margin[condition] = {}
    for rule in ('local','hybrid','margin','temporal'):
        cells = [r for r in study['cells'] if r[0] in members and r[1]==rule]
        def totals(*groups):
            return [sum(c) for c in zip(*(r[3:] for r in cells if r[2] in groups))]
        n,c,_,e,h,d,_,_ = totals('open','cover','exit')
        b,f = totals('hidden')[:2]
        x,g = totals('out')[:2]
        assert n+b+x==3840*len(members)
        returned = [r for r in study['returns'] if r[0] in members and r[1]==rule]
        group[rule] = dict(visible=[c,n],correct=[h,n],substitute=[d,n],
                           hidden=[f,b],out=[g,x],prompt=[sum(r[5] for r in returned),64*len(members)],
                           eventual=[sum(r[6] for r in returned),64*len(members)],
                           error=round(e/c,2) if c else None)
        if rule in ('margin','temporal'):
            group[rule]['changes'] = {event:[sum(col) for col in zip(*(
                r[3:] for r in study['paired'] if r[0] in members and r[1:3]==[rule,event]))]
                for event in ('visible','correct','substitute','hidden','out','prompt')}
assert len(margin)==9
study = json.loads((ROOT/'reports/annular-points-receipt.json').read_text())
annular = [{k: row[k] for k in ('gap','light','cover','reader','kind','images','exact','abstain','merge','split')
            if k in row} for row in study['cells']]
assert len(annular) == 96 and all(row['images'] == 40 for row in annular)
study = json.loads((ROOT/'reports/bilateral-events-receipt.json').read_text())
bilateral = {}
for key, row in study['groups'].items():
    counts = {k: row.get(k, 0) for k in ('both', 'repeat', 'abstain')}
    assert sum(counts.values()) == row['clips']
    bilateral[key] = dict(clips=row['clips'], **counts)
assert len(bilateral) == 72
study = json.loads((ROOT/'reports/pulse-evidence-receipt.json').read_text())
pulse = {}
for key, row in study['cells'].items():
    assert row['clips'] == (120 if key.startswith('all/') else 40)
    assert row['answered'] + row['empty'] == row['clips']
    pulse[key] = {k: row.get(k, 0) for k in ('clips','answered','raw','strict','incidental')}
assert len(pulse) == 48
data = dict(pulse=pulse, bilateral=bilateral, annular=annular, margin=margin, radius=radius, appearance=appearance, phantom=phantom, drift=drift, deals=deals, choices=choices, robots=robots, slots=slots, ids=list(orgs),models=models,funds=funds,edges=edges)
(ROOT/'docs/atlas-data.js').write_text('const atlasData = '+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
