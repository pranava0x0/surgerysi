'use strict';
const showExposure = (() => {
  const get = id => document.getElementById('pl-'+id);
  const names = {recorded:'Recorded', pulse:'Pulse', log:'Separate log', stale:'Shared delay', known:'Known time'};
  let loading=false, series;

  function errors(demo, scene, times){
    const points=demo.points[scene];
    return demo.truth.map(([x,y],i)=>{
      const t=i+8, k=times.findIndex(s=>s>=t);
      const w=(t-times[k-1])/(times[k]-times[k-1]);
      const [u,v]=points[k-1].local.map((value,j)=>(1-w)*value+w*points[k].local[j]);
      return Math.hypot(u-x,v-y);
    });
  }

  function draw(){
    const tick=Number(get('tick').value), index=tick-8;
    get('time').textContent=tick;
    const top=Math.max(4,Math.ceil(Math.max(...series.log,...series.pulse)/2)*2);
    const x=i=>30+300*i/23, y=v=>124-110*v/top;
    const line=values=>values.map((v,i)=>x(i)+','+y(v)).join(' ');
    const pulse=series.pulse[index], log=series.log[index];
    get('trace').innerHTML=[0,top/2,top].map(v=>
      '<text x="22" y="'+(y(v)+4)+'" text-anchor="end">'+v+'</text>'+
      '<path d="M30 '+y(v)+'h300" stroke="#455d70"/>').join('')+
      [0,6,12,18,23].map(i=>'<text x="'+x(i)+'" y="143" text-anchor="middle">'+(8+i)+'</text>').join('')+
      '<path stroke="#e5ecf4" d="M'+x(index)+' 10v116"/>'+
      '<polyline stroke="#ffbf8c" stroke-width="3" fill="none" points="'+line(series.pulse)+'"/>'+
      '<polyline stroke="#81ffe3" stroke-width="2.5" stroke-dasharray="6 4" fill="none" points="'+line(series.log)+'"/>'+
      '<circle cx="'+x(index)+'" cy="'+y(pulse)+'" r="6" stroke-width="2.5" stroke="#ffbf8c" fill="#0a1e30"/>'+
      '<rect x="'+(x(index)-3)+'" y="'+(y(log)-3)+'" width="6" height="6" fill="#81ffe3"/>';
    get('readout').innerHTML='<span>○ Pulse '+pulse.toFixed(2)+' px</span><span>▪ Log '+log.toFixed(2)+' px</span>';
  }

  function update(){
    const {parents,queries,results,demos}=exposureStudy;
    const kind=get('kind').value, scene=get('scene').value;
    const key=get('jump').value+'/'+get('delay').value;
    const {tests,coverage}=results[kind], {timing,errors:means}=tests[key];
    const demo=demos[kind], {clocks}=demo.traces[key];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    series={pulse:errors(demo,scene,clocks.pulse.times),log:errors(demo,scene,clocks.log.times)};
    draw();
    const delay=get('delay').value;
    const jump=get('jump').value==='0'?'The clock stays accurate':'The clock jumps at exposure '+(demo.onset+1);
    const arrival=delay==='none'?'The pulse arrives on time.':
      'The pulse falls two ticks behind at exposure '+(1+(delay==='same'?demo.onset:demo.other))+'.';
    get('onset').textContent=jump+'. '+arrival;
    get('results').querySelector('tbody').innerHTML=Object.entries(names).map(([k,label])=>{
      const fit=timing[k];
      const exact=fit?fit.exact:'—', ties=fit&&k!=='recorded'?fit.ties:'—';
      return '<tr><th scope="row">'+label+'</th><td>'+exact+'</td><td>'+ties+'</td><td>'+
        means[scene][k].toFixed(2)+'</td></tr>';
    }).join('');
    get('count').textContent='Across '+parents+' sequences, the separate log gave '+timing.log.exact+
      ' exact matches and the pulse gave '+timing.pulse.exact+'. A tie keeps the original timestamps.';
    const {kept,misses}=coverage[scene];
    get('diagnostic').textContent=scene==='glare'||scene==='dim'?
      'With known time, the saturation filter kept '+kept+' of '+queries+
      ' positions. Of those, '+misses+' missed by more than 2 px. The table includes every position.':
      'With known time, mean error was '+means[scene].raw.toFixed(2)+' px before using the reference dots and '+
      means[scene].known.toFixed(2)+' px after correction.';
  }

  get('tick').oninput=draw;
  get('kind').onchange=()=>{location.hash='imaging/log'+(get('kind').value==='ports'?'/ports':'')};
  for(const id of ['scene','jump','delay'])get(id).onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof exposureStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-log-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Exposure records unavailable. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
