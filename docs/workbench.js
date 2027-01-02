// Compare existing experiments without pooling their populations or endpoints.
const showWorkbench=(()=>{
  const el=id=>document.getElementById('wb-'+id)
  const put=(id,t)=>{el(id).textContent=t}
  const cases={
    motion:{local:'Local movement',coherent:'Whole surface',frozen:'Frozen marker',missing:'No references'},
    activity:{clean:'Original',swap:'Swapped clips',cover:'Right cover'},
    view:{band:'Obstruction',shift:'Camera shift',slip:'Slipped chart'},
    phantom:{strip:'Moving strip',sensor:'Sensor mark',offset:'Pixel shift'},
    servct:{transfer:'Specimen change',reference:'Reference flip',specimen:'Specimen flip',stable:'HSM 1 vs 2'},
    overlay:{reverse:'Reversed shear',shallow:'Shallow sample',deep:'Deep sample'}
  }
  const tasks=Object.keys(cases)
  let loading=false, task, shape, specialty='ring'
  const suffix=s=>s==='ports'?'/ports':s==='robot'?'/robot':''
  const route=(t,s)=>'#imaging/workbench/'+t+suffix(s)
  function link(id,text,path){
    put(id,text+' →')
    el(id).href='#imaging/'+path
  }
  function table(caption,headers,rows){
    put('caption',caption)
    el('columns').innerHTML='<tr>'+headers.map(t=>'<th scope="col">'+t+'</th>').join('')+'</tr>'
    el('rows').innerHTML=rows.map(([name,...nums])=>'<tr><th scope="row">'+name+'</th>'+
      nums.map(n=>'<td>'+n+'</td>').join('')+'</tr>').join('')
  }
  const green='#79f2ce',orange='#ff9f79',gray='#90a6b9'
  const text=(x,y,t,c='#edf5fa',anchor='start')=>`<text x="${x}" y="${y}" fill="${c}" text-anchor="${anchor}">${t}</text>`
  function chart(svg,description){
    el('plot').setAttribute('aria-label',description)
    el('plot').innerHTML=svg
  }
  function bars(rows){
    const labels=['Correct','Wrong','Held']
    let svg=labels.map((label,i)=>text(10+118*i,20,label,[green,orange,gray][i])).join('')
    for(const [i,[name,yes,no,held]] of rows.entries()){
      const y=33+i*33
      svg+=text(10,y+14,name)
      let x=103
      for(const [j,n] of [yes,no,held].entries()){
        const w=n*246/(yes+no+held)
        svg+=`<rect x="${x}" y="${y}" width="${w}" height="17" fill="${[green,orange,gray][j]}"/>`
        x+=w
      }
    }
    chart(svg,rows.map(([name,y,n,h])=>name+': '+y+' correct, '+n+' wrong, '+h+' held').join('. '))
  }
  function motion(d,c){
    const cut=+el('cut').value, rows=d.motion[shape][c], grids=d.grids[shape][c][cut]
    const r=rows[cut+2], n=grids[0].length, total=3*n
    put('heading','Tool motion against a moving surface')
    put('question','Synthetic '+(shape==='ring'?'mitral ring':'cystoscopy inlets')+'. Each position repeats one local image motion with a different cause. The model predicts whether the tool moved.')
    const names=['Tool','Surface','Camera']
    let svg=text(10,159,'● Correct',green)+text(126,159,'× Wrong',orange)+text(254,159,'– Held',gray)
    const descriptions=[]
    grids.forEach((grid,j)=>{
      svg+=text(60+120*j,20,names[j],'#eefaff','middle')
      const [tool,other,held]=r.by_source[j]
      descriptions.push(names[j]+': '+tool+' tool predictions, '+other+' negative, '+held+' held')
      Array.from(grid).forEach((v,i)=>{
        const x=15+j*120+(i%10)*10, y=36+10*Math.floor(i/10)
        if(v==='H') svg+=`<path d="M${x-2} ${y}h4" stroke="${gray}" stroke-width="1.5"/>`
        else if((v==='T')===(j===0)) svg+=`<circle cx="${x}" cy="${y}" r="3.1" fill="${green}"/>`
        else svg+=`<path d="M${x-2.5} ${y-2.5}l5 5m-5 0l5 -5" stroke="${orange}" stroke-width="2"/>`
      })
    })
    chart(svg,descriptions.join('. '))
    const q=d.quantiles[cut]*100
    put('value',cut?'P'+q+' · '+d.cuts[cut].toFixed(2):'off')
    el('cut').setAttribute('aria-valuetext',cut?'Calibration percentile '+q:'No rejection')
    put('note',r.issued+' of '+total+' answered. '+r.hits+' tool events found. False tool calls came from '+r.surface+' surface and '+r.camera+' camera trials.')
    table('Tool detection on matched trials',['Reader','Correct / issued','Found','False'],
      [['Local only',rows[0]],['Residual',rows[1]],['Logistic',rows[2]],['Screened',r]].map(
        ([name,s])=>[name,s.correct+' / '+s.issued,s.hits,s.surface+s.camera]))
    const explain={
      local:'The far mark stays still during local deformation. The tool and surface trials now have identical inputs. Rejecting a false tool call also loses its paired hit.',
      coherent:'The far mark moves with the surface. A fixed mark tracks camera pan. Both references help distinguish motion that looks identical in the local patch.',
      frozen:'During camera pan the fixed mark reports noise alone. The residual rule subtracts too little camera motion.',
      missing:'Both reference tracks are absent. The local rule always says the tool stayed still. Both reference readers withhold.'
    }
    if(q===50){
      const [tool,surface,camera]=r.by_source.map(([a,b])=>a+b)
      put('note',el('note').textContent+' Of '+n+' per cause, the cutoff kept '+tool+' tool, '+surface+' surface and '+camera+' camera trials.'+
        (r.issued?' The residual rule tied the model on those answers.':''))
    }
    put('explain',explain[c]+' The logistic model trained on simulated rings. P shows where the cutoff falls among confidence margins on separate rings.')
    link('lab','Compare activity on CRCD B','workbench/activity/robot')
    link('related','Match motion streams','traces'+suffix(shape))
  }
  function activity(d,c){
    const model=el('train').value, rows=d.activity[shape][c], robot=shape==='robot'
    const pairs=[['Neither',rows.middle],['Ratio',rows[model+'_ratio']],['Network',rows[model]],['Screened',rows[model+'_gate']]]
    const gate=pairs[3][1]
    put('heading',robot?'Joint activity in a porcine recording':'Travel in a simulated scene')
    put('question',robot?'CRCD B is a short nonhuman robot excerpt. The label uses joint movement. Neither specialty was recorded.':'Synthetic '+(shape==='ring'?'mitral ring':'cystoscopy inlets')+'. Tool travel sets the label. Surface motion also changes the image.')
    bars(pairs.map(([name,s])=>[name,s.correct,s.issued-s.correct,s.total-s.issued]))
    table(gate.events+' changes in '+gate.total+' clips',['Reader','Correct / issued','Found','False'],
      pairs.map(([name,s])=>[name,s.correct+' / '+s.issued,s.found,s.wrong]))
    put('note',c==='swap'?gate.unsupported+' screened answers used another clip’s images. A correct guess still lacks support.':
      'The screen kept '+gate.issued+' clips and recovered '+gate.found+' of '+gate.events+' changes. '+(c==='cover'?'The right trace ends at its opening mean.':'The constant rule misses every change.'))
    put('explain','The ratio compares the start and end. The network uses the full stereo traces. Found counts correctly directed rises and falls. False counts wrong change calls. The screen rejects conflicting views and uncertain scores.')
    el('crcd').hidden=!robot&&model!=='robot'
    link('lab','Mark a clip','activity/'+c+'/'+model+'/'+shape)
    link('related','Test stream identity','traces'+suffix(shape))
  }
  function view(d,c){
    const row=d.view[shape][c]
    const pairs=[['Turn',row.opposite],['Chart',row.reference],['Uncertainty',row.uncertainty],['Learned',row.ridge]]
    put('heading','Depth from one extra image')
    put('question','In simulation, a second angle can reveal a hidden rim. A chart can measure camera shift. The learned rule picks one from the initial stereo match.')
    bars(pairs.map(([name,s])=>[name,s.hit,s.miss+s.unsupported,s.held]))
    table('Depth estimates by point',['Rule','Correct','Off','Hidden','Held'],
      pairs.map(([name,s])=>[name,s.hit,s.miss,s.unsupported,s.held]))
    put('note',c==='band'?'A chart leaves the obstruction in place.':c==='shift'?'The second angle shares the camera error.':'The chart itself moved. Its correction can introduce error.')
    put('explain','Off means a visible point missed by more than one disparity pixel. Hidden counts answers without a visible target. Both count as wrong.')
    link('lab','Compare views','active/'+c+suffix(shape))
    link('related','Inspect visibility','visibility'+suffix(shape))
  }
  function overlay(d,c){
    const {n,stats:{rigid,local,warp,ridge,keep}}=d.overlay[shape][c]
    const middle=c==='deep' ? [['Local',local],['Warp',warp]] : [['Warp',warp],['Corrected',ridge]]
    const pairs=[['Rigid',rigid],...middle,['Screened',keep]]
    put('heading','A scan mark beneath the surface')
    put('question','Synthetic section and camera landmarks. A section sample helps fit the warp. The model learns a correction for shallow samples. The hidden mark is reserved for scoring.')
    bars(pairs.map(([name,r])=>[name,(r.issued??n)-r.missed,r.missed,n-(r.issued??n)]))
    table('Overlays on '+n+' shapes',['Reader','Correct','Missed','Held'],
      pairs.map(([name,r])=>[name,(r.issued??n)-r.missed,r.missed,n-(r.issued??n)]))
    put('note',c==='reverse'?'Reversing shear changes the hidden target while preserving the shallow measurements.':c==='deep'?'The deep sample bypasses the learned correction. The screen tests the uncorrected warp.':'The shallow sample follows the deformation law used in training.')
    put('explain','A miss exceeds two pixels at the buried mark. The screen uses fit, sample support and estimated error. A good surface fit can conceal a large target error.')
    link('lab','Inspect the overlay','fusion/'+c+suffix(shape))
    link('related','Compare depth views','active'+suffix(shape))
  }
  function phantom(data,c){
    const d=window.phantomSide[shape], k=el('keep').value
    const rows=d.scores[c][k], r=rows.active, sample=d.examples[c], codes=sample.codes[k]
    const name=shape==='ring'?'mitral ring':'cystoscopy inlets'
    put('heading','Choosing a stereo camera side')
    put('question','Synthetic '+name+'. The active rule chooses a side from the black strip in the first image. Each rule gets one more image.')
    const image=(x,png)=>`<image x="${x}" y="26" width="168" height="102" href="data:image/png;base64,${png}"/>`
    let svg=text(8,18,'First scene')+text(184,18,'Active side')+image(8,d.src)+image(184,sample.dst)
    d.q.forEach(([x,y],i)=>{
      const code=codes[i], cy=26+1.5*(y+.5)
      if(code==='I')return
      const cx=8+1.5*(x+.5), tx=184+1.5*(sample.u[i]+.5)
      svg+=`<circle cx="${cx}" cy="${cy}" r="2.1" fill="${code==='-'?gray:'#fff'}" stroke="#152634"/>`
      if(code==='-')return
      if(code==='H')svg+=`<circle cx="${tx}" cy="${cy}" r="2.5" fill="${green}" stroke="#102534"/>`
      else if(code==='M')svg+=`<path d="M${tx-3} ${cy-3}l6 6m-6 0l6 -6" stroke="${orange}" stroke-width="2"/>`
      else svg+=`<rect x="${tx-2.5}" y="${cy-2.5}" width="5" height="5" fill="#ffdc74"/>`
    })
    svg+=text(8,151,'● Hit',green)+text(86,151,'× Miss',orange)+text(178,151,'■ Hidden or out','#ffdc74')
    const count=chars=>[...codes].filter(code=>chars.includes(code)).length
    chart(svg,'First synthetic scene. At true target positions, '+count('H')+' hits, '+count('M')+
      ' misses, '+count('O')+' occluded and '+count('X')+' outside the crop.')
    const reason={
      strip:'A foreground strip moves farther than the rim.',
      sensor:'A sensor mark stays fixed. The first image looks identical to the moving strip.',
      offset:'A three-pixel shift preserves image matches but changes inferred depth.'
    }
    put('note',reason[c]+' The active rule kept '+r.issued+' of '+(r.issued+r.held)+' eligible points across '+d.n+' scenes.')
    table('Stereo estimates at equal coverage',['Rule','Hit','Miss','Hidden','Out'],
      [['Patch',rows.active_patch],['Fixed',rows.fixed],['Random',rows.random],['Active',r]]
        .map(([label,a])=>[label,a.hits,a.miss,a.occluded,a.outside]))
    const subset=k==='all'?'every eligible point':'a random subset'
    put('explain','Patch keeps '+subset+' on the active side. Fixed, Random and Active rank matches by reliability. A hit needs a visible point within one disparity pixel. Hidden means occluded. Out means beyond the crop.')
    link('lab','Compare turn and chart','workbench/view'+suffix(shape))
    link('related','Inspect stereo matches','visibility'+suffix(shape))
  }
  function servct(data,c){
    const q=el('floor').value, sample=window.servctPolicy[c], r=sample.levels[q]
    const transfer=c==='transfer', rank=window.servctPolicy.leader[q]
    const titles={
      transfer:'HSM level 2 across specimens',reference:'HSM level 3 − DispNetC (KITTI)',
      specimen:'DispNetC (SceneFlow) − Stereo-UCL',stable:'HSM level 1 − HSM level 2'
    }
    const findings={
      transfer:'With occlusions, error fell against CT and rose against structured light.',
      reference:'On specimen 2, CT favored HSM. Structured light favored DispNetC.',
      specimen:'DispNetC had fewer errors on specimen 1. Stereo-UCL had fewer on specimen 2.',
      stable:(r.decision==='lower'?'Level 1 still leads.':'The lead is uncertain.')+
        ' A strict lead needs more than '+sample.floor+'% kept per view.'
    }
    put('heading',titles[c])
    put('question','SERV-CT measured disparity errors over 3 pixels in two porcine specimens. '+
      (transfer?'Each change compares specimen 2 with CT on specimen 1.':'Negative differences favor the first model.'))
    const labels=['CT 1','CT 2','Light 2'].slice(transfer?1:0)
    const limit=Math.ceil(Math.max(...r.limits.flat().map(Math.abs)))
    const px=v=>187+v*89/limit
    let svg=text(7,16,'Occlusion')+text(98,16,'−'+limit,gray,'middle')+
      text(187,16,'0',gray,'middle')+text(276,16,'+'+limit,gray,'middle')+text(354,16,'Paper',gray,'end')+
      '<path d="M187 21V162" stroke="'+gray+'" stroke-dasharray="3 3"/>'
    const desc=[]
    sample.gaps.forEach((gap,i)=>{
      const [lo,hi]=r.limits[i], y=transfer?42+i*33:35+i*23
      const name=labels[Math.floor(i/2)], clr=hi<0?green:lo>0?orange:gray
      const signed=(gap>0?'+':'')+gap.toFixed(2)
      svg+=text(7,y+5,name)+text(80,y+5,i%2?'in':'out',gray,'end')+
        '<path d="M'+px(lo)+' '+y+'H'+px(hi)+'" stroke="'+clr+'" stroke-linecap="round" stroke-width="5"/>'+
        '<circle cx="'+px(gap)+'" cy="'+y+'" r="4" fill="white" stroke="#102534"/>'+
        text(354,y+5,signed,'#edf5fa','end')
      desc.push(name+', occlusions '+(i%2?'included':'excluded')+', published '+signed+', bounds '+lo+' to '+hi)
    })
    chart(svg,'Difference in percentage points at '+q+'% retention. '+desc.join('. '))
    const opposite=r.limits.some(([lo])=>lo>0)&&r.limits.some(([,hi])=>hi<0)
    const verdict=c==='stable'||q==='100'?'':opposite?
      ' The reversal persists at '+q+'% retention.':' At '+q+'%, the reversal is uncertain.'
    put('note',findings[c]+verdict+' Dots show published gaps in percentage points.'+
      (q==='100'?'':' Lines bound the gap after selection.'))
    table((transfer?'Specimen changes':'Model pairs')+' at '+q+'% retention',['Outcome','Count'],
      [['Reversed in the paper',r.reversal],['Uncertain at this coverage',r.unresolved],['One direction throughout',r.strict+' / '+r.total]])
    put('explain','Retention is hypothetical. Light means structured light registered to CT. '+
      (rank===1?'HSM level 1 keeps first place across all comparisons.':
       'HSM level 1 led every published column. Its rank could range from 1 to '+rank+' here.'))
    link('lab','Synthetic stereo','workbench/phantom'+suffix(shape))
    link('related','Motion coverage','workbench/motion'+suffix(shape))
  }
  function draw(){
    const c=el('case').value
    const render={motion,activity,view,phantom,servct,overlay}
    render[task](window.benchData,c)
  }
  el('floor').onchange=el('keep').onchange=el('cut').oninput=el('case').onchange=el('train').onchange=draw
  el('shape').onchange=()=>{location.hash=route(task,el('shape').value)}
  function ready(){
    const [page,key,t,s]=location.hash.slice(1).split('/')
    if(page!=='imaging'||key!=='workbench')return
    const asset=t==='phantom'&&!window.phantomSide?'phantom-side-data.js':
      t==='servct'&&!window.servctPolicy?'servct-policy-data.js':''
    if(asset){
      el('body').hidden=true
      el('status').hidden=false
      if(loading)return
      loading=true
      put('status','Loading stereo comparisons…')
      const script=document.createElement('script')
      script.src=asset
      script.onload=()=>{loading=false;ready()}
      script.onerror=()=>{loading=false;put('status','Stereo data unavailable. Reload to retry.')}
      document.head.appendChild(script)
      return
    }
    const previous=task
    task=tasks.includes(t)?t:'motion'
    shape=task==='activity'&&s==='robot'?'robot':s==='ports'?'ports':'ring'
    if(shape!=='robot')specialty=shape
    el('shape').options[2].disabled=task!=='activity'
    el('shape').value=shape
    const stereo=['view','phantom','servct'].includes(task)
    el('views').hidden=!stereo
    el('data').hidden=task==='servct'
    el('retention').hidden=task!=='servct'
    put('kind',task==='servct'?'Comparison':'Condition')
    el('budget').hidden=task!=='phantom'
    for(const [id,key] of [['turn','view'],['side','phantom'],['check','servct']]){
      el(id).href=route(key,specialty)
      if(task===key)el(id).setAttribute('aria-current','page')
      else el(id).removeAttribute('aria-current')
    }
    for(const id of tasks){
      el('src-'+id).hidden=id!==task
      if(id==='phantom'||id==='servct')continue
      el(id).href=route(id,id==='activity'?'robot':specialty)
      if(id===task||id==='view'&&stereo)el(id).setAttribute('aria-current','page')
      else el(id).removeAttribute('aria-current')
    }
    if(previous!==task){
      el('case').innerHTML=Object.entries(cases[task]).map(([v,name])=>'<option value="'+v+'">'+name+'</option>').join('')
      el('case').value=Object.keys(cases[task])[0]
    }
    el('training').hidden=task!=='activity'
    el('screen').hidden=task!=='motion'
    el('protocol').hidden=task!=='motion'&&task!=='activity'
    draw()
    el('status').hidden=true
    el('body').hidden=false
  }
  return ()=>{
    if(window.benchData)return ready()
    if(loading)return
    loading=true
    const script=document.createElement('script')
    script.src='workbench-data.js'
    script.onload=()=>{loading=false;ready()}
    script.onerror=()=>{loading=false;put('status','Comparison data unavailable. Reload to retry.')}
    document.head.appendChild(script)
  }
})()
