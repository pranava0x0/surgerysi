// Inspect held-out scores. Only the selected cutoff changes the decision.
const showTracePair = (() => {
  const el = key => document.getElementById('tp-'+key)
  const labels = {sim:'Ring',robot:'Robot',native:'Correlation',corr:'Correlation'}
  const notes = {
    clean:'Each eye sees motion from the same window as one candidate.',
    absent:'All four candidates come from other windows. Every answer is a false match.',
    one:'An unrelated moving cover replaces the right signal. Only the left eye can support a match.',
    both:'Both eyes follow the same unrelated cover. Agreement can still produce a false match.',
    wrong:'The right eye comes from a competing candidate. A confident wrong eye can overrule a weak left signal.',
    copy:'The cover moves exactly like the hidden mark. Compare Original. Scores stay identical even though neither eye can see the mark.',
    shake:'Both cameras translate together. Image change now includes motion the target never made.',
    origin:'A constant horizontal shift cancels in frame differences. Compare Original.',
    bend:'Local bending adds faster motion than the ring encoder saw in training.',
    flat:'A constant right trace leaves the left eye to decide alone.',
    still:'Both image traces are constant. Neither can distinguish the candidates.',
    gain:'One joint channel is multiplied by 100. The robot encoder scales channels separately. Summing them first changes their relative weight.'
  }
  const letter = i => i<0 ? 'none' : 'ABCD'[i]
  const text = (x,y,s,color='#edf6ff') => `<text x="${x}" y="${y}" text-anchor="middle" fill="${color}">${s}</text>`
  let loading = false
  function example(data, model, cut){
    const q = Number(el('q').value)-1, scores = data.scores[q], truth = data.slots[q]
    el('id').textContent = (q+1)+' / 5'
    let svg = '<rect width="350" height="201" fill="#0b2336"/>'
    svg += text(35,21,'Eye')
    for(let j=0;j<4;j++){
      const x=100+70*j
      svg += text(x,21,letter(j)+(truth===j?' ✓':''),truth===j?'#80fdd9':'#dceafb')
    }
    const winners = []
    const calls = scores.map((eye,i)=>{
      const top = Math.max(...eye.filter(Number.isFinite))
      const winner = eye.filter(s=>s===top).length===1 ? eye.indexOf(top) : -1
      winners.push(winner)
      const pick = cut===null||top>cut ? winner : -1
      const y = 30+39*i
      svg += text(35,y+22,i?'Right':'Left',data.bad[i]?'#ffbb8a':'#edf6ff')
      eye.forEach((s,j)=>{
        const x = 100+70*j
        const fill = j===pick ? (data.bad[i]||j!==truth?'#a3412a':'#076858') : '#223e56'
        svg += `<rect x="${x-32}" y="${y}" width="64" height="34" rx="3" fill="${fill}"/>`
        svg += text(x,y+22,s===null?'—':s.toFixed(2))
        if(j===pick) svg += `<path d="M${x-23} ${y+30}h46" stroke="#fff" stroke-width="2"/>`
      })
      return pick
    })
    svg += text(175,125,'Underlined picks · '+(cut===null?'no cutoff':'cutoff '+cut.toFixed(3)))
    if(model.loss.length){
      const loss = model.loss
      const line = loss.map((v,i)=>(i?'L':'M')+(17+i*21)+' '+(192-30*v))
      svg += `<path d="${line.join(' ')}" fill="none" stroke="#86f4d1" stroke-width="3"/>`
      svg += text(243,156,'Training loss')+text(243,180,loss[0].toFixed(2)+' → '+loss[6].toFixed(2))
    } else svg += text(175,168,'Correlation uses no fitted weights.')
    el('plot').innerHTML = svg
    const conflict = calls.every(v=>v>=0) && calls[0]!==calls[1]
    const result = Math.max(...calls)
    el('split').hidden=conflict||result<0||winners.includes(-1)||winners[0]===winners[1]
    el('split').textContent=el('split').hidden?'':'Before the cutoff, the left eye chose '+letter(winners[0])+' and the right chose '+letter(winners[1])+'. The cutoff removed the disagreement.'
    const verdict = conflict?'Withheld on disagreement.':result<0?'Both withheld.':
      'Picked '+letter(result)+(result!==truth?' incorrectly.':calls.some((v,i)=>v>=0 && data.bad[i])?' with invalid evidence.':' correctly.')
    el('choice').textContent = 'Left '+letter(calls[0])+', right '+letter(calls[1])+'. Partner '+letter(truth)+'. '+verdict
  }
  function draw(){
    const kind=el('kind').value, robot=kind==='crcd'
    const which=el('case').value, key=el('rule').value
    const rule=robot && key==='corr'?'native':key
    const level=el('level').value
    const cases=window.tracePairs.test[kind][which]
    const model=window.tracePairs.models[rule], data=cases[rule], row=data.rows[level]
    example(data, model, model.cuts[['open','median','strict'].indexOf(level)])
    el('source').hidden=el('data').hidden=!robot
    el('title').textContent=(robot?'CRCD · ':kind==='ring'?'Ring · ':'Inlets · ')+row.n+' queries'
    el('table').innerHTML=Object.entries(cases).map(([name,d])=>{
      const v=d.rows[level]
      return `<tr${rule===name?' aria-current="true"':''}><th scope="row">${labels[name]}</th><td>${v.issued}</td><td>${v.hit}</td><td>${v.supported}</td></tr>`
    }).join('')
    el('reason').textContent=(robot?'Nonhuman robot recordings. ':kind==='ring'?'Synthetic mitral ring. ':'Synthetic cystoscopy inlets. ')+notes[which]
    const rate = row.issued ? row.hit+' of '+row.issued+' answers matched the window.' : 'No answers issued.'
    el('rate').textContent=rate+' Coverage '+Math.round(100*row.issued/row.n)+'%.'
    el('risk').textContent=(row.invalid?row.passed+' of '+row.invalid+' invalid eye signals passed before the pair check. ':'')+
      row.supported+' supported, '+(row.hit-row.supported)+' correct but unsupported, '+row.wrong+' wrong, '+(row.n-row.issued)+' withheld ('+row.conflict+' disagreements).'
    const unsupported=row.hit-row.supported, withheld=row.n-row.issued
    el('balance').setAttribute('aria-label',row.supported+' supported, '+unsupported+' correct but unsupported, '+row.wrong+' wrong, '+withheld+' withheld')
    el('balance').innerHTML=[row.supported,unsupported,row.wrong,withheld].map(n=>
      `<span style="width:${100*n/row.n}%"></span>`).join('')
    el('fit').textContent=(model.loss.length?
      (rule==='sim'?'The ring encoder learned on synthetic mitral paths. ':'The robot encoder learned from five CRCD windows in recording A. ')+
      'Training rewards the original motion window over four alternatives. The curve shows training loss across 120 updates. ':
      'Correlation uses summed coordinate changes. ')+
      (robot?'Recording B supplies the test queries. ':'')+'The example slider covers the first five queries. The table uses the entire test set.'
  }
  el('kind').onchange=()=>{
    const k=el('kind').value
    location.hash='imaging/traces'+(k==='crcd'?'/robot':k==='ports'?'/ports':'')
  }
  for(const k of ['case','rule','level']) el(k).onchange=draw
  el('q').oninput=draw
  function ready(){
    const kind=el('kind').value, cases=window.tracePairs.test[kind]
    if(!cases[el('case').value]) el('case').value='clean'
    if(kind!=='crcd' && el('rule').value==='robot') el('rule').value='sim'
    for(const o of el('case').options) o.disabled=!cases[o.value]
    for(const o of el('rule').options) o.disabled=o.value==='robot' && kind!=='crcd'
    draw()
    el('status').hidden=true
    el('panel').hidden=false
  }
  return kind=>{
    el('kind').value=kind
    if(window.tracePairs) return ready()
    if(loading) return
    loading=true
    const script=document.createElement('script')
    script.src='trace-pair-data.js'
    script.onload=ready
    script.onerror=()=>{
      loading=false
      el('status').textContent='The saved scores could not load. Reload to retry.'
    }
    document.head.appendChild(script)
  }
})()
