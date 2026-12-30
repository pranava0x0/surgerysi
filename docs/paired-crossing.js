const showCrossing=(()=>{
  const get=id=>document.getElementById('pcx-'+id);
  const names={motion:'Motion',local:'Local',pool:'Pool',agree:'Agree',known:'Known'};
  const tests={
    noisy:'Each identity bit has a 22% chance of flipping independently.',
    perfect:'Both cameras read every identity bit correctly.',
    none:'No identity tags are visible after the gap.',
    glare:'Glare hides the tags in frames six and seven. The marks remain visible.',
    warp:'The image shifts sideways during each scan. Tag noise stays the same.',
    clock:'Both clocks jump one tick after the gap. Tag readings stay the same.',
    invert:'Camera B reverses every tag bit after the gap. Camera A keeps its noisy readings.',
    shared:'Both cameras reverse every tag bit after the gap, including noisy bits.'
  };
  let loading=false;
  function draw(e,m){
    const chart=get('chart'),r=e.readers[m],cols=e.packets.flatMap(p=>p.cols);
    const lo=5*Math.floor((Math.min(...cols)-1)/5),hi=5*Math.ceil((Math.max(...cols)+1)/5);
    const x=i=>40+15.5*(i+(i>=8?2:0)),y=v=>125-110*(v-lo)/(hi-lo);
    const description=[];
    let svg=[lo,(lo+hi)/2,hi].map(v=>'<text x="31" y="'+(y(v)+5)+'" text-anchor="end">'+v+
        '</text><path stroke="#476175" d="M36 '+y(v)+'H310"/>').join('')+
      '<rect x="157" y="3" width="30" height="130" fill="#314a61"/>'+
      '<text text-anchor="middle" x="172" y="76">gap</text>'+
      Array.from({length:9},(_,i)=>'<text text-anchor="middle" x="'+(47.75+31*i)+'" y="152">'+(i+1)+'</text>').join('');
    for(const j of [0,1]){
      for(const start of [0,8]){
        const points=e.packets.slice(start,start+8).map((p,i)=>x(start+i)+','+y(p.cols[j]));
        svg+='<polyline stroke="#71869a" stroke-width="1.5" fill="none" points="'+points.join(' ')+'"/>';
      }
    }
    e.packets.forEach((p,i)=>{
      const label=i<8?p.anchor:e.labels[i-8],pick=i<8?null:r.picks[i-8];
      svg+='<circle fill="#80f4d7" cx="'+x(i)+'" cy="'+y(p.cols[label])+'" r="3.7"/>'+
        '<rect fill="white" x="'+(x(i)-3.3)+'" y="'+(y(p.cols[1-label])-3.3)+'" width="6.6" height="6.6"/>';
      if(pick!==null)svg+='<circle fill="none" stroke="#ffb28b" stroke-width="2" cx="'+x(i)+'" cy="'+y(p.cols[pick])+'" r="6.4"/>';
      description.push('Frame '+(Math.floor(i/2)+(i<8?1:2))+' '+(p.side?'B':'A')+', target column '+p.cols[label]+
        (i<8?'':pick===null?', skipped':', chosen column '+p.cols[pick]));
    });
    chart.innerHTML=svg;
    chart.setAttribute('aria-label',description.join('. '));
    const correct=r.picks.filter((v,i)=>v===e.labels[i]).length;
    get('pick').textContent=r.picks.every(v=>v===null)?'All return readings withheld':correct+' of 8 choices correct after the gap';
    const bounds=b=>b?b.map(v=>v.toFixed(2)).join(' to ')+' ticks':'no estimate';
    get('times').textContent='Target switch at '+e.command.toFixed(2)+' ticks. With both active the reader returned '+bounds(r.active)+
      '. With only the neighbor active it returned '+bounds(r.inactive)+'.';
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,m=get('reader').value,t=get('twin').value;
    const table=crossingStudy.results[kind].table,r=table[c+'/'+m];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=tests[c];
    draw(crossingStudy.examples[kind][t+'/'+c],m);
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,label])=>{
      const v=table[c+'/'+id];
      return '<tr'+(m===id?' aria-current="true"':'')+'><th scope="row">'+label+'</th><td>'+v.perfect+
        '</td><td>'+v.hit+'</td><td>'+v.false+'</td></tr>';
    }).join('');
    get('rate').textContent=names[m]+' retained '+r.used+' of 1,024 readings and assigned '+r.correct+
      ' correctly. With both sources active, the timing reader issued '+r.issued+' estimates in 128 paths.';
  }
  get('kind').onchange=()=>{location.hash='imaging/crossing'+(get('kind').value==='ports'?'/ports':'')};
  get('reader').onchange=get('case').onchange=get('twin').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof crossingStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-crossing-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Tag readings could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
