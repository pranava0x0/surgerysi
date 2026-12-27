const {solid,observe,register,cases}=require('./phantom.js')
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
const grid=a=>Array.from(a,x=>x.toFixed(7)).join(',')
const hash=o=>sha(Buffer.concat([Buffer.from(o.p.buffer),Buffer.from(o.u.buffer)]))
function trial(seed,mode) {
  const s=solid(seed),o=observe(s,mode),{A,B,side,gap,margin}=register(s,o)
  if(mode==='depth'){
    const twin=observe(s,'paired',true)
    assert.equal(hash(o),hash(twin))
    assert.equal(twin.z,-o.z)
    assert.deepEqual(register(s,twin).B,B)
  }
  if(mode==='paired'){
    const ideal=register(s,{p:s.projection,u:s.echo})
    assert.deepEqual([ideal.A.x,ideal.B.x,ideal.B.z],[0,0,0])
  }
  const err=t=>Math.hypot(t.x-o.x,t.z-o.z)
  return {seed,mode,x:o.x,z:o.z,ax:A.x,az:A.z,bx:B.x,bz:B.z,sx:side.x,sz:side.z,
          gap,margin,a:err(A),b:err(B),obs_sha256:hash(o)}
}
const series=(n,start,m)=>Array.from({length:n},(_,i)=>trial(start+i,m))
const rank=(a,r)=>[...a].sort((x,y)=>x-y)[r-1]
const cal=series(48,101,'paired')
const threshold=rank(cal.map(t=>t.margin),5),radius=rank(cal.map(t=>t.b),45)
const all=[...cal],stats={}
for(const mode of cases){
  const ts=series(96,1001,mode);all.push(...ts)
  const accepted=ts.filter(t=>t.gap<=1&&t.margin>=threshold)
  function summary(key){
    const v=ts.map(t=>t[key])
    return {median:(rank(v,48)+rank(v,49))/2,p95:rank(v,92),within2:v.filter(x=>x<=2).length}
  }
  stats[mode]={A:summary('a'),B:summary('b'),covered:ts.filter(t=>t.b<=radius).length,
    accepted:accepted.length,wrongAccepted:accepted.filter(t=>t.b>2).length,
    goodWithheld:ts.filter(t=>t.b<=2&&!accepted.includes(t)).length}
}
const csv=Object.keys(all[0]).join(',')+'\n'+all.map(t=>Object.values(t).join(',')).join('\n')+'\n'
fs.writeFileSync('poses.csv',csv)
const receipt={project:"AI Surgery · Imaging",node:process.version,architecture:process.arch,order:require('node:os').endianness(),threshold,radius,stats,
  sha256:Object.fromEntries(['plan.md','phantom.js','run.cjs','poses.csv'].map(f=>[f,sha(fs.readFileSync(f))]))}
fs.writeFileSync('pilot.json',JSON.stringify(receipt,null,2)+'\n')
console.log(receipt)
