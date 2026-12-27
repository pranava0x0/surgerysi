// PM1. Run the exported NumPy heads on a new interactive layout, entirely offline.
(() => {
  const item = key => document.getElementById('pm-' + key);
  const pressed = key => item(key).getAttribute('aria-pressed') === 'true';
  const set = (key, text) => { item(key).textContent = text; };

  function raster(degrees, glare, lamp) {
    const a = degrees * Math.PI / 180;
    const dx = 18*Math.cos(a), dy = 18*Math.sin(a);
    const pixels = new Uint8Array(4096);
    for (let y=0; y<64; y++) {
      for (let x=0; x<64; x++) {
        const lit = y<4 && (x>=32) === lamp;
        if (lit || (glare && (x-48)**2 + (y-16)**2 <= 9) ||
          [-1,1].some(s => (x-32-s*dx)**2 + (y-32-s*dy)**2 <= 2.8**2)) {
          pixels[64*y+x] = 1;
        }
      }
    }
    return {pixels, dx, dy};
  }

  function moments({pixels}) {
    let n=0, x=0, y=0, xx=0, xy=0, yy=0;
    for (let i=256; i<4096; i++) {
      if (!pixels[i]) continue;
      const u = i%64, v = i>>6;
      n++; x+=u; y+=v; xx+=u*u; xy+=u*v; yy+=v*v;
    }
    xx-=x*x/n; xy-=x*y/n; yy-=y*y/n;
    return [(xx-yy)/(xx+yy), 2*xy/(xx+yy)];
  }

  function logit(z, reader) {
    const [w,b,v,c] = reader.weights;
    return b.reduce((sum, bias, i) => sum + v[i]*Math.tanh(
      z.reduce((a, x, j) => a + x*w[j][i], bias)
    ), c[0]);
  }

  function sketch(frames, ports) {
    // The rim, query halo and shutter explain the task and never enter the head.
    return frames.map(({pixels,dx,dy}, i) => {
      const halo = i===0 || (ports && i===2);
      const side = i===2 ? -1 : 1;
      const d = Array.from(pixels, (v,j) => v && j>=256 ?
        'M'+(j%64-.5)+' '+((j>>6)-.5)+'h1v1h-1z' : '').join('');
      const x = [1,105,226][i];
      return `<g transform="translate(${x} 5) scale(1.58)">
        <circle cx="32" cy="34" r="28" fill="#1c3856" stroke="#597492" stroke-width=".6"/>
        <rect x="${pixels[0]?7:36}" y="0" width="21" height="2.6" rx="1" fill="#ffcd7e"/>
        <g transform="translate(0 2)">
          ${ports ? `<path d="M${32-dx} ${32-dy}L${32+dx} ${32+dy}" stroke="#97b9db" stroke-dasharray="1 3" stroke-width=".9"/>`
            : '<circle cx="32" cy="32" r="18" fill="none" stroke="#89a8c6" stroke-width=".8"/>'}
          <path d="${d}" fill="#fff"/>
          ${halo ? `<circle cx="${32+side*dx}" cy="${32+side*dy}" r="6" fill="none" stroke="#ffcd7e" stroke-width="1.6"/>` : ''}
        </g></g>`;
    }).join('') + '<path d="M210 16v83m5-83v83m5-83v83" stroke="#a6c5ea" stroke-width="1.4" stroke-dasharray="4 3"/>';
  }

  function render() {
    if (document.getElementById('memory').hidden) return;
    const ports = location.hash === '#memory/ports';
    document.querySelectorAll('.pm-modes a').forEach(a => {
      if (a.hash === location.hash) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
    set('title', ports ? 'Same port or different?' : 'Which mark came back?');
    set('task', ports ? 'Urogynecology · Do both gold flashes come from one port? The view turns behind a screen.'
      : 'Cardiothoracic · Follow the gold rim mark. Does it return above or below after the screen?');
    set('return', ports ? 'See urogynecology evidence →' : 'See adult heart evidence →');
    item('return').href = ports ? '#urogynecology' : '#cardiothoracic/adult';
    const sign = pressed('order') ? -1 : 1;
    const angle = Number(item('angle').value);
    const glare = pressed('glare'), hidden = pressed('turn');
    const frames = [angle-sign*9, angle+sign*9, angle+90].map(a => raster(a, glare, pressed('light')));
    const z = frames.flatMap(moments);
    z.push(frames[2].pixels[0] ? -1 : 1);
    const answer = down => ports ? (down ? 'Different' : 'Same') : (down ? 'Below' : 'Above');
    const truth = (sign > 0) !== hidden;
    const geo = z[0]*z[3] - z[1]*z[2] >= 0;
    set('deg', angle+'°');
    const alt = 'Two white marks. Right mark moves '+(sign > 0 ? 'clockwise' : 'counterclockwise')+
      ' before a blackout. One mark returns above and one below. '+
      (glare ? 'A third stationary spot is visible. ' : '')+'Lamp on '+(pressed('light')?'right.':'left.');
    item('film').innerHTML = '<title id="pm-alt">'+alt+'</title>'+sketch(frames, ports);
    const bars = [];
    for (const [slot,key] of [['read','paired'],['bias','biased'],['last','last']]) {
      const model = window.PM1[key];
      const l = logit(key==='last' ? z.slice(4) : z, model);
      item(slot).dataset.logit = String(l);
      set(slot, Math.abs(l)<model.cut ? 'Unsure' : answer(l>=0));
      if (slot!=='last') {
        const name = slot==='read' ? 'Paired' : 'Biased';
        const ratio = Math.abs(l)/model.cut;
        bars.push('<div>'+name+' · '+ratio.toFixed(2)+' × cutoff</div><div class="pm-track">'+
          '<i style="width:'+Math.min(ratio*40,100)+'%"></i></div>');
      }
    }
    item('bars').innerHTML = bars.join('');
    set('score', 'The line marks each model’s cutoff from separate layouts. Below it the model says “Unsure”.');
    set('geo', answer(geo));
    set('truth', answer(truth));
    set('explain', hidden ? 'The truth flipped. No observed pixel changed. Neither reader can see the hidden U-turn.'
      : glare ? 'Glare adds a third bright spot. Try tilting the mount to 45°.'
      : 'Try a hidden U-turn. Can the readers tell when the path changes behind the screen?');
  }
  for (const key of ['order','light','glare','turn']) {
    item(key).onclick = () => {
      item(key).setAttribute('aria-pressed', String(!pressed(key)));
      render();
    };
  }
  item('angle').oninput = render;
  window.addEventListener('hashchange', render);
  render();
})();
