'use strict';
const showAngle = (() => {
  const get=id=>document.getElementById('pa-'+id);
  const ctx=get('image').getContext('2d');
  const names={nearest:'Nearest', single:'One view', pair:'Pair', checked:'Checked'};
  const conditions={
    aligned:'Both views show the current mark at the same instant.',
    parallel:'Both cameras face straight ahead at zero degrees.',
    late:'The second view shows the current mark one exposure earlier. This control assumes the correct identity is known.',
    previous:'At the switch, the second view repeats the previous image of the other mark.',
    step:'The recorder gains six ticks from the second partial exposure. The images stay aligned.',
    both:'The recorder gains six ticks and the second view repeats the previous image at the switch.',
    glare:'A saturated spot appears in the second view at the switch.',
    bend:'The marks shift horizontally with row and time in both views.',
    anchor:'The supplied starting label points to B. The images and clock stay correct.'
  };
  let loading=false;

  function line(x,y,u,v,color,width=4){
    ctx.beginPath();
    ctx.moveTo(x,y);
    ctx.lineTo(u,v);
    ctx.strokeStyle=color;
    ctx.lineWidth=width;
    ctx.stroke();
  }

  function draw(g,test){
    const j=Number(get('frame').value);
    const old=j===g.switch&&['late','previous','both'].includes(test);
    const colors=['#71d6ff','#c8aaff'];
    const truth=g.world[j+2][g.visible[j]];
    ctx.fillStyle='#0a1e30';
    ctx.fillRect(0,0,800,584);
    ctx.font='600 32px system-ui';
    const peaks=g.views[j].map((pixels,i)=>{
      const x=16+394*i, tick=g.times[j+2-Number(i===1&&old)];
      ctx.fillStyle=colors[i];
      const sign=g.angle?(i?'−':'+'):'';
      ctx.fillText(sign+g.angle+'° · tick '+tick,x+10,41);
      ctx.fillStyle='#06131e';
      ctx.fillRect(x,56,374,224);
      for(const [offset,value] of pixels){
        ctx.fillStyle='rgb('+value+','+value+','+value+')';
        ctx.fillRect(x+27+4*(offset%80),56+4*Math.floor(offset/80),4,4);
      }
      const index=pixels.reduce((best,p)=>p[1]>best[1]?p:best)[0];
      const u=index%80, v=Math.floor(index/80), px=x+29+4*u, py=58+4*v;
      line(x+6,py,px-20,py,colors[i],2);
      line(px+20,py,x+368,py,colors[i],2);
      ctx.beginPath();
      ctx.arc(px,py,16,0,2*Math.PI);
      ctx.strokeStyle=colors[i];
      ctx.lineWidth=4;
      ctx.stroke();
      return [u,v];
    });
    const rad=g.angle*Math.PI/180, c=Math.cos(rad), s=Math.sin(rad);
    const z=s?(peaks[0][0]-peaks[1][0])/(2*s):0;
    const scale=Math.min(8,94/Math.max(1,Math.abs(z),Math.abs(truth[2])));
    const X=x=>400+scale*(x-39.5), Z=h=>456-h*scale;
    ctx.fillStyle='#e9f4ff';
    ctx.fillText('Top view',22,324);
    ctx.font='30px system-ui';
    ctx.fillText('Row gap '+Math.abs(peaks[0][1]-peaks[1][1])+' px',536,324);
    line(20,Z(0),780,Z(0),'#56728a',2);
    for(let i=0;i<2;i++){
      const x=39.5+(peaks[i][0]-39.5)/c;
      const shift=112*(i?-1:1)*s/c;
      line(X(x)-shift,344,X(x)+shift,568,colors[i],5);
    }
    if(s){
      ctx.beginPath();
      ctx.arc(X(g.estimates.pair[j][0]),Z(z),16,0,Math.PI*2);
      ctx.strokeStyle='#80ffde';
      ctx.lineWidth=5;
      ctx.stroke();
    }
    const ax=X(truth[0]),az=Z(truth[2]);
    line(ax-12,az,ax+12,az,'#ffbd8e',6);
    line(ax,az-12,ax,az+12,'#ffbd8e',6);
    const [x,y]=g.estimates.pair[j];
    const error=Math.hypot(x-truth[0],y-truth[1]);
    get('crossing').textContent=s?'○ Ray crossing':'No depth estimate';
    get('state').textContent='The paired estimate misses the mark by '+error.toFixed(2)+' px. '+
      (g.flags[j]?'The check uses only the first view.':'The check keeps both views.');
  }

  function update(){
    const kind=get('kind').value, timing=get('turn').value, test=get('case').value;
    const key=timing+'/'+test, r=angleStudy.results[kind].tables[key];
    draw(angleStudy.demos[kind][key],test);
    get('ring').hidden=kind!=='ring';
    get('ports').hidden=kind!=='ports';
    get('condition').textContent=conditions[test];
    get('results').querySelector('tbody').innerHTML=Object.entries(names).map(([id,label])=>
      '<tr><th scope="row">'+label+'</th><td>'+(id==='nearest'?'—':r.error[id].toFixed(2)+' px')+
      '</td><td>'+r.correct[id]+'</td></tr>').join('');
    const [wins,losses]=r.wins['checked-pair'];
    get('change').textContent=r.fallback===0?'The check kept both views at every exposure.':
      'The check dropped the second view in '+r.fallback+' of 96 sequences. It corrected '+
      wins+' identity errors and introduced '+losses+'.';
  }

  get('kind').onchange=()=>{location.hash='imaging/angle'+(get('kind').value==='ports'?'/ports':'')};
  for(const id of ['case','turn','frame'])get(id).onchange=update;
  return kind=>{
    get('kind').value=kind;
    if(typeof angleStudy!=='undefined')return update();
    if(loading)return;
    loading=true;
    const script=document.createElement('script');
    script.src='paired-angle-data.js';
    script.onload=()=>{
      const d=angleStudy.demos[get('kind').value]['inside/previous'];
      get('frame').value=d.switch;
      update();
      get('loading').hidden=true;
      get('lab').hidden=false;
    };
    script.onerror=()=>{
      loading=false;
      get('loading').textContent='The views could not load. Reopen this experiment to retry.';
    };
    document.head.appendChild(script);
  };
})();
