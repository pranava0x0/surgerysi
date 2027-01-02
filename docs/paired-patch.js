'use strict';
const showPatch=(()=>{
  const get=id=>document.getElementById('pk-'+id);
  const ctx=get('image').getContext('2d');
  const tests={
    shared:'Both camera clocks jump by 1.6 ticks in the same direction.',
    step:'Only the target camera clock jumps by 1.6 ticks.',
    stable:'The clocks are stable and both patches are visible.',
    drift:'The beacon rate changes by 8%. Both camera clocks stay accurate.',
    drifting_step:'The beacon runs 8% fast or slow. The target clock jumps in the same direction.',
    cover:'Only the top 16 target rows remain visible. The clocks stay accurate.',
    covered_step:'Only the top 16 target rows remain visible when the target clock jumps.',
    combined:'The beacon drifts, the target clock jumps and only the top 16 target rows remain visible.',
    glare:'The middle 32 target rows saturate. The target clock jumps.',
    missing:'The target patch disappears in frames five and seven. The target clock jumps.',
    warp:'Both views distort as the mark moves. The clocks stay accurate.',
    warped_step:'Both views distort. The target clock jumps and its patch is partly covered.',
    clear:'The target clock jumps. Without the competing bright point, only one candidate remains.'
  };
  const names={raw:'Raw',pool:'Pooled',rotate:'Rotated',relative:'Relative'};
  const cells=Array.from({length:8},()=>get('readout').appendChild(document.createElement('span')));
  let example,loading=false;
  function draw(){
    const row=Number(get('row').value);
    const parts=[];
    ctx.fillStyle='#0b2237';
    ctx.fillRect(0,0,640,224);
    for(const [i,key] of ['target','reference'].entries()){
      const pixels=example[key],x=12+320*i;
      pixels.forEach((v,j)=>{
        ctx.fillStyle='rgb('+[v,v,v].join(',')+')';
        ctx.fillRect(x+(j%4)*74,4*Math.floor(j/4),73,4);
      });
      const y=(row-1)*4;
      ctx.fillStyle='#11e4bf';
      ctx.fillRect(x-10,y,316,2);
      const values=pixels.slice(y,y+4);
      values.forEach((v,j)=>cells[i*4+j].textContent=v);
      parts.push(values.join(' '));
    }
    get('number').textContent=row+' / 56';
    get('row').setAttribute('aria-valuetext','Row '+row+', target '+parts[0]+', reference '+parts[1]);
    get('image').setAttribute('aria-label','Target and reference light patches. Row '+row+' target values '+parts[0]+', reference values '+parts[1]+'.');
  }
  function update(){
    const kind=get('kind').value,side=get('side').value,c=get('case').value,key=side+'/'+c;
    const r=patchStudy.results[kind].table[key],j=patchStudy.followup[kind][key];
    example=patchStudy.examples[kind][key];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('labels').children[0].textContent='Target '+side+' · frame 7';
    get('labels').children[1].textContent='View '+(side==='A'?'B':'A')+' · frame '+example.slot;
    get('setup').textContent=tests[c];
    get('total').textContent='Mean error in ticks and readings used across '+r.n+' frames from the assigned onset. Hits cover all 480 decisions.';
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([key,name])=>{
      const m=r[key];
      return '<tr><th scope="row">'+name+'</th><td>'+m.mae.toFixed(3)+'</td><td>'+m.used+'</td><td>'+m.hits+'</td></tr>';
    }).join('');
    get('compare').textContent='From onset, timing error exceeded half a tick in '+r.rotate.misses+
      ' frames with row rotation and '+r.relative.misses+' with the other camera as a reference.';
    get('joint').hidden=!j;
    if(j){
      const [d,lo,hi]=j.effect;
      get('repeat').textContent='On 96 new paths, correcting both cameras gave '+j.both+
        ' hits out of 480. Correcting the target alone gave '+j.target+', the other camera alone '+j.other+
        ' and neither '+j.neither+'. The difference between both and target alone was '+d.toFixed(1)+
        ' percentage points (paired 95% interval '+lo.toFixed(1)+' to '+hi.toFixed(1)+').';
    }
    draw();
  }
  get('row').oninput=draw;
  get('kind').onchange=()=>{location.hash='imaging/patch'+(get('kind').value==='ports'?'/ports':'')};
  get('side').onchange=get('case').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof patchStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-patch-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The patches could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
