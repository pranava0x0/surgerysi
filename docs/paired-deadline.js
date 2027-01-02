'use strict';
const showDeadline=(()=>{
  const get=id=>document.getElementById('pt-'+id);
  const names={fit:'Tracker',prior:'Earlier slots',latest:'Latest clear',mid:'Midpoint',stamp:'Recorder',row:'Row clock'};
  const conditions={
    fixed:'The bright point stays six pixels to one side of the mark.',
    moving:'A second simulated path sets the bright point’s column in the same row.',
    clean:'Each image has one peak, so the tracker has no competing point to choose.',
    jump:'The recorder gains two ticks from frame five. The image clock remains accurate.',
    copied:'The recorder and the image clock gain two ticks from frame five.',
    warp:'A horizontal distortion varies with row and time in both views.',
    both:'Both views distort. The recorder and image clock gain two ticks from frame five.'
  };
  let loading=false;
  function update(){
    const kind=get('kind').value,side=get('side').value,c=get('case').value;
    const row=deadlineStudy.results[kind][side+'/'+c];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([key,name])=>{
      const a=row.early[key].hits,b=row.late[key].hits,d=b-a;
      return '<tr><th scope="row">'+name+'</th><td>'+a+'</td><td>'+b+
        '</td><td><span>'+(d>0?'+':'')+d+'</span><i aria-hidden="true" class="'+(d>0?'gain':'loss')+'" style="--gain:'+d+'"></i></td></tr>';
    }).join('');
    get('heading').textContent='Camera '+side+' with a clear view from '+(side==='A'?'B':'A');
    get('setup').textContent=conditions[c]+(['fixed','moving','clean'].includes(c)?'':' The bright point stays six pixels from the mark.');
    get('limit').textContent=c==='moving'?
      'The detector left out the original column in '+row.absent+' decisions. In '+row.coincident+
      ' others, both points shared a column.':'The detector kept the original column in every decision.';
    if(row.effects){
      const [d,low,high]=row.effects.mid_late_fit;
      get('change').textContent='After the clear image arrived, the midpoint scored '+d.toFixed(1)+
        ' percentage points above the tracker. The paired 95% bootstrap interval was '+low.toFixed(1)+' to '+high.toFixed(1)+' points.';
    }else{
      get('change').textContent='Across 96 paths, the tracker got all five decisions right on '+
        row.early.fit.full+' paths before the extra image and '+row.late.fit.full+' after.';
    }
  }
  get('kind').onchange=()=>{location.hash='imaging/deadline'+(get('kind').value==='ports'?'/ports':'')};
  get('case').onchange=get('side').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof deadlineStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-deadline-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The counts could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
