// RP1. The renderer and the reference answer are downstream of the search.
(() => {
  const data=window.ringPose, el=k=>document.getElementById('rp-'+k)
  const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i))
  const sum=a=>a.reduce((s,x)=>s+x,0)
  const dot=(a,b)=>sum(a.map((v,i)=>v*b[i]))
  const wrap=x=>(x+80)%40, tau=Math.PI*2
  const signed=x=>(x>0?'+':'')+x
  const readers=document.querySelectorAll('[data-rp]')
  let set=6,reader='learned',direction=data.poses[set][1],align=true,features=false

  function encode(a,w){
    const avg=seq(8,j=>sum(a.map(row=>row[j]))/40)
    const z=a.map(row=>seq(w[0].length,k=>sum(row.map((v,i)=>(v-avg[i])*w[i][k]))))
    const size=Math.max(1e-12,Math.sqrt(sum(z.map(row=>dot(row,row)))))
    return z.map(row=>row.map(v=>v/size))
  }
  // Real discrete Fourier coefficients. DC is omitted.
  const cs=seq(40,k=>seq(40,x=>Math.cos(tau*k*x/40)))
  const sn=seq(40,k=>seq(40,x=>Math.sin(tau*k*x/40)))
  function fourier(z){
    return seq(40,k=>seq(2,j=>{
      const v=z.map(row=>row[j])
      return [dot(v,cs[k]),-dot(v,sn[k])]
    }))
  }
  function phase(p,e,d,s){
    let value=0
    for(let k=1;k<40;k++) for(let j=0;j<2;j++){
      const [a,b]=p[k][j],[u,v]=e[k][j]
      const re=a*u+d*b*v, im=a*v-d*b*u
      value+=(re*cs[k][wrap(s)]-im*sn[k][wrap(s)])/Math.max(1e-10,Math.hypot(re,im))
    }
    return value/80
  }
  function search(ref,echo,method){
    const w=method==='learned'?data.w:data.inverse
    const [p,e]=[ref,echo].map((pair,i)=>pair.map(strip=>{
      const z=encode(strip,w[i])
      return method==='phase'?fourier(z):z
    }))
    const scores=[],bars=Array(17).fill(-Infinity)
    for(const swap of [0,1]) for(const d of [1,-1]) for(let s=-8;s<=8;s++){
      const value=sum(p.map((a,i)=>{
        const b=e[i^swap]
        return method==='phase'?phase(a,b,d,s):sum(a.map((v,x)=>dot(v,b[wrap(d*x+s)])))
      }))/2
      scores.push({swap,d,s,value})
      bars[s+8]=Math.max(bars[s+8],value)
    }
    scores.sort((a,b)=>b.value-a.value)
    const best=scores[0],gap=best.value-scores[1].value
    const confidence=Math.min(best.value,3*gap)
    return {...best,bars,confidence,call:gap>1e-9&&confidence>=data.cuts[method],tie:gap<=1e-9}
  }
  function dial(id,inner,outer,title){
    const c=el(id),g=c.getContext('2d')
    g.clearRect(0,0,480,480)
    g.save()
    g.translate(240,240)
    for(let i=0;i<40;i++){
      const a=tau*i/40-Math.PI/2
      for(const [z,y,tint] of [[inner,98,[89,240,240]],[outer,161,[255,177,80]]]){
        z[i].forEach((v,j)=>{
          const f=Math.max(.08,Math.min(1,features ? .5+v*Math.sqrt(40*z[i].length)*.25:(v-45)/150))
          const step=56/z[i].length
          g.beginPath()
          g.arc(0,0,y+step*j+(step-7)/2,a-.074,a+.074)
          g.strokeStyle='rgb('+tint.map(x=>Math.round(6+f*x)).join(',')+')'
          g.lineWidth=step+.4
          g.stroke()
        })
      }
      g.beginPath()
      g.moveTo(218*Math.cos(a),218*Math.sin(a))
      const r=i%5?224:234
      g.lineTo(r*Math.cos(a),r*Math.sin(a))
      g.lineWidth=i===0?9:3
      g.strokeStyle=i===0?'white':'#829cb2'
      g.stroke()
    }
    g.fillStyle='white'
    g.textAlign='center'
    g.font='bold 48px system-ui'
    g.fillText(title,0,17)
    g.restore()
  }
  function render(){
    if(location.hash!=='#imaging/rings')return
    const mode=el('case').value,s=+el('shift').value,swap=data.poses[set][0]
    let [ref,echo]=data.demo[set]
    if(mode==='null')echo=data.demo[(set+2)%8][1]
    if(mode==='mirror'){
      const mirror=pair=>[pair[0],seq(40,x=>pair[0][wrap(-x)])]
      ref=mirror(ref)
      echo=mirror(echo)
    }
    if(mode==='erased'){
      const avg=echo[0].map((row,i)=>row.map((v,j)=>Math.floor((v+echo[1][i][j])/2)))
      echo=[avg,avg]
    }
    const b=seq(2,i=>seq(40,x=>echo[i^swap][wrap(direction*(x-s))]))
    const z=search(ref,b,reader)
    const ok=mode==='ordinary'&&z.d===direction&&z.s===s&&z.swap===swap
    const state=!z.call?'skip':ok?'right':'wrong'
    const label=z.tie?'Tied · withheld':!z.call?'Withheld':ok?'Exact fit':'False match'
    const fit=(z.d===1?'forward':'reverse')+' '+signed(z.s)
    const letters=z.swap?'BA':'AB'
    const w=reader==='learned'?data.w:data.inverse
    el('map').setAttribute('aria-pressed',String(features))
    for(const [i,id] of ['one','two'].entries()){
      const partner=features?encode(b[i^z.swap],w[1]):b[i^z.swap]
      dial(id,features?encode(ref[i],w[0]):ref[i],align?seq(40,x=>partner[wrap(z.d*x+z.s)]):partner,(i+1)+'·'+letters[i])
    }
    el('name').textContent=(set%2?'Arcs':'Ridges')+' · '+(set+1)+' / 8'
    el('align').setAttribute('aria-pressed',String(align))
    el('flip').setAttribute('aria-pressed',String(direction<0))
    el('value').textContent=signed(s)
    el('bars').innerHTML=z.bars.map((v,i)=>'<i class="'+(i===z.s+8?'best':'')+
      '" style="height:'+Math.max(0,100*v)+'%"></i>').join('')
    el('verdict').dataset.state=state
    el('verdict').dataset.score=z.confidence
    el('result').textContent=label
    el('detail').textContent='Top fit '+letters+' · '+fit+' · score '+z.confidence.toFixed(3)
    const truth=(swap?'BA':'AB')+' · '+(direction===1?'forward':'reverse')+' '+signed(s)
    el('note').textContent={
      ordinary:'Actual '+truth+'. Cutoff '+data.cuts[reader].toFixed(3)+'.',
      outside:'The real offset '+signed(s)+' is outside the search. A winner here cannot be correct.',
      erased:'The echoes are identical. Both pairings explain the data.',
      mirror:'Swapping the rings and reversing direction gives an equally valid explanation.',
      null:'The echoes come from a different pair. Neither pairing is valid.'
    }[mode]
  }
  readers.forEach(button=>button.onclick=()=>{
    reader=button.dataset.rp
    readers.forEach(b=>b.setAttribute('aria-pressed',String(b===button)))
    render()
  })
  el('map').onclick=()=>{features=!features;render()}
  el('align').onclick=()=>{align=!align;render()}
  el('flip').onclick=()=>{direction*=-1;render()}
  el('next').onclick=()=>{
    set=(set+1)%8
    direction=data.poses[set][1]
    el('shift').value=data.poses[set][2]+(el('case').value==='outside'?7*Math.sign(data.poses[set][2]):0)
    render()
  }
  el('case').onchange=()=>{
    const s=+el('shift').value
    if(el('case').value==='outside')el('shift').value=s<0?-13:13
    else if(Math.abs(s)>8)el('shift').value=data.poses[set][2]
    render()
  }
  el('shift').oninput=()=>{
    if(Math.abs(+el('shift').value)>8)el('case').value='outside'
    else if(el('case').value==='outside')el('case').value='ordinary'
    render()
  }
  window.addEventListener('hashchange',render)
  render()
})()
