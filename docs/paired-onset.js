const showOnset=(()=>{
  const get=id=>document.getElementById('pon-'+id);
  const names={center:'Frame center',row:'Mark row',single:'Camera A',joint:'Both cameras'};
  const cases={
    clean:'Both cameras record the moving mark without glare or clock jumps.',
    off:'The mark keeps moving while the source stays off.',
    step:'Camera B’s clock jumps by one tick from frame five onward.',
    shared:'Both clocks jump by one tick in the same direction from frame five onward.',
    glare:'Glare hides frames four through six. The reader skips those samples.',
    bright:'Glare makes both channels bright in frame four. The reader receives no warning.',
    warp:'The mark shifts sideways. Sampling at the original column weakens the signal.',
    follow:'The sampler follows the displaced peak exactly. This assumes its location is known.',
    late:'The far channel responds an extra 1.2 ticks later than the model predicts.'
  };
  let loading=false;
  function draw(e,m){
    const x=t=>40+8.7*t, b=e.bounds[m];
    const channels=m==='center'||m==='row'?['Near']:['Near','Far'];
    const chart=get('chart'), samples=[];
    let svg=[0,5,10,15,20,25,30].map(t=>'<path stroke="#38546d" d="M'+x(t)+' 5V131"/>'+
      '<text x="'+x(t)+'" y="150" text-anchor="middle">'+t+'</text>').join('');
    if(b)svg+='<rect x="'+x(b[0])+'" y="5" width="'+(x(b[1])-x(b[0]))+'" height="126" fill="#80f4d7" fill-opacity=".25" stroke="#80f4d7" stroke-width="1"/>';
    if(e.command!==null)svg+='<path stroke="#ffb28b" d="M'+x(e.command)+' 5V131"/>';
    channels.forEach((label,j)=>{
      const base=channels.length===1?113:55+65*j;
      svg+='<text x="0" y="'+(base-18)+'">'+label+'</text><path stroke="#7790a4" d="M40 '+base+'H301"/>';
      for(const p of e.packets){
        if(!p.values||(p.side&&m==='single'))continue;
        const t=p.stamp+(m==='center'?0:p.shift), v=p.values[j];
        const y=base-(v-24)*(channels.length===1 ? .5 : .225);
        svg+='<circle cx="'+x(t)+'" cy="'+y+'" r="3.4" stroke="#fff" stroke-width="1.4" fill="'+(p.side?'#0b2237':'#fff')+'"/>';
        samples.push(label+' '+(p.side?'B':'A')+' at '+t.toFixed(2)+' ticks, intensity '+v);
      }
    });
    chart.innerHTML=svg;
    chart.setAttribute('aria-label',samples.join('. '));
    get('command').textContent=e.command===null?'Source off':'Switch at '+e.command.toFixed(2)+' ticks';
    get('estimate').textContent=b?'Estimate '+b[0].toFixed(2)+' to '+b[1].toFixed(2)+' ticks':'No compatible interval';
  }
  function update(){
    const kind=get('kind').value, c=get('case').value, m=get('reader').value;
    const table=onsetStudy.results[kind].table, r=table[c+'/'+m];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('lead').textContent=kind==='ring'?'A switch lights two channels on a simulated mitral ring at once. The cameras sample them at different times.':
      'A simulated tracer reaches the near channel first. The delay between channels helps estimate when the source switched on.';
    get('setup').textContent=cases[c];
    draw(onsetStudy.examples[kind][c],m);
    get('key').textContent=c==='off'?'Any interval issued is a false alarm. There is no switch time to score.':
      'Issued counts estimates. Inside counts intervals containing the switch time. A hit places the midpoint within half a tick of the switch.';
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,label])=>{
      const v=table[c+'/'+id];
      return '<tr'+(m===id?' aria-current="true"':'')+'><th scope="row">'+label+'</th><td>'+v.issued+
        '</td><td>'+(c==='off'?'—':v.inside)+'</td><td>'+(c==='off'?'—':v.hit)+'</td></tr>';
    }).join('');
    get('rate').textContent=c==='off'?names[m]+' · '+r.issued+' false alarms':
      r.issued?names[m]+' · Mean absolute midpoint error '+r.error.toFixed(3)+' ticks. Mean width '+r.width.toFixed(3)+' ticks across issued estimates.':
      names[m]+' · No estimates met the signal and timing requirements.';
  }
  get('kind').onchange=()=>{location.hash='imaging/onset'+(get('kind').value==='ports'?'/ports':'')};
  get('reader').onchange=get('case').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof onsetStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-onset-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Optical samples could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
