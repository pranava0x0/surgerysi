// EE1 · Local forward pass on two image modalities. No network, camera or external assets.
(() => {
  const {weights,cut,pixels,starts,shifts}=window.echoEncoder
  const bytes=Uint8Array.from(atob(pixels),c=>c.charCodeAt(0))
  const at=k=>document.getElementById('ee-'+k)
  const write=(k,s)=>{at(k).textContent=s}
  const sum=a=>a.reduce((x,y)=>x+y,0)
  const dot=(a,b)=>sum(a.map((v,i)=>v*b[i]))
  const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i))
  let set=4, query=1, swap=0
  function raster(id,side){
    const start=((set*2+id)*2+side)*1536
    const src=bytes.slice(start,start+1536)
    if(!side)return src
    const mode=at('mode').value
    return src.map((_,k)=>{
      const col=k%48
      const x=mode==='reverse'?47-col:col-(['shift','both'].includes(mode)?shifts[set]:0)
      if(x<0||x>=48)return 0
      const v=src[k-col+x]
      return ['shadow','both'].includes(mode)&&x>=starts[set]&&x<starts[set]+16?Math.floor(v/10):v
    })
  }
  function encode(img,[w,b,v]){
    const cols=seq(24,x=>seq(16,y=>{
      const i=96*y+2*x
      return (img[i]+img[i+1]+img[i+48]+img[i+49])/1020
    }))
    const pad=Array(16).fill(0)
    const vectors=cols.map((_,x)=>{
      const patch=[cols[x-1]||pad,cols[x],cols[x+1]||pad].flat()
      const hidden=b.map((bias,j)=>Math.tanh(bias+sum(patch.map((a,i)=>a*w[i][j]))))
      return seq(6,j=>sum(hidden.map((a,i)=>a*v[i][j])))
    })
    const avg=seq(6,j=>sum(vectors.map(row=>row[j]))/24)
    return vectors.map(row=>row.map((a,i)=>a-avg[i]))
  }
  function paint(key,data,col){
    const ctx=at(key).getContext('2d')
    const img=ctx.createImageData(48,32)
    const tint=key==='query'?[100,219,255]:[255,189,97]
    data.forEach((x,i)=>{
      const gain=(x/255)**.88
      img.data.set([...tint.map(v=>8+v*gain),255],4*i)
    })
    ctx.putImageData(img,0,0)
    ctx.fillStyle='rgba(255,255,255,.27)'
    ctx.fillRect(col*2,0,2,32)
    ctx.fillStyle='white'
    for (const y of [0,30])ctx.fillRect(col*2,y,2,2)
  }
  function render(){
    if(location.hash!=='#imaging/match')return
    const col=Number(at('strip').value)-1
    const [q,a,b]=[raster(query,0),raster(swap,1),raster(1-swap,1)]
    paint('query',q,col);paint('a',a,col);paint('b',b,col)
    const p=encode(q,weights[0]), u=encode(a,weights[1]), v=encode(b,weights[1])
    const local=p.map((row,i)=>(dot(row,u[i])-dot(row,v[i]))/24)
    const margin=sum(local), gap=Math.abs(margin)
    const accepted=gap>=cut&&gap>0
    const best=margin>=0?'A':'B', truth=query===swap?'A':'B'
    const correct=best===truth
    const max=Math.max(1e-9,...local.map(Math.abs))
    const desc=local.filter(x=>x>0).length+' of 24 strips favor A. Taller bars contribute more.'
    at('support').innerHTML=`<title id="ee-alt">${desc}</title>
      <rect x="${col*13}" width="13" height="68" fill="#425777"/>
      <path d="M0 34H312" stroke="#8699ac" stroke-width="1"/>`+
      local.map((value,i)=>{
        const h=Math.abs(value)*31/max
        return `<rect x="${i*13+2}" y="${value>0?33-h:35}" width="9" height="${h}" rx="1.5" fill="${value>=0?'#6affdf':'#ffab93'}"/>`
      }).join('')
    const point='Strip '+(col+1)+' · '+Math.abs(local[col]).toFixed(2)+' toward '+(local[col]>=0?'A':'B')
    write('local',point)
    at('strip').setAttribute('aria-valuetext',point)
    write('choice',accepted?'Pick '+best+(correct?' · correct':' · wrong'):'Unsure')
    write('truth','Match '+truth)
    write('gap','Gap '+gap.toFixed(2))
    write('cut','Cutoff '+cut.toFixed(2))
    at('answer').dataset.margin=margin
    at('answer').dataset.result=accepted&&!correct?'wrong':'normal'
    at('fill').style.width=Math.min(100,50*gap/cut)+'%'
    write('note',!accepted?'The model favors '+best+', but the gap is too small to call.':
      !correct?'The score gap favored the wrong echo by enough for the model to answer.': 'Reverse the echo axis to test whether the match holds.')
    write('next','Set '+(set+1)+'/6 →')
    at('next').setAttribute('aria-label','Next practice set, currently '+(set+1)+' of 6')
    const tag=at('tag').value
    const reason={
      clean:'With matching IDs, the image score determines the result.',
      stale77:'Index rejects this stale pair. Both periodic clocks repeat at 77 ticks.',
      missing:'A missing index blocks the pair even when the images match.',
      receiptCopy:'Copied IDs agree, hiding a stale view.',
      signError:'Matching capture times cannot detect a coordinate error.'
    }[tag]
    const valid=accepted&&!['missing','stale77'].includes(tag)
    write('valid',(valid?(tag==='clean'?'Retained':'Invalid pair retained'):'Withheld')+' · '+reason)
  }
  at('next').onclick=()=>{set=(set+1)%6;query=0;swap=0;render()}
  at('other').onclick=()=>{query=1-query;render()}
  at('swap').onclick=()=>{swap=1-swap;render()}
  at('support').onclick=e=>{
    const box=at('support').getBoundingClientRect()
    at('strip').value=1+Math.floor(24*(e.clientX-box.left)/box.width)
    render()
  }
  at('mode').onchange=at('tag').onchange=at('strip').oninput=render
  window.addEventListener('hashchange',render)
  render()
})()
