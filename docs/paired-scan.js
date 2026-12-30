'use strict';
const showScan=(()=>{
  const get=id=>document.getElementById('pscan-'+id);
  const ctx=get('image').getContext('2d');
  const names={first:'First',pair:'Pair',center:'Center',row:'Row',check:'Row + check'};
  const conditions={
    opposed:'The first sensor reads downward and the second reads upward.',
    same:'Both sensors start at the top and read downward.',
    reverse:'The first sensor reads upward and the second reads downward.',
    global:'All rows see the point at the same instant.',
    jump:'Both recorders gain two ticks at tick 15. The independent strips keep exposure time.',
    post:'Both recorders gain two ticks at tick 15. The strips copy the recorder after capture.',
    glare:'At tick 15 a brighter spot on the second sensor draws the tracker away. The spot stays below saturation.',
    bright:'At tick 15 the bright spot on the second sensor saturates.',
    glare_jump:'At tick 15 both recorders gain two ticks and unsaturated glare appears in the second view.',
    warp:'A horizontal distortion moves the point in both views. Its size changes with row and time.',
    warp_jump:'Both views distort and the recorders gain two ticks at tick 15.'
  };
  const shifts={
    ring:'For the ring, mean error rose from 0.15 to 0.31 px when using row times instead of center times at frame centers. Halfway between frames it fell from 0.83 to 0.74 px.',
    ports:'For the inlet, mean error rose from 0.19 to 0.53 px when using row times instead of center times at frame centers. Halfway between frames it fell from 1.54 to 1.43 px.'
  };
  let loading=false;
  function line(x,y,u,v,color,width=3){
    ctx.strokeStyle=color;
    ctx.lineWidth=width;
    ctx.beginPath();
    ctx.moveTo(x,y);
    ctx.lineTo(u,v);
    ctx.stroke();
  }
  function draw(){
    const c=get('case').value, g=scanStudy.demos[get('kind').value][c];
    const j=+get('frame').value, i=j+1, tick=scanStudy.ticks[i];
    const white='#eff8ff',orange='#ffb482',mint='#70f5d3';
    ctx.fillStyle='#091d30';
    ctx.fillRect(0,0,800,546);
    ctx.font='600 32px system-ui';
    g.views[i].forEach(({pixels,strip},side)=>{
      const o=g.obs[i][side], x=26+394*side;
      ctx.fillStyle=white;
      ctx.fillText((side?'B':'A')+'   '+o.row.toFixed(2)+' ticks',x,43);
      ctx.fillStyle='#020e19';
      ctx.fillRect(x,62,320,224);
      for(const [k,v] of pixels){
        ctx.fillStyle='rgb('+v+','+v+','+v+')';
        ctx.fillRect(x+4*(k%80),62+4*Math.floor(k/80),4,4);
      }
      strip.forEach((b,r)=>{
        const t=Math.min(1,Math.max(0,.5+(b/8-g.stamps[i])/3));
        ctx.fillStyle='rgb(60,'+Math.round(55+184*t)+',246)';
        ctx.fillRect(x+330,62+r*4,25,4);
      });
      const u=x+4*o.p[0]+2,v=64+4*o.p[1];
      line(x,v,u-18,v,'#80d7ff',2);
      line(u+18,v,x+355,v,'#80d7ff',2);
      ctx.beginPath();
      ctx.arc(u,v,18,0,2*Math.PI);
      ctx.lineWidth=3;
      ctx.stroke();
    });
    const errors=id=>g.paths[id].map(([x,y],k)=>Math.hypot(x-g.truth[k][0],y-g.truth[k][1]));
    const center=errors('center'), row=errors('row');
    const max=Math.max(.1,...center,...row);
    const X=k=>110+106*k,Y=e=>510-124*e/max;
    ctx.fillStyle=white;
    ctx.fillText('Error (px)',24,344);
    ctx.font='28px system-ui';
    ctx.fillText(max.toFixed(2),12,397);
    ctx.fillText('0',60,518);
    ctx.font='600 32px system-ui';
    line(100,386,746,386,'#516579',2);
    line(100,510,746,510,'#90a8bf',2);
    line(X(j),366,X(j),527,white,2);
    for(const [values,color,label,x] of [[center,orange,'Center',272],[row,mint,'Row',560]]){
      ctx.fillStyle=color;
      ctx.fillText(label+' '+values[j].toFixed(2),x,344);
      ctx.setLineDash(label==='Row'?[14,9]:[]);
      for(let k=1;k<7;k++)line(X(k-1),Y(values[k-1]),X(k),Y(values[k]),color,5);
      ctx.setLineDash([]);
      ctx.beginPath();
      ctx.arc(X(j),Y(values[j]),10,0,2*Math.PI);
      ctx.fill();
    }
    get('tick').value=tick;
    get('frame').setAttribute('aria-valuetext','Tick '+tick);
    const times=g.obs[i].map(o=>o.row.toFixed(2)).join(' and ');
    get('state').textContent='Recorder tick '+g.stamps[i]+'. Fitted row times '+times+
      ' ticks. Center error '+center[j].toFixed(2)+' px, row error '+row[j].toFixed(2)+' px.';
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,r=scanStudy.results[kind].table[c];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('shift').textContent='A separate test used 64 new paths with clean opposing scans. '+shifts[kind];
    get('condition').textContent=conditions[c];
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([m,label])=>
      '<tr><th scope="row">'+label+'</th><td>'+r.error[m].toFixed(2)+'</td><td>'+r.misses[m]+'</td></tr>').join('');
    draw();
  }
  get('kind').onchange=()=>{location.hash='imaging/scan'+(get('kind').value==='ports'?'/ports':'')};
  get('case').onchange=update;
  get('frame').oninput=draw;
  return kind=>{
    get('kind').value=kind;
    if(typeof scanStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const s=document.createElement('script');
    s.src='paired-scan-data.js';
    s.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    s.onerror=()=>{
      loading=false;
      get('loading').textContent='The scans could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(s);
  };
})();
