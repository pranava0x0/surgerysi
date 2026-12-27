// AI Surgery IC1. Offline, Node standard library. Results to stdout.
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const {solid,observe,register}=require('../docs/imaging-phantom.js')
const {mount,periods,phase,accepts}=require('../docs/imaging-witness.js')
const pilot=require('../reports/imaging-pilot.json')
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const read=p=>fs.readFileSync(path.resolve(__dirname,p))
const inputs=['../reports/imaging-clock-plan.md','../reports/imaging-pilot.json',
              '../docs/imaging-phantom.js','../docs/imaging-witness.js','imaging-clock.cjs']
const hashes=Object.fromEntries(inputs.map(file=>[path.basename(file),sha(read(file))]))
assert.equal(hashes['imaging-clock-plan.md'],'1038883d5c3d0eb2ee8905e89754c2200e61deb21c9d88477827e48648e95790')
assert.equal(hashes['imaging-phantom.js'],pilot.sha256['phantom.js'])
function stream(seed){
  let i=0
  return ()=>parseInt(sha('IC1/'+seed+'/'+i++).slice(0,12),16)/2**48
}
function witness(rand){
  const origin=rand()*77, lag=3+33*rand()
  const noise=periods.map(()=>[2*rand()-1,2*rand()-1,rand()])
  return {lag, sample(delta,jitter,erase){
    return periods.map((p,i)=>{
      const [a,b,u]=noise[i]
      return u<erase?null:[phase(origin+jitter*a,p),phase(origin+delta+jitter*b,p)]
    })
  }}
}
const rows=[],bank=crypto.createHash('sha256')
function picture({p,u}){return Buffer.concat([Buffer.from(p.buffer),Buffer.from(u.buffer)])}
for(let seed=91001;seed<=91128;seed++){
  const s=mount(solid(seed))
  const sync=observe(s,'paired',true),stale=observe(s,'depth')
  assert.deepEqual(picture(sync),picture(stale))
  bank.update(picture(sync))
  const {B,margin,gap}=register(s,{p:sync.p,u:sync.u})
  const fit=gap<=1&&margin>=pilot.threshold
  const dist=o=>Math.hypot(B.x-o.x,B.z-o.z)
  const {lag,sample}=witness(stream(seed))
  function compare(delta,jitter=.35,erase=0){
    function calls(dt){
      const marks=sample(dt,jitter,erase)
      return {images:fit,seven:accepts(fit,marks,1),dual:accepts(fit,marks,2),
              receipt:accepts(fit,sample(0,jitter,erase),2),abstain:false}
    }
    return [calls(0),calls(delta)]
  }
  const conditions={ordinary:compare(lag,.35,.05),stress:compare(lag,1.2,.2),
                    simultaneousSignError:compare(0)}
  for(const d of [7,11,21,77])conditions['lag'+d]=compare(d)
  rows.push({conditions,good:[dist(sync)<=2,dist(stale)<=2]})
}
function summarize(name){
  const result={},paired={}
  for(const method of ['images','seven','dual','receipt','abstain']){
    const counts=[0,1].map(()=>({accepted:0,wrong:0,withheld:0}))
    paired[method]=rows.map(({conditions,good})=>{
      const calls=conditions[name].map(turn=>turn[method])
      calls.forEach((yes,i)=>{
        if(!yes)counts[i].withheld++
        else {counts[i].accepted++; if(!good[i])counts[i].wrong++}
      })
      return Number(calls[0]&&good[0]&&!calls[1])
    })
    const [sync,other]=counts
    result[method]={sync,other,joint:paired[method].reduce((x,y)=>x+y)}
  }
  const diff=paired.dual.map((v,i)=>v-paired.seven[i])
  const rng=stream(927043),n=rows.length
  const boot=Array.from({length:4000},()=>{
    let sum=0
    for(let j=0;j<n;j++)sum+=diff[Math.floor(rng()*n)]
    return sum
  }).sort((x,y)=>x-y)
  const {sync,other,joint}=result.dual
  const delta=joint-result.seven.joint
  const contrast={delta,won:diff.filter(x=>x>0).length,lost:diff.filter(x=>x<0).length,
                  interval:[boot[99],boot[3899]]}
  if(['ordinary','stress'].includes(name))contrast.pass=
    (sync.accepted-sync.wrong)>=.8*n && other.wrong<=.05*n && delta>=.05*n
  return {...result,contrast}
}
const conditions=Object.fromEntries(Object.keys(rows[0].conditions).map(k=>[k,summarize(k)]))
console.log(JSON.stringify({hashes,paired:rows.length,observations:bank.digest('hex'),conditions},null,2))
