'use strict';
const el=id=>document.getElementById(id);
const reportRoot=location.protocol==='file:'?'../reports/screening/':'https://github.com/pranava0x0/surgerysi/blob/main/reports/screening/';
document.querySelectorAll('[data-file]').forEach(a=>a.href=reportRoot+a.dataset.file);
function dots(ok,other,miss) {
  return '<i></i>'.repeat(ok)+'<i class="second"></i>'.repeat(other)+'<i class="miss"></i>'.repeat(miss);
}
el('seal-dots').innerHTML=dots(1,5,6);
const lesion=el('lesion');
for (const [name] of screenResults.lesions)lesion.add(new Option(name));
lesion.onchange=()=>{
  const [,ok,miss,extra]=screenResults.lesions[lesion.selectedIndex];
  const n=ok+miss;
  el('lesion-result').innerHTML='<span class="large">'+ok+' of '+n+' matched</span><div class="dots many" aria-hidden="true">'+dots(ok,0,miss)+'</div><p>'+miss+' reference marks missed. The detector also drew '+extra+' extra '+(extra===1?'box':'boxes')+' that didn’t match a reference mark.</p>';
};
lesion.onchange();
const trigger=el('trigger');
trigger.onchange=()=>{
  const test=trigger.value;
  let extra=0,checks=0,falseFlags=0,found=0,n=0;
  for (const [ref,dye,flow,count] of screenResults.grafts){
    const request=test==='all'||(test==='negative'&&!flow)||(test==='positive'&&flow);
    const flag=flow||(request&&dye);
    checks+=request*count;
    n+=ref*count;
    if(flag&&ref){found+=count;if(!flow)extra+=count;}
    if(flag&&!ref)falseFlags+=count;
  }
  el('graft-result').innerHTML='<span class="large">'+found+' of '+n+' detected</span><div class="dots" aria-hidden="true">'+dots(found-extra,extra,n-found)+'</div><ul class="legend"><li><i></i>'+(found-extra)+' by flow</li><li><i class="second"></i>'+extra+' extra by dye</li><li><i class="miss"></i>'+(n-found)+' missed</li></ul><p>'+checks+' dye image reviews across 139 grafts. '+falseFlags+' false flags from the flow test remained.</p>';
};
trigger.onchange();
function score(name,rows){
  return '<div class="score"><b>'+name+'</b>'+rows.map(([label,value,text])=>'<div><span>'+label+'</span><span class="track" aria-hidden="true"><i style="width:'+value*100+'%"></i></span><span class="value">'+(text||((100*value).toFixed(1)+'%'))+'</span></div>').join('')+'</div>';
}
el('specialty').onchange=()=>{
  el('model-result').innerHTML=screenResults.scores.map(r=>score(r.name,[['Question + choices',r[el('specialty').value][0]],['Choices alone',r[el('specialty').value][1]]])).join('');
};
el('specialty').onchange();
el('method').textContent=screenResults.note;
el('reports').onchange=()=>{
  const later=el('reports').value==='later';
  const total=later?23:29;
  el('alarm-result').innerHTML=screenResults[el('reports').value].map(([name,n])=>score(name,[[later?'Descriptions':'Summaries',n/total,n+' / '+total]])).join('');
  el('report-note').textContent=later?'The models had to get all three answer orders right. The rule ran once per report. Astra only saw the summaries.':'Each model saw every summary three times with the answers in different positions. Always choosing “unspecified” would score 17 out of 29.';
};
el('reports').onchange();
