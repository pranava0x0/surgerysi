'use strict';
const showBeacon=(()=>{
  const get=id=>document.getElementById('pz-'+id);
  const tests={
    shared:'The image and trigger clocks jump together. Their difference stays the same.',
    strip:'The image clock jumps by two ticks. The trigger and beacon keep time.',
    trigger:'Only the trigger jumps. Trusting it can shift an accurate image time.',
    beacon:'The beacon jumps while the two clocks stay accurate. The phase comparison can blame the wrong clock.',
    all:'All three shift together. The readings still agree after the jump.',
    stable:'All clocks keep time. The mark still competes with a bright point.',
    offgrid:'The image clock jumps by 1.25 ticks. The reader can choose only zero or a two-tick shift.',
    warp:'Both views distort across rows and over time. The clocks stay accurate.',
    warped_step:'Both views distort and the image clock jumps by two ticks.',
    clear:'The image clock jumps. With no competing point, even a wrong time can give the correct column.'
  };
  function phase(period){
    const alias=period===4,angle=4*Math.PI/period;
    const dx=40*Math.sin(angle),y=64-40*Math.cos(angle);
    get('spokes').setAttribute('d','M66 24V64L'+(66-dx)+' '+y+'M66 64L'+(66+dx)+' '+y);
    get('marks').innerHTML=(alias?[0]:[-1,1]).map(s=>{
      const label=s===0?'±2':s===1?'+2':'−2';
      return '<circle cx="'+(66+s*dx)+'" cy="'+y+'" r="5" fill="#7cf1cc"/>'+
        '<text x="'+(66+s*dx*1.42)+'" y="'+(y+20)+'">'+label+'</text>';
    }).join('');
    get('phase').textContent=alias?
      'On a four-tick cycle, two ticks forward and two ticks back land at the same phase.':
      'On a five-tick cycle, two ticks forward and two ticks back land one tick apart.';
  }
  function update(){
    const kind=get('kind').value,side=get('side').value,c=get('case').value,p=+get('period').value;
    const row=beaconStudy.results[kind].table[side+'/'+c+'/'+p];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    phase(p);
    get('setup').textContent=tests[c];
    for(const [i,key] of ['right','wrong','unresolved'].entries()){
      get('bar').children[i].style.width=(row[key]/4.8)+'%';
      get('counts').children[i].textContent=row[key]+' '+(i===0?'correct':key);
    }
    const names={raw:'Raw',trigger:'Trigger',beacon:'Beacon',agree:'Agreement'};
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,name])=>{
      const m=row[id];
      return '<tr><th scope="row">'+name+'</th><td>'+m.accepted+'</td><td>'+m.errors+'</td><td>'+m.hits+'</td></tr>';
    }).join('');
    const comparison=beaconStudy.results[kind].effects[side+'/'+c+'/5/beacon-5/trigger'];
    const detail=p===5&&comparison?
      'The beacon reader scored '+comparison[0].toFixed(1)+' percentage points above the trigger reader (paired 95% interval '+
      comparison[1].toFixed(1)+' to '+comparison[2].toFixed(1)+').':
      'The beacon reader changed an accurate time in '+row.beacon.false+' decisions.';
    get('finding').textContent=detail+' With an accurate image clock, the tracker on camera '+side+' scored '+row.clean+' hits.';
  }
  get('kind').onchange=()=>{location.hash='imaging/beacon'+(get('kind').value==='ports'?'/ports':'')};
  get('period').onchange=get('side').onchange=get('case').onchange=update;
  let loading=false;
  return kind=>{
    get('kind').value=kind;
    if(typeof beaconStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-beacon-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The results could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
