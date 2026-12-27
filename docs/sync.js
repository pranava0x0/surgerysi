// RP3. Precomputed decisions on one separate practice movie. IDs are display-only.
(() => {
  const {rings,states}=window.syncRings
  const el=k=>document.getElementById('rs-'+k)
  const buttons=document.querySelectorAll('[data-sync]')
  function plot(side,mode){
    const g=el(side?'echo':'ref').getContext('2d')
    g.clearRect(0,0,900,150)
    g.textAlign='center'
    g.font='bold 43px system-ui'
    for(let t=0;t<6;t++){
      const index=mode==='still'?0:(t+(side && mode==='late'?5:0))%6
      const x=t*150+75
      rings[side][index].forEach((v,i)=>{
        const angle=(i/20-.5)*Math.PI
        const gain=Math.max(.12,Math.min(1,.53+.42*v))
        const tint=side?[255,179,93]:[104,255,237]
        g.beginPath()
        g.arc(x,75,53,angle-.074,angle+.074)
        g.lineWidth=32
        g.strokeStyle='rgb('+tint.map(c=>Math.round(gain*c)).join(',')+')'
        g.stroke()
      })
      g.fillStyle='#fff'
      g.fillText(index+1,x,90)
    }
  }
  function show(mode){
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.sync===mode)))
    plot(0,mode)
    plot(1,mode)
    el('note').textContent={
      sync:'Both sequences run from 1 to 6 together.',
      late:'Frame 6 wraps to the front of the echo. The mean reader still accepts the pair.',
      still:'Both sensors repeat frame 1. A timing shift now leaves the pixels unchanged.'
    }[mode]
    el('answers').innerHTML=['blind','paired','learned'].map((key,i)=>{
      const [score,call]=states[mode][key]
      return '<div><span>'+['Frame mean','Paired frames','Learned timing'][i]+'</span><span>'+
        score.toFixed(3)+'</span><b data-call="'+call+'">'+(call?'Answer':'Withhold')+'</b></div>'
    }).join('')
  }
  buttons.forEach(b=>b.onclick=()=>show(b.dataset.sync))
  show('sync')
})()
