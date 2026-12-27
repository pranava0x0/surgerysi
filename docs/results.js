'use strict';
const benchViews={
  questions:['Surgical video questions without images',{'heart':'Heart surgery · 78 questions','gyn':'Gynecology · 33 questions'}],
  heart:['Risk estimates after bypass surgery',{'death_30d':'Death within 30 days','readmission_30d':'Readmission within 30 days',shift:'Monthly updates to risk estimates'}],
  gyn:['Hysterectomy phase prediction from elapsed time',{'held_out_cases':'All seven operations',phase_boundary_60s:'Near a phase change',away_from_boundary:'Away from changes',clock_scaled_80pct:'Clock runs 20% slow',clock_scaled_120pct:'Clock runs 20% fast',phase:'By surgical phase',refresh:'Add a confirmed phase',matched_frames_held_out:'Test label leakage'}],
  motion:['Motion recognition across frames',{full:'All frames in order',shuffled:'Identical shuffled frames',endpoints:'First and last frames',question:'Question and choices only',choices:'Choices only',format:'Color names versus letters'}],
  robot:['Robot failure alarms during retries',{'5-1':'First 5 seconds · test set 1','5-2':'First 5 seconds · test set 2','10-1':'First 10 seconds · test set 1','10-2':'First 10 seconds · test set 2'}]
};
const rate=x=>(100*x).toFixed(1)+'%';
const decimal=x=>x.toFixed(3);
const resultLink=(path,title)=>'<a href="https://github.com/pranava0x0/surgerysi/blob/main/'+path+'">'+title+'</a>';
function resultLinks(stem,report=stem+'-eval'){
  return '<div class="refs">'+resultLink('reports/'+report+'.md','Study notes')+resultLink('data/'+stem+'_eval.csv','Results CSV')+resultLink('research/'+stem+'_eval.py','Code')+'</div>';
}
function resultPlot(label,series,format=rate,reference=null){
  const ref=reference===null?'':'<i style="left:'+100*reference+'%"></i>';
  return '<figure class="result-plot"><figcaption>'+label+'</figcaption>'+series.map(([name,value,lo,hi,control])=>
    '<div class="measure'+(control?' reference':'')+'"><div>'+name+'<b>'+format(value)+'</b></div>'+
    '<div class="rail" aria-hidden="true"><span style="width:'+100*value+'%"></span>'+ref+
    (lo==null?'':'<div style="left:'+lo*100+'%;width:'+(hi-lo)*100+'%"></div>')+'</div>'+
    (lo==null?'':'<small>95% interval &nbsp; '+format(lo)+' – '+format(hi)+'</small>')+'</div>').join('')+'</figure>';
}
function takeaway(title,explanation){
  return '<div class="result-note"><h3>'+title+'</h3><p>'+explanation+'</p></div>';
}
const cabgData='<a href="https://github.com/anhoej/qicharts2/blob/7246a1026062fa2e44b68b341538bec2e4e275c5/data/cabg.rda">CABG data</a>';
const autoData='<a href="https://arxiv.org/pdf/2208.02049#page=5">AutoLaparo study</a><a href="https://huggingface.co/datasets/KIST-HARILAB/SurgMLLMBench/tree/e1e6bb2372ab7d0fc92012c5cc1bd26d2e0b9893/SurgMLLMBench/AutoLaparo">Phase annotations</a>';
const smolModels='<a href="https://huggingface.co/mlx-community/SmolVLM-256M-Instruct-4bit/tree/69cb5195f414ceb6398c5581254673d2c6c8d0d8">SmolVLM 256M</a><a href="https://huggingface.co/mlx-community/SmolVLM-500M-Instruct-4bit/tree/462811eef5e83cee4df69ef545b31cd6adf0cc50">SmolVLM 500M</a>';
const resultEvidence={
  language:['<a href="https://huggingface.co/datasets/filbel/SurgAtlas/tree/e1c06ef9005b39c8a4e1b650cc8b3bdee0cba25b">SurgAtlas questions</a><a href="https://huggingface.co/mlx-community/Qwen2.5-0.5B-Instruct-4bit/tree/a5339a4131f135d0fdc6a5c8b5bbed2753bbe0f3">Qwen 0.5B</a><a href="https://huggingface.co/mlx-community/Qwen2.5-1.5B-Instruct-4bit/tree/8b403126fc14f14cfc99bb4cfa72ecbc129ea677">Qwen 1.5B</a>',
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/language-eval.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/language_eval.csv">Results CSV</a>'],
  cardiac:[cabgData,
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/cardiac-eval.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/cardiac_eval.csv">Results CSV</a>'],
  gyn:[autoData+'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/annotation_audit.csv">Annotation audit</a>',
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/gyn-eval.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/gyn_eval.csv">Results CSV</a>'],
  motion:[smolModels,
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/vision-eval.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/vision_eval.csv">Results CSV</a>'],
  robot:['<a href="https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/tree/cd240b2eeac221a9726246d72aa076de4182c214/Surgical/obuda">Óbuda Open-H data</a>',
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/robot-eval.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/robot_eval.csv">Results CSV</a>'],
  refresh:[autoData,
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/gyn-refresh.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/gyn_refresh.csv">Results CSV</a>'],
  shift:[cabgData,
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/cardiac-shift.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/cardiac_shift.csv">Results CSV</a>'],
  format:[smolModels,
    '<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/vision-eval.md">Methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/vision_format.csv">Results CSV</a>'],
};
function comparison(family,title,intro,chart,foot,links,extra){
  const [inputs,analysis]=resultEvidence[family];
  const cite=items=>'<div class="cite">'+items+'</div>';
  links+=cite(inputs);
  chart=chart.replace('</figure>',cite(analysis+inputs)+'</figure>');
  $('#result-body').innerHTML='<div class="readout"><div><h3>'+title+'</h3>'+intro+links+'</div><div>'+chart+'<p class="small">'+foot+'</p></div></div>';
  $('#result-extra').innerHTML=extra;
  all('#result-extra .result-note, #result-extra caption').forEach(el=>el.insertAdjacentHTML('beforeend',cite(analysis)));
}
function questionScores(key){
  const rows=resultsData.lang[key], small=rows['Qwen2.5-0.5B'], big=rows['Qwen2.5-1.5B'];
  const order=['Qwen2.5-0.5B','Qwen2.5-1.5B','Always A','Longest'];
  const bars=order.map((id,i)=>{
    const r=rows[id];
    return '<div class="order-row"><b>'+['Qwen 2.5 · 0.5B','Qwen 2.5 · 1.5B','Always choose A','Choose the longest answer'][i]+'</b>'+
    [r.original,r.rotated].map((v,j)=>'<div class="order-bar"><div class="rail"><span style="width:'+100*v+'%"></span></div><b><span class="visually-hidden">'+(j?'Rotated':'Original')+'</span> '+rate(v)+'</b></div>').join('')+'</div>';
  }).join('');
  const plot='<figure class="result-plot"><figcaption>Correct answers</figcaption><div class="result-key"><span>Original order</span><span>All four orders</span></div>'+bars+'</figure>';
  const same=rows['Always A'], diff=rows['Larger minus smaller'], length=rows['Larger minus longest'];
  const points=x=>(100*x).toFixed(1);
  const interval=r=>points(r.lower)+' to '+points(r.upper)+' points';
  const title=Math.round(same.original*small.questions)+' of '+small.questions+' answers were A.';
  const changes=[small,big].map((r,i)=>{
    const q=rows[order[i]+' choices'];
    return '<tr><th scope="row">'+(i?'1.5B':'0.5B')+'</th><td>'+rate(q.rotated)+'</td><td>'+rate(r.rotated)+'</td><td>'+Math.round(r.all_correct*r.questions)+' / '+r.questions+'</td></tr>';
  }).join('');
  comparison('language',title,'<p>We tested two sizes of the Qwen model on questions about surgical scenes without showing either model any images. The questions came from '+small.sources+' source videos in SurgAtlas.</p><p>Then we moved each option through all four positions, including the original order. Every option appeared first once.</p>',
    plot,'B means billion model parameters. Ties for the longest answer split the credit. These generated questions differ from the expert-reviewed questions in <a href="#experiments/checks">Test design</a>.',
    resultLinks('language')+'<div class="refs">'+resultLink('reports/specialty-cohorts.md','Question selection')+'</div>',
    takeaway('Changing the order reversed the ranking.', 'The smaller model led in the original order. Across all four orders, the larger model led by '+points(diff.rotated)+' percentage points. Against the longest-answer rule, its lead was '+points(length.rotated)+' points. That second gap could go either way. Its 95% interval spans '+interval(length)+'. We resampled whole source videos to keep related questions together.')+
    '<div class="detail-grid">'+takeaway('Accuracy with answer choices alone', 'With only the choices, a model can still favor the longest or most plausible answer. The last column counts questions answered correctly in all four positions.')+
    '<table><caption>Accuracy over all four orders</caption><thead><tr><th>Qwen</th><th>Choices only</th><th>With question</th><th>Right every time</th></tr></thead><tbody>'+changes+'</tbody></table></div>'+
    takeaway('A proposed test of video evidence', 'Give the same model the correct clip, a different clip from a similar point in another operation, and no clip. Keep the question and options fixed. The correct clip should beat both alternatives. These text scores alone cannot show that.'));
}
function heartScores(key){
  if(key==='shift')return shiftScores('all');
  const rows=resultsData.heart[key],death=key==='death_30d',log=rows.logistic,boost=rows.boosted_trees;
  const chart=resultPlot('Ranking score · AUROC',Object.entries({train_rate:'Same risk for everyone',age_only:'Age alone',logistic:'Logistic regression',boosted_trees:'Boosted trees'}).map(([k,n])=>{
    const r=rows[k];return [n,r.auc,k==='train_rate'?null:r.auc_lo,r.auc_hi,k==='train_rate'];
  }),decimal,.5);
  const noun=death?'deaths':'readmissions';
  const grid=['age_only','logistic','boosted_trees'].map((k,i)=>{
    const r=rows[k];
    return '<tr><th scope="row">'+['Age alone','Logistic regression','Boosted trees'][i]+'</th><td>'+r.expected_events.toFixed(1)+'</td><td>'+r.test_events+'</td></tr>';
  }).join('');
  comparison('cardiac',death?'Age alone nearly matched both models.':'Neither model beat chance on ranking.',
    '<p>We trained on 1,000 earlier bypass operations and tested on 1,158 later ones. The test records included '+log.test_events+' '+noun+' within 30 days.</p><p>Logistic regression combines age and recorded gender in one formula. Boosted trees learn a series of branching rules using the same two inputs.</p><p>These are teaching records. The source withholds the hospital name and doesn’t tell us whether a person can appear twice.</p>',
    chart,'Pick one operation with the outcome and one without. AUROC measures how often the model ranks the first higher, giving half credit for ties. The dashed line marks chance (0.500). Intervals resample entire months.',resultLinks('cardiac'),
    (death?takeaway('Uncertainty in the model comparison', 'The difference between the two models ranged from −0.061 to +0.064 in our 95% interval. With just 38 deaths, we can’t tell which model would do better on new operations.'):'')+
    '<div class="detail-grid">'+takeaway('Expected and observed '+noun, 'Adding the estimated risks gives the expected number of events. A model can rank cases well and still miss the total.')+
    '<table><caption>30-day '+noun+' · 1,158 operations</caption><thead><tr><th>Model</th><th>Expected</th><th>Observed</th></tr></thead><tbody>'+grid+'</tbody></table></div>'+
    (death?takeaway('Length of stay as a source of leakage','Giving boosted trees the eventual length of the hospital stay raised the ranking score from '+decimal(boost.auc)+' to '+decimal(rows.boosted_trees_future.auc)+'. That information would be unavailable before surgery.'):
    takeaway('Readmission estimates by recorded sex','For the 214 records marked female, logistic regression predicted about 36 readmissions and the data show 60. For the 944 marked male, it predicted about 202 and the data show 202. These counts describe this dataset. They cannot explain the difference.')));
}
function gynScores(key){
  if(key==='refresh')return refreshScores('5');
  const data=resultsData.gyn, phase=key==='phase', leak=key==='matched_frames_held_out';
  const rows=data[phase?'held_out_cases':key], label='Elapsed clock gradient boosting';
  const boosted=rows[label], major=data.held_out_cases['Majority phase'];
  const series=[['Most common phase',rows['Majority phase']||major],['Logistic regression',rows['Elapsed clock logistic regression']],['Boosted trees',boosted]];
  if(leak)series.push(['Leaked labels · invalid test',data.invalid_same_case['Nearest labeled frame']]);
  const plot=phase?resultPlot('Share of each phase recognized · boosted trees',resultsData.phases.map(r=>[r.phase+' · '+r.frames.toLocaleString('en-US')+' s',r.estimate])):
    resultPlot('Correct phase · equal weight per recording',series.map(([title,r],i)=>[title,r.estimate,r.lower,r.upper,i===0||i===3]));
  const detail={
    held_out_cases:'A hysterectomy removes the uterus. Of 28,060 labeled seconds in the test set, 263 show specimen removal. Boosted trees missed all 263.',
    phase_boundary_60s:'Only seconds within a minute of a change in the reference phase count here.',
    away_from_boundary:'Here the nearest phase change was more than a minute away.',
    clock_scaled_80pct:'We slowed the clock input by 20% without changing the reference labels.',
    clock_scaled_120pct:'We sped up the clock input by 20% without changing the reference labels.',
    phase:'The boosted model spotted most of one long step but missed every second of specimen removal. Four recordings included that label.',
    matched_frames_held_out:'We hid 5,575 labels and let a lookup copy nearby answers in the same operations. Its 99.7% shows how an invalid test can look impressive. The clock models had no access to those neighboring labels.'
  }[key];
  comparison('gyn',phase?'The model missed specimen removal.':leak?'Nearby test labels inflate the score.':rate(boosted.estimate)+' from time alone.',
    '<p>We trained two models on 14 hysterectomy recordings from AutoLaparo and tested on seven different operations at the same hospital. The models saw only the number of seconds since recording began.</p><p>Each second had one of seven labels. The models had to guess which step the surgeon was performing.</p><p>'+detail+'</p>',plot,
    phase?'Each bar pools labeled seconds for one phase. A zero means the model never picked the correct phase during those seconds.':'Intervals resample the seven operations. Thousands of seconds from one case still come from the same operation.',
    resultLinks('gyn'),
    takeaway('Testing reliance on elapsed time','The boosted clock scored 33.5% around phase changes and 51.2% farther away. Give a video model a different operation at the same elapsed time. If the answers hardly change, the score may tell us more about the schedule than the images.'));
}
function motionScores(key){
  if(key==='format')return formatScores();
  const rows=resultsData.vision[key], names=Object.keys(rows);
  const plot=resultPlot('Both clips right · 80 paired trials',names.map(k=>[k,rows[k].both/rows[k].pairs]));
  const grid=names.map(k=>{
    const r=rows[k];
    return '<tr><th scope="row">'+k.replace('SmolVLM-','')+'</th><td>'+r.correct+' / '+r.clips+'</td><td>'+r.both+' / '+r.pairs+'</td></tr>';
  }).join('');
  comparison('motion','Identifying which shape moved first',
    '<p>Neither model got both answers right in any held-out pair. Each got a quarter of the individual clips right with the frames in order.</p><p>Two shapes take turns moving. We made a second clip with the same frames in a different order, so the other shape moves first. A model scores a pair only by naming the first mover in both clips.</p><p>We arranged the frames on one sheet, read left to right across each row. SmolVLM received a picture of the sequence. A video player would present those pictures one after another.</p>',
    plot,'We held out 20 pairs and rotated the four answer choices. That gives 80 paired trials per model. The two clips have identical inputs in every control condition.',resultLinks('vision')+'<div class="refs"><a href="#experiments/checks">Try the frame slider</a></div>',
    '<div class="detail-grid">'+takeaway('Scoring both clips together', 'A model that always picks the same color could get one clip right in each pair. It would never identify the change. Independent random guesses would get both right about 6.25% of the time.')+
    '<table><caption>'+benchViews.motion[1][key]+'</caption><thead><tr><th>Model size</th><th>Clips right</th><th>Pairs right</th></tr></thead><tbody>'+grid+'</tbody></table></div>'+
    takeaway('Errors mapping colors to letters', 'Both models named four solid colors correctly. When asked for the corresponding letter, each scored only 4 out of 16. We ran another 40 pairs to test the difference. <button class="link" id="try-format">Compare letters and words</button>'));
  $('#try-format').onclick=()=>{const pick=$('#result-pick');pick.value='format';pick.onchange();pick.focus();};

}
function showResults(key){
  const view=key==='checks'||Object.hasOwn(benchViews,key)?key:'questions';
  $('#bench').hidden=view==='checks';
  $('#checks').hidden=view!=='checks';
  for(const a of all('.studies-nav a')){
    if(a.hash==='#experiments'+(view==='questions'?'':'/'+view))a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');
  }
  if(view==='checks')return;
  const [title,options]=benchViews[view],pick=$('#result-pick');
  $('#result-title').textContent=title;
  pick.innerHTML=Object.entries(options).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('');
  pick.onchange=()=>({questions:questionScores,heart:heartScores,gyn:gynScores,motion:motionScores,robot:robotScores})[view](pick.value);
  pick.onchange();
}

function robotScores(key){
  const rows=resultsData.robot[key],trees=rows.boosted_trees;
  const total=trees.test_failure+trees.test_perfect+trees.test_recovery;
  const plot=resultPlot('Ranking score · AUROC',[['Starting position','start_pose'],['Motion · logistic regression','logistic'],['Motion · boosted trees','boosted_trees']].map(([title,id])=>{
    const r=rows[id];return [title,r.auroc,r.auroc_lower,r.auroc_upper,id==='start_pose'];
  }),decimal,.5);
  const grid=[['Failed','failure'],['Recovered','recovery'],['Clean finish','perfect']].map(([n,k])=>
    '<tr><th scope="row">'+n+'</th><td>'+rows.logistic['flags_'+k]+'</td><td>'+trees['flags_'+k]+'</td><td>'+trees['test_'+k]+'</td></tr>').join('');
  comparison('robot','Boosted trees flagged '+trees.flags_failure+' of '+trees.test_failure+' failures.',
    '<p>Operators used a robot to move pegs on a practice board. We trained two models on one collection and tested on the other. They used the first '+key.split('-')[0]+' seconds of gripper movement.</p><p>Of the '+total+' attempts in this test, '+trees.test_recovery+' recovered after trouble. Boosted trees flagged '+trees.flags_recovery+' of those and '+trees.flags_perfect+' clean finishes.</p>'+
    (key.startsWith('10-')?'<p>Nine attempts in the second collection were too short for the ten-second test.</p>':''),
    plot,'The dashed line marks chance. Every interval for the motion models includes chance. The same operators may appear in both collections.',resultLinks('robot'),
    '<div class="detail-grid">'+takeaway('Alarm thresholds', 'We set each cutoff using training data, aiming to flag about one in ten successful attempts. The table shows actual flags after changing collections.')+
    '<table><caption>Flags by outcome</caption><thead><tr><th>Outcome</th><th>Logistic</th><th>Trees</th><th>Attempts</th></tr></thead><tbody>'+grid+'</tbody></table></div>'+
    takeaway('Uncertainty about warning time', 'The labels tell us how the attempt ended, but they don’t say when the peg first slipped. The movement we used might already include the mistake. We need that timing to measure advance warning.'));
}
function secondary(title,values,key,render){
  const slot=$('#result-extra');
  slot.insertAdjacentHTML('afterbegin','<div class="second-pick"><label for="detail-pick">'+title+'</label><select id="detail-pick">'+
    Object.entries(values).map(([v,n])=>'<option value="'+v+'">'+n+'</option>').join('')+'</select></div>');
  const field=$('#detail-pick');
  field.value=key;
  field.onchange=()=>{render(field.value);$('#detail-pick').focus({preventScroll:true})};
}
function refreshScores(interval){
  const rows=resultsData.refresh[interval];
  const labels=['Clock only','Keep last confirmation','Clock and last confirmation'];
  const names=['Time alone','Repeat the last phase','Time and last phase'];
  const plot=resultPlot('Correct phase between updates',labels.map((name,i)=>{
    const r=rows.all[name];return [names[i],r.estimate,r.lower,r.upper,i===1];
  }));
  const grid=labels.map((name,i)=>'<tr><th scope="row">'+names[i]+'</th><td>'+rate(rows.all[name].estimate)+'</td><td>'+rate(rows.first_minute_after_change[name].estimate)+'</td></tr>').join('');
  comparison('refresh','A confirmed step every '+interval+' minutes.',
    '<p>We gave the model the correct surgical phase at fixed intervals. It had to predict the steps between those updates. We excluded the exact moments when we gave it the answer.</p><p>The model got '+rate(rows.all[labels[2]].estimate)+' right. Simply repeating the most recent answer got '+rate(rows.all[labels[1]].estimate)+'. A real observer could be late or mistaken. This simulation assumes perfect updates.</p>',
    plot,'Mean over seven operations. Every method sees the same '+rows.all[labels[0]].seconds.toLocaleString('en-US')+' seconds for this interval. At five minutes the model’s gain over copying was 1.8 points. The 95% interval ran from −2.3 to +5.8.',
    '<div class="refs">'+resultLink('reports/gyn-refresh.md','How we simulated updates')+resultLink('data/gyn_refresh.csv','Results CSV')+'</div>',
    '<div class="detail-grid">'+takeaway('Accuracy after a phase change', 'When the last confirmed phase no longer matched the recording, the model using that hint got '+rate(rows.phase_differs_from_confirmation[labels[2]].estimate)+' right. The clock alone got '+rate(rows.phase_differs_from_confirmation[labels[0]].estimate)+'. We can only identify those moments after seeing the answers.')+
    '<table><caption>Phase accuracy</caption><thead><tr><th>Input</th><th>Overall</th><th>First minute after change</th></tr></thead><tbody>'+grid+'</tbody></table></div>');
  secondary('Simulated update interval',{'5':'5 minutes','10':'10 minutes','15':'15 minutes'},interval,refreshScores);
}
function shiftScores(cohort){
  const rows=resultsData.shift[cohort], n=rows.locked_logistic.test_events, size=rows.locked_logistic.test_n;
  const methods={locked_logistic:'Original model',updated_intercept:'Monthly adjustment',recent_rate:'Recent rate only'};
  const plot=resultPlot('Predicted and recorded readmissions',[
    ...Object.entries(methods).map(([key,name])=>[name,rows[key].expected_events/size]),
    ['Observed',n/size,null,null,true]],v=>(v*size).toFixed(1));
  const grid=Object.entries(methods).map(([key,name])=>'<tr><th scope="row">'+name+'</th><td>'+rows[key].brier.toFixed(4)+'</td></tr>').join('');
  comparison('shift',n+' readmissions in '+size.toLocaleString('en-US')+' operations.',
    '<p>Each month we adjusted the starting risk using 180 days of earlier bypass operations. We waited 30 days for their outcomes. The model kept the same weights for age and gender.</p><p>In the full cohort across both years, the adjustment moved the forecast from 238 to 250 readmissions. The recent rate alone also predicted 250. We recorded 262.</p><p>Among the 214 operations marked female, the adjusted model predicted 38 readmissions and 60 occurred.</p>',
    plot,'Bar lengths show the share of operations. Numbers show expected counts and the recorded count. These historical data cannot establish how well an update would travel to another hospital.',
    '<div class="refs">'+resultLink('reports/cardiac-shift.md','Monthly replay')+resultLink('data/cardiac_shift.csv','Results CSV')+'</div>',
    '<div class="detail-grid">'+takeaway('Error in individual risk estimates', 'The Brier score averages the squared gap between each predicted probability and the outcome, coded as zero or one. Lower is better. The monthly adjustment barely changed this score overall.')+
    '<table><caption>Brier score</caption><thead><tr><th>Method</th><th>Mean error</th></tr></thead><tbody>'+grid+'</tbody></table></div>');
  secondary('Compare records',{'all':'2013 and 2014','2013':'2013','2014':'2014',recorded_female:'Recorded female',recorded_male:'Recorded male'},cohort,shiftScores);
}

function formatScores(){
  const series=[],grid=[];
  for(const [name,modes] of Object.entries(resultsData.response)){
    for(const response of ['letter','word']){
      const r=modes[response], label=name.replace('SmolVLM-','')+' · '+response;
      series.push([label,r.correct/r.clips,null,null,response==='letter']);
      grid.push('<tr><th scope="row">'+label+'</th><td>'+r.correct+' / 80</td><td>'+r.changed+' / 40</td><td>'+r.both+' / 40</td></tr>');
    }
  }
  comparison('format','Color names and answer letters',
    '<p>Both models identified four solid colors when asked for a word. Each scored 4 out of 16 when asked for a letter.</p><p>We tried the two formats on 40 new pairs of moving shapes. Both versions showed the same pictures and the same four labeled colors in the same order. Only the answer instruction and the allowed responses changed.</p>',
    resultPlot('Correct individual clips',series,rate,.25),
    'The dashed line marks the 25% chance level. This follow-up used a new set of colors and one answer order per pair. Compare the formats within this test.',
    '<div class="refs">'+resultLink('reports/vision-eval.md','Study notes')+resultLink('data/vision_format.csv','Results CSV')+resultLink('research/vision_format.py','Code')+'</div>',
    '<div class="detail-grid">'+takeaway('Consistency across paired clips', 'Neither model got both clips right in any pair. In both response formats, the 500M model picked the same color for both clips in every pair.')+
    '<table><caption>SmolVLM by response format</caption><thead><tr><th>Model</th><th>Clips right</th><th>Changed color</th><th>Both right</th></tr></thead><tbody>'+grid.join('')+'</tbody></table></div>');
}
