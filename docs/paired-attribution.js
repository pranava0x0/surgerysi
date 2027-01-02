const showAttribution=(()=>{
  const get=id=>document.getElementById('pat-'+id);
  const names={bright:'Brightest',nearest:'Nearest',ridge:'Ridge',select:'Selective',known:'Known target'};
  const tests={
    both:'The two sources switch on 2.5 ticks apart.',
    target:'Only the target switches on. The brighter copy carries no timing signal.',
    copy:'Only the copy switches on. Any target estimate is a false alarm.',
    off:'Both marks move without an optical signal.',
    warp:'Both sources switch on as the marks shift sideways during each scan.',
    warp_copy:'Both marks shift sideways. Only the copy switches on.',
    step:'Both sources switch on. Camera B’s clock jumps one tick from frame five.',
    shared:'Both sources switch on. Both clocks jump one tick from frame five.',
    glare:'Glare blocks timing readings in frames four to six. The tracker still sees the marks.',
    half:'Both sources switch on. The copy supplies half the usual timing signal.'
  };
  let loading=false;
  function draw(e){
    const chart=get('chart'),step=get('step'),cols=e.peaks.flat();
    const lo=Math.floor((Math.min(...cols)-1)/5)*5,hi=Math.ceil((Math.max(...cols)+1)/5)*5;
    const x=i=>40+23*i,y=v=>123-110*(v-lo)/(hi-lo);
    chart.setAttribute('aria-label','Target circles, copy squares and the chosen path. Use the slider to inspect each frame and camera.');
    chart.innerHTML=[lo,(lo+hi)/2,hi].map(v=>'<text x="30" y="'+(y(v)+5)+'" text-anchor="end">'+v+
      '</text><path stroke="#476175" d="M34 '+y(v)+'H307"/>').join('')+
      [4,5,6,7,8,9].map((n,j)=>'<text text-anchor="middle" x="'+x(2*j+.5)+'" y="151">'+n+'</text>').join('')+
      '<line stroke="#c4d5e2" y1="3" y2="132"/>'+
      '<polyline stroke="#ffb28b" stroke-width="2.6" fill="none" points="'+e.selected.map((v,i)=>x(i)+','+y(v)).join(' ')+'"/>'+
      e.labels.map((v,i)=>{
        const other=e.peaks[i].find(col=>col!==v);
        return '<circle fill="#80f4d7" cx="'+x(i)+'" cy="'+y(v)+'" r="4"/>'+
          '<rect stroke="#fff" fill="none" x="'+(x(i)-4)+'" y="'+(y(other)-4)+'" width="8" height="8"/>';
      }).join('');
    const cursor=chart.querySelector('line');
    step.oninput=()=>{
      const i=Number(step.value), frame=(4+Math.floor(i/2))+' · '+(i%2?'B':'A');
      const label=(e.selected[i]===e.labels[i]?'Target':'Copy')+' at column '+e.selected[i]+
        (e.used[i]?' · used':' · skipped');
      cursor.setAttribute('x1',x(i));
      cursor.setAttribute('x2',x(i));
      get('frame').textContent=frame;
      get('readout').textContent=label;
      step.setAttribute('aria-valuetext','Frame '+frame+', '+label);
    };
    step.oninput();
    const time=v=>v===null?'off':v.toFixed(2);
    get('times').textContent='Switch times in ticks · Target '+time(e.target)+' · Copy '+time(e.copy)+
      (e.bounds?'. Estimated target interval '+e.bounds.map(time).join(' to ')+'.':'. No target interval.');
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,m=get('reader').value;
    const table=attributionStudy.results[kind].table, key=c+'/'+m, r=table[key];
    const e=attributionStudy.examples[kind][key],inactive=e.target===null;
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=tests[c];
    draw(e);
    get('key').textContent='Perfect means all 12 choices were correct. '+
      (inactive?'Every estimate is false because the target is off. A copy hit places the midpoint within half a tick of the copy switch.':
        'Issued counts target intervals. A target hit places the midpoint within half a tick of the true switch.');
    get('issued').textContent=inactive?'False':'Issued';
    get('hit').textContent=inactive?'Copy hit':'Target hit';
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,label])=>{
      const v=table[c+'/'+id];
      const hits=inactive?(e.copy===null?'—':v.copy_hit):v.hit;
      return '<tr'+(m===id?' aria-current="true"':'')+'><th scope="row">'+label+'</th><td>'+v.perfect+
        '</td><td>'+(inactive?v.false:v.issued)+'</td><td>'+hits+'</td></tr>';
    }).join('');
    get('rate').textContent=names[m]+' · '+r.correct+' correct choices in 1,152 images. The timing reader used '+
      r.used+' of those images.'+(inactive?'':' '+r.inside+' intervals contained the switch time.');
  }
  get('kind').onchange=()=>{location.hash='imaging/attribution'+(get('kind').value==='ports'?'/ports':'')};
  get('reader').onchange=get('case').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof attributionStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-attribution-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Tracking records could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
