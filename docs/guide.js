'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const arrow = '<svg><use href="#arrow"/></svg>';
const {sources,orgs,experiment} = guideData;
const shortTitles = {
  S043:'FDA guide', S006:'Robotics study', S126:'SharpSurg preprint', S134:'Heart study',
  S135:'Trial plan', S140:'Reader study', S136:'Japanese device label', S003:'Simulation results',
  S038:'Cardiac risk study', S039:'UK heart registry study', S062:'Video overlaps',
  S124:'Source lists', S125:'Test groups', S138:'Human research rules', S069:'FDA oversight', S067:'Study reporting'
};
function refs(ids,brief=false){
  return ids.map(id=>{
    const [name,url,domain]=sources[id];
    const label=brief ? domain.replace('www.','')+' · '+id : shortTitles[id]||name;
    return '<a href="'+esc(url)+'" title="'+esc(name)+'" target="_blank" rel="noopener noreferrer">'+esc(label)+'</a>';
  }).join('');
}
all('[data-refs]').forEach(el=>el.innerHTML=refs(el.dataset.refs.split(' ')));
const topics = {
  see:['Lesson 1 of 3','See patterns','A surgical camera sends video to a screen. Software can examine each picture and outline where it thinks an organ is. The surgeon decides whether that outline makes sense.','If the camera moves or the view is blocked, the outline can be wrong. A useful test includes difficult views and cases where the organ is absent.',['S140','S136'],'predict'],
  predict:['Lesson 2 of 3','Estimate risk','A model can study past operations and look for patterns linked to complications. A risk estimate helps a team ask which patients may need more attention.','Suppose 100 similar patients each receive a 10% estimate. If the model is well calibrated, about 10 should have that outcome. Test this in other hospitals too.',['S038','S039'],'act'],
  act:['Lesson 3 of 3','Act on a task','In robot-assisted surgery, a surgeon can move instruments from a console. Researchers are also testing robots that carry out a short sequence of actions on their own.','A robot that can do one task in a lab still needs testing for unexpected events. Who notices an error? Who takes over?',['S043','S006']],
  heart:['Anatomy','The heart','The heart pumps blood. In an operation, the view can change as tissue moves or an instrument passes in front of the camera.','In one study, researchers asked software to keep track of structures in recordings of heart surgery. Its final tracking test used six short clips from three cases.',['S134']],
  tool:['Instruments','The forceps','These small gripping tools are called forceps. A surgeon can control them using a robotic arm. The illustration shows how the parts relate. It does not depict a real procedure.','A camera may show the tip of the instrument while other parts remain outside the picture. Recognizing a tool is only one part of using it safely.',['S043']],
  arm:['Robotics','The robotic arm','Think of the arm as a movable tool. A surgeon at a console can direct its movements. The word “robotic” alone tells you very little about how much the machine decides.','Ask what moves automatically, what the surgeon controls and what happens if something unexpected occurs.',['S043','S126']]
};
const glossary = {
  'AI · Artificial intelligence':'Software that performs tasks such as recognizing objects or estimating risks. Many systems learn patterns from examples.',
  'Anatomy':'The parts of the body and how they fit together.',
  'Autonomy':'How much of a task a system can perform without a person directing each movement.',
  'Benchmark':'A shared test for comparing different systems. The test only measures the tasks it includes.',
  'Calibration':'How closely predicted chances match what actually happens in groups of similar cases.',
  'Cardiac':'Related to the heart.',
  'Clinical trial':'A study in people designed to find out how an intervention affects health or care.',
  'Dataset':'A collection of examples, such as videos and notes describing what appears in them.',
  'Data leakage':'When information from the test examples slips into training or tuning. It can make results look too good.',
  'Fine-tuning':'Adapting a trained model to a particular task using more examples.',
  'Forceps':'A tool for holding or grasping something.',
  'GPU':'A graphics processing unit. It can perform many calculations at once, which helps train some AI models.',
  'Gynecology':'The area of medicine that cares for the reproductive system, including the uterus and ovaries.',
  'Hysterectomy':'An operation to remove the uterus.',
  'Laparoscopy':'Surgery using a camera and instruments through small openings.',
  'Model':'The part of an AI system that makes a prediction. For example, a model can estimate how likely it is that a photo shows scissors. Training adjusts how much weight it gives to clues such as shape or color.',
  'Preprint':'A research paper shared before formal peer review. Its findings may change.',
  'Registry':'A record of studies or patients. A trial registry can describe a plan before results exist.',
  'Robot-assisted surgery':'An operation in which a surgeon uses a robotic system to control instruments.',
  'Sensitivity':'How often a test correctly spots something when it is present. It does not count false alarms.',
  'SI · Surgical intelligence':'Using information from surgery to better understand what happens during an operation and improve care.',
  'Simulation':'A controlled imitation of a real situation, often on a computer.',
  'Training and testing':'During training, software adjusts a model based on its errors. During testing, the model stays fixed while researchers check its predictions on new examples.',
  'Ureter':'One of two tubes that carry urine from the kidneys to the bladder.',
  'Validation':'Checking how well a model works. An external check uses a different setting, such as another hospital.'
};
const modal=$('dialog');
function showDialog(content){
  $('#pop').innerHTML=content;
  if(!modal.open) modal.showModal();
  modal.scrollTop=0;
  $('.close').focus({preventScroll:true});
}
function lesson(id){
  const [label,title,example,caution,links,next]=topics[id];
  showDialog('<div class="eyebrow">'+label+'</div><h2 id="dialog-title">'+title+'</h2><p>'+example+'</p><p>'+caution+'</p><div class="refs">'+refs(links)+'</div>'+
    (next ? '<button class="primary" data-topic="'+next+'">Next lesson '+arrow+'</button>' : '<a class="primary" href="#research">Explore research '+arrow+'</a>'));
}
function dictionary(){
  showDialog('<div class="eyebrow">Quick reference</div><h2 id="dialog-title">Glossary</h2><input aria-label="Find a term" id="word" type="search" placeholder="Find a term, like AI or model"><div id="terms"></div>');
  function filter(){
    const term=$('#word').value.toLowerCase().trim();
    const matches=Object.entries(glossary).filter(pair=>pair.join(' ').toLowerCase().includes(term));
    $('#terms').innerHTML=matches.map(([word,meaning])=>'<details '+(term?'open':'')+'><summary>'+word+'</summary><p>'+meaning+'</p></details>').join('')||'<p>No definitions match. Try a shorter word.</p>';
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
  $('#feedback').innerHTML=(i?'Correct. ':'A common mix-up. ')+'The surgeon controls the instruments in this example. A robot can follow the surgeon’s movements without making decisions on its own. '+refs(['S043']);
});
function bars(title,numbers){
  return '<h3>'+title+'</h3><div class="bars">'+numbers.map(([label,value])=>'<div>'+label+'<span>'+value+'%</span><i style="--n:'+value+'%"></i></div>').join('')+'</div>';
}
const studies={
  organs:['Recorded video','Can AI help surgeons spot an organ?','Sixteen surgeons watched short clips from operations to remove the uterus. They looked for the ureter, a tube that carries urine from the kidney to the bladder. The next day they saw the same clips with AI highlights.','The surgeons spotted the ureter more often with highlights. Seeing the same clips twice may explain part of the gain. The study did not measure whether patients had fewer injuries.',
    bars('When the ureter was visible, how often did readers spot it?',[['Without AI',43.5],['With AI',58.1]])+'<p>That’s a gain of 14.6 percentage points. A separate Japanese study plans to track injuries. Its registry did not report results at the time of this review.</p>',['S140','S135']],
  cardiac:['Recorded video','Can AI follow a moving heart structure?','Researchers trained software to keep an outline around structures in videos of open-heart surgery. They checked how closely each outline matched a human reference.','The score improved, but the final tracking test came from just three cases. Many images from a few operations leave questions about new patients and hospitals.',
    bars('Average overlap with the reference outline',[['Before extra training',82.1],['After extra training',92.2]])+'<p>The researchers evaluated 2,400 frames from six short clips. The percentages describe outline overlap, not the chance of a successful operation.</p>',['S134']],
  robots:['Animal research','When does a robot ask for help?','An early research paper describes a robot performing a sequence of tasks in three live pigs. Researchers recorded 41 unexpected events during those procedures.','The team reports that the system recovered on its own 36 times and requested human help five times. Events from the same animal are related. The study cannot establish safety in people.',
    '<div class="stat">5 of 41</div><h3>events led to requests for human help.</h3><p>This is a preprint. The team’s results may change after review.</p>',['S126','S006']],
  simulation:['Computer simulation','Does finishing mean succeeding?','Veridien tested two AI systems, GPT-6.3 Astra and Claude Opus 5.6, on simulated operations. In one task both reached the goal of removing the uterus. Both also broke safety rules.','The developer reported problems with the simulator itself. The models tried different numbers of tasks. These results cannot rank the systems or predict outcomes in patients.',
    '<div class="stat">0 of 10</div><h3>runs met the developer’s completion rules.</h3><p>Seven simulated operation attempts used Astra and three used Opus. This excludes the separate exercise moving small objects between pegs.</p>',['S003']]
};
function study(btn){
  const [kind,title,text,meaning,visual,links]=studies[btn.dataset.study];
  press(btn);
  $('#study').innerHTML='<div class="split"><div><div class="eyebrow">'+kind+'</div><h2>'+title+'</h2><p>'+text+'</p><p>'+meaning+'</p><div class="refs">'+refs(links)+'</div></div><aside>'+visual+'</aside></div>';
}
all('#studies button').forEach(b=>b.onclick=()=>study(b));
study($('#studies button'));
const explanations={
  unadjusted:'Keeping the original groups lets videos cross from one collection’s practice set into another’s test.',
  fixed_exclusions:'One exclusion list worked for one test setup. Reusing it after changing the groups left more than half the test videos exposed.',
  fold_purge:'Rechecking each group protected all three tests. The tradeoff was fewer CholecT50 training videos, down from 35 to 17–19 per round.',
  t50_only:'Protecting only CholecT50 kept all 35 of its training videos per round. We gave up the ability to evaluate the other two collections.'
};
function drawDots(){
  const choice=$('#rule').value;
  const [common,total]=experiment[choice];
  $('#dots').innerHTML='<span class="on"></span>'.repeat(common)+'<span></span>'.repeat(total-common);
  $('#finding').innerHTML='<h3>'+common+' of '+total+' test videos also appeared in practice sets.</h3><p>'+explanations[choice]+'</p>';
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
  const search=box.querySelector('input'),filter=box.querySelector('select'),more=box.querySelector('.more');
  let limit=12;
  function render(){
    const query=search.value.toLowerCase().trim();
    const results=items.filter(row=>(!filter.value||row[1]===filter.value)&&row.join(' ').toLowerCase().includes(query));
    box.querySelector('[role=status]').textContent=results.length?'Showing '+Math.min(limit,results.length)+' of '+results.length+' '+title:'No matches. Try a shorter search or choose a different category.';
    box.querySelector('.rows').innerHTML=results.slice(0,limit).map(row=>{
      const [name,type,where,role,project]=row.map(esc);
      if(organizations)return '<article class="row"><div><h3>'+name+'</h3><span>'+type+(where?' · '+where:'')+'</span></div><div>'+role+(project?'<p>'+project+'</p>':'')+'<div class="refs">'+refs(row[5],true)+'</div></div></article>';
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
}
$('#hamburger').onclick=()=>menu(!$('#nav').classList.contains('open'));
document.addEventListener('keydown',e=>{if(e.key==='Escape' && $('#nav').classList.contains('open')){menu(false);$('#hamburger').focus()}});
function route(){
  const id=location.hash.slice(1);
  const target=id==='experiment'?$('#research'):all('.page').find(page=>page.id===id)||$('#overview');
  all('.page').forEach(page=>page.hidden=page!==target);
  all('nav a').forEach(a=>a.hash==='#'+target.id?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  document.title=target.id==='overview'?'surgerysi':$('nav [aria-current]').textContent+' · surgerysi';
  const basics=id==='basics'||id==='experiment';
  const section=basics?$('#'+id):$('#main');
  if(location.hash)section.focus({preventScroll:true});
  if(basics)section.scrollIntoView();
  else window.scrollTo({top:0,behavior:'instant'});
}
window.onhashchange=route;
route();
