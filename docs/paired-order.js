'use strict';
const showOrder = (() => {
  const get = id => document.getElementById('po-'+id);
  const names = {endpoints:'Camera only', recorded:'Recorded', bits:'Optical code',
    smooth:'Motion', model:'Learned', known:'True order'};
  const ctx=get('frame').getContext('2d');
  const buttons=[...get('twins').querySelectorAll('button')];
  let loading=false, twin='turn', replay;

  function swap(list, edit){
    const result=list.slice();
    const [i,j]=pairingStudy.edits[edit];
    [result[i],result[j]]=[result[j],result[i]];
    return result;
  }

  function render(bytes,left){
    const data=atob(bytes), tile=document.createElement('canvas');
    tile.width=80;
    tile.height=56;
    const raster=tile.getContext('2d'), pixels=raster.createImageData(80,56);
    for(let i=0;i<data.length;i++){
      const v=data.charCodeAt(i);
      pixels.data.set([v+6,v+19,v+30,255],4*i);
    }
    raster.putImageData(pixels,0,0);
    ctx.imageSmoothingEnabled=false;
    ctx.drawImage(tile,8,4,64,48,left,48,320,240);
  }

  function draw(){
    const {demo,trial,call,inputs,ordered,frames,broken}=replay;
    const tick=Number(get('slot').value), slot=ordered[tick], frame=inputs[slot];
    get('time').textContent=(tick+1)+' / 7';
    ctx.fillStyle='#0a1e30';
    ctx.fillRect(0,0,720,310);
    ctx.font='600 28px system-ui';
    ctx.fillStyle='#eff6ff';
    ctx.fillText('Start',20,34);
    ctx.fillText((tick===0||tick===6?'Camera':'Section')+' · stamp '+trial.stamps[slot],380,34);
    render(frames[0],20);
    render(frames[frame],380);
    const point=([x,y],left)=>[left+(x-7.5)*5,(y-3.5)*5+48];
    const track=ordered.slice(0,tick+1).map((s,i)=>point(trial.points[s][call.ids[i]],380));
    ctx.strokeStyle='#7bffdd';
    ctx.lineWidth=3;
    ctx.beginPath();
    for(const [x,y] of track)ctx.lineTo(x,y);
    ctx.stroke();
    ctx.lineWidth=5;
    for(const [x,y] of [[track[0][0]-360,track[0][1]],track[tick]]){
      ctx.beginPath();
      ctx.arc(x,y,16,0,Math.PI*2);
      ctx.stroke();
    }
    if(tick===6){
      const [x,y]=point(trial.points[6][trial.final],380);
      ctx.strokeStyle='#ffbd8e';
      ctx.beginPath();
      ctx.moveTo(x-10,y);ctx.lineTo(x+10,y);
      ctx.moveTo(x,y-10);ctx.lineTo(x,y+10);
      ctx.stroke();
    }
    const recordedWord=demo.strip[broken?slot:frame];
    const mismatches=(recordedWord^demo.words[tick]).toString(2).replace(/0/g,'').length;
    const status=call.edit===0?'The reader kept the recorded order.':
      'The reader exchanged sections '+pairingStudy.edits[call.edit].join(' and ')+'.';
    get('point').textContent=status+' '+(tick===6?
      (call.ids[6]===trial.final?'The tracker found A.':'The tracker followed the other mark.') :
      'The optical code differs from the log by '+mismatches+(mismatches===1?' bit.':' bits.'));
  }

  function update(){
    const kind=get('kind').value, scene=get('scene').value, condition=get('case').value;
    const method=get('reader').value;
    const demo=pairingStudy.demos[kind], key=scene+'/'+condition;
    const trial=demo.examples[twin+'/'+key], call=trial.calls[method];
    const edit=['swap','both','repaint'].includes(condition)?demo.swap:0;
    const slots=[0,1,2,3,4,5,6];
    replay={demo,trial,call,inputs:swap(slots,edit),ordered:swap(slots,call.edit),
      frames:demo.frames[twin+'/'+scene],broken:condition==='repaint'};
    draw();
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.value===twin)));
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    const table=pairingStudy.results[kind].tables[key];
    get('results').querySelector('tbody').innerHTML=Object.entries(names).map(([name,label])=>{
      const r=table[name];
      return '<tr'+(method===name?' aria-current="true"':'')+'><th scope="row">'+label+
        '</th><td>'+(r.order??'—')+'</td><td>'+r.identity+'</td><td>'+r.twins+'</td></tr>';
    }).join('');
    const r=table[method];
    const extra=r.identity-r.joint;
    get('joint').textContent='The selected reader got both the order and A right in '+r.joint+
      ' of 192 sequences.'+(extra?' It also found A in '+extra+
      (extra===1?' sequence with the wrong order.':' sequences with the wrong order.'):'');
  }

  get('kind').onchange=()=>{location.hash='imaging/order'+(get('kind').value==='ports'?'/ports':'')};
  buttons.forEach(b=>b.onclick=()=>{twin=b.value;update()});
  for(const key of ['case','scene','reader'])get(key).onchange=update;
  get('slot').oninput=draw;
  return kind=>{
    get('kind').value=kind;
    if(typeof pairingStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-order-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The sequence could not load. Reopen this experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
