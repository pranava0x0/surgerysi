// Re-run the unchanged imaging lane scripts with their original input names.
// Writes are assertions against reviewed bytes. No disk or network output.
const fs=require('node:fs'),assert=require('node:assert/strict')
const path=require('node:path'),vm=require('node:vm')
const read=(file,encoding)=>fs.readFileSync(path.resolve(__dirname,file),encoding)
const files={
  'plan.md':'../reports/imaging-plan.md','phantom.js':'../docs/imaging-phantom.js',
  'poses.csv':'../reports/imaging-poses.csv','pilot.json':'../reports/imaging-pilot.json',
  'run.cjs':'imaging-run.cjs','exhibit.html':'imaging-exhibit.html',
  'depth.html':'../docs/depth.html','depth.svg':'../docs/depth.svg'
}
const outputs=[]
const memory={
  readFileSync:(name,encoding)=>read(files[name],encoding),
  writeFileSync(name,body){
    assert.equal(body,read(files[name],'utf8'),name+' differs')
    outputs.push(name)
  }
}
const modules={
  'node:fs':memory,'node:assert/strict':assert,'node:crypto':require('node:crypto'),
  'node:os':require('node:os'),'node:zlib':require('node:zlib'),
  './phantom.js':require('../docs/imaging-phantom.js'),
  './pilot.json':require('../reports/imaging-pilot.json')
}
// This adapter supplies paths to trusted local source, not an isolation boundary.
for(const file of ['imaging-run.cjs','imaging-build.cjs']){
  vm.runInNewContext(read(file,'utf8'),{require:id=>modules[id],Buffer,process},{filename:file})
}
assert.deepEqual(outputs,['poses.csv','pilot.json','depth.html','depth.svg'])
const ledger=read('../reports/imaging-sources.jsonl','utf8').trim().split('\n').map(JSON.parse)
const report=read('../reports/imaging.md','utf8')
assert.equal(ledger.length,59)
assert.equal(new Set(ledger.map(s=>s.url)).size,59)
ledger.forEach((s,i)=>{
  assert.equal(s.id,'IM'+String(i+1).padStart(2,'0'))
  const url=new URL(s.url)
  assert.ok(url.protocol==='https:'&&!url.search&&!url.username&&!url.password)
  assert.ok(s.bytes>0&&/^[a-f0-9]{64}$/.test(s.sha256_web_text))
  assert.ok(report.includes(']['+s.id+']')&&report.includes('['+s.id+']: '+s.url+'\n'))
})
const {accepts,phase,distance}=require('../docs/imaging-witness.js')
const pair=t=>[7,11].map(p=>[0,phase(t,p)])
for(let t=0;t<=77;t++){
  assert.equal(accepts(true,pair(t),1),t%7===0)
  assert.equal(accepts(true,pair(t),2),t%77===0)
}
assert.equal(distance([.125,6.875],0),.25)
assert.ok(accepts(true,pair(.75),2))
assert.ok(!accepts(true,pair(.76),2))
for(const invalid of [null,[0,11],[0,NaN],[0],[0,-1]]){
  assert.equal(accepts(true,[[0,0],invalid],2),false)
}
assert.equal(accepts(false,pair(0),2),false)
const receipt=read('../reports/imaging-clock-receipt.json','utf8')
const replay=require('node:child_process').execFileSync(process.execPath,
  [path.join(__dirname,'imaging-clock.cjs')],{encoding:'utf8'})
assert.equal(replay,receipt)
const {conditions,paired}=JSON.parse(receipt)
for(const row of Object.values(conditions)){
  for(const key of ['images','seven','dual','receipt','abstain']){
    const {sync,other,joint}=row[key]
    for(const trial of [sync,other])assert.equal(trial.accepted+trial.withheld,paired)
    assert.ok(joint<=sync.accepted-sync.wrong&&joint<=other.withheld)
    assert.equal(other.wrong,other.accepted)
  }
  assert.equal(row.receipt.joint,0)
  assert.equal(row.contrast.delta,row.dual.joint-row.seven.joint)
}
assert.ok(conditions.ordinary.contrast.pass&&!conditions.stress.contrast.pass)
assert.equal(conditions.lag77.dual.other.wrong,128)
assert.equal(conditions.simultaneousSignError.dual.other.wrong,128)
console.log('AI Surgery · exact pilot, 432 rows, HTML and SVG, 59 references, IC1 controls and receipt passed')
