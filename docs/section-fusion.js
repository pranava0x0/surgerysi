// Replay saved projections. Scoring truth is never an input to the fit.
const showFusion = (() => {
  const el = id => document.getElementById('sf-'+id)
  const fixed = v => v.toFixed(2)
  const mint='#78e8ce', coral='#ff9076', light='#f1f7fa', gold='#ffd278'
  const label=(x,y,s,color=light)=>`<text x="${x}" y="${y}" fill="${color}">${s}</text>`
  const line=(x,y,u,v,c)=>`<path d="M${x} ${y}L${u} ${v}" stroke="${c}" stroke-width="1.6"/>`
  const dot=([x,y],r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`
  const cross=([x,y])=>`<path d="M${x-4} ${y-4}l8 8m0 -8l-8 8" stroke="${coral}" stroke-width="2.4"/>`
  const bg='<rect width="100%" height="100%" fill="#0c2334"/>'
  const notes={
    rigid:'Only the camera moves. The local fit can introduce noise.',
    visible:'The camera sees the moving surface. The correction learns how far the deeper mark usually follows.',
    covered:'The entire moving patch is hidden. Opposite motions give identical camera points.',
    cross:'This section measures along an axis with no motion. The reading contains noise alone.',
    shallow:'A shallow reading tracks the surface. Reverse the shear to change the buried motion without changing any input.',
    reverse:'The buried layer shears the other way. The shallow reading, camera points and prediction stay fixed. Only the scoring target moves.',
    deep:'This ideal deep reading measures motion in the target layer nearby. The warp uses it directly.',
    reverse_deep:'Reversing shear changes this deep reading. The warp assumes a known spatial profile and skips the learned correction.',
    slip:'The shallow section misses the moving patch. The fit assumes the planned position and treats noise as evidence.',
    lens:'Radial distortion moves the camera points away from the assumed projection. Visible landmarks expose the error.'
  }
  function plot(r,ring){
    const xs=r.voxels.map(p=>p[0]), zs=r.voxels.map(p=>p[2])
    const normalize=(a,v)=>(v-Math.min(...a))/(Math.max(...a)-Math.min(...a))
    const profile=r.voxels.map(([x,,z])=>[12+104*normalize(xs,x),42+78*normalize(zs,z)])
    const mark=profile.pop()
    const span=Math.max(...r.camera.concat(r.guesses,[r.truth]).map(([x,y])=>Math.max(Math.abs(x)/97,Math.abs(y)/53)))
    const map=([x,y])=>[244+x/span,82+y/span]
    const [gx,gy]=map(r.guesses[3]), target=map(r.truth)
    let s=bg+label(10,21,'Scan · x/z')+label(146,21,'Camera · x/y')+line(130,8,130,144,'#395465')
    for(let y=34;y<=136;y+=17)s+=line(6,y,123,y,'#203b50')+line(139,y,352,y,'#203b50')
    s+=profile.map(v=>dot(v,2.2,mint)).join('')+line(...profile[0],...mark,gold)+dot(mark,4,gold)
    const paths=ring?[[0,36,true]]:[[0,16,true],[16,32,true],[32,57,false]]
    for(const [a,b,loop] of paths){
      const path=r.warp.slice(a,b).map(map).map(v=>v.join(',')).join(' ')
      s+=`<path d="M${path}${loop?'Z':''}" fill="none" stroke="#96aec1" stroke-dasharray="3 3"/>`
    }
    s+=r.camera.map(p=>dot(map(p),2.3,mint)).join('')
    s+=`<circle cx="${gx}" cy="${gy}" r="6" fill="none" stroke="white" stroke-width="2" stroke-dasharray="${r.keep?'none':'3 2'}"/>`+cross(target)
    s+=label(9,157,'● Buried mark',gold)+label(145,157,'○ Estimate')+label(246,157,'× Truth',coral)
    const limit=Math.max(5,r.error[3],r.rms)
    for(const [y,name,v,tol] of [[183,'Fit RMS',r.rms,1],[211,'Mark error',r.error[3],2]]){
      const x=100+161*tol/limit
      s+=label(9,y,name)+`<rect x="100" y="${y-10}" width="161" height="8" fill="#344e61"/><rect x="100" y="${y-10}" width="${161*v/limit}" height="8" fill="${v>tol?coral:mint}"/>`+line(x,y-14,x,y+2,light)+label(273,y,fixed(v)+' px')
    }
    el('plot').innerHTML=s
  }
  const row=(name,values)=>'<tr><th scope="row">'+name+'</th>'+values.map(v=>'<td>'+v+'</td>').join('')+'</tr>'
  const counts=(name,v)=>row(name,[v.issued,v.missed,v.withheld_good])
  const scene=()=>el('kind').value==='ring'?'Mitral ring':'Cystoscopy inlets'
  function spacing(){
    const c=el('fault').value, stats=window.sectionSpacing[el('kind').value][c]
    const dx={shift:.35,outside:1.5}[c]||0
    const gain=x=>c==='stationary'?0:Math.max(0,1-(x/(c==='narrow'?.6:1))**2)**2
    const x=u=>142+104*u, y=u=>88-51*gain(u)
    let s=bg+label(10,20,'Motion profile')+line(9,88,350,88,'#9fb5c2')
    const points=Array.from({length:101},(_,i)=>i/50-1).map(u=>x(u)+','+y(u))
    s+='<polyline points="'+points.join(' ')+'" fill="none" stroke="'+mint+'" stroke-width="2"/>'
    for(const [u,color] of [[dx-1/3,gold],[dx+1/3,coral]]){
      s+=line(x(u),30,x(u),88,color)+dot([x(u),y(u)],5,color)
    }
    el('curve').innerHTML=s+label(9,114,'● Pair only',gold)+label(128,114,'● Pair and repeat',coral)
    el('why').textContent={
      aligned:'Both sites sample the same height on the modeled curve.',
      shift:'Slip raises one response and lowers the other. Their mean changes little here. Rejecting disagreement discards many accurate estimates.',
      outside:'Both locations miss all motion. The readings match the stationary control exactly.',
      stationary:'The mark stays still. A weak-signal check also rejects these accurate overlays.',
      narrow:'Both responses shrink equally. Agreement hides the incorrect width.'
    }[c]+(dx?' The sketch shows positive slip. Trials include both signs.':'')
    el('budget').textContent=scene()+' · 100 fresh shapes'
    el('spacing').innerHTML=['Repeat','Pair','Repeat + check','Pair + check','Fit slip'].map((name,i)=>counts(name,stats[['repeat','pair','repeat_gate','pair_gate','invert'][i]])).join('')
  }
  const reversed=c=>c==='reverse'||c==='reverse_deep'
  const deep=c=>c==='deep'||c==='reverse_deep'
  function screen(){
    const c=el('response').value, stats=window.sectionEnvelope[el('kind').value][c]
    el('pairs').textContent=scene()+' · 120 fresh pairs'
    el('screen').innerHTML=['Ridge','Midpoint','Screened'].map((name,i)=>{
      const v=stats[['ridge','warp','envelope'][i]]
      return row(name,[v.issued,v.missed,v.disjoint_issued])
    }).join('')
    el('risk').textContent='Disjoint counts issued pairs that no estimate could satisfy. '+{
      aligned:'The screen caught all disjoint pairs but still exceeded the planned 10% miss limit.',
      half:'A weaker response makes motion look small. The interval shrinks even as target error grows.',
      outside:'Only noise remains. The screen withholds every estimate.'
    }[c]
  }
  function draw(){
    const kind=el('kind').value,c=el('case').value,d=window.sectionFusion[kind]
    const r=d.examples[c][el('q').value-1], stats=d.stats[c]
    el('id').textContent=el('q').value+' / 4'
    plot(r,kind==='ring')
    el('flip').textContent=reversed(c)?'Restore shear':'Reverse shear'
    el('depth').textContent=deep(c)?'Read shallow':'Read deeper'
    el('flip').hidden=el('depth').hidden=!['shallow','reverse','deep','reverse_deep'].includes(c)
    const verdict=!r.keep?'Withheld':r.error[3]>2?'Issued outside tolerance':'Issued within tolerance'
    const radius=r.radius===null?'No motion evidence.':'Estimated radius '+fixed(r.radius)+' px.'
    el('outcome').textContent=verdict+'. '+radius+' Fit RMS '+fixed(r.rms)+' px, target error '+fixed(r.error[3])+' px.'
    const reading=r.section?' Section displacement '+fixed(r.section[1])+' scene units.':''
    el('note').textContent=notes[c]+reading
    el('title').textContent=scene()+' · 120 held-out shapes'
    el('errors').innerHTML=['Rigid','Local','Warp','Warp + ridge'].slice(0,deep(c)?3:4).map((name,i)=>{
      const v=stats[['rigid','local','warp','ridge'][i]]
      return row(name,[fixed(v.median),fixed(v.p95),v.missed])
    }).join('')
    el('issued').innerHTML=counts('Fit only',stats.fit)+counts('Fit + support',stats.keep)
    spacing()
    screen()
  }
  function compare(flip){
    const c=el('case').value
    const useDeep=flip?deep(c):!deep(c)
    const reverse=flip?!reversed(c):reversed(c)
    el('case').value=reverse?(useDeep?'reverse_deep':'reverse'):(useDeep?'deep':'shallow')
    draw()
  }
  el('flip').onclick=()=>compare(true)
  el('depth').onclick=()=>compare(false)
  el('case').onchange=draw
  el('fault').onchange=spacing
  el('response').onchange=screen
  el('q').oninput=draw
  el('kind').onchange=()=>{location.hash='imaging/fusion'+(el('kind').value==='ports'?'/ports':'')}
  let loading=false
  function load(){
    if(window.sectionFusion&&window.sectionSpacing&&window.sectionEnvelope){
      draw()
      el('status').hidden=true
      el('panel').hidden=false
      return
    }
    if(loading)return
    loading=true
    const script=document.createElement('script')
    script.src=!window.sectionFusion?'section-fusion-data.js':
      !window.sectionSpacing?'section-spacing-data.js':'section-envelope-data.js'
    script.onload=()=>{loading=false;load()}
    script.onerror=()=>{loading=false;el('status').textContent='Saved projections unavailable. Reload to retry.'}
    document.head.appendChild(script)
  }
  return kind=>{el('kind').value=kind;load()}
})()
