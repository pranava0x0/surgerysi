'use strict';
const showPulses=(()=>{
  const get=id=>document.getElementById('pmx-'+id);
  const names={raw:'Lights',rank:'Order',fixed:'Fixed',time:'Time',coded:'Code',known:'Known'};
  const tests={
    loss:'Each clock independently drops a reading with 20% probability.',
    complete:'Both streams keep every reading. The two records of a pulse can arrive at different times.',
    controller:'Only the controller loses readings. Each has a 20% chance of being lost.',
    recorder:'Only the recorder loses readings. Each has a 20% chance of being lost.',
    jump:'The recorder adds one tick to every timestamp starting with pulse six.',
    copied:'The recorder runs 4% fast along with the lights.',
    echo:'If the recorder receives pulse four, it logs an extra copy 0.35 ticks later.',
    late:'Recorder readings take four extra ticks to arrive.',
    clean:'The recorder preserves every code bit on the pulses it receives.',
    random:'The recorder assigns an unrelated three-bit code to each pulse.',
    no_step:'The camera clock stays accurate while the lights run 4% fast.',
    inner:'The visible strips move inward by four rows, narrowing the glare gap.',
    warp:'Both images distort sideways during each scan. The pulse records stay unchanged.',
    clear:'The brighter competing point disappears. The tracker has one candidate.'
  };
  let loading=false;
  function draw(example,method){
    const {left,right,links}=example;
    const key=pair=>pair.join('/');
    const truth=new Set(links.known.map(key)),chosen=new Set(links[method].map(key));
    const x=t=>14+t*11.8;
    let svg='<text x="6" y="16">Controller</text><text x="6" y="157">Recorder</text>';
    for(let t=0;t<=24;t+=6){
      svg+='<path stroke="#3b536b" d="M'+x(t)+' 24V115"/><text x="'+x(t)+'" y="137" text-anchor="middle">'+t+'</text>';
    }
    function line([i,j],color,dash){
      svg+='<line x1="'+x(left[i][0])+'" x2="'+x(right[j][0])+'" y1="34" y2="110" stroke="'+color+
        '" stroke-width="2.6" stroke-dasharray="'+dash+'"/>';
    }
    const missing=links.known.filter(p=>!chosen.has(key(p)));
    const wrong=links[method].filter(p=>!truth.has(key(p)));
    const good=chosen.size-wrong.length;
    missing.forEach(p=>line(p,'#d9e4ff','2 4'));
    links[method].filter(p=>truth.has(key(p))).forEach(p=>line(p,'#80f4d7','none'));
    wrong.forEach(p=>line(p,'#ffae85','7 4'));
    for(const [row,y] of [[left,34],[right,110]]){
      row.forEach(([t])=>{svg+='<circle cx="'+x(t)+'" cy="'+y+'" r="4" fill="white" stroke="#0b2237"/>'});
    }
    get('chart').innerHTML=svg;
    get('good').textContent=good+' correct';
    get('wrong').textContent=wrong.length+' wrong';
    get('missed').textContent=missing.length+' missed';
    get('chart').setAttribute('aria-label',left.length+' controller readings and '+right.length+' recorder readings. '+
      good+' correct links, '+wrong.length+' incorrect links, '+missing.length+' missed pairs.');
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,side=get('side').value,m=get('method').value;
    const key=side+'/'+c,study=pulseStudy.results[kind],rows=study.table[key],selected=rows[m];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=tests[c];
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,name])=>{
      const r=rows[id];
      return '<tr'+(m===id?' aria-current="true"':'')+'><th scope="row">'+name+'</th><td>'+
        (r.exact??'—')+'</td><td>'+r.time.toFixed(3)+'</td><td>'+r.hits+'</td></tr>';
    }).join('');
    get('errors').textContent='At the frame deadlines, '+selected.correct+' of '+selected.inferred+
      ' proposed links were correct. '+selected.available+' pairs were available in total. On withheld pulses, mean absolute error was '+
      study.probes[c][m].toFixed(3)+' ticks.';
    draw(pulseStudy.examples[kind][key],m);
  }
  get('kind').onchange=()=>{location.hash='imaging/pulses'+(get('kind').value==='ports'?'/ports':'')};
  get('side').onchange=get('case').onchange=get('method').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof pulseStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-pulses-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Pulse records could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
