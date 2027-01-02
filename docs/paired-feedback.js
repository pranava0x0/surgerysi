'use strict';
const showFeedback=(()=>{
  const get=id=>document.getElementById('pf-'+id);
  const ctx=get('image').getContext('2d');
  const orders={
    prompt:'A arrives before each decision on B.',
    late:'A arrives late. The tracker keeps positions in delivery order.',
    reordered:'A arrives late. The tracker sorts delivered positions by capture slot.',
    missing:'A stops sending images when the reflection appears.'
  };
  const conditions={
    fixed:'The reflection stays six pixels to one side.',
    alternate:'The reflection switches sides in every frame.',
    clear:'Frame six shows only the mark. The reflection returns in frame seven.',
    jump:'B’s recorder gains two ticks from frame five. Its image clock stays accurate.',
    copied:'B’s recorder and image clock gain two ticks from frame five.',
    warp:'A horizontal distortion changes with row and time in both cameras.',
    both:'Both images distort. B’s recorder and image clock gain two ticks from frame five.'
  };
  const shifts={ring:['21.03','16.91','14.33'],ports:['21.03','16.96','15.36']};
  let loading=false;
  function line(x,y,u,v,color,width=3){
    ctx.strokeStyle=color;
    ctx.lineWidth=width;
    ctx.beginPath();
    ctx.moveTo(x,y);
    ctx.lineTo(u,v);
    ctx.stroke();
  }
  function draw(g){
    const white='#eef6ff',mint='#88f4d6',orange='#ffb788';
    const xs=g.choices.flat(),lo=Math.min(...xs),hi=Math.max(...xs);
    const X=i=>115+i*125;
    ctx.fillStyle='#091d30';
    ctx.fillRect(0,0,800,578);
    ctx.font='600 32px system-ui';
    ctx.fillStyle=white;
    ctx.fillText('Frame',8,42);
    for(let j=0;j<6;j++){
      ctx.fillText(String(j+4),X(j)-9,42);
      line(X(j),54,X(j),562,'#33516b',2);
    }
    let summaries=[];
    for(const [i,name] of ['original','copy'].entries()){
      const seq=g.calls[name], offset=67+i*255;
      const Y=x=>offset+210-142*(x-lo)/(hi-lo);
      const label=i?'Reflection start':'Mark start';
      ctx.fillStyle=white;
      ctx.fillText(label,18,offset+29);
      ctx.font='28px system-ui';
      ctx.fillText(hi,17,Y(hi)+10);
      ctx.fillText(lo,17,Y(lo)+10);
      ctx.font='600 32px system-ui';
      for(let j=1;j<6;j++)line(X(j-1),Y(seq[j-1]),X(j),Y(seq[j]),'#aac6df',5);
      const hits=[];
      for(const [j,p] of seq.entries()){
        const x=X(j), y=Y(p);
        for(const other of g.choices[j]){
          if(other===p)continue;
          ctx.save();
          ctx.translate(x,Y(other));
          ctx.rotate(Math.PI/4);
          ctx.strokeStyle='#d4e4f7';
          ctx.lineWidth=3;
          ctx.strokeRect(-7,-7,14,14);
          ctx.restore();
        }
        const hit=p===g.labels[j];
        if(j)hits.push(hit);
        if(hit){
          ctx.fillStyle=mint;
          ctx.beginPath();
          ctx.arc(x,y,12,0,Math.PI*2);
          ctx.fill();
        }else{
          line(x-10,y-10,x+10,y+10,orange,7);
          line(x+10,y-10,x-10,y+10,orange,7);
        }
      }
      ctx.fillStyle=white;
      ctx.fillText(hits.filter(Boolean).length+' / 5 correct',553,offset+29);
      summaries.push(label+' followed by '+hits.map(hit=>hit?'mark':'reflection').join(', ')+'.');
    }
    get('image').setAttribute('aria-label',summaries.join(' '));
    const count=g.calls.copy.slice(1).filter((p,i)=>p!==g.calls.original[i+1]).length;
    get('state').textContent='In this example the runs differ on '+count+' of the next five frames.';
  }
  function update(){
    const kind=get('kind').value,order=get('order').value,c=get('case').value,key=order+'/'+c;
    const r=feedbackStudy.results[kind].table[key], p=r.paired;
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=orders[order]+' '+conditions[c];
    get('results').tBodies[0].innerHTML=['original','copy'].map((m,i)=>
      '<tr><th scope="row">'+(i?'Reflection':'Mark')+'</th><td>'+r[m].first+'</td><td>'+r[m].last+'</td></tr>').join('');
    const returned=96-p.first_return[5];
    const paths=n=>n+(n===1?' path':' paths');
    get('return').textContent=returned?
      'After a reflection start, the tracker found the mark again on '+paths(returned)+'. '+
      (p.relapse?'It later lost the mark on '+paths(p.relapse)+'.':'It kept the mark after each return.'):
      'After a reflection start, the tracker stayed on the reflection in all 96 paths.';
    get('change').textContent='The two runs ended on different peaks on '+paths(p.final_differ)+'.';
    get('natural').textContent='When the tracker also chose its own starting point, it finished correctly on '+
      paths(r.fit.last)+' and stayed correct through all six frames on '+r.fit.all+'.';
    const [a,b,d]=shifts[kind];
    get('memory').textContent='On 96 new paths with A late, shifting A’s last point pulled the forecast '+a+
      ' pixels toward the reflection on average. Shifting B’s point instead pushed it '+b+
      ' pixels away. After sorting by capture slot, shifting B’s point pulled it '+d+' pixels toward the reflection.';
    draw(feedbackStudy.demos[kind][key]);
  }

  get('kind').onchange=()=>{location.hash='imaging/feedback'+(get('kind').value==='ports'?'/ports':'')};
  get('case').onchange=get('order').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof feedbackStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-feedback-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The paths could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
