'use strict';
const showPartial = (() => {
  const get=id=>document.getElementById('pp-'+id);
  const ctx=get('image').getContext('2d');
  const names={nearest:'Nearest',recorded:'Turn, recorder',log:'Turn, log',fixed:'Fixed identity',
    axis:'Axis, recorder',logged:'Axis, log'};
  let loading=false, demo, movie, clock;

  function plot(pixels,x,y,scale){
    ctx.fillStyle='#06131e';
    ctx.fillRect(x,y,80*scale,56*scale);
    for(const [index,value] of pixels){
      ctx.fillStyle='rgb('+value+','+value+','+value+')';
      ctx.fillRect(x+(index%80)*scale,y+Math.floor(index/80)*scale,scale,scale);
    }
  }

  function draw(){
    const i=Number(get('frame').value), exposure=demo.slots[i]+1;
    const label=movie.labels[i][0], call=movie.trials[clock].logged;
    get('time').textContent=exposure;
    ctx.fillStyle='#0a1e30';
    ctx.fillRect(0,0,800,384);
    plot(movie.pixels[i],12,8,5);
    ctx.lineWidth=5;
    if(i===5){
      ctx.strokeStyle='#7bffdd';
      ctx.beginPath();
      ctx.arc(14.5+5*call.point[0],10.5+5*call.point[1],16,0,Math.PI*2);
      ctx.stroke();
    }
    if(label){
      const x=14.5+5*label[0], y=10.5+5*label[1];
      ctx.strokeStyle='#ffbd8e';
      ctx.beginPath();
      ctx.moveTo(x-10,y);ctx.lineTo(x+10,y);
      ctx.moveTo(x,y-10);ctx.lineTo(x,y+10);
      ctx.stroke();
    }
    const stage=i===0?'Prior pair':i===1?'A identified':i===5?'Pair returns':label?'A visible':'B visible';
    ctx.fillStyle='#eaf6ff';
    ctx.font='600 34px system-ui';
    ctx.fillText(stage,442,56);
    ctx.font='32px system-ui';
    for(const [j,[name,key]] of [['Recorder',clock],['Log','log'],['True time','accurate']].entries()){
      ctx.fillText(name,442,119+j*57);
      ctx.fillText(demo[key][i]+' ticks',622,119+j*57);
    }
    movie.pixels.forEach((frame,j)=>{
      const x=16+130*j;
      plot(frame,x,300,1.45);
      if(i===j){
        ctx.strokeStyle='#7bffdd';
        ctx.strokeRect(x-3,297,122,86);
      }
    });
    const selected=i===5?'Axis with log selected '+(call.correct?'A.':'B.'):
      i===0?'The earlier pair provides a direction of motion.':i===1?'This frame supplies the identity of A.':
      'Only '+(label?'A':'B')+' is visible.'+(i===3&&get('scene').value==='glare'?' Glare is brighter than the mark.':'');
    const events=[];
    if(get('motion').value==='reverse')events.push('reversal at '+(demo.reversal+1));
    if(clock==='step')events.push('clock jump at '+(demo.jump+1));
    get('state').textContent=selected+(events.length?' This sequence has a '+events.join(' and a ')+'.':'');
  }

  function update(){
    const kind=get('kind').value;
    const key=['motion','scene','visibility'].map(id=>get(id).value).join('/');
    clock=get('step').checked?'step':'accurate';
    demo=partialStudy.demos[kind];
    movie=demo.movies[key];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    draw();
    const result=partialStudy.results[kind], table=result.tables[key+'/'+clock];
    get('results').querySelector('tbody').innerHTML=Object.entries(names).map(([id,label])=>
      '<tr><th scope="row">'+label+'</th>'+table[id].correct.map((count,j)=>
        '<td>'+count+(table[id].tied[j]?'*':'')+'</td>').join('')+'</tr>').join('');
    const [common,wins,losses]=table.log.overlap;
    get('overlap').textContent='Axis and Turn with log each kept 96 sequences. They shared '+common+
      '. Axis alone was correct in '+wins+' of those and Turn alone in '+losses+'.';
    get('ties').hidden=!Object.values(table).some(row=>row.tied.some(Boolean));
    const split=result.exploratory.inside;
    get('subset').hidden=key!=='reverse/clean/switch'||clock!=='step';
    get('subset').textContent='In '+split.n+' layouts the reversal fell within the partial views. Nearest got '+
      split.correct.nearest+' right and Axis with log got '+split.correct.logged+' right in this exploratory subset.';
  }

  get('kind').onchange=()=>{location.hash='imaging/partial'+(get('kind').value==='ports'?'/ports':'')};
  for(const id of ['scene','motion','visibility','step'])get(id).onchange=update;
  get('frame').oninput=draw;
  get('ties').textContent='* A tie at the cutoff was resolved using the same fixed layout priority for each tracker.';
  return kind=>{
    get('kind').value=kind;
    if(typeof partialStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-partial-data.js';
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
