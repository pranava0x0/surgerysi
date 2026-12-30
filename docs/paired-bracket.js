'use strict';
const showBracket=(()=>{
  const get=id=>document.getElementById('pb-'+id);
  const ctx=get('image').getContext('2d');
  const names={stamp:'Recorder',center:'Center',row:'Row',pool:'Pooled',check:'Checked'};
  const timing={
    zero:'Both frame centers fall on the target ticks.',
    quarter:'Both frame centers fall 0.75 ticks before the target.',
    half:'Both frame centers fall 1.5 ticks before the target.',
    early:'A’s frame center falls 0.75 ticks before the target and B’s falls 0.75 ticks after.',
    late:'B’s frame center falls 0.75 ticks before the target and A’s falls 0.75 ticks after.'
  };
  const conditions={
    clean:'The sensors scan in opposite directions.',
    same:'Both sensors read downward.',
    global:'Each sensor reads all its rows at once.',
    jump:'B’s recorder gains two ticks from frame five. Its clock strip stays accurate.',
    copied:'B’s recorder and clock strip both gain two ticks from frame five.',
    glare:'A bright spot draws B away from the mark in frame five.',
    warp:'Both images distort horizontally as the mark moves.',
    both:'Glare affects B’s fifth frame. Its recorder and clock strip gain two ticks from that frame onward.'
  };
  const near={ring:[0,3,31,56],ports:[4,9,35,55]};
  let loading=false;

  function line(x,y,u,v,color,width=3){
    ctx.strokeStyle=color;
    ctx.lineWidth=width;
    ctx.beginPath();
    ctx.moveTo(x,y);
    ctx.lineTo(u,v);
    ctx.stroke();
  }
  function dot(x,y,r,color){
    ctx.beginPath();
    ctx.arc(x,y,r,0,Math.PI*2);
    ctx.fillStyle=color;
    ctx.fill();
  }
  function draw(){
    const key=get('shift').value+'/'+get('case').value;
    const g=bracketStudy.demos[get('kind').value][key];
    const j=+get('frame').value,t=bracketStudy.ticks[j];
    const colors=['#7cdbff','#c9b1ff'],white='#eff8ff',mint='#78ffdd',peach='#ffb380';
    const obs=g.obs.flatMap((stream,s)=>stream.map((o,i)=>({...o,s,drop:i===g.dropped[s]})));
    const kept=obs.filter(o=>!o.drop).sort((a,b)=>a.row-b.row);
    const a=kept.filter(o=>o.row<=t).pop(),b=kept.find(o=>o.row>=t);
    const xs=obs.map(o=>o.p[0]).concat(g.truth.map(p=>p[0]));
    const lo=Math.floor(Math.min(...xs))-1,hi=Math.ceil(Math.max(...xs))+1;
    const X=u=>68+23*u,Y=x=>400-191*(x-lo)/(hi-lo);
    ctx.fillStyle='#091d30';
    ctx.fillRect(0,0,800,498);
    ctx.font='600 32px system-ui';
    for(const [i,y] of [42,98].entries()){
      ctx.fillStyle=colors[i];
      ctx.fillText(i?'B':'A',21,y+10);
      line(65,y,773,y,'#4f6783',2);
    }
    ctx.fillStyle=white;
    ctx.fillText('Horizontal position (px)',22,165);
    ctx.fillText('Tick '+t,620,165);
    ctx.fillText(hi,12,220);
    ctx.fillText(lo,12,411);
    for(const y of [209,400])line(65,y,773,y,'#4f6783',2);
    line(X(t),8,X(t),126,white,2);
    line(X(t),190,X(t),421,white,2);
    line(X(a.row),Y(a.p[0]),X(b.row),Y(b.p[0]),mint,6);
    for(const o of obs){
      const x=X(o.row), y=Y(o.p[0]);
      for(const v of [42+56*o.s,y]){
        if(o.drop){
          line(x-9,v-9,x+9,v+9,peach,5);
          line(x-9,v+9,x+9,v-9,peach,5);
        }else{
          const selected=o.row===a.row||o.row===b.row;
          if(selected)dot(x,v,15,white);
          dot(x,v,selected?10:7,colors[o.s]);
        }
      }
    }
    const u=X(t),v=Y(g.truth[j][0]);
    dot(u,Y(g.paths.check[j][0]),10,mint);
    line(u-14,v,u+14,v,peach,6);
    line(u,v-14,u,v+14,peach,6);
    ctx.fillStyle=peach;
    ctx.fillText('+ Target',25,471);
    ctx.fillStyle=mint;
    ctx.fillText('● Estimate',280,471);
    ctx.fillStyle=peach;
    ctx.fillText('× Dropped',565,471);
    const err=m=>Math.hypot(...g.paths[m][j].map((v,i)=>v-g.truth[j][i])).toFixed(2);
    const stamp=o=>(o.s?'B':'A')+' at '+o.row.toFixed(2);
    get('tick').value=t;
    get('frame').setAttribute('aria-valuetext','Tick '+t);
    get('state').textContent='Checked uses '+stamp(a)+(a===b?'':' and '+stamp(b))+
      ' ticks. Pooled error '+err('pool')+' px, checked error '+err('check')+' px.';
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,shift=get('shift').value;
    const r=bracketStudy.results[kind].table[shift+'/'+c];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=timing[shift]+' '+conditions[c];
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([m,label])=>
      '<tr><th scope="row">'+label+'</th><td>'+r.error[m].toFixed(2)+'</td><td>'+r.misses[m]+'</td></tr>').join('');
    get('count').textContent='The check dropped '+r.removed+' observations'+
      (['glare','both'].includes(c)?', including '+r.hit+' of 64 glare spots.':'.');
    get('bars').innerHTML=near[kind].map((v,i)=>'<div class="pv-bar"><span>'+
      (i?4*i+' px':'Clean')+'</span><i style="width:'+100*v/64+'%"></i><b>'+v+'/64</b></div>').join('');
    get('trade').textContent=kind==='ports'?
      'On clean paths the check increased mean error from 0.49 to 0.70 px. With glare 12 pixels away it reduced error from 1.27 to 0.79 px.':
      'With glare four pixels away the check changed mean error from 0.52 to 0.53 px. At 12 pixels it reduced error from 1.12 to 0.44 px.';
    draw();
  }

  get('kind').onchange=()=>{location.hash='imaging/bracket'+(get('kind').value==='ports'?'/ports':'')};
  get('case').onchange=get('shift').onchange=update;
  get('frame').oninput=draw;
  return kind=>{
    get('kind').value=kind;
    if(typeof bracketStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const s=document.createElement('script');
    s.src='paired-bracket-data.js';
    s.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    s.onerror=()=>{
      loading=false;
      get('loading').textContent='The observations could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(s);
  };
})();
