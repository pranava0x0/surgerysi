// PM2 · One shot per attempt. Only the two cue rails enter the selector.
(() => {
  const {layouts, training, calibration} = window.glimpseData;
  const el = key => document.getElementById('gl-' + key);
  const ticks = [1,2,3,4,5,6,7];
  const crossing = ([old, now]) => (96-now)/(now-old);
  const rate = ([wins,n]) => (wins+1)/(n+2);
  const bin = (x, edges) => edges.filter(b => x>=b).length;
  function pick(rails) {
    const [a,b] = rails.map(crossing);
    const value = t => rate(training[4*bin(Math.abs(t-a),[.5,1,1.5,2])+bin(Math.abs(t-b),[.5,1,1.5])]);
    return ticks.slice().sort((u,v) => value(v)-value(u) ||
      Math.abs(u-a)-Math.abs(v-a) || u-v)[0];
  }

  function photo(layout, tick, sign, hard) {
    const [, [mid, screen, lag], [cx,cy,r,size,ghost,dist]] = layout;
    const img = new Uint8Array(4096);
    if (tick>0 && tick<8 && Math.abs(tick-screen-(hard?lag:0))<=.85) return img;
    const phase = (tick-mid+2)/4;
    const a = phase<=0 ? 0 : phase>=1 ? Math.PI/2 : sign*phase*Math.PI/2;
    for (const [rad,angle,width] of [[r,a,size],[dist,ghost,hard?2.8:1.25]]) {
      for (const side of [-1,1]) {
        const x = cx+side*rad*Math.cos(angle), y = cy+side*rad*Math.sin(angle);
        for(let j=Math.ceil(y-width);j<=y+width;j++)
          for(let i=Math.ceil(x-width);i<=x+width;i++)
            if ((i-x)**2+(j-y)**2<=width**2) img[64*j+i]=1;
      }
    }
    return img;
  }

  function read(img) {
    let n=0,x=0,y=0,xy=0,r=0;
    img.forEach((on,k) => {
      if (!on) return;
      const u=k%64,v=k>>6;
      n++; x+=u; y+=v; xy+=u*v; r+=u*u+v*v;
    });
    const scale = r*n-x*x-y*y;
    if (!scale) return .5;
    const z = 2*(xy*n-x*y)/scale;
    const p = z ? Math.max(.5,rate(calibration[bin(Math.abs(z),[.15,.30,.45,.60,.75,.90])])) : .5;
    return z>=0 ? p : 1-p;
  }

  let index=0, hard=false, sign=1, t=0;
  const buttons = ticks.map(k => {
    const b = document.createElement('button');
    b.textContent=k;
    b.setAttribute('aria-label','Frame '+k);
    b.onclick=()=>take(k);
    el('times').append(b);
    return b;
  });
  function take(k) {
    if (t) return;
    t=k;
    render();
  }
  function dial(img, x, size, start) {
    const [cx,cy,r] = layouts[index][2];
    let path='';
    if (img) img.forEach((v,i) => {
      if(v) path+='M'+(i%64-.5)+' '+((i>>6)-.5)+'h1v1h-1z';
    });
    return `<g transform="translate(${x} 63) scale(${size}) translate(-32 -32)">
      <circle cx="32" cy="32" r="31" fill="#152d49" stroke="#557292" stroke-width=".6"/>
      <circle cx="32" cy="32" r="28" fill="none" stroke="#7795ad" stroke-dasharray="1 4" stroke-width="1.5"/>
      ${img ? `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#67829c" stroke-width=".6"/>
        <path fill="#fff" d="${path}"/>` :
        '<circle cx="32" cy="32" r="24" fill="url(#gl-stripe)"/><text x="32" y="39" text-anchor="middle" fill="#fff" font-size="20">?</text>'}
      ${start ? `<circle cx="${cx+r}" cy="${cy}" r="6" fill="none" stroke="#ffd49a" stroke-width="1.6"/>` : ''}
      ${img&&!path ? '<path d="M17 32h30" stroke="#ffd49a" stroke-width="3"/>' : ''}
    </g>`;
  }

  function render() {
    const layout=layouts[index], [turn,shade]=layout[0].map(crossing);
    const pos = k => (k-.5)*48;
    const forecast = 'Turn near frame '+turn.toFixed(1)+', screen near '+shade.toFixed(1)+'.';
    el('strip').innerHTML=`<title id="gl-forecast">${forecast}</title>
      <path d="M0 30H336" stroke="#607892" stroke-width="1"/>
      ${ticks.map(k=>`<path d="M${pos(k)} 25v11" stroke="#89a3ba"/>`).join('')}
      <rect x="${pos(shade)-40.8}" width="81.6" y="4" height="32" fill="url(#gl-stripe)" stroke="#ffd49a" stroke-width="1" rx="4"/>
      <circle cx="${pos(turn)}" cy="16" r="7" fill="#7df1d8" stroke="#0c1c31"/>
      <path d="M${pos(turn)} 16v23" stroke="#7df1d8" stroke-width="2"/>`;
    const img = t ? photo(layout,t,sign,hard) : null;
    const p = img ? read(img) : .5;
    const blocked = img && !img.includes(1);
    const accepts = Math.max(p,1-p)>=.95;
    const guess = p>.5 ? 'Below' : 'Above';
    const truth = sign>0 ? 'Below' : 'Above';
    const alt = 'Right bead marked at start. Two beads finish vertically. '+
      (!t ? 'No middle view yet.' : blocked ? 'View blocked.' : 'Frame '+t+' sampled. ' + (p===.5 ? 'No clear tilt.' : p>.5 ? 'Tilt down to the right.' : 'Tilt up to the right.'));
    el('picture').innerHTML=`<title id="gl-alt">${alt}</title>
      <defs><pattern id="gl-stripe" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><path d="M0 0v6" stroke="#bd9262" stroke-width="2"/></pattern></defs>
      <path stroke="#a9c5df" stroke-dasharray="2 4" d="M66 63H270"/>
      ${dial(photo(layout,0,sign,hard),44,1.29,true)}
      ${dial(img,168,1.84,false)}
      ${dial(photo(layout,8,sign,hard),292,1.29,false)}`;
    el('capture').textContent=t?'Frame '+t:'Your view';
    el('above').textContent='Above '+((1-p)*100).toFixed(1)+'%';
    el('below').textContent=(p*100).toFixed(1)+'% Below';
    el('fill').dataset.probability = String(p);
    el('fill').style.width=((1-p)*100)+'%';
    el('response').textContent=t ? (!accepts?'Unsure':guess===truth?'Correct':'Wrong')+' · Finished '+truth.toLowerCase()
      : 'Equal odds · Disk '+(index+1)+' of '+layouts.length;
    el('hint').textContent=!t ? forecast+' Aim for the turn, outside the stripes.'
      : blocked ? 'The screen hid both marks. No evidence changed the odds.'
      : !accepts ? 'The signal stayed below the 95% cutoff. The reader skipped this one.'
      : guess!==truth ? 'Confident and wrong. Glare can tilt the image in the wrong direction.'
      : 'Correct on this path. Try the opposite path at the same time.';
    buttons.forEach((b,i) => {
      b.setAttribute('aria-pressed',String(i+1===t));
      b.setAttribute('aria-disabled',String(!!t));
    });
    el('ask').setAttribute('aria-disabled',String(!!t));
    el('ask').textContent=t?'View spent · '+t:'Let the model pick';
    el('reset').textContent=t?'Try again':'Reset';
    el('twin').hidden=!t;
    el('shift').setAttribute('aria-pressed',String(hard));
  }
  el('ask').onclick=()=>take(pick(layouts[index][0]));
  el('reset').onclick=()=>{t=0;render();buttons[0].focus({preventScroll:true});};
  el('twin').onclick=()=>{sign*=-1;render();};
  el('shift').onclick=()=>{hard=!hard;render();};
  el('next').onclick=()=>{index=(index+1)%layouts.length;sign=index%2?-1:1;t=0;render();};
  render();
})();
