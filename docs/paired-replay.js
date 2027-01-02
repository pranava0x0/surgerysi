'use strict';
const showReplay=(()=>{
  const get=id=>document.getElementById('py-'+id);
  const methods={raw:'Raw',forward:'Forward',retime:'Retime',replay:'Replay',clean:'Accurate strip'};
  const setups={
    sparse:'The image clock jumps. Trigger records arrive one frame late and some never arrive.',
    immediate:'The image clock jumps. A trigger record arrives with every image.',
    delayed:'The image clock jumps. Each trigger record arrives one frame later.',
    stable:'Neither clock changes. A second bright point still competes with the mark.',
    stamp:'The recorder jumps. The tracker reads the strip, which stays accurate.',
    common:'The same jump reaches the strip and the trigger. They still agree, so the tracker misses the fault.',
    trigger:'Only the trigger changes. The tracker mistakes the disagreement for a fault in the strip.',
    brief:'The strip returns to its original time before the record of the jump arrives.',
    warp:'The two views distort across rows and over time. The clocks stay accurate.',
    warped_step:'Both views distort as the target camera’s image clock jumps.',
    clear:'The clock jumps but each image has only one candidate. Even a wrong time can yield the right column.'
  };
  function update(){
    const kind=get('kind').value,side=get('side').value,c=get('case').value;
    const r=replayStudy.results[kind][side+'/'+c];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    for(const [key,bar] of [['changed','strip'],['flagged','alert']]){
      get(key).textContent=r[key]+' / '+replayStudy.n;
      get(bar).style.width=(100*r[key]/replayStudy.n)+'%';
    }
    get('setup').textContent=setups[c];
    get('results').tBodies[0].innerHTML=Object.entries(methods).map(([key,name])=>{
      const v=r.counts[key];
      return '<tr><th scope="row">'+name+'</th><td>'+v.hits+'</td><td>'+v.gained+'</td><td>'+v.lost+'</td></tr>';
    }).join('');
    const d=r.counts.replay.hits-r.counts.retime.hits;
    let text='Replay changed '+r.revisions+' earlier '+(r.revisions===1?'choice':'choices')+' in memory. ';
    text+=d===0?'Replay and retiming alone had the same total score.':
      'Compared with retiming alone, replay made '+Math.abs(d)+(d>0?' more':' fewer')+' correct '+(Math.abs(d)===1?'choice.':'choices.');
    if(r.effects){
      const [mean,lo,hi]=r.effects['replay-raw'];
      text+=' Replay improved on the raw clock by '+mean.toFixed(1)+' percentage points (paired 95% interval '+lo.toFixed(1)+' to '+hi.toFixed(1)+').';
    }
    get('finding').textContent=text;
    get('timing').textContent='The offset estimate for camera '+side+' was correct in '+r.exact+' of 480 decisions, including times when no correction was needed.';
  }
  get('kind').onchange=()=>{location.hash='imaging/replay'+(get('kind').value==='ports'?'/ports':'')};
  get('case').onchange=get('side').onchange=update;
  let loading=false;
  return kind=>{
    get('kind').value=kind;
    if(typeof replayStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-replay-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The results could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
