'use strict';
const showArrival=(()=>{
  const get=id=>document.getElementById('pd-'+id);
  const ctx=get('image').getContext('2d');
  const names={bright:'Brightest',nearest:'Nearest',stamp:'Stamp speed',row:'Row speed',
    fit:'Fitted motion',shuffle:'Shuffled',offline:'Look-ahead'};
  const conditions={
    single:'B sees a single peak. Every tracker has just one choice.',
    glare:'The reflection is six pixels away and one gray level brighter than the mark.',
    equal:'The peaks are six pixels apart and equally bright. Ties go to the left.',
    wide:'The brighter reflection is ten pixels from the mark.',
    jump:'B’s recorder gains two ticks. The clock strip in the image stays accurate.',
    copied:'The same two-tick jump affects B’s recorder and clock strip.',
    warp:'A moving distortion shifts both images horizontally by different amounts at each row.',
    both:'Both images distort. B’s recorder and clock strip gain two ticks.'
  };
  let loading=false;
  function line(x,y,u,v,color,w=4){
    ctx.strokeStyle=color;
    ctx.lineWidth=w;
    ctx.beginPath();
    ctx.moveTo(x,y);
    ctx.lineTo(u,v);
    ctx.stroke();
  }
  function circle(x,y,r,color,outline=false){
    ctx.beginPath();
    ctx.arc(x,y,r,0,Math.PI*2);
    ctx.strokeStyle=ctx.fillStyle=color;
    ctx.lineWidth=5;
    if(outline)ctx.stroke();
    else ctx.fill();
  }
  function draw(pair,method){
    const white='#edf8ff',mint='#84f7db',orange='#ffb788',purple='#cfb9ff';
    const g=pair[0];
    const cols=pair.flatMap(d=>[...d.prior.map(o=>o.x),...d.choices.map(p=>p[0]),d.forecasts[method]]);
    const lo=Math.min(...cols),hi=Math.max(...cols);
    const scale=Math.min(34,488/Math.max(1,hi-lo));
    const X=x=>480+scale*(x-(lo+hi)/2);
    ctx.fillStyle='#091d30';
    ctx.fillRect(0,0,800,510);
    ctx.fillStyle='#02101c';
    ctx.fillRect(175,10,615,122);
    ctx.save();
    ctx.beginPath();
    ctx.rect(175,10,615,122);
    ctx.clip();
    for(const [k,v] of g.pixels){
      ctx.fillStyle='rgb('+v+','+v+','+v+')';
      ctx.fillRect(X(k%104-12-.5),71+scale*(Math.floor(k/104)-g.y-.5),scale+.5,scale+.5);
    }
    ctx.restore();
    ctx.font='600 32px system-ui';
    ctx.fillStyle=white;
    ctx.fillText('B crop',16,78);
    ctx.fillText('Column',16,171);
    for(const [col] of g.choices){
      const x=X(col);
      ctx.fillStyle=white;
      ctx.fillText(col,x-17,171);
      ctx.setLineDash([7,8]);
      line(x,180,x,504,'#6f8599',2);
      ctx.setLineDash([]);
    }
    for(const [i,d] of pair.entries()){
      const y=196+162*i, target=y+111, pred=X(d.forecasts[method]);
      ctx.fillStyle=white;
      ctx.fillText(i?'A late':'On time',16,y+71);
      const path=d.prior.map((o,k)=>[X(o.x),y+k*26]);
      for(let j=1;j<4;j++)line(...path[j-1],...path[j],'#7c9db9',3);
      for(const p of path)circle(...p,8,'#9acfff');
      line(...path[3],pred,target,purple,3);
      ctx.save();
      ctx.translate(pred,target);
      ctx.rotate(Math.PI/4);
      ctx.fillStyle=purple;
      ctx.fillRect(-10,-10,20,20);
      ctx.restore();
      circle(X(d.calls[method]),target,21,mint,true);
      const t=X(d.truth);
      line(t-12,target,t+12,target,orange,6);
      line(t,target-12,t,target+12,orange,6);
    }
    line(15,335,784,335,'#415d75',2);
    const [a,b]=pair.map(d=>d.calls[method]);
    get('state').textContent='The mark is in column '+g.truth+'. '+names[method]+
      ' selects column '+a+' on time and '+b+' when A is late.';
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,m=get('method').value;
    const single=c==='single', side=single?'1':get('side').value;
    get('side').disabled=single;
    const {table}=arrivalStudy.results[kind];
    const keys=['prompt/'+c,'late/'+c];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('condition').textContent=conditions[c];
    get('score').textContent=single?'Each path has one test image.':
      'Each path runs twice, once with the reflection on the left and once on the right. Both choices must be correct. Changing sides only updates the example.';
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,label])=>
      '<tr'+(m===id?' aria-current="true"':'')+'><th scope="row">'+label+'</th>'+
      keys.map(k=>'<td>'+table[k][id][0]+'</td>').join('')+'</tr>').join('');
    draw(keys.map(k=>arrivalStudy.demos[kind][k+'/'+side]),m);
  }
  get('kind').onchange=()=>{location.hash='imaging/arrival'+(get('kind').value==='ports'?'/ports':'')};
  for(const id of ['case','method','side'])get(id).onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof arrivalStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-arrival-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The histories could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
