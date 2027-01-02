'use strict';
const showSignal = (() => {
  const get = key => document.getElementById('ps-'+key);
  const ctx = get('frame').getContext('2d');
  const color = {mint:'#80ffde', apricot:'#ffbd8e', ivory:'#e9f6ff'};
  const signed = n => n>0?'+'+n:String(n).replace('-', '−');
  let loading=false;

  function drawImage(bytes,x,y,width,scale,type){
    const tile=document.createElement('canvas');
    tile.width=width;
    tile.height=56;
    const raster=tile.getContext('2d'), buffer=raster.createImageData(width,56);
    const data=atob(bytes);
    for(let i=0;i<data.length;i++){
      const v=data.charCodeAt(i);
      const pixel=type==='camera'?[v*.6,v*1.2,v*1.5]:type==='rail'?[v*.45+20,v+36,v+48]:[v+5,v+12,v+18];
      buffer.data.set([...pixel,255],i*4);
    }
    raster.putImageData(buffer,0,0);
    ctx.imageSmoothingEnabled=false;
    ctx.drawImage(tile,x,y,width*scale,56*scale);
  }

  function draw(demo,scene,stamps,row,truth){
    ctx.fillStyle='#0a1e30';
    ctx.fillRect(0,0,920,412);
    drawImage(demo.camera,12,54,80,6,'camera');
    ctx.fillStyle=color.ivory;
    ctx.font='600 30px system-ui';
    ctx.fillText('Camera at tick 7',15,37);
    ctx.fillText('Section stamps',518,37);
    [row.right-1,row.right].forEach((index,i)=>{
      const [field,rail]=demo.frames[scene][index], y=54+180*i;
      drawImage(rail,518,y,15,3,'rail');
      drawImage(field,566,y,80,3,'section');
      ctx.fillText(stamps[index],830,y+96);
    });
    const point=([x,y])=>[15+6*x,57+6*y];
    const [x,y]=point(row.positions.local),[u,v]=point(truth);
    ctx.lineWidth=5;
    ctx.strokeStyle=color.mint;
    ctx.beginPath();
    ctx.arc(x,y,20,0,Math.PI*2);
    ctx.stroke();
    ctx.strokeStyle=color.apricot;
    ctx.beginPath();
    ctx.moveTo(u-14,v);ctx.lineTo(u+14,v);
    ctx.moveTo(u,v-14);ctx.lineTo(u,v+14);
    ctx.stroke();
  }

  function decode(demo,channel,stamps,trial){
    const bits=n=>n.toString(2).padStart(3,'0');
    const codes=demo.signals[channel], shifts=[-2,0,2];
    const line=(title,items)=>'<div><span>'+title+'</span>'+items.map(t=>'<code>'+t+'</code>').join('')+'</div>';
    get('pulses').innerHTML=line('Stamp',stamps.slice(1))+
      line('Signal',codes.map(n=>n===null?'—':bits(n)))+
      shifts.map(d=>line(signed(d)+' ticks',codes.map((n,i)=>{
        if(n===null)return '—';
        return [...bits(demo.ref[stamps[i+1]-d])].map((b,j)=>bits(n)[j]===b?b:'<b>'+b+'</b>').join('');
      }))).join('');
    get('decode').textContent='Underlined bits differ. Mismatches for −2, 0 and +2 ticks were '+
      trial.costs.join(', ')+'. '+(trial.tie?'The best scores tied.':'The best fit was '+signed(trial.shift)+' ticks.');
  }

  function explain(){
    const {demos}=signalStudy;
    const kind=get('kind').value, jump=Number(get('jump').value);
    const scene=get('scene').value, channel=get('channel').value;
    const demo=demos[kind], trial=demo.trials[[channel,jump,scene].join('/')];
    const stamps=demo.times.map((t,i)=>i===0?t:t+jump);
    const tick=Number(get('tick').value), row=trial.rows[tick-10], truth=demo.labels[tick-10];
    const [x,y]=row.positions.local;
    const delta=Math.hypot(x-truth[0],y-truth[1]);
    draw(demo,scene,stamps,row,truth);
    get('time').textContent=tick;
    const decision=row.accept?(delta>2?'Kept despite a miss over 2 px.':'Kept within 2 px.'):trial.tie?'Withheld because the pulse scores tied.':'Withheld because a contributing frame saturated.';
    get('point').textContent='Estimated jump '+signed(trial.shift)+' ticks. Local error '+delta.toFixed(2)+' px. '+decision;
    return {kind,jump,scene,channel,demo,stamps,trial};
  }

  function update(){
    const {kind,jump,scene,channel,demo,stamps,trial}=explain();
    decode(demo,channel,stamps,trial);
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    const stats=signalStudy.tests[kind][[channel,jump,scene].join('/')];
    const labels={hold:'Hold still',recorded:'Recorded time',pulse:'Pulse timing',median:'Pulse + median',local:'Pulse + local',known:'Known + local'};
    get('count').textContent='The estimated clock shift was correct in '+stats.correct+' of '+stats.parents+
      ' sequences.'+(stats.ties?' The reader kept the recorded time in '+stats.ties+
        (stats.ties===1?' tied vote.':' tied votes.'):' No votes tied.');
    get('bars').innerHTML=Object.entries(labels).map(([key,name])=>{
      const v=stats.mean[key];
      return '<div class="pv-bar" data-ps="'+key+'"><span>'+name+'</span><i style="width:'+v/16*100+'%"></i><b>'+v.toFixed(2)+' px</b></div>';
    }).join('');
    const gain=stats.mean.recorded-stats.mean.pulse;
    const effects=signalStudy.contrasts[kind];
    let text='Across '+stats.queries+' hidden positions, pulse timing '+
      (Math.abs(gain)<.005?'changed mean error by less than 0.01 px.':(gain>0?'reduced':'increased')+' mean error by '+Math.abs(gain).toFixed(2)+' px.');
    if(channel==='normal' && scene==='clean' && jump!==0){
      const [lo,hi]=effects[jump].interval;
      text+=' The paired 95% interval for the reduction was '+lo.toFixed(2)+' to '+hi.toFixed(2)+' px.';
    }else if(channel==='normal' && scene==='bend' && jump===0){
      const {mean,interval:[lo,hi]}=effects.spatial;
      text='Local correction reduced error by '+mean.toFixed(2)+' px compared with a single median shift (paired 95% interval '+lo.toFixed(2)+' to '+hi.toFixed(2)+' px).';
    }
    get('effect').textContent=text;
    get('calls').textContent='The rule kept '+stats.accepted+' of '+stats.queries+' estimates. Among these, '+stats.selected_misses.local+
      ' missed by more than 2 px with the local correction and '+stats.selected_misses.pulse+' with pulse timing alone.';
  }

  get('kind').onchange=()=>{location.hash='imaging/signal'+(get('kind').value==='ports'?'/ports':'')};
  for(const key of ['jump','channel','scene'])get(key).onchange=update;
  get('tick').oninput=explain;
  return kind=>{
    get('kind').value=kind;
    if(typeof signalStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-signal-data.js';
    script.onload=()=>{
      get('loading').hidden=true;
      get('lab').hidden=false;
      update();
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Replay unavailable. Open this experiment again to retry.';
    };
    document.head.appendChild(script);
  };
})();
