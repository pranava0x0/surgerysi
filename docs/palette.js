'use strict';
// Command palette (Cmd/Ctrl+K or /) and light/dark theme toggle.
(() => {
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const storageKey = 'surgerysi-theme';
  const root = document.documentElement;

  function applyTheme(theme, persist){
    root.dataset.theme = theme;
    const btn = document.getElementById('theme-toggle');
    if(btn){
      const dark = theme === 'dark';
      btn.setAttribute('aria-pressed', String(dark));
      btn.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
      btn.title = dark ? 'Switch to light theme' : 'Switch to dark theme';
      const label = btn.querySelector('.theme-glyph');
      if(label) label.textContent = dark ? '☀' : '☾';
    }
    if(persist){
      try { localStorage.setItem(storageKey, theme); } catch(_){}
    }
  }

  let initial = 'light';
  try {
    const saved = localStorage.getItem(storageKey);
    if(saved === 'dark' || saved === 'light') initial = saved;
    else if(matchMedia && matchMedia('(prefers-color-scheme: dark)').matches) initial = 'dark';
  } catch(_){}
  applyTheme(initial, false);

  const themeBtn = document.getElementById('theme-toggle');
  if(themeBtn){
    themeBtn.addEventListener('click', () => {
      applyTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true);
    });
  }

  // Build searchable command palette index lazily on first open.
  const STATIC_ROUTES = [
    {title:'Overview', sub:'Main guide & surgical AI basics', group:'Pages', href:'#overview', tags:'home intro start'},
    {title:'Research & overlap experiment', sub:'Studies, CholecT50 splits & clinical trials', group:'Pages', href:'#research', tags:'studies split overlap trials'},
    {title:'Cardiothoracic surgery', sub:'Congenital, adult heart & thoracic VATS', group:'Specialties', href:'#cardiothoracic', tags:'heart mitral aortic thoracic vats'},
    {title:'Adult heart surgery', sub:'Mitral & aortic benchmarks', group:'Specialties', href:'#cardiothoracic/adult', tags:'mitral aortic valve doppler'},
    {title:'Thoracic VATS', sub:'Airflow, phase boundaries & bronchoscopy', group:'Specialties', href:'#cardiothoracic/thorax', tags:'thoracic bronchoscopy airflow'},
    {title:'Urogynecology', sub:'Prolapse, continence & pelvic anatomy', group:'Specialties', href:'#urogynecology', tags:'pelvic prolapse continence sling bladder'},
    {title:'Model workbench', sub:'Motion attribution, transfer, view choice and overlays', group:'Imaging', href:'#imaging/workbench', tags:'model comparison stereo registration'},
    {title:'Imaging lab · Timing', sub:'Dual-clock synchronization (IC1)', group:'Imaging', href:'#imaging', tags:'timing clock witness ic1'},
    {title:'Imaging lab · Depth', sub:'Hidden depth interactive exhibit', group:'Imaging', href:'#imaging/depth', tags:'depth projection slice'},
    {title:'Imaging lab · Match', sub:'Projection-to-echo encoder (EE1)', group:'Imaging', href:'#imaging/match', tags:'echo encoder ee1'},
    {title:'Imaging lab · Inside', sub:'Internal echo direction & shift (EE2)', group:'Imaging', href:'#imaging/inside', tags:'internal echo ee2'},
    {title:'Imaging lab · Rings', sub:'Ring pose, rejection & sync (RP1–RP4)', group:'Imaging', href:'#imaging/rings', tags:'rings pose reject sync exposure'},
    {title:'Tracking lab · Rim memory', sub:'Hidden path & flash matching (PM1)', group:'Labs', href:'#memory', tags:'tracking memory pm1'},
    {title:'Tracking lab · One glimpse', sub:'Adaptive view selection (PM2)', group:'Labs', href:'#glimpse', tags:'glimpse pm2 view selection'},
    {title:'Field guide · Organizations', sub:'159 organizations & funding graph', group:'Field guide', href:'#organizations', tags:'orgs companies universities network'},
    {title:'Field guide · 42 Models & tools', sub:'Compare surgical AI models and datasets', group:'Field guide', href:'#models', tags:'models catalog datasets'},
    {title:'Field guide · Funding', sub:'Financing, alliances & grants', group:'Field guide', href:'#funding', tags:'funding deals investors grants'},
    {title:'Experiments', sub:'Independent model evaluations & test design', group:'Pages', href:'#experiments', tags:'evals cardiac gyn language vision robot'},
    {title:'Build a model', sub:'Storage calculator & training considerations', group:'Pages', href:'#build', tags:'storage calculator training'},
    {title:'Sources', sub:'236 documented public source records', group:'Pages', href:'#sources', tags:'bibliography citations references'},
    {title:'Second-check screening guide', sub:'FDA reports & model screening analysis', group:'Pages', href:'screening.html', tags:'screening fda astra nemotron gemma'}
  ];

  let catalog = null;
  function getCatalog(){
    if(catalog) return catalog;
    const items = [...STATIC_ROUTES];
    if(Array.isArray(window.SURGERYSI_LABS)){
      for(const lab of window.SURGERYSI_LABS){
        items.push({
          title: lab.title,
          sub: lab.cat + ' · ' + lab.tags.join(', '),
          group: 'Imaging lab',
          href: '#imaging/' + lab.key,
          tags: lab.key + ' ' + lab.cat + ' ' + lab.tags.join(' ')
        });
      }
    }
    if(typeof atlasData !== 'undefined' && typeof orgs !== 'undefined'){
      for(const [id, m] of Object.entries(atlasData.models || {})){
        items.push({
          title: m.name,
          sub: (m.task || '') + (m.kind ? ' · ' + m.kind : ''),
          group: 'Model',
          href: '#models',
          modelId: id,
          tags: (m.task || '') + ' ' + (m.kind || '') + ' ' + id
        });
      }
      (atlasData.ids || []).forEach((id, idx) => {
        const row = orgs[idx];
        if(!row) return;
        items.push({
          title: row[0].split(' (historical')[0],
          sub: row[1] + (row[2] ? ' · ' + row[2] : ''),
          group: 'Organization',
          href: '#organizations/' + id,
          tags: row[1] + ' ' + row[2] + ' ' + (row[3] || '') + ' ' + id
        });
      });
    }
    if(typeof glossary !== 'undefined'){
      for(const [term, def] of Object.entries(glossary)){
        items.push({
          title: term,
          sub: def.slice(0, 96) + (def.length > 96 ? '…' : ''),
          group: 'Glossary',
          glossaryTerm: term,
          tags: def
        });
      }
    }
    catalog = items;
    return catalog;
  }

  let dialog = null, input = null, list = null, status = null, activeIdx = 0, currentMatches = [];

  function ensureDialog(){
    if(dialog) return;
    dialog = document.createElement('dialog');
    dialog.id = 'cmd-palette';
    dialog.setAttribute('aria-label', 'Quick jump and search');
    dialog.innerHTML = `<div class="cp-head">
      <input id="cp-input" type="search" autocomplete="off" spellcheck="false" aria-label="Search labs, pages, models, organizations and glossary" placeholder="Search labs, models, organizations and glossary…">
      <button type="button" class="cp-close" aria-label="Close search">Esc</button>
    </div>
    <p id="cp-status" class="cp-status" role="status"></p>
    <div id="cp-list" class="cp-list" role="listbox"></div>
    <div class="cp-foot"><span><kbd>↑</kbd><kbd>↓</kbd> navigate</span><span><kbd>Enter</kbd> open</span><span><kbd>[</kbd><kbd>]</kbd> prev/next lab</span></div>`;
    document.body.appendChild(dialog);
    input = dialog.querySelector('#cp-input');
    list = dialog.querySelector('#cp-list');
    status = dialog.querySelector('#cp-status');

    dialog.querySelector('.cp-close').onclick = () => dialog.close();
    dialog.addEventListener('click', e => {
      const rect = dialog.getBoundingClientRect();
      if(e.target === dialog && (e.clientX < rect.left || e.clientX > rect.right || e.clientY < rect.top || e.clientY > rect.bottom)){
        dialog.close();
      }
    });
    input.addEventListener('input', () => { activeIdx = 0; render(); });
    input.addEventListener('keydown', e => {
      if(e.key === 'ArrowDown'){
        e.preventDefault();
        if(currentMatches.length){ activeIdx = (activeIdx + 1) % currentMatches.length; highlight(); }
      }else if(e.key === 'ArrowUp'){
        e.preventDefault();
        if(currentMatches.length){ activeIdx = (activeIdx - 1 + currentMatches.length) % currentMatches.length; highlight(); }
      }else if(e.key === 'Enter'){
        e.preventDefault();
        if(currentMatches[activeIdx]) activate(currentMatches[activeIdx]);
      }
    });
  }

  function highlight(){
    list.querySelectorAll('.cp-item').forEach((el, i) => {
      el.setAttribute('aria-selected', String(i === activeIdx));
      if(i === activeIdx) el.scrollIntoView({block:'nearest'});
    });
  }

  function activate(item){
    dialog.close();
    if(item.glossaryTerm){
      const btn = document.querySelector('[data-glossary]');
      if(btn) btn.click();
      const word = document.getElementById('word');
      if(word){ word.value = item.glossaryTerm; word.dispatchEvent(new Event('input')); }
      return;
    }
    if(item.href && !item.href.startsWith('#')){
      location.href = item.href;
      return;
    }
    if(item.href){
      location.hash = item.href;
      if(item.modelId){
        setTimeout(() => {
          const btn = document.querySelector(`button[data-model="${item.modelId}"]`);
          if(btn) btn.click();
        }, 40);
      }
    }
  }

  function render(){
    const q = input.value.trim().toLowerCase();
    const allItems = getCatalog();
    const tokens = q ? q.split(/\s+/) : [];
    const scored = [];
    for(const item of allItems){
      const hay = (item.title + ' ' + item.sub + ' ' + item.group + ' ' + (item.tags || '')).toLowerCase();
      if(tokens.every(t => hay.includes(t))){
        let score = 0;
        if(!q){
          score = item.group === 'Imaging lab' ? 2 : item.group === 'Pages' ? 3 : 1;
        }else{
          const titleLow = item.title.toLowerCase();
          if(titleLow === q) score += 100;
          else if(titleLow.startsWith(q)) score += 60;
          else if(titleLow.includes(q)) score += 30;
          if(item.group === 'Imaging lab') score += 8;
        }
        scored.push([score, item]);
      }
    }
    scored.sort((a, b) => b[0] - a[0]);
    currentMatches = scored.slice(0, 18).map(x => x[1]);
    status.textContent = q
      ? `${scored.length} match${scored.length === 1 ? '' : 'es'}${scored.length > 18 ? ' (showing top 18)' : ''}`
      : `${allItems.length} indexed items · Type to filter`;
    list.innerHTML = currentMatches.length ? currentMatches.map((item, i) =>
      `<button type="button" class="cp-item" role="option" aria-selected="${i === activeIdx}" data-idx="${i}">
        <div><strong>${esc(item.title)}</strong><span>${esc(item.sub)}</span></div>
        <em class="cp-tag">${esc(item.group)}</em>
      </button>`
    ).join('') : '<p class="cp-empty">No matches. Try "glare", "mitral", "crossing", or an organization name.</p>';
    list.querySelectorAll('.cp-item').forEach(btn => {
      btn.onclick = () => activate(currentMatches[Number(btn.dataset.idx)]);
    });
  }

  function openPalette(){
    ensureDialog();
    if(!dialog.open) dialog.showModal();
    input.value = '';
    activeIdx = 0;
    render();
    input.focus();
  }

  const openBtn = document.getElementById('palette-open');
  if(openBtn) openBtn.addEventListener('click', openPalette);

  document.addEventListener('keydown', e => {
    if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'){
      e.preventDefault();
      if(dialog && dialog.open) dialog.close();
      else openPalette();
      return;
    }
    if(e.key === '/' && !e.metaKey && !e.ctrlKey && !e.altKey){
      const tag = e.target && e.target.tagName;
      if(tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (e.target && e.target.isContentEditable)) return;
      if(dialog && dialog.open) return;
      e.preventDefault();
      openPalette();
    }
  });
})();
