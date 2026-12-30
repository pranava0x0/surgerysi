'use strict';
const showGaps=(()=>{
  const get=id=>document.getElementById('pg-'+id);
  const rules={fit:'Original',horizon:'Horizon',past:'History',both:'Both signs',absolute:'Absolute',signed:'Signed'};
  const baselines={fit:'Original',latest:'Latest clear',row:'Row clock',prior:'Earlier slots',switch:'Switch'};
  const setups={
    'fixed/jitter':'Both cameras have variable delays. A bright point stays beside the mark.',
    'fixed/early':'The target arrives just before the next clear frame.',
    'fixed/late':'The next clear frame always arrives before the target.',
    'clean/jitter':'With no added bright point, only one candidate remains.',
    'jump/jitter':'The recorder jumps forward. The tracker reads the image clock, which stays accurate.',
    'copied/jitter':'The recorder jumps forward and the image clock copies the error.',
    'warp/jitter':'Both views stretch horizontally by different amounts across rows and over time.',
    'both/jitter':'Both views distort and the image clock copies the recorder jump.'
  };
  const descriptions={
    shared:'Every rule uses the original tracker’s last four positions. Only the time calculation changes.',
    own:'Each tracker stores its own choices, so an error can affect later decisions.',
    other:'The switch uses interpolation when both clear neighbors have arrived. Otherwise it uses the earlier slots.'
  };
  const effects={shared:'shared/both-shared/fit',own:'own/both-own/fit',other:'own/switch-own/prior'};
  function bar(n){
    return '<td><span style="width:'+n/1.5+'%" aria-hidden="true"></span>'+n+'</td>';
  }
  function change(d){
    if(!d)return 'matched the score of';
    const n=Math.abs(d);
    return 'made '+n+(d>0?' more':' fewer')+' correct '+(n===1?'choice':'choices')+' than';
  }
  function update(){
    const kind=get('kind').value,side=get('side').value,mode=get('mode').value,c=get('case').value;
    const row=gapStudy.results[kind][side+'/'+c];
    const base=mode==='other',prefix=mode==='shared'?'shared/':'own/';
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('results').tBodies[0].innerHTML=Object.entries(base?baselines:rules).map(([id,name])=>{
      const r=row.counts[prefix+id];
      return '<tr><th scope="row">'+name+'</th><td>'+r.hits+'</td>'+bar(r.gained)+bar(r.lost)+'</tr>';
    }).join('');
    get('heading').textContent=base?'Interpolation and earlier captures':mode==='shared'?'Holding the positions fixed':'How earlier choices affect the score';
    get('description').textContent=descriptions[mode];
    const a=row.counts[prefix+(base?'switch':'both')],b=row.counts[prefix+(base?'prior':'fit')];
    let summary=(base?'The switch ':'With the original gap sizes and the signs restored, the tracker ')+change(a.hits-b.hits)+(base?' the earlier-slot tracker.':' the original rule.');
    if(row.effects){
      const [d,lo,hi]=row.effects[effects[mode]];
      summary+=' The difference was '+d.toFixed(1)+' percentage points (paired 95% interval '+lo.toFixed(1)+' to '+hi.toFixed(1)+').';
    }
    get('finding').textContent=summary;
    get('setup').textContent=setups[c];
    get('timing').textContent='The next clear frame arrived before camera '+side+'’s target frame in '+row.later+
      ' decisions. The image clock placed the target before the last observation in '+row.negative+'.';
  }
  get('kind').onchange=()=>{location.hash='imaging/gaps'+(get('kind').value==='ports'?'/ports':'')};
  get('case').onchange=get('side').onchange=get('mode').onchange=update;
  let loading=false;
  return kind=>{
    get('kind').value=kind;
    if(typeof gapStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-gaps-data.js';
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
