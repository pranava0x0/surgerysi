// Original geometric phantoms. No camera, patient image, remote assets or telemetry.
(() => {
  const at = key => document.getElementById('im-'+key)
  const write = (key,value) => { at(key).textContent = value }
  const mint='#82ffe0', coral='#ff9e76', ice='#add8ff'
  const text=(x,y,label,color=ice)=>`<text x="${x}" y="${y}" fill="${color}">${label}</text>`
  const line=(d,color=ice)=>`<path d="${d}" fill="none" stroke="${color}" stroke-width="1" stroke-dasharray="3 3"/>`
  const sign=n=>n>0?'+'+n:String(n).replace('-','−')
  const grid=`<defs><pattern id="im-grid" width="15" height="15" patternUnits="userSpaceOnUse">
    <path d="M15 0H0V15" fill="none" stroke="#30506b" stroke-width=".45"/></pattern></defs>
    <rect width="360" height="230" fill="url(#im-grid)"/>`

  // One unscored IC1 example. Convert scalar arrays to color locally.
  function image(samples,rgb){
    const c=document.createElement('canvas')
    c.width=c.height=64
    const ctx=c.getContext('2d'), img=ctx.createImageData(64,64)
    samples.forEach((v,i)=>img.data.set([...rgb.map(x=>x*v**.73),255],4*i))
    ctx.putImageData(img,0,0)
    return c.toDataURL()
  }
  function edge(samples){
    let d=''
    samples.forEach((v,k)=>{
      if(!v)return
      const x=k%64,y=k>>6
      if(!samples[k-1])d+='M'+x+' '+y+'v1'
      if(!samples[k+1])d+='M'+(x+1)+' '+y+'v1'
      if(!samples[k-64])d+='M'+x+' '+y+'h1'
      if(!samples[k+64])d+='M'+x+' '+(y+1)+'h1'
    })
    return d
  }
  function example(){
    const s=Witness.mount(Imaging.solid(93001))
    const o=Imaging.observe(s,'depth'), fit=Imaging.register(s,{p:o.p,u:o.u})
    return {fit,s,p:image(o.p,[123,238,255]),u:image(o.u,[255,219,166]),outline:edge(s.slice)}
  }
  let display
  function plate(lag){
    if (!display) display=example()
    const {fit,s,p,u,outline}=display
    const z=lag?s.z:-s.z
    const err=Math.hypot(fit.B.x-s.x,fit.B.z-z)
    const contour=(x,y,color,w)=>`<path d="${outline}" fill="none" stroke="${color}" stroke-width="${w}" transform="translate(${x} ${y})"/>`
    at('volume').innerHTML=`<title id="im-vol-label">Projection and side section of a simulated ring. Fit depth ${fit.B.z}, true depth ${z}. Error ${err} cells.</title>
      ${grid}
      <defs><clipPath id="im-crop"><rect x="8" y="10" width="47" height="43" rx=".8"/></clipPath></defs>
      <g transform="matrix(2.68 1.13 -1.08 2.28 46 -4)">
        <rect x="8" y="10" width="47" height="43" fill="#224962" stroke="#75c9f1" stroke-width=".35"/>
        <image href="${p}" width="64" height="64" clip-path="url(#im-crop)" style="mix-blend-mode:screen"/>
        <path d="M8 32H55" stroke="#e1faff" stroke-width=".3" stroke-dasharray="2 1"/>
      </g>
      ${line('M110 78L188 31M66 136L179 192','#75c9f1')}
      <g transform="matrix(3.1 -.99 0 3.36 157 37)">
        <rect x="8" y="10" width="47" height="43" fill="#1e334d" stroke="#f1cda9" stroke-width=".4"/>
        <image href="${u}" width="64" height="64" clip-path="url(#im-crop)" style="mix-blend-mode:screen"/>
        ${contour(s.x,z,coral,.95)}${contour(fit.B.x,fit.B.z,mint,.47)}
      </g>
      ${text(14,19,'Projection')}${text(166,217,'Side section','#ffdab0')}
      ${line('M16 178v28h26')}${text(11,174,'Y')}${text(47,210,'X')}
      ${line('M333 141v38')}${text(329,192,'Z',coral)}`
    write('est','Fit '+sign(fit.B.z))
    write('truth','Truth '+sign(z))
    write('err',err+' cells off')
    return fit.gap<=1 && fit.margin>=.2280512649820906
  }
  function dial(period,pair,i){
    const delta=pair?Witness.distance(pair,i):null
    const ok=pair && delta<=.75
    const color=ok?mint:coral
    const angle=pair?360*pair[1]/period:0
    const ticks=Array.from({length:period},(_,k)=>`<path transform="rotate(${k*360/period} 24 24)" d="M24 3v4" stroke="#92b5ca"/>`).join('')
    return `<div class="im-dial"><svg aria-hidden="true" viewBox="0 0 48 48">
      <circle cx="24" cy="24" r="21" stroke="#4c667e" fill="#0a1929"/>${ticks}
      <path d="M24 24V8" stroke="#fff" stroke-width="4"/>
      ${pair?`<path d="M24 24V8" transform="rotate(${angle} 24 24)" stroke="${color}" stroke-width="2"/>`:''}
      <circle cx="24" cy="24" r="3" fill="${color}"/></svg>
      <div>${period} ticks<b style="color:${color}">${!pair?'Missing':ok?'Match':'Gap '+delta}</b></div></div>`
  }
  function timing(){
    const lag=Number(at('lag').value), mode=at('stamp').value
    const fit=plate(lag)
    const marks=Witness.periods.map((p,i)=>i===1&&mode==='missing'?null:
      [0,Witness.phase(mode==='receipt'?0:lag,p)])
    const pass=Witness.accepts(fit,marks,2)
    write('number',lag+' ticks')
    at('clocks').innerHTML=marks.map((pair,i)=>dial(Witness.periods[i],pair,i)).join('')
    at('buttons').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',Number(b.textContent)===lag))
    write('call',pass?(lag?'Accepted in error':'Accepted · synchronized'):'Withheld')
    at('status').dataset.bad=String(pass&&!!lag)
    write('note',mode==='missing'?'The reader withholds the fit because one signal is missing.':
      mode==='receipt'?'Arrival stamps agree even if capture times differ.':
      lag===77?'Both dials have wrapped. The same readings can hide a 77-tick delay.':
      !lag?'Both exposures are synchronized. A 7-tick delay tests the shorter clock.':
      lag%7===0?'Only the 11-tick dial catches this delay.':
      'The reader withholds the fit because the timing signals disagree.')
  }
  function specialty(heart){
    const k=Number(at('state').value)/100
    const ring=(x,y,rx,ry,color,w=2)=>`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" stroke="${color}" fill="none" stroke-width="${w}"/>`
    const angle=Math.round(k*360), offset=Math.round(k*14)
    const explain=heart?'A fixed reference above a changing elliptical rim.':'A stack of elliptical sections with one selected plane.'
    let scene=''
    if(heart){
      const r=96-30*Math.sin(k*Math.PI)**2
      scene=`${text(15,23,'Fixed reference')}${text(190,206,'Moving rim',mint)}
        ${line('M150 44L72 151M210 44L288 151')}
        <rect x="147" y="31" width="66" height="16" rx="5" fill="#c3e3ff"/>
        ${ring(180,141,96,41,coral,1)}
        ${Array.from({length:11},(_,i)=>ring(180,141-i,r,r*.42,`rgba(117,245,220,${.2+i*.065})`)).join('')}
        <circle cx="${180+r}" cy="131" r="5" fill="${mint}"/>`
    }else{
      scene=`${text(15,23,'Plane stack')}${text(217,211,'Minimum',mint)}
        ${Array.from({length:15},(_,i)=>{
          const r=58+.85*(7-i)**2
          return ring(180,48+9*i,r,r*.24,i===offset?coral:i===7?mint:'#557999',i===offset?3:i===7?2:1)
        }).join('')}
        ${line('M238 111L290 200',mint)}
        ${line('M34 '+(48+9*offset)+'h84',coral)}`
    }
    at('schematic').innerHTML=`<title id="im-description">${explain}</title>${scene}`
    write('question',heart?'Cardiac motion under a fixed probe':'Pelvic ultrasound plane selection')
    write('context',heart?'Move through the cardiac cycle to compare the changing rim with the fixed reference.':'Select the narrowest section before tracing its boundary.')
    write('control',heart?'Cycle angle':'Section')
    write('level',heart?angle+'°':(offset+1)+' / 15')
    at('state').setAttribute('aria-valuetext',at('level').textContent)
    write('learning',heart?'The reference stays fixed. The rim is '+Math.round(30*Math.sin(k*Math.PI)**2)+' grid units inside its widest radius.':
      offset===7?'The selected section is the narrowest.':'The selected section is '+Math.abs(offset-7)+(Math.abs(offset-7)===1?' step':' steps')+' from the narrowest.')
    write('test',heart?'Would a timing signal improve alignment of a hidden point if the probe never moves?':
      'How often does an accurate outline conceal a wrong plane choice?')
    at('source').href=heart?'https://pmc.ncbi.nlm.nih.gov/articles/PMC4644157/':'https://pmc.ncbi.nlm.nih.gov/articles/PMC9828486/'
    write('source',heart?'Probe registration study ↗':'Pelvic ultrasound study ↗')
  }
  const psRoot = location.protocol==='file:'?'../':'https://github.com/pranava0x0/surgerysi/blob/main/'
  document.querySelectorAll('[data-ps-path]').forEach(a=>{ a.href=psRoot+a.dataset.psPath })

  // Declarative registry for all paired imaging labs (lazy-loaded on route activation).
  const PAIRED_LABS = [
    {key:'paired', file:'paired.js', get:()=>typeof showPaired==='function'?showPaired:null, title:'Camera cover & clock fitting', cat:'Clock & timing', tags:['clock','cover','interpolation','PV1']},
    {key:'visibility', file:'rim-visibility.js', get:()=>typeof showVisibility==='function'?showVisibility:null, title:'Rim depth behind an obstruction', cat:'Identity & occlusion', tags:['stereo','depth','glare','visibility','calibration','mitral','cystoscopy','STIRC','SERV-CT']},
    {key:'fusion', file:'section-fusion.js', get:()=>typeof showFusion==='function'?showFusion:null, title:'Overlay from a preoperative scan', cat:'Identity & occlusion', tags:['radiology','registration','mitral','cystoscopy','projection','section','uncertainty','deformation']},
    {key:'activity', file:'activity.js', get:()=>typeof showActivity==='function'?showActivity:null, title:'Changes in tool activity', cat:'Identity & occlusion', tags:['activity','events','CRCD','kinematics','motion','rise','fall','occlusion','mitral','cystoscopy','annotation']},
    {key:'traces', file:'trace-pair.js', get:()=>typeof showTracePair==='function'?showTracePair:null, title:'Matching stereo video to motion', cat:'Identity & occlusion', tags:['contrastive','training','robot','CRCD','mitral','cystoscopy','occlusion','retrieval']},
    {key:'active', file:'active-view.js', get:()=>typeof showActiveView==='function'?showActiveView:null, title:'Choosing one extra image', cat:'Identity & occlusion', tags:['active','policy','calibration','glare','uncertainty','mitral','cystoscopy','viewpoint','reference']},
    {key:'stereo', file:'stereo.js', get:()=>typeof showStereo==='function'?showStereo:null, title:'Stereo depth during a clock jump', cat:'Clock & timing', tags:['CRCD','lag','mitral','bladder','delay','ridge','glare','calibration','abstention','robot match']},
    {key:'signal', file:'paired-signal.js', get:()=>typeof showSignal==='function'?showSignal:null, title:'Clock jumps, glare & warp', cat:'Clock & timing', tags:['clock jump','glare','distortion','pulse']},
    {key:'log', file:'paired-log.js', get:()=>typeof showExposure==='function'?showExposure:null, title:'Exposure logs & backward jumps', cat:'Clock & timing', tags:['log','clock jump','glare','pulse']},
    {key:'beacon', file:'paired-beacon.js', get:()=>typeof showBeacon==='function'?showBeacon:null, title:'Periodic beacon & clock shifts', cat:'Clock & timing', tags:['beacon','clock','irregular']},
    {key:'dual', file:'paired-dual.js', get:()=>typeof showDual==='function'?showDual:null, title:'Dual light cycles & shared drift', cat:'Clock & timing', tags:['dual','drift','fallback']},
    {key:'anchor', file:'paired-anchor.js', get:()=>typeof showAnchor==='function'?showAnchor:null, title:'Asynchronous pulse calibration', cat:'Clock & timing', tags:['anchor','calibration','pulse']},
    {key:'pulses', file:'paired-pulses.js', get:()=>typeof showPulses==='function'?showPulses:null, title:'Matching pulses across two clocks', cat:'Clock & timing', tags:['pulses','dropout','codes']},
    {key:'onset', file:'paired-onset.js', get:()=>typeof showOnset==='function'?showOnset:null, title:'Switch time from two arrivals', cat:'Clock & timing', tags:['onset','arrival','delay']},
    {key:'scan', file:'paired-scan.js', get:()=>typeof showScan==='function'?showScan:null, title:'Row timing & opposing scans', cat:'Rolling scan & glare', tags:['rolling scan','row','motion']},
    {key:'bracket', file:'paired-bracket.js', get:()=>typeof showBracket==='function'?showBracket:null, title:'Staggered scans & nearby glare', cat:'Rolling scan & glare', tags:['staggered','glare','schedule']},
    {key:'patch', file:'paired-patch.js', get:()=>typeof showPatch==='function'?showPatch:null, title:'Rolling exposure & clock drift', cat:'Rolling scan & glare', tags:['rolling','patch','drift']},
    {key:'readout', file:'paired-readout.js', get:()=>typeof showReadout==='function'?showReadout:null, title:'Scan direction under glare', cat:'Rolling scan & glare', tags:['readout','glare','gap','reversal']},
    {key:'reset', file:'paired-reset.js', get:()=>typeof showReset==='function'?showReset:null, title:'Clock reset during rolling scan', cat:'Rolling scan & glare', tags:['reset','rolling scan','row delay']},
    {key:'strips', file:'paired-strips.js', get:()=>typeof showStrips==='function'?showStrips:null, title:'Clock jumps under glare strips', cat:'Rolling scan & glare', tags:['strips','glare','residuals']},
    {key:'order', file:'paired-order.js', get:()=>typeof showOrder==='function'?showOrder:null, title:'Frame swaps & target identity', cat:'Identity & occlusion', tags:['swap','identity','order']},
    {key:'recovery', file:'paired-recovery.js', get:()=>typeof showRecovery==='function'?showRecovery:null, title:'Tracking after hidden reversal', cat:'Identity & occlusion', tags:['reversal','recovery','identity']},
    {key:'partial', file:'paired-partial.js', get:()=>typeof showPartial==='function'?showPartial:null, title:'Identity under partial cover', cat:'Identity & occlusion', tags:['partial','cover','glare']},
    {key:'angle', file:'paired-angle.js', get:()=>typeof showAngle==='function'?showAngle:null, title:'Opposing views & late exposures', cat:'Identity & occlusion', tags:['angle','projection','stale']},
    {key:'attribution', file:'paired-attribution.js', get:()=>typeof showAttribution==='function'?showAttribution:null, title:'Switch attribution to wrong mark', cat:'Identity & occlusion', tags:['attribution','brighter copy','switch']},
    {key:'crossing', file:'paired-crossing.js', get:()=>typeof showCrossing==='function'?showCrossing:null, title:'Mark identity after hidden crossing', cat:'Identity & occlusion', tags:['crossing','tags','readout']},
    {key:'reference', file:'paired-reference.js', get:()=>typeof showReference==='function'?showReference:null, title:'Second crossing vs inverted tag', cat:'Identity & occlusion', tags:['reference','inverted tag','crossing']},
    {key:'arrival', file:'paired-arrival.js', get:()=>typeof showArrival==='function'?showArrival:null, title:'Tracking at frame delivery', cat:'Replay & deadlines', tags:['arrival','delay','forecast']},
    {key:'feedback', file:'paired-feedback.js', get:()=>typeof showFeedback==='function'?showFeedback:null, title:'Tracking after a wrong choice', cat:'Replay & deadlines', tags:['feedback','reflection','history']},
    {key:'deadline', file:'paired-deadline.js', get:()=>typeof showDeadline==='function'?showDeadline:null, title:'Ambiguous frame deadlines', cat:'Replay & deadlines', tags:['deadline','interpolation','frozen']},
    {key:'gaps', file:'paired-gaps.js', get:()=>typeof showGaps==='function'?showGaps:null, title:'Reversed time gaps', cat:'Replay & deadlines', tags:['gaps','out-of-order','history']},
    {key:'replay', file:'paired-replay.js', get:()=>typeof showReplay==='function'?showReplay:null, title:'Late trigger records & replay', cat:'Replay & deadlines', tags:['replay','late trigger','clock fault']}
  ]
  const LAB_MAP = new Map(PAIRED_LABS.map((lab,idx)=>[lab.key,{...lab,index:idx}]))
  const pendingScripts = new Map()
  window.SURGERYSI_LABS = PAIRED_LABS

  function loadAndShow(lab, kind){
    const fn = lab.get()
    if(fn){ fn(kind); return }
    if(pendingScripts.has(lab.file)){
      pendingScripts.get(lab.file).push(()=> { const f=lab.get(); if(f) f(kind) })
      return
    }
    const queue = [()=>{ const f=lab.get(); if(f) f(kind) }]
    pendingScripts.set(lab.file, queue)
    const script = document.createElement('script')
    script.src = lab.file
    script.onload = ()=>{
      const callbacks = pendingScripts.get(lab.file) || []
      pendingScripts.delete(lab.file)
      callbacks.forEach(cb=>cb())
    }
    script.onerror = ()=>{
      pendingScripts.delete(lab.file)
      script.remove()
      const panel = at(lab.key)
      const status = panel && panel.querySelector('[role="status"]')
      if(status) status.textContent = 'Could not load '+lab.file+'. Reload to retry.'
    }
    document.head.appendChild(script)
  }

  // Build unified Imaging Lab Explorer + Prev/Next navigation bar inside #im-experiments.
  let explorerBuilt = false, activeCat = 'All', activeQuery = ''
  function ensureExplorer(){
    if(explorerBuilt) return
    explorerBuilt = true
    const host = at('experiments')
    const box = document.createElement('div')
    box.id = 'im-explorer'
    const count = PAIRED_LABS.length
    box.innerHTML = `<div class="im-pager" aria-label="Paired lab navigation">
      <a id="im-prev-lab" class="im-step" href="#imaging/paired">← Prev</a>
      <span id="im-lab-pos" class="im-pos"></span>
      <a id="im-next-lab" class="im-step" href="#imaging/signal">Next →</a>
      <button type="button" id="im-all-toggle" aria-expanded="false" aria-controls="im-catalog">All ${count} labs ▾</button>
    </div>
    <div id="im-catalog" hidden>
      <div class="im-cat-bar">
        <input id="im-lab-search" type="search" aria-label="Filter ${count} paired labs" placeholder="Filter ${count} labs (e.g. glare, clock jump, crossing)…">
        <div class="im-cats" role="group" aria-label="Lab category">
          <button type="button" data-cat="All" aria-pressed="true">All (${count})</button>
          <button type="button" data-cat="Clock & timing" aria-pressed="false">Clock &amp; timing</button>
          <button type="button" data-cat="Rolling scan & glare" aria-pressed="false">Rolling scan</button>
          <button type="button" data-cat="Identity & occlusion" aria-pressed="false">Identity</button>
          <button type="button" data-cat="Replay & deadlines" aria-pressed="false">Replay</button>
        </div>
      </div>
      <div id="im-lab-list" class="im-lab-list"></div>
    </div>`
    host.appendChild(box)
    const toggle = at('all-toggle'), catalog = at('catalog'), search = at('lab-search')
    toggle.onclick = ()=>{
      const open = catalog.hidden
      catalog.hidden = !open
      toggle.setAttribute('aria-expanded', String(open))
      toggle.textContent = open ? 'Hide labs ▴' : `All ${count} labs ▾`
      if(open){ renderCatalog(); search.focus({preventScroll:true}) }
    }
    search.oninput = ()=>{ activeQuery = search.value.trim().toLowerCase(); renderCatalog() }
    box.querySelectorAll('.im-cats button').forEach(btn=>{
      btn.onclick = ()=>{
        activeCat = btn.dataset.cat
        box.querySelectorAll('.im-cats button').forEach(b=>b.setAttribute('aria-pressed', String(b===btn)))
        renderCatalog()
      }
    })
  }

  function renderCatalog(){
    const list = at('lab-list')
    if(!list) return
    const [,currentKey] = location.hash.slice(1).split('/')
    const suffix = location.hash.endsWith('/ports') ? '/ports' : ''
    const matches = PAIRED_LABS.filter(lab=>{
      if(activeCat !== 'All' && lab.cat !== activeCat) return false
      if(!activeQuery) return true
      return (lab.title+' '+lab.key+' '+lab.cat+' '+lab.tags.join(' ')).toLowerCase().includes(activeQuery)
    })
    list.innerHTML = matches.length ? matches.map(lab=>{
      const current = lab.key === currentKey ? ' aria-current="page"' : ''
      return `<a href="#imaging/${lab.key}${suffix}"${current}><strong>${lab.title}</strong><span>${lab.cat}</span></a>`
    }).join('') : '<p class="im-empty">No labs match that filter.</p>'
  }

  function updateExplorer(key, ports){
    ensureExplorer()
    const entry = LAB_MAP.get(key)
    if(!entry) return
    const suffix = ports ? '/ports' : ''
    const prev = PAIRED_LABS[(entry.index - 1 + PAIRED_LABS.length) % PAIRED_LABS.length]
    const next = PAIRED_LABS[(entry.index + 1) % PAIRED_LABS.length]
    const prevEl = at('prev-lab'), nextEl = at('next-lab'), posEl = at('lab-pos')
    prevEl.href = '#imaging/' + prev.key + suffix
    prevEl.title = prev.title
    nextEl.href = '#imaging/' + next.key + suffix
    nextEl.title = next.title
    posEl.textContent = `${entry.index + 1} / ${PAIRED_LABS.length} · ${entry.cat}`
    if(!at('catalog').hidden) renderCatalog()
  }

  // Keyboard shortcuts [ and ] to step through the paired imaging labs.
  document.addEventListener('keydown', e=>{
    if(e.metaKey || e.ctrlKey || e.altKey) return
    const tag = e.target && e.target.tagName
    if(tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (e.target && e.target.isContentEditable)) return
    const [page, key] = location.hash.slice(1).split('/')
    if(page !== 'imaging' || !LAB_MAP.has(key)) return
    if(e.key === '[' || e.key === ']'){
      const entry = LAB_MAP.get(key)
      const delta = e.key === ']' ? 1 : -1
      const target = PAIRED_LABS[(entry.index + delta + PAIRED_LABS.length) % PAIRED_LABS.length]
      location.hash = '#imaging/' + target.key + (location.hash.endsWith('/ports') ? '/ports' : '')
    }
  })

  function route(){
    const [page,key]=location.hash.slice(1).split('/')
    if(page!=='imaging')return
    const special=key==='heart'||key==='pelvis'
    const paired=LAB_MAP.has(key)
    const bench=key==='workbench'
    at('workbench').hidden=!bench
    at('tabs').hidden=bench
    write('title',bench?'Model workbench':'Imaging lab')
    at('work-link').textContent=bench?'Imaging labs →':'Model workbench →'
    at('work-link').href=bench?'#imaging':'#imaging/workbench'+
      (location.hash.endsWith('/ports')||key==='pelvis'?'/motion/ports':'')
    if(bench){
      document.title='Model workbench · surgerysi'
      loadAndShow({key, file:'workbench.js', get:()=>typeof showWorkbench==='function'?showWorkbench:null})
    }
    const ports=location.hash.endsWith('/ports')
    // Carry a comparison into the detailed replay, including its held-out condition.
    const [, , condition, training]=location.hash.slice(1).split('/')
    const control={activity:'ac',active:'av',fusion:'sf'}[key]
    if(['activity','active','fusion'].includes(key)){
      const target=key==='activity'?'activity':key==='active'?'view':'overlay'
      at('work-link').href='#imaging/workbench/'+target+
        (ports?'/ports':key==='activity'&&location.hash.endsWith('/robot')?'/robot':'')
    }
    if(control && condition && !['ports','robot','ring'].includes(condition)){
      const select=document.getElementById(control+'-case')
      if(select && Array.from(select.options).some(o=>o.value===condition)){
        select.value=condition
        if(key==='activity' && ['sim','robot'].includes(training))
          document.getElementById('ac-train').value=training
        if(key==='active'){
          document.getElementById('av-all').checked=false
          document.getElementById('av-rule').value='ridge'
        }
      }
    }
    at('experiments').hidden=!paired
    at('experiments').classList.toggle('stereo-nav',['stereo','visibility','active','traces','fusion','activity'].includes(key))
    for(const [link,view] of [['original-link','paired'],['signal-link','signal'],['log-link','log'],['order-link','order']]){
      at(link).hidden=['stereo','visibility','active','traces','fusion','activity'].includes(key)
      at(link).href='#imaging/'+view+(ports?'/ports':'')
      if(key===view)at(link).setAttribute('aria-current','page')
      else if(view==='log'&&['scan','bracket','arrival','feedback','deadline','gaps','replay','beacon','patch','readout','dual','anchor','pulses','reset','strips','onset','attribution','crossing','reference'].includes(key))at(link).setAttribute('aria-current','location')
      else if(view==='order'&&['recovery','partial','angle'].includes(key))at(link).setAttribute('aria-current','location')
      else at(link).removeAttribute('aria-current')
    }
    for(const lab of PAIRED_LABS){
      const link = at(lab.key+'-link')
      if(link) link.href = '#imaging/'+lab.key+(ports?'/ports':'')
      const panel = at(lab.key)
      if(panel) panel.hidden = key !== lab.key
      if(key === lab.key) loadAndShow(lab, ['traces','activity'].includes(key) && location.hash.endsWith('/robot') ? 'crcd' : ports ? 'ports' : 'ring')
    }
    if(paired) updateExplorer(key, ports)
    at('special').hidden=!special
    at('match').hidden=key!=='match'
    at('rings').hidden=key!=='rings'
    at('inside').hidden=key!=='inside'
    at('time').hidden=bench||special||paired||key==='depth'||key==='match'||key==='inside'||key==='rings'
    at('depth').hidden=key!=='depth'
    const timeActive = !at('time').hidden
    document.querySelectorAll('.im-tabs a').forEach(a=>{
      if (a.hash===location.hash || (paired && !['visibility','active','traces','fusion','activity'].includes(key) && a.hash==='#imaging/paired') || (['visibility','active','traces','fusion','activity'].includes(key) && a.hash==='#imaging/visibility') || (timeActive && a.hash==='#imaging')) a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    })
    if(paired){
      document.title = LAB_MAP.get(key).title + ' · Imaging · surgerysi'
    }else if(special){
      document.title = (key==='heart'?'Heart motion':'Pelvic planes') + ' · Imaging · surgerysi'
    }else if(key && !timeActive){
      const labels = {depth:'Depth',match:'Match',inside:'Inside',rings:'Rings'}
      if(labels[key]) document.title = labels[key] + ' · Imaging · surgerysi'
    }
    if(special)specialty(key==='heart')
    else if(timeActive)timing()
  }
  at('buttons').onclick=e=>{
    if(e.target.tagName==='BUTTON'){at('lag').value=e.target.textContent;timing()}
  }
  at('lag').oninput=timing
  at('stamp').onchange=timing
  at('state').oninput=()=>specialty(location.hash==='#imaging/heart')
  window.addEventListener('hashchange',route)
  route()
})()
