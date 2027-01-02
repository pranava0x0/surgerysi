// Static held-out examples. The browser displays the saved decisions, including failures.
const showVisibility = (() => {
  const el = name => document.getElementById('rv-' + name)
  const notes = {
    clear: 'Even a clear view can hide a point behind the rim. A patch can still match the surrounding pixels.',
    band: 'A band covers part of the first image. The opposite view can supply a missing match, unless the two estimates conflict.',
    both: 'The bands overlap. A visible patch edge can make a hidden center look like a good match.',
    glare: 'A saturated reflection erases detail in the first target. The opposite image retains its texture.',
    weak: 'Faint texture leaves many plausible matches along the same row. Agreement can occur by chance.',
    bias: 'An extra 3 px of apparent disparity in the first view makes the depth estimates disagree. Almost every point is withheld.',
    shared: 'Both views add 3 px to disparity. The matches agree, yet every depth they report fails the test.'
  }
  let loading = false, last, rasters
  const mint = '#64ffda', gold = '#ffbf65'
  const text = (x,y,s,color='white') => `<text x="${x}" y="${y}" fill="${color}">${s}</text>`
  const dot = (x,y,r,c) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`
  function raster(bytes) {
    const pixels = atob(bytes), paths = Array(16).fill('')
    for (let i=0; i<pixels.length;) {
      const level = pixels.charCodeAt(i)>>4
      let end = i+1
      while (end%112 && pixels.charCodeAt(end)>>4 === level) end++
      paths[level] += `M${i%112} ${Math.floor(i/112)}h${end-i}v1H${i%112}z`
      i = end
    }
    return '<g shape-rendering="crispEdges" transform="scale(1.5)">' +
      paths.map((path,i)=>`<path fill="rgb(${15+16*i},${7+14*i},${15+12*i})" d="${path}"/>`).join('')+'</g>'
  }
  function draw() {
    const scene = el('kind').value, condition = el('case').value
    const p = window.rimViews.surfaces[scene][condition]
    if (last !== p) {
      last = p
      rasters = p.images.map(raster)
      el('context').textContent = notes[condition]
      el('table').innerHTML = [['patch','Patch'],['reverse','Return'],['learned','Learned'],['two','Two views']].map(([rule,name])=>{
        const t = p.totals[rule]
        return `<tr><th scope="row">${name}</th><td>${t.hit}</td><td>${t.wrong}</td><td>${t.unsupported}</td><td>${1024-t.issued}</td></tr>`
      }).join('')
      const t = p.totals.two
      el('risk').textContent = (t.hidden ? `The two-view rule reported depth for ${t.hidden_calls} of ${t.hidden} points hidden from both targets. ` : 'Every point was visible in at least one target. ') +
        (t.depth ? `On ${t.issued-t.unsupported} visible calls its 90th percentile absolute depth error was ${t.depth[1].toFixed(1)} simulated units.` : 'It made no supported calls.')
    }
    const i = +el('point').value-1, [x,y] = p.points[i], chosen = p.choices.two[i]
    const px = v => (v+.5)*1.5
    const ring = (a,b) => `<circle cx="${px(a)}" cy="${px(b)}" r="6" stroke="#092032" stroke-width="4" fill="none"/><circle cx="${px(a)}" cy="${px(b)}" r="6" stroke="white" stroke-width="2" fill="none"/>`
    let svg = text(2,17,'Source') + '<g transform="translate(0,24)">'+rasters[0] +
      p.points.map(([a,b])=>dot(px(a),px(b),1.6,mint)).join('')+ring(x,y)+'</g>'
    const depth = d => 960/d
    const dx = j => 183+j*5, dy = d => 29+90*Math.log(d/3)/Math.log(6)
    svg += text(178,17,'Depth')+text(228,17,'• hit',mint)+text(270,17,'× failed',gold)
    svg += `<path stroke="#688293" d="M${dx(i)} 24V126"/>`
    svg += '<path fill="none" stroke="white" stroke-width="1.5" d="'+p.truth.map((d,j)=>
      (!j || (scene==='ports' && j===16) ? 'M':'L')+dx(j)+' '+dy(d)).join('')+'"/>'
    p.choices.two.forEach((v,j)=>{
      if(v<0) return
      const d = p.pred[v][j]
      svg += p.visible[v][j] && Math.abs(d-p.truth[j])<=1 ? dot(dx(j),dy(d),2.3,mint)
        : `<path stroke="${gold}" stroke-width="1.7" d="M${dx(j)-2} ${dy(d)-2}l4 4m0 -4l-4 4"/>`
    })
    for (const eye of [0,1]) {
      const offset = 176*eye, sign = eye ? 1 : -1
      const bias = condition==='shared' || (condition==='bias' && !eye) ? 3 : 0
      const label = (eye?'Opposite':'First') + (p.visible[eye][i]?'':' hidden') + (chosen===eye?' · used':'')
      const a = px(x+sign*p.pred[eye][i]), b = px(y)
      svg += text(offset+1,147,label,chosen===eye?mint:'white') +
        `<g transform="translate(${offset},155)">`+rasters[eye+1]+ring(x+sign*(p.truth[i]+bias),y)+
        `<path d="M${a-4} ${b}h8m-4 -4v8" stroke="#071927" stroke-width="4"/><path d="M${a-4} ${b}h8m-4 -4v8" stroke="${gold}" stroke-width="2"/></g>`
    }
    el('plot').innerHTML = svg
    el('label').textContent = 'Point '+(i+1)+' / 32'
    const j = i ^ (scene==='ports' ? 16 : 8)
    const other = p.choices.two[j]
    const gap = chosen<0 || other<0 ? null : p.pred[chosen][i]-p.pred[other][j]
    const nearer = difference => difference===0 ? 'both points are level' : 'point '+(1+(difference>0?i:j))+' is closer'
    const order = gap===null ? 'a depth is missing' : Math.abs(gap)<=2 ? 'the gap is too small to decide' :
      nearer(gap)+(!p.visible[chosen][i] || !p.visible[other][j] ? ' (unsupported)' : '')
    el('pair').textContent = `In the simulation, ${nearer(p.truth[i]-p.truth[j])} (pair ${i+1} and ${j+1}). With the margin rule, ${order}.`
    const conflicts = p.choices.learned[i]===0 && p.scores[1][i]>=window.rimViews.threshold
    const outcome = chosen<0 ? (conflicts?'Withheld after disagreement':'Neither score passed') :
      (chosen?'Opposite':'First')+' view gave '+depth(p.pred[chosen][i]).toFixed(1)+(p.visible[chosen][i]?'':' despite a hidden point')
    el('detail').textContent = `True depth ${depth(p.truth[i]).toFixed(1)} simulated units. ${outcome}. Patch offsets were ${p.pred[0][i]} and ${p.pred[1][i]} px against a true disparity of ${p.truth[i]} px.`
  }
  el('case').onchange = el('point').oninput = draw
  el('kind').onchange = () => { location.hash = 'imaging/visibility'+(el('kind').value==='ports'?'/ports':'') }
  return function(kind) {
    el('kind').value = kind
    el('point').value = kind==='ports'?3:10
    function ready(){
      draw()
      el('status').hidden = true
      el('panel').hidden = false
    }
    if(window.rimViews) return ready()
    if(loading) return
    loading = true
    const script = document.createElement('script')
    script.src = 'rim-visibility-data.js'
    script.onload = ready
    script.onerror = () => {
      loading = false
      el('status').textContent = 'The saved views could not load. Reload to retry.'
    }
    document.head.appendChild(script)
  }
})()
