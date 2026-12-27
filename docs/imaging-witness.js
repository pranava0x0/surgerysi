// IC1 · Shared geometry and decision functions. No labels enter the gate.
const Witness = (() => {
  const periods = [7,11]
  function mount(s) {
    // Reflect the samples and remove a patch in each template plane.
    for(const field of ['projection','slice','echo','face']){
      const old=s[field]
      s[field]=old.map((_,k)=>{
        const x=k%64,y=k>>6
        return x>=39&&x<=44&&y>=26&&y<=34 ? 0 : old[64*y+63-x]
      })
    }
    return s
  }
  const phase = (t,period)=>((t%period)+period)%period
  function distance(pair,i) {
    const d=Math.abs(pair[0]-pair[1])
    return Math.min(d,periods[i]-d)
  }
  function accepts(fit,marks,count) {
    if (!fit || marks.length<count) return false
    for(let i=0;i<count;i++){
      const pair=marks[i]
      if (!pair || pair.length!==2 ||
          !pair.every(x=>Number.isFinite(x)&&x>=0&&x<periods[i]) ||
          distance(pair,i)>.75) return false
    }
    return true
  }
  return {mount,periods,phase,distance,accepts}
})()
if(typeof module!=='undefined')module.exports=Witness
