// The plot uses the first held-out path. Scores use every path for this surface.
const showStereo=(()=>{
  const at=id=>document.getElementById('sd-'+id)
  const teal='#79e9cf', gold='#ffbd83'
  const poly=(points,stroke,width=1,extra='')=>
    '<polyline fill="none" stroke="'+stroke+'" stroke-width="'+width+'" points="'+points.join(' ')+'" '+extra+'/>'
  const dot=([x,y],c,r)=>'<circle cx="'+x+'" cy="'+y+'" fill="'+c+'" r="'+r+'"/>'
  const label=(x,y,c,t)=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+t+'</text>'
  const readers={direct:'Same frame',global:'One lag',split:'Fixed split',search:'Find jump',known:'Known times'}
  const controls={
    late:'The right view falls four frames behind at frame 88.',
    jump:'The right view falls four frames behind at frame 64.',
    glare:'After the jump at 64, glare hides the right mark for frames 85–96.',
    bend:'The surface flexes locally. The right view falls four frames behind at frame 64.',
    steady:'Both cameras capture the same instant throughout.',
    still:'A four-frame jump at frame 64 leaves the stationary mark unchanged. This control has no noise.'
  }

  function draw(e,kind,reader,t){
    const mark=e.target[t], depth=e[reader].depth[t], match=e[reader].match[t]
    // Oblique view of the simulated coordinates, independent of the camera projections.
    const project=([x,y,z])=>[91+x*2.5,71+.75*(y*1.9+(z-82)*2.5)]
    const points=e.base.map((p,i)=>project(p.map((x,k)=>{
      const f=e.far[t][k]-e.base[18][k]
      return x+f+e.mix[i]*(mark[k]-e.base[0][k]-f)
    })))
    let scene=label(10,17,teal,'True surface')+label(177,17,gold,'Estimated depth')
    const curve=kind==='ring'?points:points.slice(32)
    const outline=(a)=>kind==='ring'?[...a,a[0]]:a
    const foot=curve.map(([x,y])=>[x,y+7])
    scene+=poly(outline(foot),'#346680',2)
    curve.forEach((p,i)=>{scene+=poly([p,foot[i]],'#346680',1.5)})
    scene+=poly(outline(curve),teal,2.5)
    if(kind==='ports'){
      for(const i of [0,16])scene+=poly([...points.slice(i,i+16),points[i]],teal,2.5)
    }
    const actual=project(mark)
    if(depth!==null){
      const [x,y]=project([mark[0],mark[1],depth])
      const end=[x,Math.min(116,Math.max(28,y))]
      scene+=poly([actual,end],gold,2)+dot(end,gold,6)
      if(end[1]!==y)scene+=label(x+7,end[1]+4,gold,y<28?'↑':'↓')
    }
    scene+=dot(actual,teal,3.5)
    const truth=mark[2].toFixed(2), estimate=depth===null?'Withheld':depth.toFixed(2)
    scene+=label(180,55,teal,'True '+truth)+label(180,77,gold,estimate)
    scene+=label(180,100,'white',match===null?'No pair':'Left '+t+' · Right '+match)
    const x=i=>10+332*(i-12)/103
    const y=z=>Math.max(126,Math.min(175,151-(z-82)*1.5))
    for(const [z,c] of [[e.target.map(p=>p[2]),teal],[e[reader].depth,gold]]){
      for(let i=13;i<=115;i++){
        if(z[i]!==null&&z[i-1]!==null)scene+=poly([[x(i-1),y(z[i-1])],[x(i),y(z[i])]],c,1.8)
      }
    }
    scene+=poly([[x(t),124],[x(t),180]],'white')
    at('plot').innerHTML=scene
    at('index').textContent=t
    at('caption').textContent=(depth===null?'No estimate for this frame.':
      'Depth error '+Math.abs(depth-mark[2]).toFixed(2)+' scene units. '+
      'The right image shows frame '+e.actual[match]+'.')+
      ((t>=52&&t<76)?' Outside the scored frames.':'')
    at('plot').setAttribute('aria-label','First simulated path. Frame '+t+', true depth '+truth+
      ', estimate '+estimate+'. Depth traces below, clipped at the plot edges.')
  }

  function update(){
    const data=window.stereoEvidence
    const kind=at('shape').value, task=at('case').value, m=at('reader').value
    const e=data.examples[kind][task], scores=data.scores[kind][task]
    const target=kind==='ring'?'a point on a mitral repair ring':'the rim of one inlet during simulated cystoscopy'
    const info={
      direct:'The reader uses matching frame numbers.',
      global:'The reader fits a single delay using motion from both halves.',
      split:'The reader fits separate delays before and after frame 64.',
      search:!e.step?'The first path has too little motion to fit a jump.':e.step[1]?
        'On the first path the reader estimates a delay of '+e.step[1]+' frames starting at '+e.step[0]+'.':
        'The reader finds no jump on the first path.',
      known:'This comparison uses the true capture times.'
    }
    at('context').textContent='The simulation tracks '+target+'. '+controls[task]+' '+info[m]
    at('scores').innerHTML=Object.entries(readers).map(([key,name])=>{
      const row=scores[key]
      return '<tr'+(m===key?' class="sd-picked"':'')+'><th scope="row">'+name+'</th><td>'+
        (row.median===null?'—':row.median.toFixed(2))+'</td><td>'+row.issued+' / 5120</td></tr>'
    }).join('')
    const found=scores.search.steps.filter(s=>s&&s[1]===4&&Math.abs(s[0]-(task==='late'?88:64))<=3).length
    at('summary').textContent='Error is the median absolute depth difference in scene units across usable frames. '+
      (task==='still'?'Motion readers withheld every estimate.':task==='steady'?'The jump search flagged no paths.':
      'The search recovered the four-frame delay within three frames of its onset on '+found+' of 64 paths.')
    const rows=data.vertical[kind]
    const labels={steady:'Steady',late:'Late jump',glare:'Glare',bend:'Bending'}
    at('scene').textContent=(kind==='ring'?'Mitral ring':'Bladder inlet')+' · 64 new paths'
    at('bias').textContent='The mark should appear at the same height in both images. Moving the right image down one pixel made the timing search flag '+rows.steady.offset.flagged+' steady paths.'
    at('offsets').innerHTML=Object.entries(labels).map(([key,name])=>{
      const field=key==='steady'?'flagged':'recovered'
      return '<tr><th scope="row">'+name+'</th>'+['vertical','offset','recentered'].map(m=>
        '<td>'+rows[key][m][field]+'</td>').join('')+'</tr>'
    }).join('')
    const render=()=>draw(e,kind,m,Number(at('frame').value))
    at('frame').oninput=render
    render()
  }

  function recorded(data){
    const names={zero:'No change',correlation:'Correlation',peak:'Peak fit',ridge:'Ridge'}
    at('recovery').innerHTML=Object.entries(names).map(([key,name])=>{
      const [paired,wrong]=data.recovery[key]
      return '<tr><th scope="row">'+name+'</th><td>'+paired+' / 40</td><td>'+wrong+' / 360</td></tr>'
    }).join('')
    const hits=m=>data.ranks[m].filter(r=>r===1).length
    at('ranks').textContent='Given ten possible joint traces for each original video window, ridge ranked the matching trace first '+hits('ridge')+' times. Correlation with summed joint motion did so '+hits('correlation')+' times.'
    const chart=()=>{
      const i=Number(at('shift').value), d=2*i-4
      const values=data.windows.map(w=>w[i].ridge-w[2].ridge)
      const y=v=>82-4*v
      let line=poly([[10,y(d)],[340,y(d)]],gold,2)
      values.forEach((v,j)=>{
        const x=24+33*j
        line+=poly([[x,y(d)],[x,y(v)]],teal,1.5)+dot([x,y(v)],teal,4)+label(x-7,163,'white',v)
      })
      at('chart').innerHTML='<svg viewBox="0 0 352 173" role="img" aria-label="Ridge changes in frames by window: '+
        values.join(', ')+'">'+label(10,14,teal,'Ridge change')+label(206,14,gold,'Added delay '+d)+line+'</svg>'
    }
    at('shift').onchange=chart
    chart()
  }

  const descriptions={
    mimic:'The cameras capture together. A vertical shift makes the right target trace identical to the delayed one. The fixed mark moves with the camera.',
    delay:'The right image arrives late. Switch to Camera shift to see the identical target trace with a different cause. The fixed mark stays level here.',
    drift:'The right view starts late, drifts vertically and steps down. The fixed mark measures that vertical shift even before the step.',
    glare:'Glare hides the right target for 24 frames during drift and delay. The fit compares only frames available at every candidate lag.',
    wrong:'The right view follows a different simulated path. Even its best fit leaves a large residual.',
    still:'The target stays still. Noise can favor one lag, but neighboring fits are almost as good.',
    periodic:'The motion repeats every eight frames. A four-frame lead and a four-frame delay fit equally well apart from noise.',
    missing:'The right reference is hidden. The reader cannot measure vertical translation, even when the target traces look similar.'
  }
  const signed=d=>d>0?'+'+d:String(d)
  function witness(kind, cause){
    const sync=at('sync').checked
    const row=window.stereoWitness[kind][cause+(sync?'_sync':'')]
    const e=row.example, name=kind==='ring'?'opposite ring mark':'other inlet'
    const say=d=>d===null?'withheld':signed(d)
    const outcome=e.joint===null?'Withheld':e.joint===e.truth?'Correct':'Wrong'
    let scene=label(12,21,teal,'Target '+say(e.target))+label(175,21,gold,'Second '+say(e.witness))
    const x=i=>20+25*i
    const max=Math.max(...e.first,...(e.second||[]))
    const y=v=>171-105*v/max
    const truth=x(e.truth+6)
    scene+=label(12,49,'white','True lag '+signed(e.truth)+' frames')
    scene+=poly([[truth,56],[truth,176]],'white',1.4,'stroke-dasharray="4 3"')
    for(const [data,color] of [[e.first,teal],[e.second,gold]]){
      if(!data)continue
      const points=data.map((v,i)=>[x(i),y(v)])
      scene+=poly(points,color,2)+dot(points[data.indexOf(Math.min(...data))],color,5)
    }
    for(let i=0;i<=12;i+=2)scene+=label(x(i)-8,195,'white',signed(i-6))
    scene+=label(12,223,'white',outcome+' · paired estimate '+say(e.joint))
    const text='First path. Target '+say(e.target)+', '+name+' '+say(e.witness)+'. '+outcome+' for true lag '+signed(e.truth)+'.'
    at('traces').innerHTML=scene
    at('traces').setAttribute('aria-label','Row error at each lag in frames. '+text)
    at('verdict').textContent='Dots mark the lowest row error for the target and the '+name+'. The dashed line marks the injected lag.'
    at('why').textContent={
      clean:'The camera shifts by a different amount at each column. Two edge marks measure the slope. A center mark checks it. The two moving points agree after correction.',
      target:'Only the target has a false row trace. Its best lag disagrees with the second point, so the reader withholds.',
      shared:'Both moving points mimic the same false lag. The fixed marks still fit the camera shift. The reader accepts the wrong delay on every path.',
      missing:'The second point is hidden. Requiring agreement discards even correct target estimates.'
    }[cause]
    at('cam-title').textContent=(kind==='ring'?'Mitral ring':'Cystoscopy')+' · 64 paths'
    at('cam-results').innerHTML=Object.entries({target:'Target',witness:'Second point',joint:'Agreement'}).map(([key,label])=>{
      const c=row.counts[key]
      return '<tr><th scope="row">'+label+'</th><td>'+c.wrong+'</td><td>'+c.exact+'</td></tr>'
    }).join('')
    at('limits').textContent='The agreement rule withheld '+row.counts.joint.withheld+' of 64 estimates. A shared distortion can fool both points. These paths are synthetic.'
  }

  function brightness(kind, cause){
    const r=window.stereoLight[kind][cause], e=r.example
    const notes={
      clean:'The simulated cameras see one irregular light pattern. The fit uses its brightness changes without timestamps or a known code.',
      geometry:'Both moving points give the wrong lag. The light trace recovers the true delay. The combined reader withholds because the estimates disagree.',
      unrelated:'The right view records a different light source. No clear peak links its brightness to the left view.',
      repeat:'The pattern repeats every eight frames. Two possible lags produce similar peaks.',
      light:'The light trace has the opposite lag from the moving points. A strong peak can still be wrong.',
      both:'The light trace and both moving points all support the opposite lag. Agreement alone cannot expose a shared fault.'
    }
    const say=d=>d===null?'withheld':signed(d)
    let plot=label(10,20,teal,'Left light')+label(176,20,gold,'Right light')
    for(const [values,color,base] of [[e.left,teal,45],[e.right,gold,82]]){
      let d=''
      values.forEach((v,i)=>{
        if(v!==null)d+=(i&&values[i-1]!==null?'L':'M')+(10+2.87*i).toFixed(2)+' '+(base-13*v).toFixed(2)+' '
      })
      plot+='<path d="'+d+'" stroke="'+color+'" fill="none" stroke-width="1.6"/>'
    }
    plot+=label(10,119,'white','Brightness correlation by lag (frames)')
    const x=i=>20+i*25
    plot+=poly([[10,168],[330,168]],'#58799b')+poly([[x(6+e.truth),126],[x(6+e.truth),207]],'white',1.5,'stroke-dasharray="4 3"')
    e.scores.forEach((v,i)=>{
      plot+=poly([[x(i),168],[x(i),168-39*v]],e.light===i-6?gold:teal,7)
      if(i%2===0)plot+=label(x(i)-8,226,'white',signed(i-6))
    })
    const text='First path. True lag '+signed(e.truth)+' frames (dashed). Motion '+say(e.marks)+', light '+say(e.light)+', combined '+say(e.joint)+'.'
    at('traces').innerHTML=plot
    at('traces').setAttribute('aria-label',text)
    at('verdict').textContent=text
    at('why').textContent=notes[cause]
    at('cam-title').textContent=(kind==='ring'?'Mitral ring':'Cystoscopy')+' · 64 paths'
    at('cam-results').innerHTML=Object.entries({marks:'Two points',light:'Light',joint:'Agreement'}).map(([key,name])=>{
      const c=r.counts[key]
      return '<tr><th scope="row">'+name+'</th><td>'+c.wrong+'</td><td>'+c.exact+'</td></tr>'
    }).join('')
    at('limits').textContent='The combined rule withheld '+r.counts.joint.withheld+' of 64 estimates. The light signal is synthetic. The robot experiment used no light reference.'
  }

  function camera(){
    const kind=at('model').value, cause=at('cause').value
    const pair=cause.startsWith('pair-'), light=cause.startsWith('light-')
    for(const id of ['light-code','light-cites'])at(id).hidden=!light
    for(const id of ['sync-choice','pair-code','pair-cites'])at(id).hidden=!pair
    for(const id of ['camera-code','cam-cites'])at(id).hidden=pair||light
    at('issue-label').textContent=pair||light?'Wrong':'Issued'
    if(light)return brightness(kind,cause.slice(6))
    if(pair)return witness(kind,cause.slice(5))
    const group=window.stereoMatch.surfaces[kind], e=group.examples[cause], counts=group.counts[cause]
    const blue='#a4c9ed'
    let scene=label(10,18,teal,'Left target')+label(121,18,gold,'Right target')+label(267,18,'white','Row px')
    function line(values,mid,scale,color){
      const x=i=>10+320*i/(values.length-1)
      let path=''
      values.forEach((v,i)=>{
        if(v!==null)path+=(i&&values[i-1]!==null?'L':'M')+x(i).toFixed(2)+' '+(mid-v*scale).toFixed(2)+' '
      })
      scene+='<path d="'+path+'" stroke="'+color+'" fill="none" stroke-width="1.8"/>'
    }
    const ys=e.left.concat(e.right).filter(v=>v!==null)
    const hi=Math.max(...ys), lo=Math.min(...ys), center=(hi+lo)/2
    const scale=59/Math.max(hi-lo,5)
    for(const [values,c] of [[e.left,teal],[e.right,gold]])line(values,55+center*scale,scale,c)
    scene+=label(10,103,blue,'Fixed mark · right minus left (px)')
    scene+=poly([[10,127],[330,127]],'#51718b')
    if(e.after)line(e.reference,127,19/Math.max(5,...e.reference.map(Math.abs)),blue)
    else scene+=label(145,123,'white','Hidden')
    scene+=label(10,165,gold,'Target error')+label(137,165,teal,'After correction')+label(293,165,'white','px')
    const max=Math.max(...e.before,...(e.after||[]))
    e.before.forEach((v,i)=>{
      const x=20+i*25
      for(const [n,c,offset] of [[v,gold,-4],[e.after?.[i],teal,4]]){
        if(n!=null)scene+=poly([[x+offset,215],[x+offset,215-43*n/max]],c,6)
      }
      if(i%2===0)scene+=label(x-8,233,'white',signed(i-6))
    })
    const choice=e.gate===null?'withheld':signed(e.gate)
    const text='First path, in frames. Target alone '+signed(e.raw)+', with mark '+choice+
      (e.truth===null?'. No true pair.':'. Injected delay '+signed(e.truth)+'.')
    at('traces').innerHTML=scene
    at('traces').setAttribute('aria-label','Row traces over time and RMS errors by lag. '+text)
    at('verdict').textContent=text
    at('why').textContent=descriptions[cause]
    at('cam-title').textContent=(kind==='ring'?'Mitral ring':'Cystoscopy inlet')+' · 64 paths'
    at('cam-results').innerHTML=Object.entries({zero:'Zero lag',correlation:'Correlation',raw:'Target alone',gate:'With mark'}).map(([key,name])=>{
      const r=counts[key]
      return '<tr><th scope="row">'+name+'</th><td>'+r.issued+'</td><td>'+(r.exact??'—')+'</td></tr>'
    }).join('')
    at('limits').textContent=(counts.gate.exact===null?'The goal here is to withhold. ':
      cause==='mimic'?'All paths are synchronized. Only zero lag is correct. ':
      'Exact counts include both signs of the delay and give no credit for withholding. ')+
      'Shorter bars mean less row error at that lag in frames. A single mark measures vertical translation only.'
  }

  function matching(){
    const data=window.stereoMatch.motion, rule=at('rule').value
    const grid=data.tests[Number(at('added').value)]
    let right=0, wrong=0, scene=label(28,17,'white','Joint window')
    grid.forEach((row,i)=>{
      scene+=label(6,40+20*i,'white',i+1)
      row.forEach((v,j)=>{
        const x=35+j*20, y=35+i*20
        const accept=v&&(rule==='ridge'||(rule==='gate'&&v[0]>data.threshold))
        if(i===j)scene+='<rect x="'+(x-9)+'" y="'+(y-9)+'" width="18" height="18" stroke="#7697af" fill="none"/>'
        if(!accept)scene+=dot([x,y],'#5d7d96',2)
        else if(i===j){right++;scene+=dot([x,y],teal,7)}
        else{
          wrong++
          scene+=poly([[x-5,y-5],[x+5,y+5]],gold,3)+poly([[x+5,y-5],[x-5,y+5]],gold,3)
        }
      })
    })
    scene+=label(238,50,teal,'Matched')+label(238,72,teal,right+' / 10')+
      label(238,108,gold,'False')+label(238,130,gold,wrong+' / 90')+
      label(238,166,'white','Withheld')+label(238,188,'white',100-right-wrong)
    const text=right+' matching pairs accepted and '+wrong+' wrong pairs accepted. '+
      (rule==='gate'?'The cutoff is '+data.threshold.toFixed(3)+' from a separate recording.':'This comparison ignores the scores.')
    at('map').innerHTML=scene
    at('map').setAttribute('aria-label','Image windows by joint window. '+text)
    at('accept').textContent=text
    const names={gate:'Calibrated',ridge:'All ridge',correlation:'Correlation',zero:'Zero lag',abstain:'Withhold'}
    at('comparison').innerHTML=Object.entries(names).map(([key,name])=>{
      const r=data.counts[key]
      return '<tr'+(rule===key?' class="sd-picked"':'')+'><th scope="row">'+name+'</th><td>'+r.paired+'</td><td>'+r.hits+'</td><td>'+r.wrong+'</td></tr>'
    }).join('')
  }

  let pending=false
  function switchView(id){
    for(const button of at('modes').children){
      const panel=button.getAttribute('aria-controls')
      button.setAttribute('aria-pressed',String(panel===id))
      document.getElementById(panel).hidden=panel!==id
    }
    const status=at('status')
    status.hidden=true
    if(id==='sd-depth')return
    if(window.stereoMatch&&window.stereoWitness&&window.stereoLight){
      camera()
      matching()
      return
    }
    document.getElementById(id).hidden=true
    status.hidden=false
    status.textContent='Loading motion scores…'
    if(pending)return
    pending=true
    const script=document.createElement('script')
    script.src=!window.stereoMatch?'stereo-match-data.js':
      !window.stereoWitness?'stereo-witness-data.js':'stereo-light-data.js'
    script.onload=()=>{
      pending=false
      switchView(at('modes').querySelector('[aria-pressed=true]').getAttribute('aria-controls'))
    }
    script.onerror=()=>{pending=false;status.textContent='Scores unavailable. Choose the experiment again to retry.'}
    document.head.appendChild(script)
  }

  let loading=false
  function show(kind){
    at('shape').value=at('model').value=kind
    for(const b of at('modes').children)b.onclick=()=>switchView(b.getAttribute('aria-controls'))
    at('sync').onchange=at('cause').onchange=camera
    at('model').onchange=()=>{location.hash='imaging/stereo'+(at('model').value==='ports'?'/ports':'')}
    at('rule').onchange=at('added').onchange=matching
    if(window.stereoMatch&&window.stereoWitness&&window.stereoLight)camera()
    if(!window.stereoEvidence){
      if(loading)return
      loading=true
      const script=document.createElement('script')
      script.src='stereo-data.js'
      script.onload=()=>{loading=false;show(at('shape').value)}
      script.onerror=()=>{loading=false;at('loading').textContent='Could not load projections. Reload to retry.'}
      document.head.appendChild(script)
      return
    }
    at('loading').hidden=true
    at('lab').hidden=false
    at('shape').onchange=()=>{location.hash='imaging/stereo'+(at('shape').value==='ports'?'/ports':'')}
    at('reader').onchange=at('case').onchange=update
    update()
    recorded(window.stereoEvidence)
  }
  return show
})()
