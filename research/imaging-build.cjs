// Build the standalone exhibit and an SVG plate from the measured example.
const fs=require('node:fs'),zlib=require('node:zlib'),{solid,observe,register,clamp,N}=require('./phantom.js')
const r=require('./pilot.json'),s=solid(1001)
function int(x){const b=Buffer.alloc(4);b.writeUInt32BE(x);return b}
function chunk(t,b){
  const val=Buffer.concat([Buffer.from(t),b])
  return Buffer.concat([int(b.length),val,int(zlib.crc32(val))])
}
function raster(a,echo=false){
  const buf=[]
  const scale=echo?[247,228,201]:[145,237,255]
  for(let j=0;j<N;j++){
    buf.push(0)
    for(let i=0;i<N;i++){
      const v=clamp(a[j*N+i])**(echo?.68:.78)
      const bg=[9,21,37]
      for(let c=0;c<3;c++)buf.push(Math.round(bg[c]+(scale[c]-bg[c])*v))
    }
  }
  const png=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([int(N),int(N),Buffer.from([8,2,0,0,0])])),chunk('IDAT',zlib.deflateSync(Buffer.from(buf))),chunk('IEND',Buffer.alloc(0))])
  return 'data:image/png;base64,'+png.toString('base64')
}
function contour(a){
  let d=''
  a.forEach((v,n)=>{
    if(!v)return
    const i=n%N,j=n>>6
    if(!a[n-1])d+='M'+i+' '+j+'v1'
    if(!a[n+1])d+='M'+(i+1)+' '+j+'v1'
    if(!a[n-N])d+='M'+i+' '+j+'h1'
    if(!a[n+N])d+='M'+i+' '+(j+1)+'h1'
  })
  return d
}
const data={slice:raster(s.slice),path:contour(s.slice),modes:[]}
for(const mode of ['paired','depth','lateral','shadow']){
  const o=observe(s,mode,mode==='paired'),t=register(s,o)
  data.projection=raster(o.p)
  data.modes.push({x:o.x,z:o.z,us:raster(o.u,true),a:t.A.x,b:t.B.x,h:t.B.z,gap:t.gap,margin:t.margin,
    hold:t.gap>1||t.margin<r.threshold,profile:t.joint.filter(v=>v.x===t.B.x).map(v=>v.v)})
}
const doc=fs.readFileSync('exhibit.html','utf8').replace('/*EXAMPLE*/null',JSON.stringify(data))
fs.writeFileSync('depth.html',doc)
const d=data.modes[1]
const tile=(x,url,title,content='')=>`<g transform="translate(${x} 142)">
<text y="-13" fill="#9db3c9" font-size="17">${title}</text>
<svg width="308" height="265" viewBox="5 9 54 46" overflow="hidden">
<image width="64" height="64" href="${url}"/>${content}</svg></g>`
fs.writeFileSync('depth.svg',`<svg xmlns="http://www.w3.org/2000/svg" width="706" height="546" viewBox="0 0 706 546" font-family="Helvetica,Arial,sans-serif" fill="#faf7ed">
<rect width="706" height="546" fill="#0b192a" rx="20"/>
<text x="36" y="39" font-size="14" letter-spacing="2" fill="#6ae5ce">AI SURGERY   /   IMAGING     +     SYNTHETIC PHANTOM</text>
<text x="34" y="84" font-size="36" font-weight="bold">Two depths. Identical views.</text>
${tile(36,data.projection,'01   Projection  ·  x / y')}
${tile(362,d.us,'02   Speckled section  ·  x / z',`<g fill="none" stroke-width=".38" stroke-linecap="round"><path d="${data.path}" stroke="#69ffe0" transform="translate(2 -5)"/><path d="${data.path}" stroke="#ff9269" transform="translate(2 5)"/></g>`)}
<text x="36" y="444" font-size="18" fill="#69ffe0">Estimate  −5</text><text x="362" y="444" font-size="18" fill="#ff9269">Hidden depth  +5</text>
<text x="36" y="485" font-size="21">The alignment rule accepts a 10-cell error.</text>
<text x="36" y="516" font-size="15" fill="#9db3c9">Depth reversal · example 1001 · geometric simulation only · no clinical use</text></svg>`)
