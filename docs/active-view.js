// The plot uses one held-out example. The table always uses all test layouts.
const showActiveView = (() => {
  const el = id => document.getElementById('av-'+id)
  const rules = ['initial','opposite','reference','uncertainty','ridge']
  const names = ['Before','Turn','Chart','Uncertainty','Learned']
  const colors = ['#fff','#62ffcf','#ffaf52','#ff739e']
  const notes = {
    clear:'Without an imposed fault, a missing chart dot can still force the whole estimate to be withheld.',
    band:'The far side can see around the band. The chart cannot recover covered pixels.',
    glare:'Glare erases texture in the first image. The opposite target keeps its texture.',
    both:'Both views have an obstruction. Matching the rim beside a hidden point can still give a convincing false match.',
    weak:'Low contrast makes many offsets plausible. Correct camera registration cannot restore texture.',
    gradient:'The shift changes across the image. The chart fits a straight line through noisy measurements.',
    mixed:'The band hides some points. Turning can reveal them, but both views share a calibration shift.',
    shift:'Compare Depth change. The scene images are identical, but here the chart measures a camera shift.',
    twin:'Compare Camera shift. The scene moved in depth here and the chart stayed aligned. A turn cannot distinguish the two cases.',
    slip:'All chart dots slipped together. Their spacing still looks consistent, so the correction can be wrong.'
  }
  let loading = false, last, images
  const text = (x,y,s) => `<text x="${x}" y="${y}" fill="#fff">${s}</text>`
  function raster(data){
    const bytes = atob(data), tones = Array(16).fill('')
    for(let i=0;i<bytes.length;){
      const level = bytes.charCodeAt(i)>>4
      let j = i+1
      while(j%112 && bytes.charCodeAt(j)>>4 === level) j++
      tones[level] += `M${i%112} ${Math.floor(i/112)}h${j-i}v1H${i%112}z`
      i = j
    }
    return '<g shape-rendering="crispEdges">'+tones.map((d,t)=>
      `<path fill="rgb(${10+t*15},${12+t*12},${20+t*11})" d="${d}"/>`).join('')+'</g>'
  }
  function mark(x,y,v,size){
    const shape = [
      '<circle r="2.2" fill="none" stroke="white"/>',
      '<circle r="2.3" stroke="#00392d"/>',
      '<path d="M0 -3.1L3 0L0 3.1L-3 0Z" stroke="#442607"/>',
      '<path d="M-2.6 -2.6L2.6 2.6M2.6 -2.6L-2.6 2.6" stroke="#ff739e" stroke-width="2"/>'
    ][v]
    return `<g transform="translate(${x} ${y}) scale(${size})" fill="${colors[v]}" stroke-width=".85">${shape}</g>`
  }
  function mix(){
    const share = Number(el('mix').value), fraction = share/100
    const cases = Object.entries(window.activeViews[el('kind').value].totals)
    const shifted = ['shift','gradient','mixed','slip']
    el('share').textContent = share+'%'
    const scores = rules.slice(1).map(rule => cases.reduce((sum,[key,row])=>{
      const weight = shifted.includes(key) ? fraction/4 : (1-fraction)/6
      return sum + weight*row[rule].utility/48
    },0))
    // A consistent scale across shapes and mixtures. All outcomes lie in [-64,32].
    el('bars').innerHTML = scores.map((score,i)=>{
      const length = Math.abs(score)*50/64
      const style = 'left:'+(score<0?50-length:50)+'%;width:'+length+'%'
      return `<div><span>${names[i+1]}</span><span aria-hidden="true"><i class="${score<0?'negative':'positive'}" style="${style}"></i></span><b>${score.toFixed(2)}</b></div>`
    }).join('')
    const best = Math.max(...scores)
    el('best').textContent = best<0 ? 'All four rules score below withholding every estimate.' :
      names[scores.indexOf(best)+1]+' scores highest at this mix.'
  }
  el('mix').oninput = mix
  function draw(){
    mix()
    const scene = el('kind').value, condition = el('case').value, rule = el('rule').value
    const data = window.activeViews[scene], p = data.examples[condition]
    const ref = p.choices[rules.indexOf(rule)], index = ref+1
    if(p !== last){
      images = p.images.map(raster)
      last = p
    }
    function image(x,y,n,states){
      const overlay = states ? p.points.map(([a,b],i)=>mark(a+.5,b+.5,states[i],1)).join('') : ''
      return `<g transform="translate(${x} ${y}) scale(1.375)">${images[n]}${overlay}</g>`
    }
    const before = p.states[0], after = p.states[index]
    const hits = row => row.filter(v=>v===1).length
    let svg = '<rect width="352" height="249" fill="#0a2235"/>' +
      text(12,15,'First target') + text(186,15,ref?'Calibration chart':'Opposite view') +
      image(12,19,1) + image(186,19,ref?3:2) +
      text(12,128,'Before · '+hits(before)+' hits')+text(186,128,'After · '+hits(after)+' hits') +
      image(12,132,0,before)+image(186,132,0,after)
    ;['Hit','Miss','Hidden','Held'].forEach((s,i)=>{
      const x = [18,91,174,276][i]
      svg += mark(x,238,[1,2,3,0][i],1.65)+text(x+10,243,s)
    })
    el('plot').innerHTML = svg
    const count = test => after.filter((v,i)=>test(before[i],v)).length
    const corrected = count((b,a)=>b>=2 && a===1), withheld = count((b,a)=>b>=2 && a===0)
    const added = count((b,a)=>b<2 && a>=2)
    const action = ref?'the chart':'the opposite view'
    el('caption').textContent = `This layout used ${action}. Of ${before.filter(v=>v>=2).length} initial failures, ${corrected} became hits and ${withheld} were withheld. It introduced ${added} new failures.`
    el('reason').textContent = notes[condition]
    const all = el('all').checked, rows = all ? data.overall : data.totals[condition]
    const n = all ? 480 : 48, selected = rows[rule]
    el('title').textContent = all?'All conditions · 15,360 points':'Selected condition · 1,536 points'
    el('table').innerHTML = rules.map((key,i)=>{
      const t = rows[key]
      return `<tr${key===rule?' aria-current="true"':''}><th scope="row">${names[i]}</th><td>${t.hit}</td><td>${t.miss}</td><td>${t.unsupported}</td><td>${t.held}</td></tr>`
    }).join('')
    el('change').textContent = `Across ${n} layouts, this rule used the chart ${selected.reference} times. It corrected ${selected.corrected} failures, withheld ${selected.suppressed} and introduced ${selected.new}. It lost ${selected.lost} initial hits.`
    const issued = n*32-selected.held
    el('limit').textContent = (issued ? `${selected.miss+selected.unsupported} of ${issued} estimates failed.` : 'The rule withheld every estimate.') +
      (selected.blind ? ` It reported depth at ${selected.blind_calls} of ${selected.blind} points hidden from both targets.` : '')
  }
  el('kind').onchange = () => { location.hash='imaging/active'+(el('kind').value==='ports'?'/ports':'') }
  el('case').onchange = el('rule').onchange = el('all').onchange = draw
  return function(kind){
    el('kind').value = kind
    function ready(){
      draw()
      el('status').hidden = true
      el('panel').hidden = false
    }
    if(window.activeViews) return ready()
    if(loading) return
    loading = true
    const script = document.createElement('script')
    script.src = 'active-view-data.js'
    script.onload = ready
    script.onerror = ()=>{
      loading = false
      el('status').textContent='The saved observations could not load. Reload to retry.'
    }
    document.head.appendChild(script)
  }
})()
