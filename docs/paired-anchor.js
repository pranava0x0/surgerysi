'use strict';
const showAnchor=(()=>{
  const get=id=>document.getElementById('pac-'+id);
  const cases={
    drift:'Both lights run 4% fast. The target camera clock jumps by one tick.',
    no_step:'Both lights run 4% fast. The camera clocks stay accurate.',
    step_only:'The lights keep time. Only the target camera clock jumps by one tick.',
    stable:'The lights and both camera clocks keep time.',
    single:'The recorder adds one tick to the fourth pulse alone.',
    persistent:'The recorder adds one tick to every pulse starting with the fourth.',
    copied:'The recorder runs 4% fast along with the lights.',
    late:'Each calibration record arrives four ticks later than usual.',
    early:'Only the first two calibration pulses arrive.',
    absent:'No calibration pulses arrive. The readers keep the original light times.',
    inner:'The visible strips move inward by four rows on both cameras.',
    warp:'Both images distort sideways during the scan.',
    clear:'The tracker sees only the original point.'
  };
  const names={center:'Center',raw:'Lights',offset:'Offset',line:'Line',median:'Median',reapply:'Reapply',truth:'True'};
  let loading=false;
  function draw(rows){
    const mode=get('mode').value;
    const methods=mode==='frames'?['raw','median']:['median','reapply'];
    const peak=Math.max(...methods.flatMap(m=>rows[m][mode]));
    const top=Math.ceil(peak*10)/10;
    const x=i=>54+55*i,y=v=>104-88*v/top;
    let svg='',labels=[];
    for(const value of [0,top/2,top]){
      svg+='<path d="M41 '+y(value)+'H293" stroke="#45617a"/><text x="35" y="'+(y(value)+5)+'" text-anchor="end">'+value.toFixed(2)+'</text>';
    }
    for(let i=0;i<5;i++){
      svg+='<text x="'+x(i)+'" y="126" text-anchor="middle">'+(i+4)+'</text>';
    }
    methods.forEach((method,j)=>{
      const color=j?'#80f4d7':'#ffb28b';
      const values=rows[method][mode];
      const points=values.map((v,i)=>x(i)+','+y(v)).join(' ');
      svg+='<polyline points="'+points+'" fill="none" stroke="'+color+'" stroke-width="2"/>';
      values.forEach((v,i)=>{
        svg+=j?'<circle cx="'+x(i)+'" cy="'+y(v)+'" r="3.5" fill="'+color+'"/>':
          '<rect x="'+(x(i)-5)+'" y="'+(y(v)-5)+'" width="10" height="10" fill="'+color+'"/>';
      });
      labels.push(names[method]+' '+values.map(v=>v.toFixed(3)).join(', '));
      get('plot').querySelectorAll('span')[j].textContent=names[method];
    });
    get('chart').innerHTML=svg;
    get('chart').setAttribute('aria-label',get('mode').selectedOptions[0].text+' in ticks for frames 4 through 8. '+labels.join('. '));
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,side=get('side').value;
    const study=anchorStudy.results[kind],rows=study.table[side+'/'+c],probe=study.probes[c];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    const control=['drift','no_step','step_only','stable'].includes(c);
    get('setup').textContent=cases[c]+(control?'':c==='copied'?' The target clock jumps by one tick.':
      ' The lights run 4% fast and the target clock jumps by one tick.');
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([key,name])=>{
      const m=rows[key];
      return '<tr><th scope="row">'+name+'</th><td>'+m.time.toFixed(3)+'</td><td>'+m.interval.toFixed(3)+'</td><td>'+m.hits+'</td></tr>';
    }).join('');
    get('probes').textContent='On 480 pulses excluded from calibration, mean absolute error was '+
      probe.raw.toFixed(3)+' ticks before correction, '+probe.offset.toFixed(3)+' with the latest offset, '+
      probe.line.toFixed(3)+' with least squares and '+probe.median.toFixed(3)+' with the median slope. Both cameras share this test.';
    draw(rows);
  }
  get('kind').onchange=()=>{location.hash='imaging/anchor'+(get('kind').value==='ports'?'/ports':'')};
  get('side').onchange=get('case').onchange=get('mode').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof anchorStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-anchor-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Pulse measurements could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
