// AI Surgery · Imaging | original geometric phantom. Node + browser, no imports.
const Imaging = (() => {
  const N=64,H=N/2,L=8, make=()=>new Float64Array(N*N)
  const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x))
  function rng(seed) {
    let t=seed>>>0
    return ()=>{ t=(Math.imul(t,1664525)+1013904223)>>>0;return (t+.5)/4294967296 }
  }
  const cases=['paired','shadow','lateral','depth']
  function solid(seed) {
    const rand=rng(seed),test=seed>=1000
    const a=14+rand()*2,b=10+rand()*3,c=5+rand()*2,
      slope=rand()*.42-.21, phi=rand()*6.28, hole=rand()*.09+.39
    const x=Math.floor(rand()*7)-3,z=(rand()<.5?-1:1)*(2+Math.floor(rand()*5))
    const studs=Array.from({length:test?3:2},(_,i)=>{
      const ang=phi+6.283185*i/(test?3:2)
      return [Math.cos(ang)*a*.8,Math.sin(ang)*b*.8,1.7+rand()*1.1]
    })
    const projection=make(),slice=make(),face=make(),echo=make()
    // Analytic density sampled on a 3D grid. z is collapsed only in projection.
    for(let j=-18;j<=18;j++)for(let i=-20;i<=20;i++){
      let u=i/a,v=j/b,r=Math.hypot(u,v), theta=Math.atan2(v,u)
      let bore=hole+(test?.108*Math.cos(5*theta+phi):0)
      for(let k=-18;k<=18;k++){
        const w=k-i*slope
        let d=(r<1&&r>bore&&Math.abs(w)<c*(1.15-.28*r))?.53:0
        if(test&&i>4&&i<18&&Math.abs(j)<2&&w>0&&w<6)d=.82
        for(const [sx,sy,rad] of studs)
          if((i-sx)**2+(j-sy)**2<rad*rad&&w>-c-3&&w<c+2)d=1
        if(Math.abs(j)<2&&i<-8&&i>-13&&Math.abs(w+6)<3)d=.94
        projection[(j+H)*N+i+H]+=d/14
        if(!j)slice[(k+H)*N+i+H]=d
        if(!k)face[(j+H)*N+i+H]=d
      }
    }
    for(let i=N;i<N*N-N;i++)echo[i]=.44*slice[i]+.56*Math.abs(slice[i]-slice[i-N])+.2*Math.abs(slice[i]-slice[i-1])
    return {seed,x,z,projection,slice,face,echo}
  }
  function observe(s,mode,opposite=false){
    const rand=rng(3571*s.seed+933),z=opposite?-s.z:s.z,x=s.x
    const dx=x+(mode==='lateral'?(s.seed%2?5:-5):0)
    const dz=['depth','lateral'].includes(mode)?-z:z
    const bad=mode==='shadow',p=make(),u=make()
    const normal=()=>Math.sqrt(-2*Math.log(rand()))*Math.sin(2*Math.PI*rand())
    for(let j=0;j<N;j++)for(let i=0;i<N;i++){
      const n=j*N+i, xx=i-dx-(bad?Math.round(.38*(j-H-dz)):0), yy=j-dz
      // Heteroscedastic noise in a line-integral proxy, Rayleigh echo amplitude,
      // depth attenuation, gain band, and partial dropout on one side.
      const v=s.projection[n-x]||0
      p[n]=clamp(v+.032+(.011+.029*Math.sqrt(v))*normal()+.012*Math.sin(i*.43))
      const ray=Math.sqrt(-2*Math.log(rand()))*.798
      let back=(s.echo[yy*N+xx]||0)
      const shadow=bad?(i<35?.055:1):(i<22?.68:1)
      u[n]=clamp((.046+back)*(.23+.92*ray)*Math.exp((25-j)/55)*shadow+.017*normal())
    }
    return {p,u,x,z,mode}
  }
  // Zero-padded reference fits inside the field for all searched translations.
  // Centering and norms use the entire field, dot product uses sparse support.
  function scores(a,b,depth){
    let sa=0,sb=0,aa=0,bb=0,idx=[]
    for(let i=0;i<a.length;i++){
      sa+=a[i];sb+=b[i];aa+=a[i]*a[i];bb+=b[i]*b[i]
      if(a[i])idx.push(i)
    }
    const norm=Math.sqrt((aa-sa*sa/a.length)*(bb-sb*sb/b.length))
    if(!(norm>1e-9))throw Error('No contrast')
    const out=[]
    for(let z=-depth;z<=depth;z++)for(let x=-L;x<=L;x++){
      let dot=0,off=z*N+x
      for(const i of idx)dot+=a[i]*b[i+off]
      out.push({x,z:z||0,v:(dot-sa*sb/a.length)/norm})
    }
    return out
  }
  const peak=arr=>arr.reduce((a,b)=>b.v>a.v?b:a)
  function register(s,o){
    const px=scores(s.projection,o.p,0),us=scores(s.echo,o.u,L)
    const A=peak(px),side=peak(us)
    const joint=us.map(t=>({...t,v:t.v+px[t.x+L].v}))
    const B=peak(joint)
    const runner=peak(us.filter(t=>Math.max(Math.abs(t.x-side.x),Math.abs(t.z-side.z))>=3))
    return {A,B,gap:Math.abs(A.x-side.x),margin:side.v-runner.v,side,joint}
  }
  return {solid,observe,register,cases,N,L,clamp}
})()
if(typeof module!=='undefined')module.exports=Imaging
