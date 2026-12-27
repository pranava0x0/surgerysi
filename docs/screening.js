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
const modelLinks={
  'Nemotron 3 Nano 4B':'https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-GGUF/tree/ba223d14e45525f7fae81db77ea8cabeb2fc6c25',
  'Gemma 4 E4B':'https://huggingface.co/google/gemma-4-E4B-it-qat-q4_0-gguf/tree/4b4a2c1d584be7264f87aac328a1bc739ce81b6c',
  'GPT-6.3 Astra':'https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/screening/models.md',
  'Keyword rule':'https://github.com/pranava0x0/surgerysi/blob/d30dbcc5e65be075dee1f77ffef388ec1870fe0d/reports/screening/later.md'
};
function score(name,rows,file){
  const label='<a href="'+modelLinks[name]+'">'+name+'</a>';
  const csv='<a class="score-file" href="'+reportRoot+file+'" aria-label="'+name+' scores CSV">Scores CSV</a>';
  return '<div class="score"><b>'+label+csv+'</b>'+rows.map(([label,value,text])=>'<div><span>'+label+'</span><span class="track" aria-hidden="true"><i style="width:'+value*100+'%"></i></span><span class="value">'+(text||((100*value).toFixed(1)+'%'))+'</span></div>').join('')+'</div>';
}
el('specialty').onchange=()=>{
  el('model-result').innerHTML=screenResults.scores.map(r=>score(r.name,[['Question + choices',r[el('specialty').value][0]],['Choices alone',r[el('specialty').value][1]]],'model-scores.csv')).join('');
};
el('specialty').onchange();
el('method').textContent=screenResults.note+' Astra is the recorded model name. We could not verify the exact build.';
el('reports').onchange=()=>{
  const key=el('reports').value;
  const label=key==='alarms'?'Summaries':'Descriptions';
  el('alarm-result').innerHTML=screenResults[key].map(([name,n,total])=>score(name,[[label,n/total,n+' / '+total]],key==='alarms'?'alarm-scores.csv':'later-scores.csv')).join('');
  const scope=key==='later'?'Excludes the self-test.':'Includes the self-test as positive.';
  el('report-note').textContent=key==='alarms'
    ? 'Historical scores on the original summaries. The exact Astra build is unverified. Models had to answer correctly in all three orders. Always choosing “unspecified” would score 17 out of 29.'
    : scope+' The rule ran once. Models had to answer correctly in all three orders. Astra only saw the earlier summaries.';
};
el('reports').onchange();
