const showStrips=(()=>{
  const get=id=>document.getElementById('pst-'+id);
  const layouts={edge:'Edges',center:'Center + edges',spread:'Four pairs'};
  const labels={jump:'Jump',steady:'No jump',skip:'Undecided'};
  const cases={
    jump:'The light clock jumps by one tick during the scan.',
    slew:'The light clock gains or loses one tick gradually over 1.2 ticks. Any jump call is a false alarm.',
    small:'The light clock jumps by a quarter tick.',
    stable:'The light clock and scan speed stay steady.',
    speed:'The camera scans twice as fast. The light clock stays steady.',
    both:'The camera scans twice as fast and the light clock jumps by one tick.',
    warp:'The moving mark shifts sideways while the light clock jumps by one tick.'
  };
  let loading=false;
  function draw(e,rows){
    const chart=get('chart');
    get('caption').textContent='Frame '+e.frame+' · Light minus fit in ticks';
    chart.setAttribute('aria-label',rows.map((row,i)=>'Row '+row+', '+e.residuals[i].toFixed(3)+' ticks').join('. '));
    chart.innerHTML='<rect x="37" y="3" width="266" height="12" fill="#38546d"/>'+
      rows.map(r=>'<rect x="'+(37+4.75*r)+'" y="3" width="4.75" height="12" fill="#80f4d7"/>').join('')+
      [.4,0,-.4].map(v=>'<text x="32" y="'+(88-145*v)+'" text-anchor="end">'+v+'</text>'+
        '<path stroke="#62778c" d="M37 '+(83-145*v)+'H303"/>').join('')+
      '<text x="2" y="164">Row</text>'+
      rows.map((r,i)=>{
        const x=53+33.3*i, y=83-145*e.residuals[i];
        return '<path stroke="#ffb28b" stroke-width="3" d="M'+x+' 83V'+y+'"/>'+
          '<circle cx="'+x+'" cy="'+y+'" r="4" fill="#ffb28b"/>'+
          '<text x="'+x+'" y="164" text-anchor="middle">'+r+'</text>';
      }).join('');
    get('example').textContent=labels[e.decision]+' · RMS residual '+e.rms.toFixed(3)+' ticks';
  }
  function update(){
    const kind=get('kind').value, c=get('case').value, prefix=get('side').value+'/'+c+'/';
    const mask=get('mask').querySelector(':checked').value;
    const data=stripStudy.results[kind].table, r=data[prefix+mask];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=cases[c];
    draw(stripStudy.examples[kind][prefix+mask],stripStudy.masks[mask]);
    get('counts').tBodies[0].innerHTML=Object.entries(layouts).map(([id,label])=>{
      const o=data[prefix+id];
      return '<tr'+(id===mask?' aria-current="true"':'')+'><th scope="row">'+label+'</th><td>'+
        o.calls+'</td><td>'+o.skip+'</td><td>'+o.wrong+'</td></tr>';
    }).join('');
    get('rate').textContent='The residual rule classified '+(64-r.skip)+
      ' of 64 frames. Guard used the change in row delay and called '+r.alarm+
      ' jumps in 64 frames ('+r.alarm_wrong+(r.alarm_wrong===1?' error).':' errors).');
    const names={current:'Current',guard:'Guard',residual:'Residual',truth:'True'};
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,label])=>
      '<tr><th scope="row">'+label+'</th><td>'+r[id].toFixed(3)+'</td><td>'+r[id+'_hits']+'</td></tr>').join('');
  }
  get('kind').onchange=()=>{location.hash='imaging/strips'+(get('kind').value==='ports'?'/ports':'')};
  get('side').onchange=get('case').onchange=get('mask').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof stripStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-strips-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Light readings could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
