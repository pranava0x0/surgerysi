const showReset=(()=>{
  const get=id=>document.getElementById('prs-'+id);
  const conditions={
    full:'The light clock jumps by one tick. All rows remain visible.',
    light:'The light clock jumps by one tick. Glare leaves only the outer four rows at each edge visible.',
    inner:'The light clock jumps by one tick. Both visible strips move four rows toward the center.',
    speed:'The scan takes half as long. All clocks stay stable.',
    combined:'The scan takes half as long and the light clock jumps by one tick.',
    stable:'The clocks and scan speed stay steady. Glare hides the middle rows.',
    camera:'Only the camera clock jumps by one tick.',
    witness:'Only the separate clock that timestamps the frame center jumps by one tick.',
    camera_light:'The camera and light clocks jump together by one tick.',
    camera_witness:'The camera and witness clocks jump together by one tick.',
    light_witness:'The light and witness clocks jump together by one tick.',
    shared:'All three clocks jump together by one tick.',
    missing:'The light clock jumps by one tick. Each witness timestamp has a 40% chance of loss.',
    dropout:'Clocks stay steady. Each witness timestamp has a 40% chance of loss.',
    warp:'The light clock jumps by one tick. The mark shifts sideways during the scan.',
    clear:'The light clock jumps by one tick. The tracker sees the mark without a competing point.'
  };
  let loading=false;
  function draw(e){
    const x=i=>36+4.8*i, y=t=>80-23*t;
    const rows=Array.from({length:56},(_,i)=>{
      const [a,b,c,d]=e.pixels[1].slice(4*i,4*i+4);
      // Express the long-cycle reading on the turn nearest the simulated center.
      const angle=Math.atan2(c-d,a-b)-e.center*Math.PI/5;
      const light=Math.hypot(a-b,c-d)<60?null:Math.atan2(Math.sin(angle),Math.cos(angle))*5/Math.PI;
      const f=(i-27.5)/27.5;
      return [e.actual*f,light,e.fitted_center-e.center+e.estimated*f];
    });
    const chart=get('chart');
    get('caption').textContent='Frame '+e.frame+' · Ticks from frame center';
    get('duration').textContent='First to last row in ticks · True '+(2*Math.abs(e.actual)).toFixed(3)+
      ' · Fit '+(2*Math.abs(e.estimated)).toFixed(3);
    chart.setAttribute('aria-label','Row time by image row. White shows true time, orange dots show light readings and the dashed line shows the fit. Use the slider for values.');
    chart.innerHTML=[3,0,-3].map(t=>
      '<text x="24" y="'+(y(t)+5)+'" text-anchor="end">'+t+'</text>'+
      '<path stroke="#52677a" d="M36 '+y(t)+'H300"/>').join('')+
      [0,14,28,42,55].map(i=>'<text x="'+x(i)+'" y="164" text-anchor="middle">'+i+'</text>').join('')+
      '<path stroke="white" stroke-width="2" d="M36 '+y(rows[0][0])+'L300 '+y(rows[55][0])+'"/>'+
      '<path stroke="#80f4d7" stroke-width="2.5" stroke-dasharray="6 4" d="M36 '+y(rows[0][2])+'L300 '+y(rows[55][2])+'"/>'+
      '<line stroke="#ced9e4" y1="7" y2="150"/>'+
      rows.map(([,light],i)=>light===null?'':'<circle cx="'+x(i)+'" cy="'+y(light)+'" r="2.2" fill="#ffb28b"/>').join('');
    const cursor=chart.querySelector('line'), slider=get('row');
    slider.value=e.y;
    slider.oninput=()=>{
      const i=Number(slider.value), label=i+(i===e.y?' · mark':'');
      cursor.setAttribute('x1',x(i));
      cursor.setAttribute('x2',x(i));
      const values=rows[i].map(v=>v===null?'Glare':v.toFixed(3));
      values.forEach((v,k)=>get('values').children[k].textContent=v);
      get('number').textContent=label;
      slider.setAttribute('aria-valuetext','Row '+label+', true time '+values[0]+', light '+values[1]+', fit '+values[2]+', in ticks');
    };
    slider.oninput();
  }
  function update(){
    const kind=get('kind').value, c=get('case').value, key=get('side').value+'/'+c;
    const r=resetStudy.results[kind].table[key];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=conditions[c];
    const names={camera:'Camera',light:'Light',current:'Current',fixed:'Fixed',guard:'Guard',truth:'True'};
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,label])=>
      '<tr><th scope="row">'+label+'</th><td>'+r[id].event.toFixed(3)+'</td><td>'+r[id].later.toFixed(3)+'</td><td>'+r[id].hits+'</td></tr>').join('');
    get('flags').textContent='Guard reused the warm-up delay on '+r.flag+' of 96 test frames and '+r.outside+' of 384 other frames.';
    draw(resetStudy.examples[kind][key]);
  }
  get('kind').onchange=()=>{location.hash='imaging/reset'+(get('kind').value==='ports'?'/ports':'')};
  get('side').onchange=get('case').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof resetStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-reset-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Row measurements could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
