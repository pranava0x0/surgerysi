'use strict';
const showRecovery = (() => {
  const get=id=>document.getElementById('pr-'+id);
  const ctx=get('image').getContext('2d');
  const names={nearest:'Nearest',recorded:'Recorder',log:'Log',known:'True time',agree:'Agreement'};
  const descriptions={A:'selected A',B:'selected B',glare:'selected the reflection',
    hidden:'waited while A was hidden',skip:'withheld the call because the trackers differed'};
  const symbols={A:'A',B:'B',glare:'G',hidden:'–',skip:'·'};
  let reader='log', loading=false, movie, trial;

  function draw(){
    const i=Number(get('tick').value)-1;
    get('time').textContent=(i+1)+' / 13';
    ctx.fillStyle='#0a1e30';
    ctx.fillRect(0,0,400,280);
    for(const [offset,v] of movie.pixels[i]){
      ctx.fillStyle='rgb('+v+','+v+','+v+')';
      ctx.fillRect((offset%80)*5,Math.floor(offset/80)*5,5,5);
    }
    const call=trial.paths[reader][i], truth=movie.labels[i][0];
    const pixel=n=>5*n+2.5;
    ctx.lineWidth=4;
    if(call){
      ctx.strokeStyle='#7bffdd';
      ctx.beginPath();
      ctx.arc(pixel(call[0]),pixel(call[1]),16,0,Math.PI*2);
      ctx.stroke();
    }
    if(truth){
      const [x,y]=truth.map(pixel);
      ctx.strokeStyle='#ffbd8e';
      ctx.beginPath();
      ctx.moveTo(x-10,y);ctx.lineTo(x+10,y);
      ctx.moveTo(x,y-10);ctx.lineTo(x,y+10);
      ctx.stroke();
    }
    const {recorded,log,known}=trial.channels;
    get('times').innerHTML=[['Recorder',recorded],['Log',log],['True',known]]
      .map(([name,ts])=>'<dt>'+name+'</dt><dd>'+ts[i]+'</dd>').join('');
    get('state').textContent=i===0?'The camera identifies A in the first frame.':
      names[reader]+' '+descriptions[trial.states[reader][i]]+'.';
    for(const b of get('tracks').children){
      const states=trial.states[b.value];
      b.setAttribute('aria-label',names[b.value]+', frame '+(i+1)+', '+(i?descriptions[states[i]]:'initial A'));
      for(const [index,slot] of [...b.querySelectorAll('i')].entries())
        slot.classList.toggle('pr-current',index===i);
    }
  }

  function update(){
    const kind=get('kind').value;
    const key=[get('motion').value,get('cover').checked?'gap':'visible',get('scene').value].join('/');
    const clock=get('clock').value;
    movie=recoveryStudy.demos[kind].movies[key];
    trial=movie.trials[clock];
    get('ports').hidden=kind!=='ports';
    get('ring').hidden=kind!=='ring';
    const table=recoveryStudy.results[kind].tables[key+'/'+clock];
    for(const b of get('tracks').children){
      b.setAttribute('aria-pressed',String(reader===b.value));
      b.innerHTML='<span>'+names[b.value]+'</span>'+trial.states[b.value].map(s=>
        '<i data-call="'+s+'">'+symbols[s]+'</i>').join('');
    }
    get('results').querySelector('tbody').innerHTML=Object.entries(names).map(([id,name])=>{
      const row=table[id];
      return '<tr'+(reader===id?' aria-current="true"':'')+'><th scope="row">'+name+
        '</th><td>'+row.first+'</td><td>'+row.final+'</td><td>'+row.continuous+'</td></tr>';
    }).join('');
    const stats=table[reader], consensus=table.agree;
    get('outcome').textContent=stats.temporary?
      names[reader]+' finished on A after an earlier error in '+stats.temporary+
      (stats.temporary===1?' sequence.':' sequences.')+
      (stats.recovered?' The tracker was wrong at frame 9 in '+stats.recovered+' of those.':''):
      names[reader]+' never finished on A after an earlier wrong call.';
    get('risk').textContent='At frame 9, Recorder and Log agreed in '+consensus.first_kept+
      ' sequences. '+(consensus.first_kept===consensus.first?'Every shared call was correct.':
        'They chose the wrong point in '+(consensus.first_kept-consensus.first)+' of those.');
    draw();
  }

  for(const id of Object.keys(names)){
    const button=document.createElement('button');
    button.value=id;
    button.onclick=()=>{reader=id;update()};
    get('tracks').appendChild(button);
  }
  get('kind').onchange=()=>{location.hash='imaging/recovery'+(get('kind').value==='ports'?'/ports':'')};
  for(const id of ['motion','cover','clock','scene'])get(id).onchange=update;
  get('tick').oninput=draw;
  return kind=>{
    get('kind').value=kind;
    if(typeof recoveryStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-recovery-data.js';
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
