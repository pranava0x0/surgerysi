'use strict';
// Load only on entering the paired-view experiment.
const showPaired = (() => {
  const get = key => document.getElementById('pv-'+key);
  const canvas = get('frame'), ctx = canvas.getContext('2d');
  const tile = document.createElement('canvas');
  tile.width=80;
  tile.height=56;
  const raster=tile.getContext('2d');
  let loading=false;

  function image(encoded, x, y, scale, mirror){
    const bytes=atob(encoded), pixels=raster.createImageData(80,56);
    for(let i=0; i<bytes.length; i++){
      const v=bytes.charCodeAt(i);
      pixels.data.set(mirror ? [v,v,v,255] : [.55*v,1.2*v,1.5*v,255],4*i);
    }
    raster.putImageData(pixels,0,0);
    ctx.save();
    ctx.translate(x+(mirror?80*scale:0),y);
    ctx.scale(mirror?-scale:scale,scale);
    ctx.imageSmoothingEnabled=false;
    ctx.drawImage(tile,0,0);
    ctx.restore();
  }

  function draw(demo, trial, row, donor, tick){
    ctx.fillStyle='#081929';
    ctx.fillRect(0,0,800,420);
    image(demo.camera[Math.min(7,tick)],12,60,6,false);
    ctx.fillStyle='#e5f1ff';
    ctx.font='600 27px system-ui';
    ctx.fillText(row?'Last camera view · 7':'Camera · '+tick,18,39);
    ctx.fillText('Section stamps',528,39);
    const right=row?row.right:Math.max(1,trial.stamps.findIndex(t=>t>=tick+trial.delta));
    [right-1,right].forEach((i,j)=>{
      const y=60+180*j;
      image((donor?demo.unpaired:demo.section)[i],524,y,3,true);
      ctx.fillStyle='#ffffff';
      ctx.fillText(trial.stamps[i],530,y+32);
    });
    if(!row)return;
    const [x,y]=row.positions.fit, [u,v]=row.truth;
    const a=15+x*6, b=63+y*6, c=15+u*6, d=63+v*6;
    ctx.lineWidth=4;
    ctx.strokeStyle='#7fffe4';
    ctx.beginPath();
    ctx.arc(a,b,19,0,Math.PI*2);
    ctx.stroke();
    ctx.strokeStyle='#ffaf80';
    ctx.beginPath();
    ctx.moveTo(c-12,d);ctx.lineTo(c+12,d);
    ctx.moveTo(c,d-12);ctx.lineTo(c,d+12);
    ctx.stroke();
  }

  function update(){
    const kind=get('geometry').value, key=get('case').value;
    const demo=pairedData.demos[kind], trial=demo[key], tick=Number(get('tick').value);
    const row=trial.replay[tick-8], stats=pairedData.tests[kind][key];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    draw(demo,trial,row,key==='donor',tick);
    get('key').style.visibility=row?'visible':'hidden';
    get('time').textContent=tick+' of 13';
    if(row){
      const [x,y]=row.positions.fit;
      const error=Math.hypot(x-row.truth[0],y-row.truth[1]);
      const verdict=row.score>=pairedData.cutoff?'accepted':'withheld';
      get('explain').textContent='Fitted offset '+trial.delta+' ticks. The estimate is '+error.toFixed(2)+' px from the mark. The model '+verdict+' it.';
    }else{
      get('explain').textContent='The mark is visible. These camera frames supply the clock fit. Scoring begins at tick 8.';
    }
    get('size').textContent=stats.sequences+' test sequences · '+stats.locations+' hidden locations';
    const labels={hold:'Hold still',linear:'Linear motion',recorded:'Recorded time',fit:'Fitted offset',capture:'Known time'};
    get('bars').innerHTML=Object.entries(labels).map(([id,name])=>{
      const v=stats.mean[id];
      return '<div class="pv-bar" data-method="'+id+'"><span>'+name+'</span><i style="width:'+v*5+'%"></i><b>'+v.toFixed(2)+' px</b></div>';
    }).join('');
    const [lo,hi]=stats.interval;
    get('interval').textContent='Recorded minus fitted error was '+stats.gain.toFixed(2)+' px (95% interval '+lo.toFixed(2)+' to '+hi.toFixed(2)+'). '+
      (key==='donor'?'The views come from different simulations. Even the known clock pairs unrelated points.':'Positive values favor fitting the offset.');
    const calls=stats.calls.learned;
    get('calls').textContent='The confidence model accepted '+calls.accepted+' of '+stats.locations+' locations. '+calls.wrong+' accepted estimates missed by more than 2 px.';
  }

  function maskSummary(){
    const [sample, mass]=get('grid').value==='8'?['47.59','0.197']:['8.91','0.056'];
    get('mask-result').textContent='Across the five pairs, the largest change was '+sample+
      ' px when sampling one pixel per block across all grid origins. Weighting each block center by its foreground count gave a maximum of '+mass+' px on a fixed grid.';
  }
  get('grid').onchange=maskSummary;
  maskSummary();
  get('case').onchange=update;
  get('tick').oninput=update;
  get('geometry').onchange=()=>{
    location.hash='imaging/paired'+(get('geometry').value==='ports'?'/ports':'');
  };
  return kind=>{
    get('geometry').value=kind;
    if(typeof pairedData!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-data.js';
    script.onload=()=>{
      get('loading').hidden=true;
      get('lab').hidden=false;
      update();
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Replay unavailable. Reopen Paired to retry.';
    };
    document.head.appendChild(script);
  };
})();
