// EE2. Rendered color and annotations never feed the matching functions.
(() => {
  const data=window.internalEcho
  const pixels=Uint8Array.from(atob(data.pixels),c=>c.charCodeAt(0))
  const at=id=>document.getElementById('ix-'+id)
  const text=(id,v)=>{at(id).textContent=v}
  const vec=(n,f)=>Array.from({length:n},(_,i)=>f(i))
  const sum=a=>a.reduce((s,x)=>s+x,0)
  const dot=(a,b)=>sum(a.map((v,i)=>v*b[i]))
  const flip=a=>a.slice().reverse()
  const cosine=(p,e)=>sum(p.map((a,i)=>dot(a,e[i])))
  let set=7,query=0,swap=0,map=false

  function input(id,side,mode){
    const mirror=mode==='mirror' && id===1
    const start=((2*set+(mirror?0:id))*2+side)*1536
    const img=vec(48,x=>vec(32,y=>pixels[start+48*y+x]))
    return mirror?flip(img):img
  }
  function encode(img,[w,b,v]){
    const raw=img.map(col=>{
      const h=b.map((bias,j)=>Math.tanh(bias+sum(col.map((px,k)=>px/255*w[k][j]))))
      return vec(8,j=>sum(h.map((a,i)=>a*v[i][j])))
    })
    const avg=vec(8,j=>sum(raw.map(c=>c[j]))/48)
    return normalize(raw.map(c=>c.map((a,j)=>a-avg[j])))
  }
  function normalize(cols){
    const norm=Math.max(1e-12,Math.sqrt(cosine(cols,cols)))
    return cols.map(c=>c.map(v=>v/norm))
  }
  function width(img){
    const profile=img.map(col=>{
      const c=col.map(v=>Math.max(0,v/255-.15)),m=sum(c)
      const y=sum(c.map((x,i)=>x*i))/m
      return Math.sqrt(sum(c.map((x,i)=>x*(i-y)**2))/m)
    })
    const avg=sum(profile)/48
    return normalize(profile.map(v=>[v-avg]))
  }
  function compare(p,e){
    const forward=cosine(p,e), back=cosine(p,flip(e))
    return {forward,best:Math.max(forward,back),aligned:back>forward?flip(e):e}
  }
  function paint(key,cols){
    const canvas=at(key),h=cols[0].length
    canvas.height=h
    canvas.dataset.map=String(map)
    const ctx=canvas.getContext('2d'),img=ctx.createImageData(48,h)
    cols.forEach((col,i)=>col.forEach((v,j)=>{
      const gain=map?Math.min(1,8*Math.abs(v)):Math.pow(v/255,1.25)
      const color=map?(v>=0?[99,246,210]:[255,118,159]):key==='p'?[78,214,255]:[255,180,96]
      img.data.set([...color.map(x=>10+x*gain),255],4*(48*j+i))
    }))
    ctx.putImageData(img,0,0)
  }
  function render(){
    if(location.hash!=='#imaging/inside')return
    const mode=at('mode').value
    const p=input(query,0,mode)
    let echoes=[input(swap,1,mode),input(1-swap,1,mode)]
    if(mode==='erased'){
      const avg=echoes[0].map((col,i)=>col.map((v,j)=>Math.floor((v+echoes[1][i][j])/2)))
      echoes=[avg,avg]
    }
    if(mode==='reverse')echoes=echoes.map(flip)
    if(mode==='roll')echoes=echoes.map(e=>e.slice(-8).concat(e.slice(0,-8)))
    const proj=encode(p,data.weights[0])
    const [a,b]=echoes.map(e=>compare(proj,encode(e,data.weights[1])))
    const [u,v]=echoes.map(e=>compare(width(p),width(e)))
    const truth=swap===query?'A':'B'
    paint('p',map?proj:p)
    paint('a',map?a.aligned:echoes[0])
    paint('b',map?b.aligned:echoes[1])
    text('set',(set%2?'Steps':'Ridges')+' · '+(set+1)+' / 8')
    at('map').setAttribute('aria-pressed',String(map))
    text('caption',map?'Eight channels · echoes aligned to the query':'Raw input · stretched horizontally for display')
    text('true','True match '+truth)
    function row(name,diff,cut){
      const gap=Math.abs(diff)<=1e-9?0:Math.abs(diff)
      const choice=diff>0?'A':'B'
      const out=!gap||gap<cut?'skip':choice===truth?'right':'wrong'
      const result=out==='skip'?'Unsure':choice+' · '+out
      return `<div class="ix-rank" data-out="${out}" data-gap="${gap}">
        <div class="ix-pair"><span>${name}</span><b>${result}</b><span>${gap.toFixed(3)}</span></div>
        <div class="ix-track"><i style="width:${Math.min(100,gap*50)}%"></i>
        ${cut?'<span style="left:'+50*cut+'%"></span>':''}</div></div>`
    }
    at('comparison').innerHTML=row('Both directions',a.best-b.best,data.cut)+
      row('Fixed axis',a.forward-b.forward,data.fixed)+row('Width alone',u.best-v.best,0)
    text('why',{
      reverse:'The echoes run backward. Checking both directions gives the model a second way to line up the pattern.',
      forward:'Both scans run in the same direction. The width profiles tie at every column.',
      roll:'A shift moves the interior eight columns. Reversing the axis cannot undo it.',
      mirror:'Either echo fits after a flip. With no orientation cue, the reader should withhold.',
      erased:'Both echoes now have identical pixels. There is no evidence for choosing a side.'
    }[mode])
  }
  at('mode').onchange=render
  at('map').onclick=()=>{map=!map;render()}
  at('next').onclick=()=>{set=(set+1)%8;query=swap=0;render()}
  at('query').onclick=()=>{query=1-query;render()}
  at('swap').onclick=()=>{swap=1-swap;render()}
  window.addEventListener('hashchange',render)
  render()
})()
