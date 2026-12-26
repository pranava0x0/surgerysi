"""Export checked aggregates only. The web guide never receives patient rows or test prompts."""
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT/'data'/(name+'_eval.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def selected(row, keys):
    return {k:float(row[k]) if row[k] else None for k in keys.split()}


def build():
    heart={}
    for r in rows('cardiac'):
        if r['cohort']!='2013_2014' or r['timing'] not in ['preoperative','postoperative_control']:
            continue
        key=r['model']+('_future' if r['timing']=='postoperative_control' else '')
        heart.setdefault(r['outcome'],{})[key]=selected(r,'auc auc_lo auc_hi expected_events test_events test_n ap brier')
    assert all(len(v)==6 and v['logistic']['test_n']==1158 for v in heart.values())
    gyn={}
    phases=[]
    for r in rows('gyn'):
        if r['metric']=='phase_recall' and r['model']=='Elapsed clock gradient boosting' and r['evaluation']=='held_out_cases':
            phases.append(dict(phase=r['phase'],**selected(r,'estimate cases frames')))
        if r['metric']=='case_macro_accuracy':
            gyn.setdefault(r['evaluation'],{})[r['model']]=selected(r,'estimate lower upper cases frames')
    assert sum(r['frames'] for r in phases)==28060 and len(phases)==7
    lang={}
    for r in rows('language'):
        if r['subset']!='scene' or r['release']!='disjoint': continue
        key=r['model']+(' choices' if r['input']=='choices' else '')
        lang.setdefault(r['specialty'],{})[key]=selected(r,'questions sources original rotated lower upper same_answer all_correct gain gain_lower gain_upper')
    assert set(lang)=={'heart','gyn'} and all(len(v)==8 for v in lang.values())
    for group,n,src,first in [('heart',78,32,73),('gyn',33,10,32)]:
        scores=lang[group]
        assert all(r['questions']==n and r['sources']==src for r in scores.values())
        assert round(scores['Always A']['original']*n)==first and scores['Always A']['rotated']==0.25
        assert abs(scores['Qwen2.5-1.5B']['rotated']-scores['Qwen2.5-0.5B']['rotated']-scores['Larger minus smaller']['rotated'])<2e-6
    vision={}
    for r in rows('vision'):
        if r['scope']!='heldout': continue
        assert int(r['pairs'])==80 and int(r['clips'])==160
        vision.setdefault(r['input'],{})[r['model']]=selected(r,'correct clips both pairs')
    assert len(vision)==5 and all(len(v)==2 for v in vision.values())
    response={}
    with (ROOT/'data/vision_format.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            assert r['pairs']=='40' and r['clips']=='80'
            assert 0<=int(r['both'])<=int(r['changed'])<=40
            response.setdefault(r['model'],{})[r['response']]=selected(r,'correct clips both pairs changed')
    assert set(response)==set(vision['full']) and all(set(v)=={'word','letter'} for v in response.values())
    with (ROOT/'data/vision_check.csv').open(newline='') as f:
        controls=list(csv.DictReader(f))
        assert len(controls)==16 and all(r['correct']=='1' and int(r['total'])=={'word':1,'letter':4}[r['response']] for r in controls)
    robot={}
    for r in rows('robot'):
        if r['features'] not in ('motion','start_pose'): continue
        key=r['seconds']+'-'+r['held_out_collection']
        model=r['features'] if r['features']=='start_pose' else r['model']
        robot.setdefault(key,{})[model]=selected(r,'auroc auroc_lower auroc_upper test_failure test_perfect test_recovery flags_failure flags_perfect flags_recovery')
    assert len(robot)==4 and all(len(v)==3 for v in robot.values())
    refresh={}
    with (ROOT/'data/gyn_refresh.csv').open(newline='') as fp:
        for r in csv.DictReader(fp):
            if r['metric']=='case_macro_accuracy' and r['slice'] in ['all','first_minute_after_change','phase_differs_from_confirmation']:
                group=refresh.setdefault(r['interval_min'],{}).setdefault(r['slice'],{})
                group[r['model']]=selected(r,'estimate lower upper seconds')
    shift={}
    with (ROOT/'data/cardiac_shift.csv').open(newline='') as fp:
        for r in csv.DictReader(fp):
            shift.setdefault(r['cohort'],{})[r['model']]=selected(r,'expected_events test_events test_n brier')
    assert len(refresh)==3 and len(shift['all'])==4
    for k,seconds in [('5',27962),('10',28009),('15',28025)]:
        assert len(refresh[k])==3 and all(len(v)==3 for v in refresh[k].values())
        assert all(r['seconds']==seconds for r in refresh[k]['all'].values())
    assert all(shift[k]['locked_logistic']['test_events']==n for k,n in [('all',262),('recorded_female',60),('recorded_male',202)])
    return dict(response=response,refresh=refresh,shift=shift,robot=robot,heart=heart,gyn=gyn,phases=phases,lang=lang,vision=vision)


if __name__=='__main__':
    content=json.dumps(build(),ensure_ascii=False,separators=(',',':'),allow_nan=False)
    (ROOT/'docs/results-data.js').write_text('const resultsData = '+content+';\n')
