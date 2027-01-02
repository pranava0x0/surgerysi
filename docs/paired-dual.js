'use strict';
const showDual=(()=>{
  const get=id=>document.getElementById('pdu-'+id);
  const ctx=get('image').getContext('2d');
  const faults={
    both:'Both lights run 4% fast.',
    short:'Only the short cycle runs 4% fast.',
    long:'Only the long cycle runs 4% fast.',
    slow:'Only the short cycle runs 4% slow.',
    missing:'Both cameras lose the long signal in frames five and seven.',
    clear:'The competing bright point is absent.'
  };
  let loading=false;
  function describe(c){
    const gap=c.startsWith('inner')?'narrow':'wide';
    const clock=c.includes('stable')?'Both clocks stay accurate.':'The target clock jumps by one tick.';
    const motion=c.endsWith('warp')?' Both images distort sideways.':'';
    return (faults[c]||'Both lights keep their nominal rate.')+' Glare leaves a '+gap+' gap. '+clock+motion;
  }
  function draw(m){
    const good=m.accepted-m.kept_misses;
    const back=480-m.accepted;
    ctx.clearRect(0,0,576,120);
    for(let i=0;i<480;i++){
      ctx.fillStyle=i<good?'#80f4d7':i<m.accepted?'#ffab80':'#94a9c0';
      ctx.fillRect((i%48)*12,Math.floor(i/48)*12,10,10);
    }
    get('good').textContent=good;
    get('bad').textContent=m.kept_misses;
    get('back').textContent=back;
    get('image').setAttribute('aria-label',good+' accepted within half a tick, '+m.kept_misses+
      ' accepted beyond half a tick, '+back+' camera clock fallbacks.');
    get('accepted').textContent=m.accepted?
      'The check accepted '+m.accepted+' readings. Their mean absolute error was '+m.kept_time.toFixed(3)+' ticks.':
      'The check rejected every reading. All positions used the camera clock.';
  }
  function update(){
    const kind=get('kind').value,side=get('side').value,c=get('case').value,limit=get('limit').value;
    const r=dualStudy.results[kind].table[side+'/'+c],m=r[limit];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=describe(c);
    draw(m);
    const names={center:'Center',across:'Short',within:'Within',long:'Long',dual:'Dual',[limit]:'Checked',truth:'True'};
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([key,name])=>{
      const row=r[key];
      return '<tr><th scope="row">'+name+'</th><td>'+row.time.toFixed(3)+'</td><td>'+
        row.interval.toFixed(3)+'</td><td>'+row.hits+'</td></tr>';
    }).join('');
    get('compare').textContent='Including fallbacks, '+m.misses+' checked times missed by more than half a tick. '+
      'The unchecked two-light reader missed by that much '+r.dual.misses+' times.';
  }
  get('kind').onchange=()=>{location.hash='imaging/dual'+(get('kind').value==='ports'?'/ports':'')};
  get('side').onchange=get('case').onchange=get('limit').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof dualStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-dual-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The timing results could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
