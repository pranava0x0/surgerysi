'use strict';
const showReadout=(()=>{
  const get=id=>document.getElementById('pu-'+id);
  const ctx=get('image').getContext('2d');
  const tests={
    outer:'Glare leaves four rows at each edge. The gap spans 2.85 ticks, more than half a light cycle.',
    inner:'Moving both strips inward by four rows reduces the gap to 2.39 ticks, just under half a cycle.',
    split:'Only the first and last eight rows remain visible.',
    full:'All 56 rows remain visible.',
    top:'Only the first 16 rows remain visible.',
    middle:'Only the middle 16 rows remain visible.',
    stable:'Glare separates the strips. Both cameras keep accurate time.',
    clear:'The tracker sees only the original point.',
    warp:'The image bends sideways during each scan. Both clocks stay accurate.',
    warped_step:'The image bends sideways during each scan.',
    shared:'Both camera clocks jump by one tick in the same direction.'
  };
  const names={center:'Center',fixed:'Fixed',across:'Across',within:'Within',oracle:'True'};
  let loading=false;
  function draw(e){
    ctx.fillStyle='#0b2237';
    ctx.fillRect(0,0,640,224);
    e.pixels.forEach((v,j)=>{
      ctx.fillStyle='rgb('+[v,v,v].join(',')+')';
      ctx.fillRect(20+(j%4)*30,4*Math.floor(j/4),29,4);
    });
    const shifts=[e.actual,e.fits.across,e.fits.within];
    const labels=[];
    shifts.forEach((v,i)=>{
      const x=240+i*160;
      ctx.fillStyle='#38536c';
      ctx.fillRect(x-1,0,2,224);
      ctx.strokeStyle=['#fff','#ffb591','#80f4d7'][i];
      ctx.lineWidth=6;
      ctx.beginPath();
      ctx.moveTo(x-31*v,0);
      ctx.lineTo(x+31*v,224);
      ctx.stroke();
      const label=(v<0?'−':'+')+Math.abs(v*2).toFixed(2);
      get('values').children[i+1].textContent=label;
      labels.push(label);
    });
    get('image').setAttribute('aria-label','Light strip and top-to-bottom time shifts in ticks. True '+labels[0]+', across '+labels[1]+', within '+labels[2]+'.');
  }
  function update(){
    const kind=get('kind').value,side=get('side').value,c=get('case').value,key=side+'/'+c;
    const follow=c==='inner'||c==='outer';
    const group=readoutStudy[follow?'followup':'results'][kind],r=group.table[key];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    let description=tests[c];
    if(!description){
      description='The light runs 4% '+(c.startsWith('fast')?'fast. ':'slow. ');
      description+=c.endsWith('_pos')?'The target clock jumps forward one tick.':
        c.endsWith('_neg')?'The target clock jumps back one tick.':'Both clocks stay accurate.';
    }else if(!['stable','warp','shared'].includes(c)){
      description+=' The target clock jumps by one tick.';
    }
    get('setup').textContent=description;
    get('total').textContent=(follow?'Follow-up':'Initial test')+' on 96 simulated paths. Errors are in ticks. Correct directions and hits are out of 480 frames.';
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([method,name])=>{
      const m=r[method];
      return '<tr><th scope="row">'+name+'</th><td>'+m.time.toFixed(3)+'</td><td>'+m.interval.toFixed(3)+'</td><td>'+
        (m.direction??'—')+'</td><td>'+m.hits+'</td></tr>';
    }).join('');
    const effect=group.effects[key+'/hits/within-across'];
    if(effect){
      const delta=effect[0];
      const change=delta===0?'Both fits found the correct column equally often.':
        'Fitting within strips changed tracking accuracy by '+(delta>0?'+':'')+delta.toFixed(2)+
        ' percentage points compared with bridging the gap.';
      get('compare').textContent=change+' The paired 95% interval was '+effect[1].toFixed(2)+' to '+
        effect[2].toFixed(2)+' points.';
    }else{
      get('compare').textContent=['full','top','middle'].includes(c)?
        'All visible rows are adjacent, so the two fitted readers use the same measurements.':
        'Across bridges the gap. Within estimates the scan rate from changes inside each strip.';
    }
    draw(readoutStudy.examples[kind][key]);
  }
  get('kind').onchange=()=>{location.hash='imaging/readout'+(get('kind').value==='ports'?'/ports':'')};
  get('side').onchange=get('case').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof readoutStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-readout-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The scans could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
