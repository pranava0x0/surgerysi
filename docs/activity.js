// Only local, transient annotations. The model never reads a viewer's answer.
const showActivity=(()=>{
  const el=id=>document.getElementById('ac-'+id)
  const names=['fall','neither','rise','unsure']
  const hints={
    clean:'Both image traces are intact.',
    single:'The reader has only the left view.',
    absent:'Only the constant baseline answers without a view.',
    cover:'The right signal ends at its opening average. This simulates a cover at the trace level.',
    gain:'Both image signals double in the last interval. Actual activity is unchanged by this edit.',
    swap:'The next clip supplies both views. Every visual call lacks support, including correct guesses.',
    reverse:'The traces and activity run backward together.',
    reference:'The simulation supplies a separate noisy estimate of background motion. No such channel exists in the recorded extract.'
  }
  let loading=false, mark=null
  const kind=()=>el('kind').value
  const fault=()=>el('case').value
  const index=()=>Number(el('q').value)-1
  const data=()=>window.activityData[kind()][fault()]
  const bg='<rect width="360" height="100%" fill="#102839"/>'
  const text=(x,y,t,c='#edf8ff')=>`<text x="${x}" y="${y}" fill="${c}">${t}</text>`
  const path=(points,c,w=2)=>`<polyline points="${points.map(p=>p.join(',')).join(' ')}" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" fill="none"/>`
  function plot(){
    const d=data(), i=index(), step=Number(el('step').value)
    let s=bg
    for(const x of [76,260]) s+=`<rect x="${x}" y="0" width="92" height="178" fill="#203e50"/>`
    s+=text(95,17,'First')+text(283,17,'Last')
    const peak=Math.max(...d.eyes[i].flat(),1e-6)
    const series=[...d.eyes[i],d.activity[i]]
    series.forEach((v,j)=>{
      const y=64+j*51, c=['#79f3d1','#9dbfff','#ffcf86'][j]
      s+=text(7,y-10,['Left','Right',kind()==='robot'?'Joints':'Travel'][j],c)
      if(j===2&&mark===null){s+=text(83,y-10,'Reveal by marking the clip');return}
      const cap=j===2?Math.max(...v,1e-6):peak
      if(!v.some(Boolean)){s+=text(83,y-10,'Missing');return}
      s+=path(v.map((z,t)=>[80+t*8.375,y-38*z/cap]),c)
    })
    if(mark!==null){
      const x=80+(step-1)*8.375
      s+=path([[x,21],[x,172]],'#fff',1.3)
    }
    el('plot').innerHTML=s
    el('time').textContent=step+' / 33'
    if(mark===null||kind()==='robot')return
    const scene=window.activityPaths[kind()][i], rev=fault()==='reverse'
    const frame=rev?33-step:step
    const points=scene.surface[frame], tip=scene.tip[frame]
    const all=scene.surface.flat().concat(scene.tip)
    const scale=Math.min(1.7,44/Math.max(...all.map(p=>Math.abs(p[1]))),104/Math.max(...all.map(p=>Math.abs(p[0]))))
    const map=([x,y])=>[111+x*scale,51+y*scale]
    let body=bg
    for(const [a,b] of kind()==='ring'?[[0,36]]:[[0,16],[16,32],[32,57]]){
      const segment=points.slice(a,b)
      if(b!==57)segment.push(segment[0])
      body+=path(segment.map(map),'#7ee4d1',2.4)
    }
    body+=path(scene.tip.map(map),'#d8b584',1.3)
    const [x,y]=map(tip)
    body+=`<circle cx="${x}" cy="${y}" r="4.5" fill="#ffcf86" stroke="#102839"/>`
    el('scene').innerHTML=body+text(228,28,'Tool path','#ffcf86')+text(228,52,kind()==='ring'?'Mitral ring':'Inlet rims','#7ee4d1')+text(228,81,'Target clip')
  }
  function draw(){
    const d=data(), i=index(), model=el('train').value, robot=kind()==='robot'
    const truth=d.actual[i], pred=d.rows[model+'_gate'].guesses[i]
    el('intro').textContent=robot?'CRCD B shows image change from a nonhuman robot recording. The hidden label uses joint movement.':'In this '+(kind()==='ring'?'mitral ring':'cystoscopy')+' simulation, tool travel and surface motion both change the image. Only tool travel sets the label.'
    el('id').textContent=(i+1)+' / 6'
    el('replay').hidden=mark===null
    el('scene').hidden=robot
    el('surface').hidden=robot
    el('source').hidden=!robot
    el('data').hidden=!(robot||model==='robot')
    for(const [j,id] of ['down','flat','up','hold'].entries()){
      el(id).setAttribute('aria-pressed',String(mark===j-1))
    }
    const a=d.activity[i]
    const avg=v=>v.reduce((s,x)=>s+x,0)/v.length
    const ratio=(avg(a.slice(-11))+.05)/(avg(a.slice(0,11))+.05)
    el('verdict').textContent=mark===null?'':('Your mark: '+names[mark+1]+'. Measured: '+names[truth+1]+' ('+ratio.toFixed(2)+'×). Screened model: '+(pred===2?'withheld':names[pred+1])+'.')
    const base=d.rows.middle.stats
    el('title').textContent=base.events+' changes in '+base.total+' clips'
    el('table').innerHTML=['middle',model+'_ratio',model,model+'_gate'].map((key,i)=>{
      const r=d.rows[key].stats
      return '<tr><th scope="row">'+['Neither','Ratio','Network','Screened'][i]+'</th><td>'+r.correct+' / '+r.issued+'</td><td>'+r.found+'</td><td>'+r.wrong+'</td></tr>'
    }).join('')
    el('fault').textContent=hints[fault()]
    plot()
  }
  function reset(){mark=null;draw()}
  el('kind').onchange=()=>{location.hash='imaging/activity'+(kind()==='robot'?'/robot':kind()==='ports'?'/ports':'')}
  el('case').onchange=reset
  el('train').onchange=draw
  el('q').oninput=reset
  el('step').oninput=plot
  for(const [i,id] of ['down','flat','up','hold'].entries()){
    el(id).onclick=()=>{mark=i-1;draw()}
  }
  function ready(){
    const robot=kind()==='robot'
    for(const o of el('case').options) o.disabled=robot&&o.value==='reference'
    if(robot&&fault()==='reference')el('case').value='clean'
    reset()
    el('panel').hidden=false
    el('status').hidden=true
  }
  return k=>{
    el('kind').value=k==='crcd'?'robot':k
    if(window.activityData)return ready()
    if(loading)return
    loading=true
    const script=document.createElement('script')
    script.src='activity-data.js'
    script.onload=ready
    script.onerror=()=>{loading=false;el('status').textContent='Saved clips unavailable. Reload to retry.'}
    document.head.appendChild(script)
  }
})()
