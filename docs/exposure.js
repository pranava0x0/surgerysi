// RP4. Read simulated capture stamps independently of the displayed signal.
(() => {
  const el=k=>document.getElementById('eg-'+k)
  const labels=['Reference','Echo']
  let freeze=false
  function draw(parent,values,side){
    const canvas=document.createElement('canvas')
    canvas.width=40
    canvas.height=1
    canvas.setAttribute('aria-hidden','true')
    const g=canvas.getContext('2d')
    values.forEach((v,i)=>{
      const f=Math.min(1,Math.max(.08,.5+v*.45))
      const hue=side?[255,194,91]:[100,252,229]
      g.fillStyle='rgb('+hue.map(x=>Math.round(8+x*f)).join(',')+')'
      g.fillRect(i,0,1,1)
    })
    parent.appendChild(canvas)
  }
  function render(){
    const key=el('case').value,mode=el('clock').value
    const {t,bands}=window.exposureDemo[key]
    const tags=t.map((row,j)=>row.map((v,i)=>{
      if(mode==='arrival')return i
      if(mode==='missing'&&j===1&&i===2)return null
      return mode==='coarse'?Math.floor(v/2):v/2
    }))
    const film=el('film')
    film.replaceChildren()
    const issues=[]
    for(let i=0;i<6;i++){
      const col=document.createElement('div')
      const [a,b]=tags.map(row=>row[i])
      const known=a!==null && b!==null
      const repeat=i>0&&tags.some(row=>row[i-1]!==null&&row[i]<=row[i-1])
      const issue=!known?'missing':repeat?'repeated':a!==b?'different':''
      if(issue)issues.push(i+1)
      col.dataset.test=issue||'equal'
      col.setAttribute('role','img')
      col.setAttribute('aria-label','Slot '+(i+1)+'. '+labels[0]+' '+a+', '+labels[1]+' '+(b??'missing')+'. '+(issue||'Match'))
      const add=(kind,text)=>{
        const elem=document.createElement(kind)
        elem.textContent=text
        col.appendChild(elem)
      }
      add('b',a)
      draw(col,bands[0][freeze?0:i],0)
      add('span',!known?'?':issue?'×':'✓')
      draw(col,bands[1][freeze?0:i],1)
      add('b',b??'?')
      film.appendChild(col)
    }
    const pass=!issues.length
    const actual=key==='valid'||key==='donor'
    const missing=mode==='missing'
    el('status').dataset.state=pass?(actual?'ok':'false'):'block'
    el('call').textContent=!pass?(missing?'Incomplete · withhold':'Time check failed'):
      actual?'Time check passed':'False timing pass'
    let note
    if(!pass)note='Check '+(issues.length===1?'slot ':'slots ')+issues.join(', ')+'. '+
      (missing?'An echo stamp is missing.':key==='both'||key==='pad'?'Each source must advance.':'The two clocks disagree.')
    else if(key==='donor')note='Both streams are on time. One rim comes from a different movie.'
    else if(key==='valid')note='Both streams skip tick 3. A common gap keeps the pairs aligned.'
    else if(mode==='arrival')note='Numbering slots on arrival conceals the capture error.'
    else note='Tick 2 and tick 2.5 share the same rounded stamp.'
    el('reason').textContent=note
    el('freeze').setAttribute('aria-pressed',String(freeze))
  }
  el('case').onchange=render
  el('clock').onchange=render
  el('freeze').onclick=()=>{freeze=!freeze;render()}
  render()
})()
