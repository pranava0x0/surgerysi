// RP2. Each dot is one parent, sorted by outcome. No individual data.
(() => {
  const el=k=>document.getElementById('rr-'+k)
  const buttons=document.querySelectorAll('.rr-switch button')
  let matched=0
  function render(){
    const sensor=el('sensor').value,method=el('method').value
    const [calls,wrong,...neg]=window.ringOutcomes[sensor][method][matched]
    const right=calls-wrong
    buttons.forEach((button,i)=>button.setAttribute('aria-pressed',String(i===matched)))
    el('count').textContent=(calls/3.2).toFixed(1)+'% answered'
    el('cells').innerHTML='<i class="rr-good"></i>'.repeat(right)+
      '<i class="rr-bad"></i>'.repeat(wrong)+'<i></i>'.repeat(320-calls)
    el('key').innerHTML='<span>'+right+' right</span><span>'+wrong+' wrong</span><span>'+(320-calls)+' unknown</span>'
    el('bars').innerHTML=neg.map((n,i)=>
      '<div class="rr-row"><span>'+['Unrelated','One rim changed','Beyond range'][i]+'</span><b>'+n+'</b></div>'+
      '<div class="rr-track"><i style="width:'+n/3.2+'%"></i></div>').join('')
    const risk=calls?(wrong*100/calls).toFixed(1)+'% error among answers.':'The error rate is undefined because the reader gave no answers.'
    el('note').textContent=matched?'Retrospective selection of 256 valid-pair answers changes which invalid pairs pass. '+risk:
      'We fixed the cutoff before testing. '+risk
    const methodText={
      learned:'The trained network scores the best proposed match.',
      robust:'The physics rule checks the weaker rim and the strongest rival, even beyond the allowed range.',
      untrained:'The same network keeps its random starting weights.',
      rp1:'The original reader searches only the allowed range. It ignores the sensor description.'
    }[method]
    const sensorText={
      base:'Both sensors use the original response patterns.',
      gain:'Individual bands change strength without a calibration update.',
      new:'The new sensor equations are supplied. Choose stale to keep the same pixels but use the old equations.',
      stale:'The reader applies old equations to the new sensor images. Select updated to use the current equations.'
    }[sensor]
    el('context').textContent=methodText+' '+sensorText
  }
  buttons.forEach((button,i)=>button.onclick=()=>{matched=i;render()})
  el('method').onchange=el('sensor').onchange=render
  render()
})()
