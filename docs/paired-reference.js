const showReference=(()=>{
  const get=id=>document.getElementById('pfx-'+id);
  const names={running:'Running',current:'Current',corrected:'Corrected',unanimous:'Unanimous',known:'Known'};
  const tests={
    exchange:'The marks exchange sides again at slot eight. The cameras keep reading the tags normally.',
    invert:'At slot eight both cameras reverse every tag bit. The marks stay on their original sides after the gap.',
    steady:'The marks keep their order after the gap. Only independent bit errors affect the tags.',
    both:'The marks exchange sides and both cameras reverse their tag readings at slot eight.',
    clock:'The marks exchange sides again at slot eight. Both timestamps jump one tick together.',
    warp:'The image shifts sideways during each scan. The marks exchange sides again at slot eight.',
    glare:'Both cameras reverse their tag readings from slot eight. Glare hides the fixed tag for that slot.',
    fault:'Only the fixed tag flips at slot eight. The moving tags keep their order.'
  };
  let loading=false;
  const side=j=>j===null?'skip':j?'right':'left';
  function lamps(count){
    if(count===null)return '<td>Hidden</td>';
    return '<td aria-label="'+count+' of 3">'+[0,1,2].map(i=>
      '<i aria-hidden="true" class="'+(i<count?'on':'')+'"></i>').join('')+'</td>';
  }
  function draw(e,m,slot){
    const j=slot-6, r=e.readers[m], snapshot=r.times[slot];
    get('caption').textContent='Slot '+slot+' · Ones received per tag';
    get('tags').tBodies[0].innerHTML=e.packets.slice(2*j,2*j+2).map(p=>
      '<tr><th scope="row">'+(p.side?'B':'A')+'</th>'+[...p.tags,p.ref].map(lamps).join('')+'</tr>').join('');
    get('choice').textContent='Target '+side(e.labels[j])+' · '+(snapshot.pick===null?'No choice':'Chose '+side(snapshot.pick));
    get('history').textContent=r.picks.slice(0,j+1).map((v,i)=>(i+6)+' '+side(v)).join(' · ');
    const interval=b=>b?b.map(v=>v.toFixed(2)).join(' to ')+' ticks':'no estimate';
    get('times').textContent='Target switch at '+e.command.toFixed(2)+' ticks. With both active the reader returned '+
      interval(snapshot.active)+'. With only the neighbor active it returned '+interval(snapshot.inactive)+'.';
  }
  function update(){
    const kind=get('kind').value,c=get('case').value,m=get('reader').value,slot=Number(get('slot').value);
    const table=referenceStudy.results[kind].table,r=table[c+'/'+m+'/'+slot];
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('setup').textContent=tests[c];
    draw(referenceStudy.examples[kind][c],m,slot);
    get('results').tBodies[0].innerHTML=Object.entries(names).map(([id,label])=>{
      const v=table[c+'/'+id+'/'+slot];
      return '<tr'+(m===id?' aria-current="true"':'')+'><th scope="row">'+label+'</th><td>'+v.correct+
        '</td><td>'+v.hit+'</td><td>'+v.false+'</td></tr>';
    }).join('');
    get('rate').textContent='At slot '+slot+', '+names[m]+' chose the wrong mark on '+r.wrong+
      ' paths and skipped '+(80-r.assigned)+'. With both sources active, the timing reader issued '+r.issued+' estimates.';
  }
  get('kind').onchange=()=>{location.hash='imaging/reference'+(get('kind').value==='ports'?'/ports':'')};
  get('reader').onchange=get('case').onchange=get('slot').onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof referenceStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-reference-data.js';
    script.onload=()=>{
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='Camera readings could not load. Reopen the experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
