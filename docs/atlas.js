'use strict';
// The graph shows one neighborhood at a time. Line widths carry no dollar meaning.
const {ids,models,funds,edges}=atlasData;
const cmrClose='https://ally-bridge.com/news/cmr-surgical-confirms-completion-of-strategic-alliance-with-stryker/';
function org(id){return orgs[ids.indexOf(id)]}
function orgName(id){return esc(org(id)[0].split(' (historical')[0])}
function orgLink(id){return '<a href="#organizations/'+id+'">'+orgName(id)+'</a>'}
function modelButton(id){
  return '<button class="model" data-model="'+id+'">'+esc(models[id].name)+'</button>';
}
function orgNode(id,label,sources){
  return '<div class="neighbor"><a href="#organizations/'+id+'"><small>'+esc(label)+'</small>'+orgName(id)+'</a><div class="refs">'+refs(sources)+'</div></div>';
}
function wires(){
  const net=$('#network');
  if(!net.offsetWidth || matchMedia('(max-width:740px)').matches) return;
  const hub=net.querySelector('.hub').getBoundingClientRect();
  const rect=net.getBoundingClientRect();
  net.querySelector('svg').innerHTML=all('#network .neighbor').map(node=>{
    const box=node.getBoundingClientRect(), left=box.left<hub.left;
    const x=(left?box.right:box.left)-rect.left, y=box.top+box.height/2-rect.top;
    const u=(left?hub.left:hub.right)-rect.left, v=hub.top+hub.height/2-rect.top, middle=(x+u)/2;
    return '<path d="M'+x+' '+y+' C'+middle+' '+y+' '+middle+' '+v+' '+u+' '+v+'"/>';
  }).join('');
}
function network(id){
  const pick=$('#org-pick');
  if(!pick.options.length){
    pick.innerHTML=[...ids].sort((a,b)=>org(a)[0].localeCompare(org(b)[0])).map(i=>'<option value="'+i+'">'+orgName(i)+'</option>').join('');
    pick.onchange=()=>location.hash='organizations/'+pick.value;
    new ResizeObserver(wires).observe($('#network'));
  }
  pick.value=id;
  const left=[],right=[];
  for(const [a,b,rel,links] of edges){
    if(a!==id && b!==id)continue;
    const f=funds[rel],other=a===id?b:a;
    if(f){
      const type=rel==='F002'?'Strategic alliance':rel==='F004'?'Financing group':f.parent==='F019'?'Up to $'+f.amount/1e6+'M':f.parent?'Part of a round':f.amount?'Financing':rel==='F020'?'Investment':'Research support';
      const direction=a===id?'Recipient':'Backer';
      const year=f.date?f.date.slice(0,4):f.parent==='F019'?'2026':'';
      left.push(orgNode(other,direction+' · '+type+(year?' · '+year:''),links));
    }else right.push(orgNode(other,rel,links));
  }
  for(const [key,m] of Object.entries(models)){
    if(m.groups.includes(id))right.unshift('<div class="neighbor"><small>'+esc(m.task)+' · '+esc(m.kind)+'</small>'+modelButton(key)+'</div>');
  }
  const [,type,,role,project,links]=org(id);
  const events=Object.keys(funds).filter(key=>funds[key].org===id && fundingGroup(key));
  const group=(name,nodes)=>'<div class="cluster">'+(nodes.length?'<b>'+name+'</b>'+nodes.join(''):'')+'</div>';
  $('#network').innerHTML='<svg aria-hidden="true"></svg>'+group('Funding links',left)+
    '<div class="hub"><small>'+esc(id==='I028'?'University & health system':type)+'</small><h3>'+orgName(id)+'</h3><p>'+esc(role)+'</p>'+
    (project?'<p>'+esc(project)+'</p>':'')+'<div class="refs">'+refs(links)+'</div>'+
    (['I004','I005'].includes(id)?'<a class="cashlink" href="'+cmrClose+'">December alliance update ↗</a>':'')+
    (events.length?'<a class="cashlink" href="#funding/'+events[0]+'">View funding ↗</a>':'')+
    (!left.length&&!right.length?'<p>No further connections recorded.</p>':'')+'</div>'+group('Projects & partners',right);
  wires();
}
function matrix(){
  const kinds={'Software':'Development tools','Recordings':'Past cases & video','Simulation':'Simulation','Lab':'Bench & animal tests','People':'Studies with people','Clinical tools':'Clinical tools'};
  const task=$('#task').value;
  $('#matrix').innerHTML=Object.entries(kinds).map(([kind,title])=>{
    const list=Object.keys(models).filter(i=>models[i].kind===kind&&(!task||models[i].task===task));
    return list.length?'<div class="band"><div style="--share:'+list.length/Object.values(models).filter(m=>!task||m.task===task).length*100+'%"><b>'+title+'</b> · '+list.length+'</div><div>'+list.map(modelButton).join('')+'</div></div>':'';
  }).join('');
}
document.addEventListener('click',e=>{
  const btn=e.target.closest('[data-model]');
  if(!btn)return;
  const m=models[btn.dataset.model];
  showDialog('<h2 id="dialog-title">'+esc(m.name)+'</h2><p class="small">'+esc(m.task)+' · '+esc(m.kind)+'</p><p>'+esc(m.goal)+'</p><p>'+esc(m.limit)+'</p>'+
    (m.groups.length?'<div class="suggest">Related organizations '+m.groups.map(orgLink).join('')+'</div>':'')+
    '<div class="refs">'+refs(m.refs)+(btn.dataset.model==='M001'?runTable:'')+'</div>');
});
const chartGroups={
  robots:{note:'Each bar shows one funding round in US dollars. Several investors can share a round.',items:{
    F012:'Series G · Dexter',F003:'Series D · Symani',F011:'Series B · eye surgery',F010:'Series D · then called Memic',F001:'Venture round · Maestro',F009:'Series C extension · MIRA'}},
  air:{note:'ARPA-H announced up to $175.3M over five years. The seven project ceilings total $183.5M. These limits do not measure spending. The sources leave the $8.2M difference unexplained. Payments depend on milestones.',items:{
    F026:'ARIES',F027:'A-RISE',F028:'Magnetic robots',F029:'Soft growing robot',F030:'TAIR testing platform',F031:'M3bot',F032:'FLEX-AIR'}},
  video:{note:'Selected rounds for operating room software and virtual training. Caresyntax announced $80M in equity and up to $100M in credit. The bar shows equity only. The amount drawn on the credit line is unconfirmed.',items:{
    F004:'Equity commitment',F006:'Series C',F013:'Series C',F008:'Series A extension',F014:'Series B',F018:'Series A'}}
};
for(const d of atlasData.deals){
  chartGroups[d.group].items[d.key]=d.round;
  funds[d.key]={extra:d,amount:Number(d.usd),names:[d.participant],date:d.announced,refs:[]};
}
function fundingGroup(id){return Object.keys(chartGroups).find(k=>Object.prototype.hasOwnProperty.call(chartGroups[k].items,id))}
function money(focus){
  const select=$('#capital'), key=fundingGroup(focus)||select.value, group=chartGroups[key];
  select.value=key;
  const keys=Object.keys(group.items).sort((a,b)=>funds[b].amount-funds[a].amount);
  const max=funds[keys[0]].amount;
  const rows=keys.map(k=>{
    const f=funds[k], year=f.date.slice(0,4)||'2026', d=f.extra;
    const name=d?esc(d.recipient):orgName(f.org);
    const source=d?'<a href="'+esc(d.source)+'">Funding announcement for '+name+'</a>':'';
    const part=k==='F003'?'The €17M co-investment is part of this round.':k==='F006'?'The $12.5M British Patient Capital contribution is part of this round.':k==='F012'?'Johnson &amp; Johnson announced a separate investment in 2026 without disclosing its size.':'';
    const links=[...new Set([...f.refs,...(k==='F012'?funds.F020.refs:[]),...(k==='F006'?funds.F007.refs:[])])];
    return '<div class="award"><details '+(k===focus?'open':'')+'><summary><span>'+name+'<small>'+year+' · '+group.items[k]+'</small></span>'+
      '<i style="--bar:'+f.amount/max*100+'%"></i><b>'+(key==='air'?'≤ ':'')+'$'+f.amount/1e6+'M</b></summary>'+
      '<p>'+esc(d?d.purpose:org(f.org)[3])+' '+part+'</p><p>Named in the announcement · '+esc(f.names.join(', '))+'</p>'+(d?'<div class="refs"><a href="'+esc(d.source)+'">Announcement and participants</a></div>':'<div class="suggest">'+orgLink(f.org)+'</div>')+ (links.length>f.refs.length?'<div class="refs">'+refs(links.slice(f.refs.length))+'</div>':'')+'</details>'+
      '<div class="cite">'+(source||refs(f.refs))+'</div></div>';
  }).join('');
  const terms=key==='air'?refs(['S091'])+'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/frontier.md#funding-discrepancy">Reconciliation of seven awards</a>':
    key==='video'?refs(['E004'])+'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/ecosystem.md">Financing breakdown</a>':'';
  $('#money').innerHTML='<p class="small">'+group.note+'</p>'+
    (terms?'<div class="cite">'+terms+'</div>':'')+'<div class="rounds">'+rows+'</div>'+
    (key==='robots'?'<div class="deal"><h3>Strategic investments</h3><p>Medtronic reported paying about <b>$650M</b> for its investment in Cornerstone Robotics. The earlier announcement put it at about $700M. The filing doesn’t explain the difference.</p><div class="refs"><a href="https://www.sec.gov/Archives/edgar/data/1613103/000162828026076741/R14.htm">Medtronic filing</a><a href="https://www.sec.gov/Archives/edgar/data/1613103/000162828026060473/R27.htm">Earlier estimate</a></div><p>Stryker agreed to invest about <b>$400M</b> in CMR Surgical. CMR confirmed in December that the alliance had taken effect. Stryker holds an option to buy the remaining shares.</p><div class="refs">'+refs(['E002'])+'<a href="https://www.sec.gov/Archives/edgar/data/310764/000031076426000061/syk-20260930.htm">Stryker filing</a><a href="'+cmrClose+'">Closing update</a></div></div>':'')+
    '<a class="next" href="https://github.com/pranava0x0/surgerysi/blob/main/reports/robotics-investment.md">More deals and sources '+arrow+'</a>';
}
function showAtlas(view,key){
  for(const a of all('.subnav a')){
    if(a.hash==='#'+view)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');
  }
  for(const part of ['connections','models','funding','directory']){
    $('#'+part).hidden=part==='connections'?view!=='organizations':part==='directory'?!['organizations','directory'].includes(view):part!==view;
  }
  if(view==='organizations')network(ids.includes(key)?key:'I028');
  if(view==='models'){showPathway(key);$('#task').onchange=matrix;matrix()}
  if(view==='funding'){$('#capital').onchange=()=>money();money(key)}
}

function showChecks(){
  function scale(label,n,total){
    return '<div>'+label+'<b>'+n+' / '+total+'</b><i style="--bar:'+n/total*100+'%"></i></div>';
  }
  const choice=$('#choices'), split=$('#robot-split'), fold=$('#fold');
  function answer(){
    const q=atlasData.choices[choice.value], rotated=$('#rotate button:last-child').getAttribute('aria-pressed')==='true';
    const total=q.mcq*(rotated?4:1);
    $('#choice-bars').innerHTML='<p>Correct answers by position</p>'+[...'ABCD'].map(letter=>scale(letter,rotated?q.mcq:q[letter],total)).join('')+
      '<p>Always pick A · <b>'+(rotated?25:(100*q.A/total).toFixed(1))+'%</b><br>Pick the longest · <b>'+q.longest_pct+'%</b></p><p>'+(rotated?'Each question appears four times, once with each answer in first place. ':'')+'Ties for longest split the credit equally.</p>';
  }
  all('#rotate button').forEach(btn=>btn.onclick=()=>{press(btn);answer()});
  choice.onchange=answer;
  split.onchange=()=>{
    const counts=atlasData.robots[split.value], total=counts.reduce((a,b)=>a+b);
    $('#robot-bars').innerHTML=['Clean finishes','Recoveries','Failures'].map((name,i)=>scale(name,counts[i],total)).join('')+
      '<p>'+({test:'With zero failures, the fraction of failures caught is undefined.',outside:'This group alone can’t tell us how often an alarm goes off unnecessarily.',all:'These counts describe the recordings in the collection. They cannot tell us how often robots fail in practice.'})[split.value]+'</p>';
  };
  fold.onchange=()=>{
    const k=+fold.value, rows=atlasData.slots;
    const [n,a,b]=k?rows[k-1]:rows.reduce((s,r)=>r.map((v,i)=>v+s[i]),[0,0,0]);
    $('#slot-bars').innerHTML=scale('After exclusions',a,n)+scale('After swaps',b,n)+'<p><b>'+ (b-a)+' slots recovered.</b> '+(n-b)+' still conflict with a test. A slot means one recording in one round.</p>';
  };
  answer();split.onchange();fold.onchange();
}

// An illustrated pair with identical endpoints. The full research harness
// randomizes color, position and shape, and includes four answer choices.
function pairedDemo(){
  const slider=$('#pair-frame');
  const offsets=[0,3,6,9,12,9,6,3,0,3,6,9,12,9,6,3,0];
  const mixed=[0,9,4,1,16,13,5,8,12,6,7,14,15,3,10,11,2];
  function draw(){
    const step=Number(slider.value), mode=$('#pair-order').value;
    const n=mode==='shuffled'?mixed[step]:step;
    const first=offsets[n<=8?n:0],second=offsets[n>8?n:0];
    $('#pair-position').textContent=(step+1)+' / 17';
    $('#pair-panels').innerHTML=['A','B'].map((letter,i)=>{
      const swap=i===1&&mode!=='shuffled';
      const blue=swap?second:first, gold=swap?first:second;
      return '<div><b>Clip '+letter+'</b><svg role="img" aria-label="'+(blue?'Blue square raised':gold?'Gold circle raised':'Both shapes at rest')+'" viewBox="0 0 104 56">'+
      '<path d="M8 44H96" stroke="#8492ad" stroke-width=".6"/><rect x="15" y="'+(32-blue)+'" width="12" height="12" fill="#558bff"/>'+
      '<circle cx="42" cy="'+(38-gold)+'" r="6" fill="#fbbb35"/><path fill="#2ec2a9" d="M63 31l7 7-7 7-7-7z"/><path fill="#e96084" d="M83 31l7 13H76z"/></svg></div>';
    }).join('');
    $('#pair-note').textContent=mode==='shuffled'?'Both clips now show the same sequence. The original answers still differ.':
      step===0||step===16?'Both clips look identical here. Step through the middle frames.':
      step===8?'Both shapes have returned to the starting line.':
      step<8?'The blue square moves first in A. The gold circle moves first in B.':'Now the other shape moves in each clip.';
  }
  slider.oninput=draw;
  $('#pair-order').onchange=draw;
  draw();
}

// Read down a column across tasks, or open one study to inspect its full evidence chain.
const stages = ['Pretraining','Task training','Validation','Return and abstention'];
const pathwayEvidence={
  pulse:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/pulse-evidence.md">BE2 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/pulse-evidence-receipt.json">Results</a>',
  bilateral:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/bilateral-events.md">BE1 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/bilateral-events-receipt.json">Results</a>',
  annular:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/annular-points.md">AP1 analysis</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/annular-points-receipt.json">Results</a>',
  margin:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-margin.md">PE7 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-margin-receipt.json">Results</a>',
  radius:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-radius.md">PE6 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-radius-receipt.json">Results</a>',
  appearance:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-appearance.md">PE5 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-appearance-receipt.json">Results</a>',
  phantom:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-duration.md">PE4 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/phantom-duration-receipt.json">Results</a>',
  endpoint:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/porcine-endpoint.md">PE1 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/porcine-endpoint-receipt.json">Results</a>',
  proxy:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/cardiac-gyn-evidence-expansion.md">Video overlap review</a>',
  drift:'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/porcine-drift.md">PE2 methods</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/porcine-replication.md">PE3 replication</a><a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/porcine-replication-receipt.json">Results</a>'
};
const pathways = {
  pulse:['Optical pulse detection', 'BE2 · Optical simulation · No learned model',['S173','S174'],
    'No training. The clinical studies motivate the question of visible evidence. All test pixels came from a simulation.',
    'One rule keeps the earlier brightness cutoff. Two rules use thresholds selected on 16 separate development layouts. The matched control is visible only to the scorer.',
    'Local contrast reduced false calls from 119/120 to 23/120 motion-only clips. It recovered 81/120 full pulses under the strict rule. All three detectors missed the combined targets.',
    'A silent rule avoids false alarms but can miss faint signals. Local contrast recovered only 1/120 weak pulses. Fully masked clips had identical pixels to their no-pulse controls.'],
  bilateral:['Port identification','BE1 · Simulated signals · No learned model',['S173','S174','S175'],
    'No pretraining. Zhao measured clinician detection of bilateral jets. Barba studied postoperative outcomes. Neither study supplied these simulated signals.',
    'A shared intensity threshold came from 12 development layouts. Only the initial port mapping and pixels reached the four rules.',
    'Guard made 3/144 false bilateral calls on repeated-source clips. All three came from the obscured subset, giving 3/48 overall there and 3/22 among answered clips. Clear two-source recall was 48/48.',
    'When the turn was hidden, Guard abstained every time. Track could get credit for a highlight even when the simulated pulse was invisible.'],
  annular:['Mitral suture points','Sharan et al. · M042 · AdaptOR',['S170','S171','S172'],
    'Sharan’s team tested separate operative and simulator configurations. These scores cannot isolate a benefit from pretraining.',
    'A U-Net learned one heatmap for all suture points. Wider target peaks made close points harder to separate. AdaptOR counts left and right frames separately and removes their pairing links.',
    'Point F1 was 0.4798 in fourfold validation on 2,376 operative images and 0.7734 in fivefold validation on 2,708 simulator images. On an additional operative test the team reported 0.4290.',
    'Frame-level matches cannot show that the same point returns. AdaptOR lists CC BY-NC-SA and requires approval. Group by case or session before splitting.'],

  valve:['Mitral valve','Stereo endoscopy · M038',['S161'],
    'Mellert and colleagues started from S2M2-S, a pretrained stereo network.',
    'Experts outlined tools and valve leaflets. A larger model supplied depth-related disparity labels. The team trained the segmentation head first, then updated the whole network.',
    'Adding tool classification raised average Dice from 0.792 to 0.805 but lowered posterior leaflet Dice from 0.688 to 0.645. Only three patients were in the test set.',
    'Stereo estimates of occlusion compare two views at one time. They cannot verify which leaflet returns after a gap.'],
  heart:['Congenital heart','Overhead video · M036',['S141','S142'],
    'The team adapted SAM 2, an existing segmentation model. The linked deposit has no verified map to the paper’s training cases.',
    'An engineer propagated masks and corrected them with clinical input. The detector learned from selected masks. Shared reference errors can affect both systems.',
    'Six test clips came from just three operations. Report outcomes by case and separate runs with manual resets.',
    'Obtain independent visibility and identity labels. A detector confidence cutoff alone cannot tell us how often a confident return is wrong.'],
  lung:['Thoracic VATS','Lobectomy · M040',['S144'],
    'LungSurg learned to reconstruct surgical images with up to 75% hidden at random.',
    'For outlines, Mask R-CNN used a ResNet-50 encoder held fixed for 20 epochs, then updated throughout. A separate phase network combined MobileNetV3 with a bidirectional LSTM.',
    'Across three external centers, pulmonary artery average precision at an overlap threshold of 0.5 was 0.607 on the left and 0.615 on the right.',
    'An artery label does not identify a particular branch. Test phase predictions with future observations withheld before claiming live performance.'],
  pelvis:['Prolapse repair','URPS · Sacrocolpopexy · M041',['S150','S163'],
    'Zhang and colleagues started with a video network trained on gallbladder operations. Its new task was recognizing phases of sacrocolpopexy.',
    'They fine-tuned the 3D convolutional network and compared sequence models including LSTMs and Transformers.',
    'Seven folds used 14 complete successful cases from one surgeon. Frame accuracy can favor a different model than event order. Report omissions and fragmented phases.',
    'A separate 15-patient fluorescence study concerns visibility. Neither phase timing nor fluorescence alone identifies the same nerve after an obstruction.'],
  proxy:['Hysterectomy','Camera proxy · SurgMotion v5 preprint · M037',['S160','S026','S153'],
    'SurgMotion learned from 3,658 hours across 50 sources. It predicted hidden features, weighted motion, matched relationships across space and time and discouraged uniform features.',
    'The backbone stayed fixed. Researchers trained 16 attention probes with different settings and reported the best result. This adapts a readout without updating the encoder.',
    'AutoLaparo phase accuracy was 86.37% and F1 was 78.73%. The pretraining table lists 25 videos. The project lists 21. Resolve case overlap and how the best head was chosen.',
    'Hysterectomy phase labels cannot establish recovery of a pelvic landmark in prolapse or continence surgery.'],
  tissue:['Tissue tracking','SurgT and simulation · M039',['S162'],
    'The tracker combines optical flow and camera localization with a self-supervised encoder that learns to match tissue patches.',
    'A contrastive objective separates matching and competing templates. The tracker searches over several keyframes after losing the patch.',
    'On SurgT the tracker beat CoTracker3 on box overlap (0.721 vs 0.715), yet had larger center error (1.09% vs 0.64% of the frame diagonal). Long gaps were mainly synthetic.',
    'The similarity cutoff of 0.7 is a decision rule. To measure reliability, count alarms during absence and wrong identities on the first accepted return.'],
  margin:['Competing matches','PE7 · Simulated optical phantom · No learned model',[],
    'The starting template and subsequent pixels supply the evidence. Two substitutes can resemble the target or have distinct patterns. We change their distance and background motion separately.',
    'All four cutoffs use the same 32 development layouts. The margin and temporal rules can withhold the hybrid candidate. Neither can change which position won.',
    'With nearby look-alikes, Temporal reduced mistaken locations from 60.6% to 25.5% of visible samples. It also withheld more correct locations. Neither new rule passed the prespecified test.',
    'A wrong match can move consistently. Check both the first call after the shutter opens and whether the tracker ever returns to the correct position.'],
  radius:['Inside the search radius','PE6 · Simulated optical phantom · No learned model',[],
    'A target and a similar patch move over a textured background. Both keep their appearance. Fractional shifts change how their edges and patterns land on the image grid.',
    'Global tracking follows image motion. Local matching checks the entire image. The hybrid searches for the original texture near the global estimate. We calibrate each cutoff on the same 32 development layouts.',
    'The hybrid passed all criteria only with a distant look-alike and an aligned background. With the look-alike nearby it reported a position in 330 of 448 hidden samples, even without a background shift.',
    'A rule can follow a convincing substitute while the target is absent. Check false reports behind the shutter and after departure separately, then test the first call after return.'],
  appearance:['Texture tracking', 'PE5 · Simulated textures · No learned model',[],
    'The reader sees the starting location and pixels. It keeps a 15 × 15 patch from the first image. The simulator separately supplies the coordinates and visibility used for scoring.',
    'Global registration checks agreement between two motion estimates. Local matching searches the whole image for the starting texture. The hybrid searches near the direct motion estimate.',
    'The hybrid withheld every call during absence, but answered only 72.6% of visible samples. The simulator kept the look-alike outside the search radius. A changing target rarely triggered a prompt return.',
    'Withholding a location can reduce false calls while leaving visible targets unanswered. Check both, then ask how often the first answer after a shutter opens is close to the target.'],
  phantom:['Tracking duration', 'PE4 · Simulated optical phantom · No model',[],
    'A textured patch moves independently across a moving background. Simulator coordinates supply its position and visibility. The reader gets only the starting point and image intensities.',
    'Using 32 development layouts, we set a common cutoff or separate short and long cutoffs. The two rules each accepted 48 of 64 endpoints. No model weights changed.',
    'Matching cutoffs by duration raised long-clip coverage by 17.19 percentage points. On short clips coverage fell from 64 to 50 of 64. The matched rule failed both visibility tests.',
    'A tracker can follow background motion despite losing the patch. Test false calls during occlusion and departure separately. A call after reopening does not confirm identity.'],
  drift:['Accumulated tracking error','PE2 + PE3 · Porcine video · Three sessions',['S168','S169'],
    'We used three left-camera clips from the 2024 STIR challenge. This separate release shares the earlier study’s data family. No training or animal-level independence claim.',
    'Starting at the pooled mask center, add global shifts every five frames and include the last frame. Compare with one direct shift and with holding still.',
    'In session 04 the five-frame chain missed by 81.32 px versus 371.50 px for one shift. In session 11 it missed by 175.74 px versus 132.65 px. The advantage failed to replicate.',
    'A sharp peak can still give the wrong shift. Neither visibility nor recovery of a particular landmark can be scored here. These clips provide no heart or pelvic surgery validation.'],
  endpoint:['Porcine endpoints','PE1 · Real camera, nonhuman · No learned model',['S166','S167'],
    'No pretraining. We used three short white-light clips from separate porcine sessions. Infrared masks mark the beginning and end only.',
    'No fitting. Start at the center of all marked pixels. Compare staying there with shifting by the global movement estimated from the first and last images.',
    'On two test clips the shift reduced center error from 31.63 to 16.41 pixels in one and tied at 5.92 pixels in the other. One additional clip was reserved for development.',
    'We never matched individual points. A center can stay fixed while points trade places. The labels cannot score visibility between endpoints, wrong identities or time to return.']
};
function showPathway(key){
  $('#pulse').hidden = key!=='pulse';
  if(key==='pulse') showPulse();
  $('#bilateral').hidden = key!=='bilateral';
  if(key==='bilateral') showBilateral();
  $('#annular').hidden = key!=='annular';
  if(key==='annular') showAnnular();
  $('#margin').hidden = key!=='margin';
  if(key==='margin') showMargin();
  $('#radius').hidden = key!=='radius';
  if(key==='radius') showRadius();
  $('#appearance').hidden = key!=='appearance';
  if(key==='appearance') showAppearance();
  $('#phantom').hidden = key!=='phantom';
  if(key==='phantom') showPhantom();
  $('#drift').hidden = key!=='drift';
  if(key==='drift') showDrift();
  const selected = Object.hasOwn(pathways,key);
  const pick = $('#stage-pick');
  $('#path-title').textContent = selected ? pathways[key][0] : 'Model training and validation';
  $('#path-intro').hidden = selected;
  pick.parentElement.hidden = selected;
  $('#path-back').hidden = !selected;
  function display(){
    const i = Number(pick.value);
    const items = selected ? [[key,pathways[key]]] : Object.entries(pathways);
    $('#path-rows').innerHTML = items.map(([slug,[task,kind,links,...body]])=>{
      const title = selected ? esc(task) : '<a href="#models/'+slug+'">'+esc(task)+' ↗</a>';
      const content = selected ? stages.map((label,k)=>'<dt>'+label+'</dt><dd>'+esc(body[k])+'</dd>').join('')
        : '<dt>'+title+'</dt><dd>'+esc(body[i])+'</dd>';
      const earlier = {margin:'radius',radius:'appearance',appearance:'phantom',phantom:'drift'}[slug];
      const source = (pathwayEvidence[slug]||'')+refs(links)+(earlier ? '<a href="#models/'+earlier+'">'+esc(pathways[earlier][0])+'</a>' : '');
      return '<section><div><span>'+esc(kind)+'</span></div><dl>'+content+
        '</dl><div class="refs">'+source+'</div></section>';
    }).join('');
  }
  pick.onchange = display;
  display();
}

function showDrift(){
  const clip = $('#drift-clip');
  const slider = $('#drift-frame');
  const buttons = document.querySelectorAll('.drift-pair button');
  for(const button of buttons) button.onclick = ()=>{
    clip.value = button.dataset.clip;
    draw();
  };
  function draw(){
    const {samples,gap,errors,breach} = atlasData.drift[clip.value];
    const labels = ['Hold still','One shift','Every 5 frames','Order control'];
    if(breach!==null) labels.splice(3,0,'Every 10 frames');
    for(const button of buttons) button.setAttribute('aria-pressed',String(clip.value===button.dataset.clip));
    for(const id of ['#drift-breach','#drift-guard','#drift-outside']) $(id).hidden = breach===null;
    const max = Math.max(...gap);
    const scale = max<=20 ? 20 : Math.ceil(max/100)*100;
    const last = samples.length-1;
    const x = i=>6+588*i/last;
    $('#drift-scale').textContent = 'Scale 0–'+scale+' px';
    $('#drift polyline').setAttribute('points',gap.map((g,i)=>x(i)+','+(130-124*g/scale)).join(' '));
    function select(){
      const i = Number(slider.value);
      const text = 'Frame '+samples[i]+' · '+gap[i].toFixed(2)+' px apart';
      $('#drift-gap').textContent = text;
      slider.setAttribute('aria-valuetext',text);
      for(const attr of ['x1','x2']) $('#drift line').setAttribute(attr,x(i));
    }
    slider.max = last;
    slider.value = last;
    slider.oninput = select;
    function jump(i){
      slider.value = i;
      select();
      slider.focus({preventScroll:true});
    }
    $('#drift-peak').onclick = ()=>jump(gap.indexOf(max));
    $('#drift-breach').onclick = ()=>jump(samples.indexOf(breach));
    select();
    $('#drift-errors').innerHTML = errors.map((e,i)=>
      '<div><span>'+labels[i]+'</span><i aria-hidden="true" style="width:'+100*e/Math.max(...errors)+
      '%"></i><strong>'+e.toFixed(2)+' px</strong></div>').join('');
  }
  clip.value = '11';
  clip.onchange = draw;
  draw();
}

function showPhantom(){
  const length = $('#ph-length');
  const policy = $('#ph-policy');
  function draw(){
    const data = atlasData.phantom[length.value];
    function bar(rule,label,key){
      const [calls,total,error] = data[rule][key];
      const pct = 100*calls/total;
      const note = key!=='open' ? '' : error===null ? ' · No accepted error' :
        ' · '+error.toFixed(2)+' px mean error';
      return '<div class="ph-row"><span>'+esc(label)+'</span><strong>'+calls+'/'+total+
        ' ('+pct.toFixed(1)+'%)'+note+'</strong><div aria-hidden="true"><i style="width:'+pct+'%"></i></div></div>';
    }
    const groups = [['open','Open endpoints answered'],['hidden','False calls behind shutter'],['out','False calls after departure']];
    $('#ph-output').innerHTML = groups.map(([key,title])=>
      '<div class="ph-group"><h4>'+title+'</h4>'+bar('matched','Duration-matched',key)+
      bar(policy.value,policy.selectedOptions[0].textContent,key)+'</div>').join('');
  }
  length.value = '528';
  policy.value = 'pool';
  length.onchange = policy.onchange = draw;
  draw();
}

function showAppearance(){
  const texture = $('#ap-texture'), decoy = $('#ap-decoy'), allConditions = $('#ap-all');
  const titles = {guarded:'Global agreement',local:'Local template',hybrid:'Hybrid search'};
  function draw(){
    const pooled = allConditions.checked;
    texture.disabled = decoy.disabled = pooled;
    const key = pooled ? 'all' : texture.value+'-'+decoy.value;
    const data = atlasData.appearance[key];
    function fraction([calls,total]){
      return calls+'/'+total+' ('+(100*calls/total).toFixed(1)+'%)';
    }
    function bar(title, pair){
      const rate = pair[0]/pair[1];
      return '<dt>'+title+'</dt><dd>'+fraction(pair)+'<div aria-hidden="true"><i style="width:'+
        100*rate+'%"></i></div><span>'+(rate<=.10?'Within ceiling':'Above ceiling')+'</span></dd>';
    }
    const label = pooled ? 'All four conditions' :
      texture.selectedOptions[0].textContent+' target · '+decoy.selectedOptions[0].textContent+' distractor';
    $('#ap-output').innerHTML = '<h4>'+esc(label)+'</h4>'+Object.entries(titles).map(([rule,title])=>{
      const {visible,hidden,out,prompt,decoy} = data[rule];
      const error = visible[2]===null ? 'Undefined' : visible[2].toFixed(2)+' px';
      return '<section><h5>'+title+'</h5><dl>'+bar('Behind shutter',hidden)+bar('After departure',out)+
        '<dt>Visible calls</dt><dd>'+fraction(visible)+'</dd><dt>Mean visible error</dt><dd>'+error+
        '</dd><dt>Visible calls near distractor</dt><dd>'+decoy+' of '+visible[0]+
        '</dd><dt>Prompt return</dt><dd>'+fraction(prompt)+'</dd></dl></section>';
    }).join('');
  }
  texture.value = 'change';
  decoy.value = 'copy';
  allConditions.checked = false;
  texture.onchange = decoy.onchange = allConditions.onchange = draw;
  draw();
}

function showRadius(){
  const distance = $('#ra-distance'), bias = $('#ra-bias');
  const titles = ['Hybrid','Local','Global guard'];
  function percent([calls,n]){
    return (calls*100/n).toFixed(1)+'%';
  }
  function draw(){
    const near = distance.value==='near', shifted = bias.value==='biased';
    const data = atlasData.radius[distance.value+'-'+bias.value];
    $('#ra-center').setAttribute('transform',shifted?'translate(-44 0)':'translate(0 0)');
    $('#ra-copy').setAttribute('x',near?139:39);
    const metrics = [
      ['hidden','False calls behind shutter'],['out','False calls after departure'],
      ['open','Open samples near look-alike'],['visible','Visible samples answered'],
      ['decoy','Visible calls near look-alike'],['error','Mean visible error'],['prompt','Prompt returns']
    ];
    const heading = (near?'Near':'Far')+' · '+(shifted?'Shifted background':'Aligned background');
    $('#ra-output').innerHTML = '<h4>'+heading+'</h4><p>The look-alike was inside the measured search radius at '+
      data.inside+' of '+data.total+' samples. The target was inside at '+data.target+' of '+
      data.visible+' visible samples. The false-call ceiling is 10% for each type of absence.</p>'+
      metrics.map(([key,label])=>'<section><h5>'+label+'</h5><div>'+
        ['hybrid','local','guarded'].map((name,i)=>{
          const value = data[name][key];
          const above = ['hidden','out'].includes(key) && value[0]>.1*value[1];
          const detail = key==='error' ? value.toFixed(2)+' px' :
            percent(value)+'<small>'+value.join('/')+(above?' · Above limit':'')+'</small>';
          return '<div'+(above?' class="ra-over"':'')+'><span>'+titles[i]+'</span><strong>'+detail+'</strong></div>';
        }).join('')+'</div></section>').join('');
  }
  distance.value = 'near';
  bias.value = 'aligned';
  distance.onchange = bias.onchange = draw;
  draw();
}

function showMargin(){
  const scene = $('#mg-scene'), metric = $('#mg-metric');
  const names = {local:'Local', hybrid:'Hybrid', margin:'Margin', temporal:'Temporal'};
  const notes = {
    substitute:'Calls near either substitute per visible sample. Lower is better.',
    visible:'Share of visible samples with a reported position. A call may be wrong.',
    correct:'Calls near the true target per visible sample. Higher is better.',
    error:'Mean distance to the target on answered visible samples only. Bars rescale for each condition.',
    hidden:'Any position reported while the shutter hides the target. The limit is 10%.',
    out:'Any position reported after the target center exits the image. The limit is 10%.',
    prompt:'The first call must be correct within two samples after reopening. The target is 70%.',
    eventual:'Episodes with any correct call after reopening, even after an earlier mistake.'
  };
  function draw(){
    const group = atlasData.margin[scene.value], key = metric.value;
    const max = key==='error' ? Math.max(1,...Object.values(group).map(r=>r.error)) : 1;
    const bars = Object.entries(names).map(([rule,label])=>{
      const value = group[rule][key];
      const size = key==='error' ? value/max : value[0]/value[1];
      const text = key==='error' ? (value===null?'Undefined':value.toFixed(2)+' px') :
        (size*100).toFixed(1)+'% <small>'+value.join('/')+'</small>';
      return '<div class="mg-row"><span>'+label+'</span><div aria-hidden="true"><i style="width:'+
        100*size+'%"></i></div><strong>'+text+'</strong></div>';
    }).join('');
    const paired = group.temporal.changes[key];
    const events = {visible:'visible calls',correct:'correct calls',substitute:'mistaken locations',
      hidden:'false calls',out:'false calls',prompt:'prompt returns'};
    const extra = paired ? '<p class="mg-paired">Hybrid alone recorded <b>'+paired[0]+
      '</b> '+events[key]+'. Temporal alone recorded <b>'+paired[1]+
      '</b>. These counts exclude events shared by both rules.</p>' : '';
    $('#mg-output').innerHTML = '<p>'+notes[key]+'</p>'+bars+extra;
  }
  scene.value='primary';
  metric.value='substitute';
  scene.onchange=metric.onchange=draw;
  draw();
}

function showAnnular(){
  const measure = $('#ap-measure'), light = $('#ap-light'), cover = $('#ap-cover');
  const notes = {
    exact:'Both marks matched once with no extra calls.',
    merge:'One peak falls within reach of both marks. This could also mean one mark was missed. The circles cannot overlap at 14 or 22 px.',
    abstain:'The filter returned no points on a two-mark image.',
    single:'One mark matched with no extra calls. Gap describes the original pair before removal.',
    split:'Two or more calls on a one-mark control. An extra glint can count as a split.'
  };
  function draw(){
    const m = measure.value;
    const kind = ['single','split'].includes(m) ? 'single' : 'pair';
    const rows = atlasData.annular.filter(d=>d.kind===kind && (!light.value || light.value===d.light)
      && (!cover.value || cover.value===d.cover));
    const totals = [0,0];
    let n = 0;
    $('#ap-chart').innerHTML = [5,9,14,22].map(gap=>{
      const bars = ['fine','broad'].map((reader,i)=>{
        const group = rows.filter(d=>d.reader===reader && d.gap===gap);
        const sum = key=>group.reduce((acc,d)=>acc+d[key],0);
        const count = sum(m==='single' ? 'exact' : m);
        const images = sum('images');
        totals[i] += count;
        if(i===0) n += images;
        return '<div class="ap-bar"><span>'+(i?'Broad':'Fine')+'</span><i aria-hidden="true" style="--rate:'+
          (100*count/images)+'%"></i><b>'+count+'/'+images+'</b></div>';
      }).join('');
      return '<div class="ap-gap"><strong>'+gap+' px</strong><div>'+bars+'</div></div>';
    }).join('');
    $('#ap-note').textContent = measure.selectedOptions[0].text+' across gaps · Fine '+totals[0]+'/'+n+
      ' · Broad '+totals[1]+'/'+n+'. '+notes[m];
  }
  measure.onchange = light.onchange = cover.onchange = draw;
  draw();
}

function showBilateral(){
  const truth = $('#be-truth'), view = $('#be-view');
  const reading = {
    both:'Both is the correct clip decision. Count cannot say which port fired first.',
    repeat:'Both is a false bilateral call. Repeat identifies a single source.',
    motion:'Both and Repeat are false calls. Abstain can include a lone false trigger.'
  };
  function display(){
    const rows = ['count','screen','track','guard'].map(rule=>
      atlasData.bilateral[[view.value,truth.value,rule].join('/')]);
    const caption = rows[0].clips+' clips per rule · '+truth.selectedOptions[0].text+' · '+view.selectedOptions[0].text;
    $('#be-caption').textContent = caption;
    const names = ['Count','Screen','Track','Guard'];
    $('#be-rows').innerHTML = rows.map((row,i)=>{
      const cells = ['both','repeat','abstain'].map(k=>
        '<td style="--rate:'+100*row[k]/row.clips+'%">'+row[k]+'</td>');
      return '<tr><th scope="row">'+names[i]+'</th>'+cells.join('')+'</tr>';
    }).join('');
    $('#be-reading').textContent = reading[truth.value]+' Track abstained on '+rows[2].abstain+
      '/'+rows[2].clips+' clips and Guard on '+rows[3].abstain+'/'+rows[3].clips+'.';
  }
  view.onchange = truth.onchange = display;
  display();
}

function showPulse(){
  const field = $('#pulse-field'), arm = $('#pulse-arm');
  function draw(){
    const masked = arm.value==='zero';
    const plural = (n,word)=>n+' '+word+(n===1?'':word.endsWith('match')?'es':'s');
    const rows = ['count','recut','contrast'].map(rule=>{
      const key = field.value+'/'+rule+'/';
      return [atlasData.pulse[key+'motion'],atlasData.pulse[key+arm.value]];
    });
    $('#pulse-plot').innerHTML = rows.map(([negative,test],i)=>{
      const n = test.clips;
      const bar = (label,value)=>'<div class="pulse-line"><span>'+label+'</span>'+
        '<i aria-hidden="true" style="--rate:'+100*value/n+'%"></i><b>'+value+'/'+n+'</b></div>';
      const detail = masked ? 'No recovery credit' :
        plural(test.raw,'time and location match');
      return '<div class="pulse-row"><h4>'+['Count','Recut','Contrast'][i]+'</h4><div>'+
        bar('False alarms',negative.answered)+
        (masked ? bar('Coincidences',test.incidental) : bar('Strict hits',test.strict))+
        '<small>'+detail+' · '+plural(n-test.answered,'silent test clip')+'</small></div></div>';
    }).join('');
    const [noise,signal] = rows[2];
    const note = masked ? plural(signal.incidental,'incidental match')+'. The masked and no-pulse clips are pixel-identical. Neither can show a visible pulse.' :
      plural(signal.strict,'strict hit')+'. '+plural(signal.raw-signal.strict,'match')+
      ' lost credit for extra calls or a trigger in the no-pulse twin.';
    $('#pulse-note').textContent = 'Contrast · '+field.selectedOptions[0].text+' · '+noise.answered+
      ' false alarms in '+noise.clips+' no-pulse clips and '+note;
  }
  field.onchange = arm.onchange = draw;
  draw();
}
