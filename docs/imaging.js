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
  function route(){
    const [page,key]=location.hash.slice(1).split('/')
    if(page!=='imaging')return
    const special=key==='heart'||key==='pelvis'
    at('paired').hidden=key!=='paired'
    if(key==='paired')showPaired(location.hash.endsWith('/ports')?'ports':'ring')
    at('special').hidden=!special
    at('match').hidden=key!=='match'
    at('rings').hidden=key!=='rings'
    at('inside').hidden=key!=='inside'
    at('time').hidden=special||key==='paired'||key==='depth'||key==='match'||key==='inside'||key==='rings'
    at('depth').hidden=key!=='depth'
    document.querySelectorAll('.im-tabs a').forEach(a=>{
      if (a.hash===location.hash || (key==='paired' && a.hash==='#imaging/paired'))a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    })
    if(special)specialty(key==='heart')
    else if(!at('time').hidden)timing()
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
