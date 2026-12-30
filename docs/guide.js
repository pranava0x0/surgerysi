'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const arrow = '<svg><use href="#arrow"/></svg>';
const {sources,orgs,experiment} = guideData;
const shortTitles = {
  S113:'Cardiothoracic risk review', S036:'FDA Versius decision', S037:'FDA Versius review',
  S078:'FDA cardiac indications', S079:'FDA Maestro decision', S099:'FDA OTTAVA order',
  E004:'Caresyntax financing terms', S091:'ARPA-H program announcement',
  S170:'Sharan · Tables 1–3', S171:'AdaptOR labels', S172:'Access terms',
  S173:'Barba cohort', S174:'Zhao trial', S175:'Galhotra timing data',
  S160:'SurgMotion v5', S161:'Mellert · Table 1', S162:'Inglezou · Table 1', S163:'Jun fluorescence study',
  S168:'STIR 2024 data', S169:'STIR 2024 paper',
  S164:'DICOM E.3.1', S165:'IMDRF principles', S166:'STIR release', S167:'Challenge paper',
  S157:'Pulmonary-AV repository', S158:'Mohr study and rights', S159:'Utrecht esophagectomy study',
  S141:'Stenmark tracking paper', S142:'Zenodo record', S134:'Full tracking study', S106:'Mitral study', S083:'SurgFormer code',
  S143:'Bypass study', S144:'LungSurg paper', S145:'LungRes80 access', S146:'Robotic atlas abstract',
  S147:'AUGS history', S148:'Prolapse terminology', S149:'Continence terminology', S150:'Zhang study',
  S151:'ESGE abstract · p. 79', S152:'PFUS1 paper', S156:'PFUS1 deposit and license', S026:'AutoLaparo site', S153:'AutoLaparo paper',
  S043:'FDA guide', S006:'Robotics study', S126:'SharpSurg preprint',
  S135:'Japan trial registry', S140:'Takenaka reader study', S136:'Japanese device label', S003:'Veridien benchmarks',
  S038:'Cardiac risk study', S039:'UK heart registry study', S062:'Video overlaps',
  S124:'CAMMA video lists', S125:'CholecT50 splits', S138:'Human research rules', S069:'FDA oversight', S067:'Study reporting'
};
function refs(ids){
  return ids.map(id=>{
    const [name,url]=sources[id];
    const label=shortTitles[id] || name;
    return '<a href="'+esc(url)+'" title="'+esc(name)+'" target="_blank" rel="noopener noreferrer">'+esc(label)+'</a>';
  }).join('');
}
all('[data-refs]').forEach(el=>el.innerHTML=refs(el.dataset.refs.split(' ')));
const topics = {
  see:['Following an outline','In a video of heart surgery, software can draw an outline around part of the heart and update it as the tissue moves.','If an instrument blocks the camera, the outline can drift. Researchers compare it with the outline a person drew on the same image.',['S141','S134'],'predict'],
  predict:['Interpreting a 10% risk estimate','In this arithmetic example, a model assigns 100 patients a 10% risk of a complication after surgery.','We’d expect about ten of those patients to have the complication. Comparing predictions with actual counts across groups tells us how well the model estimates risk. Researchers call this calibration.',['S038','S039'],'act'],
  act:['Surgeon intervention','Some robots follow a surgeon’s hand movements. In a lab, researchers tested a robot that could carry out a series of tasks on its own.','During three operations on pigs, the robot asked a surgeon to take over five times. The study tells us little about how often a surgeon would need to step in during an operation on a person.',['S043','S126']],
  heart:['The heart','An instrument can briefly hide part of the heart from the camera. The tracker then has to find the outline again.','One team tested tracking on six short clips from three operations. A video can contain thousands of images of the same heart.',['S141','S134']],
  tool:['Forceps','Forceps grip tissue much like tweezers grip a small object. In the illustration, the robotic arm holds the forceps. The surgeon controls the arm from a console.','If the camera shows only the tips, a video model has fewer clues to tell forceps and scissors apart.',['S043']],
  arm:['The robotic arm','A surgeon can sit at a console and move the tips of the instruments by moving hand controls. The arm carries out those movements.','In experiments with more independent robots, researchers also count how often a person has to step in.',['S043','S126']]
};
const glossary = {
  'AI · Artificial intelligence':'Software that can recognize objects, make predictions or choose actions. A surgical video system might mark where it sees a tool.',
  'Anatomy':'The parts of the body and how they fit together.',
  'Autonomy':'How much of a task a system can perform without a person directing each movement.',
  'Benchmark':'A common test for comparing systems, such as asking each one to find the same tool in the same videos.',
  'Calibration':'How closely predictions match what happens. If 100 people each get a 10% risk estimate, we’d expect about ten cases.',
  'Cardiac':'Related to the heart.',
  'Clinical trial':'A study that assigns people to a treatment or other change in care and measures what happens.',
  'Dataset':'A collection of examples, such as videos and notes describing what appears in them.',
  'Data leakage':'Information from a test influences how a model is built. For instance, two clips from the same operation could end up on opposite sides of a training and testing split.',
  'Fine-tuning':'Taking a trained model and training it further. For example, a model that recognizes everyday objects could practice on photos of surgical instruments.',
  'Forceps':'A tool for holding or grasping something.',
  'GPU':'A graphics processing unit. It can perform many calculations at once, which helps train some AI models.',
  'Gynecology':'Medical care of the reproductive system, including the uterus and ovaries.',
  'Hysterectomy':'An operation to remove the uterus.',
  'Laparoscopy':'Surgery using a camera and instruments through small openings.',
  'Model':'The part of an AI system that makes a prediction. For example, a model can estimate how likely it is that a photo shows scissors. Training adjusts how much weight it gives to clues such as shape or color.',
  'Preprint':'A research paper shared before formal peer review. Its findings may change.',
  'Registry':'A record of studies or patients. A trial registry can describe a plan before results exist.',
  'Robot-assisted surgery':'An operation in which a surgeon uses a robotic system to control instruments.',
  'Sensitivity':'The share of real cases a test finds. For example, if scissors appear in ten images and a model spots them in eight, its sensitivity is 80%.',
  'SI · Surgical intelligence':'Using records of surgery to study how operations go. A team might review videos to find out when surgeons need to pause.',
  'Simulation':'A controlled imitation of a real situation, often on a computer.',
  'Training and testing':'During training, software adjusts a model based on its errors. During testing, the model stays fixed while researchers check its predictions on new examples.',
  'Ureter':'One of two tubes that carry urine from the kidneys to the bladder.',
  'Validation':'Checking how well a model performs. One external test uses records from a hospital that supplied no training data.'
};
const modal=$('dialog');
function showDialog(content){
  $('#pop').innerHTML=content;
  if(!modal.open) modal.showModal();
  modal.scrollTop=0;
  $('.close').focus({preventScroll:true});
}
function lesson(id){
  const [title,example,caution,links,next]=topics[id];
  const step=['see','predict','act'].indexOf(id)+1;
  const progress=step?'<p class="small">Lesson '+step+' of 3</p>':'';
  showDialog('<h2 id="dialog-title">'+title+'</h2><p>'+example+'</p><p>'+caution+'</p><div class="refs">'+refs(links)+'</div>'+progress+
    (next ? '<button class="primary" data-topic="'+next+'">Next lesson '+arrow+'</button>' : '<a class="primary" href="#research">Read the studies '+arrow+'</a>'));
}
function dictionary(){
  showDialog('<h2 id="dialog-title">Glossary</h2><input aria-label="Find a term" id="word" type="search" placeholder="Search definitions"><div id="terms"></div>');
  function filter(){
    const term=$('#word').value.toLowerCase().trim();
    const matches=Object.entries(glossary).filter(pair=>pair.join(' ').toLowerCase().includes(term));
    $('#terms').innerHTML=matches.map(([word,meaning])=>'<details '+(term?'open':'')+'><summary>'+word+'</summary><p>'+meaning+'</p>'+(word==='Ureter'?'<div class="cite">'+refs(['S140'])+'</div>':'')+'</details>').join('')||'<p>No definitions match. Try a shorter word.</p>';
  }
  filter();
  $('#word').oninput=filter;
  $('#word').focus();
}
$('.close').onclick=()=>modal.close();
modal.onclick=e=>{const rect=modal.getBoundingClientRect();
  if(e.target===modal && (e.clientX<rect.left || e.clientX>rect.right || e.clientY<rect.top || e.clientY>rect.bottom)) modal.close()};
document.addEventListener('click',e=>{
  const item=e.target.closest('[data-topic], [data-glossary], a');
  if(!item)return;
  if(item.dataset.topic) lesson(item.dataset.topic);
  if(item.hasAttribute('data-glossary')) dictionary();
  if(item.matches('a[href="#main"]')){
    e.preventDefault();
    $('#main').focus();
    return;
  }
  if(item.matches('a[href^="#"]')){
    if(modal.open)modal.close();
    menu(false);
    if(item.hash===location.hash) route();
  }
});
function press(button){
  button.parentElement.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b===button));
}
all('.quiz button').forEach((btn,i)=>btn.onclick=()=>{
  press(btn);
  $('#feedback').innerHTML=(i?'Correct. ':'No. ')+'The surgeon chooses each movement. The robot copies it. '+refs(['S043']);
});
function bars(title,numbers){
  return '<h3>'+title+'</h3><div class="bars">'+numbers.map(([label,value])=>'<div>'+label+'<span>'+value+'%</span><i style="--n:'+value+'%"></i></div>').join('')+'</div>';
}
const studies={
  organs:['Ureter recognition in recorded video','The ureter carries urine from a kidney to the bladder. Sixteen surgeons looked for it in half-second clips of operations to remove the uterus. The next day, they watched the same clips with AI highlights.','Surgeons spotted the ureter more often on day two. They may also have remembered the clips. The study didn’t measure injuries.',
    bars('Mean sensitivity for visible ureters',[['Day one, unaided',43.5],['Day two, with AI',58.1]])+'<p>The difference was 14.6 percentage points. A separate study in Japan is tracking injuries.</p>',['S140','S135']],
  cardiac:['Tracking heart motion in recorded video','Researchers drew outlines on images from open-heart surgery. They compared those outlines with the ones software drew as the video played.','The final test included 2,400 images, all from six short clips of just three operations. Performance on other patients remains uncertain.',
    bars('Mean overlap with human outlines (IoU)',[['Before extra training',82.1],['After extra training',92.2]])+'<p>A perfect match would score 100%. The score measures how closely the outlines agree.</p>',['S141','S134']],
  robots:['Surgeon intervention in pig operations','Researchers tested a robot called SharpSurg during gallbladder surgery on three pigs. They recorded 41 unexpected events.','The team says the robot recovered on its own 36 times. All 41 events came from just three animals, so the study can’t tell us how safe this would be in people.',
    '<div class="stat">5 of 41</div><h3>events led the robot to ask a surgeon to take over.</h3><p>The researchers shared these results before peer review.</p>',['S126']],
  simulation:['Safety violations in simulated hysterectomy','Veridien asked two AI systems to remove a uterus in a simulator. Both removed the uterus and broke safety rules. Even the developer’s scripted example broke a rule about how objects could move.','Veridien also reported problems with the simulator’s clock. Only three operations had a run from each system, so there’s little basis for ranking them.',
    '<div class="stat">0 of 10</div><h3>attempts met all the developer’s requirements for a completed operation.</h3><p>GPT-6.3 Astra attempted seven simulated operations and Claude Opus 5.6 attempted three. We excluded a separate exercise moving objects between pegs.</p>',['S003']]
};
const runTable='<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/data/simulation_runs.csv">Operation runs</a>';
const studyEvidence={
  organs:()=>refs(['S140','S135'])+'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/screening/tissue-gyn.md">Reader study analysis</a>',
  cardiac:()=>refs(['S141','S134'])+'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/cardiac-gyn-evidence-expansion.md">Test cases</a>',
  robots:()=>refs(['S126']),
  simulation:()=>refs(['S003'])+runTable+'<a href="https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/screening/README.md">Grading notes</a>'
};
function study(btn){
  const [title,text,meaning,visual,links]=studies[btn.dataset.study];
  press(btn);
  $('#study').innerHTML='<div class="split"><div><h2>'+title+'</h2><p>'+text+'</p><p>'+meaning+'</p><div class="refs">'+refs(links)+'</div></div><aside>'+visual+'<div class="cite">'+studyEvidence[btn.dataset.study]()+'</div></aside></div>';
}
all('#studies button').forEach(b=>b.onclick=()=>study(b));
study($('#studies button'));
const explanations={
  unadjusted:'With the original lists, nearly two thirds of the test videos turn up in at least one other collection’s training or tuning list.',
  fixed_exclusions:'The first list of videos to remove worked for the original test. When we changed the test videos, it missed more than half the repeats.',
  fold_purge:'Removing repeats before each round kept all three tests separate from training. That left 17 to 19 training videos per round in CholecT50, down from 35.',
  t50_only:'We kept all 35 CholecT50 training videos per round by dropping the other two tests. Those collections supplied only training footage.'
};
function drawDots(){
  const choice=$('#rule').value;
  const [common,total]=experiment[choice];
  $('#dots').innerHTML='<span class="on"></span>'.repeat(common)+'<span></span>'.repeat(total-common);
  $('#finding').innerHTML='<h3>'+common+' of '+total+' test videos also appeared on training or tuning lists.</h3><p>'+explanations[choice]+'</p>';
}
$('#rule').onchange=drawDots;
drawDots();
function calculate(){
  const hours=Number($('#hours').value),rate=Number($('#rate').value),gb=hours*rate*.45;
  $('#duration').value=hours.toLocaleString('en-US');
  $('#bitrate').value=rate+' Mbps';
  $('#amount').value=gb>=1000 ? +(gb/1000).toFixed(2)+' TB' : +gb.toFixed(2)+' GB';
}
['#hours','#rate'].forEach(id=>$(id).oninput=calculate);
calculate();
function directory(box){
  const organizations=box.dataset.collection==='orgs';
  const items=organizations ? orgs : Object.entries(sources).map(([id,[title,url,domain,date,access,group]])=>[title,group,domain,date,id,url,access]);
  const groups=Array.from(new Set(items.map(row=>row[1]))).sort();
  const title=organizations?'organizations':'sources';
  box.innerHTML='<div class="filters"><input type="search" aria-label="Search '+title+'" placeholder="'+(organizations?'Search by name, place or project':'Search by title, website or reference ID')+'"><select aria-label="Filter '+title+'"><option value="">All '+title+'</option>'+groups.map(x=>'<option>'+esc(x)+'</option>').join('')+'</select></div><p class="small" role="status"></p><div class="rows"></div><button class="primary more">Show more '+arrow+'</button>';
  box.querySelector('[role=status]').insertAdjacentHTML('afterend','<div class="cite"><a href="https://github.com/pranava0x0/surgerysi/blob/main/docs/index-data.js">Guide index used for these counts</a></div>');
  const search=box.querySelector('input'),filter=box.querySelector('select'),more=box.querySelector('.more');
  let limit=12;
  function render(){
    const query=search.value.toLowerCase().trim();
    const results=items.filter(row=>(!filter.value||row[1]===filter.value)&&row.join(' ').toLowerCase().includes(query));
    box.querySelector('[role=status]').textContent=results.length?'Showing '+Math.min(limit,results.length)+' of '+results.length+' '+(results.length===1?title.slice(0,-1):title):'No matches. Try fewer words or clear the filter.';
    box.querySelector('.rows').innerHTML=results.slice(0,limit).map(row=>{
      const [name,type,where,role,project]=row.map(esc);
      if(organizations)return '<article class="row"><div><h3><a href="#organizations/'+atlasData.ids[orgs.indexOf(row)]+'">'+name+'</a></h3><span>'+type+(where?' · '+where:'')+'</span></div><div>'+role+(project?'<p>'+project+'</p>':'')+'<div class="refs">'+refs(row[5])+'</div></div></article>';
      const warning=/inaccessible|fail|shell|index|challenge|metadata_only/.test(row[6])&&!row[6].startsWith('read_direct')?' · Limited access at review':'';
      return '<article class="row"><a class="source-title" target="_blank" rel="noopener noreferrer" href="'+esc(row[5])+'">'+name+'</a><div>'+where+'<br><span>'+project+(role?' · '+role:'')+warning+'</span></div></article>';
    }).join('');
    more.hidden=results.length<=limit;
  }
  more.onclick=()=>{const before=limit;limit+=12;render();box.querySelectorAll('.row')[before].querySelector('a').focus({preventScroll:true})};
  search.oninput=filter.onchange=()=>{limit=12;render()};
  render();
}
all('.directory').forEach(directory);
function menu(open){
  $('#nav').classList.toggle('open',open);
  $('#hamburger').setAttribute('aria-expanded',open);
  if(open) $('#nav a').focus();
}
$('#hamburger').onclick=()=>menu(!$('#nav').classList.contains('open'));
document.addEventListener('focusin',e=>{
  if($('#nav').classList.contains('open') && !e.target.closest('#nav, #hamburger')) menu(false);
});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && $('#nav').classList.contains('open')){menu(false);$('#hamburger').focus()}});
// Only top-level procedure switches have shareable routes.
const specialtyRoutes = new Map();
function selectPanel(button) {
  for (const option of button.closest('.sp-switch').querySelectorAll('button')) {
    option.setAttribute('aria-pressed', String(option === button));
    document.getElementById(option.getAttribute('aria-controls')).hidden = option !== button;
  }
}
for (const button of all('.sp-switch button')) {
  const group = button.closest('.ct-rail, .ur-switch');
  const path = group && group.closest('.page').id + '/' + button.getAttribute('aria-controls').slice(3);
  if (path) specialtyRoutes.set(path, button);
  button.addEventListener('click', () => {
    selectPanel(button);
    if (path) history.replaceState(history.state, '', '#' + path);
  });
}
let lastPage=null, lastView=null, lastKey=null;
function route(){
  const id=location.hash.slice(1);
  if(id==='main'){
    $('#main').focus();
    return;
  }
  const [view,key]=id.split('/');
  const atlas=['organizations','directory','models','funding'].includes(view);
  const panel=specialtyRoutes.get(id);
  const lab=view==='memory' || view==='glimpse';
  const target=(lab||view==='imaging')?$('#'+view):panel?panel.closest('.page'):view==='experiments'?$('#experiments'):atlas?$('#organizations'):id==='experiment'?$('#research'):all('.page').find(page=>page.id===id)||$('#overview');
  const sameContext = target===lastPage && (
    (view==='imaging' && lastView==='imaging' && key===lastKey) ||
    (view==='organizations' && lastView==='organizations' && document.activeElement && document.activeElement.id==='org-pick')
  );
  lastPage=target; lastView=view; lastKey=key;
  all('.page').forEach(page=>page.hidden=page!==target);
  if(atlas) showAtlas(view,key);
  if(view==='experiments') showResults(key);
  all('nav a').forEach(a=>a.hash==='#'+(lab?'build':target.id)?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  let title=view==='glimpse'?'Frame selection · surgerysi':lab?'Tracking lab · surgerysi':target.id==='overview'?'surgerysi':$('nav [aria-current]').textContent+' · surgerysi';
  if(view==='organizations' && key && typeof atlasData!=='undefined' && atlasData.ids.includes(key)){
    const o=orgs[atlasData.ids.indexOf(key)];
    if(o) title=o[0].split(' (historical')[0]+' · Field guide · surgerysi';
  }
  document.title=title;
  if(panel){
    selectPanel(panel);
    panel.focus({preventScroll:true});
    panel.closest('.sp-switch').scrollIntoView({block:'start',behavior:'instant'});
    return;
  }
  if(sameContext) return;
  const basics=id==='basics'||id==='experiment';
  const method = view==='models' && key;
  const section=method ? $(key==='catalog'?'#model-index':'#path-title') : basics?$('#'+id):$('#main');
  if(location.hash)section.focus({preventScroll:true});
  if(method){
    document.title=section.textContent+' · surgerysi';
    section.scrollIntoView({block:'start',behavior:'instant'});
  }else if(basics)section.scrollIntoView();
  else window.scrollTo({top:0,behavior:'instant'});
}
window.onhashchange=route;
route();
showChecks();
pairedDemo();
