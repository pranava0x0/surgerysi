'use strict';
for (const link of document.querySelectorAll('a[data-study]')) {
  const base = location.protocol === 'file:' ? '../reports/' :
    'https://github.com/pranava0x0/surgerysi/blob/main/reports/';
  link.href = base + link.dataset.study + '.md';
}

// ME1 uses elapsed steps, independent of the time origin of either plot.
const frameSteps = document.getElementById('me-steps');
function updateTimingComparison() {
  const n = Number(frameSteps.value);
  const play = n / 30;
  const scaled = n * 120 / 5578;
  const bars = document.querySelectorAll('#me-times i');
  document.getElementById('me-count').textContent = n.toLocaleString('en-US');
  document.getElementById('me-play').textContent = play.toFixed(2) + ' s';
  document.getElementById('me-scale').textContent = scaled.toFixed(2) + ' s';
  bars[0].style.setProperty('--span', 100 * play / 120 + '%');
  bars[1].style.setProperty('--span', 100 * scaled / 120 + '%');
  document.getElementById('me-delta').textContent =
    'Difference of ' + (play - scaled).toFixed(2) + ' seconds';
}
frameSteps.addEventListener('input', updateTimingComparison);
updateTimingComparison();

// MT1. Signed V2 minus V1 contrasts from mitral-transfer-receipt.json.
// The four displayed columns share one test set.
const mtGaps = {
  'F0.5': [-0.026124996, -0.006800989, -0.03500356, -0.032045083],
  'F1': [0.0436, 0.0316, -0.0297, -0.0202],
  'F2': [0.067875934, 0.046564017, -0.025659192, -0.01375437]
};
const mtWeight = document.getElementById('mt-weight');
function compareTransfer() {
  const metric = mtWeight.querySelector('input:checked').value;
  const gaps = mtGaps[metric];
  const average = gaps.reduce((sum, x) => sum + x, 0) / gaps.length;
  const lead = average > 0 ? 2 : 1;
  const wins = gaps.filter(x => Math.sign(x) === Math.sign(average)).length;
  document.getElementById('mt-summary').textContent =
    `Variant ${lead} leads by ${Math.abs(average).toFixed(6)} in mean ${metric} and wins ${wins} of 4 columns.`;
  const plot = document.getElementById('mt-columns');
  plot.replaceChildren();
  gaps.forEach((gap, index) => {
    const row = document.createElement('div');
    row.setAttribute('role', 'listitem');
    const mark = document.createElement('i');
    mark.setAttribute('aria-hidden', 'true');
    mark.style.setProperty('--delta', Math.abs(gap) / 0.16 * 100 + '%');
    mark.classList.toggle('mt-left', gap < 0);
    const value = document.createElement('b');
    value.textContent = (gap < 0 ? '−' : '+') + Math.abs(gap).toFixed(4);
    row.append('f' + (index + 1), mark, value);
    plot.append(row);
  });
}
mtWeight.addEventListener('change', compareTransfer);
compareTransfer();

// SC1. Group totals are published. All memberships below are hypothetical.
const scTotals = { hand: [4, 18], head: [3, 17], force: [6, 25] };
function scCrossing(d) {
  // Probability all d contributors land in the same half, given the first.
  let together = 1;
  for (let i = 1; i < d; i++) together *= (8 - i) / (16 - i);
  return 1 - together;
}
function showSlingClusters() {
  const [expert, k] = scTotals[document.querySelector('#sc-signal :checked').value];
  const budget = Number(document.querySelector('#sc-budget :checked').value);
  document.getElementById('sc-expert').textContent = expert + ' clusters';
  document.getElementById('sc-novice').textContent = k + ' clusters';
  document.getElementById('sc-floor').textContent =
    `Suppose every cluster reported for novices has at least one novice contributor and the original assignments stay fixed. Under those assumptions, drawing eight of the 16 novices uniformly at random without replacement gives an average of at least ${k / 2} occupied clusters across all draws.`;
  const target = document.getElementById('sc-pairs');
  target.replaceChildren();
  const total = budget * 16;
  for (const spread of [false, true]) {
    const row = document.createElement('section');
    const title = document.createElement('h4');
    title.textContent = spread ? 'Spread repeats evenly' : 'Concentrate repeats';
    const tiles = document.createElement('div');
    tiles.className = 'sc-tiles';
    tiles.setAttribute('aria-hidden', 'true');
    const support = new Map();
    let shared = 0;
    for (let i = 0; i < k; i++) {
      const d = spread ? Math.floor(total / k) + Number(i < total % k)
        : 1 + Math.min(15, Math.max(0, total - k - 15 * i));
      support.set(d, (support.get(d) || 0) + 1);
      shared += scCrossing(d);
      const tile = document.createElement('span');
      tile.textContent = String(d);
      if (d > 1) tile.className = 'sc-repeat';
      tiles.append(tile);
    }
    const key = document.createElement('p');
    key.textContent = Array.from(support, ([d, count]) =>
      `${count} ${count === 1 ? 'cluster' : 'clusters'} with ${d} ${d === 1 ? 'person' : 'people'}`).join(' · ');
    const result = document.createElement('strong');
    result.textContent = Number(shared.toFixed(4)) + ' shared on average';
    row.append(title, tiles, key, result);
    target.append(row);
  }
  document.getElementById('sc-reading').textContent =
    `Both examples use ${total} memberships across ${k} clusters. The averages cover all 6,435 ways to split the group. The study totals alone cannot tell us which patterns recur.`;
}
document.getElementById('sc-study').addEventListener('change', showSlingClusters);
showSlingClusters();

// TB1. In this family only the middle positions can be wrong.
// The outgoing boundary takes precedence wherever both windows cover a frame.
const tbWidth = document.getElementById('tb-width');
const tbSwitch = document.getElementById('tb-switch');
const tbMethods = {
  strict: 'Every raw prediction stands. Neither trace contains B.',
  ordered: 'In the public evaluator, the later window wins an overlap. It accepts B or C there, even where the earlier window would have accepted A.',
  union: 'Experimental rule. Allow either window to give credit. This removes the directional preference but can hide more omissions.',
  anchored: 'Experimental rule. Allow either window only if the raw trace contains a correct B inside this run. One lucky hit could still unlock credit.'
};
function drawPhaseStrip(row, letters) {
  row.replaceChildren();
  for (const letter of letters) {
    const cell = document.createElement('span');
    cell.textContent = letter;
    cell.className = 'tb-' + letter;
    row.append(cell);
  }
}
function compareBoundaries() {
  const w = Number(tbWidth.value);
  tbSwitch.max = String(w);
  const q = Number(tbSwitch.value);
  const rule = document.querySelector('#tb-rule input:checked').value;
  document.getElementById('tb-length').textContent = w + (w === 1 ? ' frame' : ' frames');
  document.getElementById('tb-count').textContent = q + ' of ' + w;
  document.getElementById('tb-explain').textContent = tbMethods[rule];
  drawPhaseStrip(document.getElementById('tb-reference'), 'A' + 'B'.repeat(w) + 'C');
  const traces = document.getElementById('tb-traces');
  traces.replaceChildren();
  const counts = [q, w-q].map((cut, index) => {
    const inside = 'A'.repeat(cut) + 'C'.repeat(w-cut);
    const result = Array.from(inside, (letter, i) => {
      if (rule === 'strict' || rule === 'anchored') return letter;
      const entry = i < 5;
      const exit = i >= w-5;
      if (exit && letter === 'C') return 'B';
      if (entry && letter === 'A' && (!exit || rule === 'union')) return 'B';
      return letter;
    });
    const credited = result.filter(x => x === 'B').length;
    const title = document.createElement('div');
    title.className = 'tb-key';
    const score = document.createElement('span');
    score.textContent = credited + ' / ' + w + ' B frames credited';
    title.append(index ? 'Mirror' : 'First', score);
    traces.append(title);
    for (const [label, middle] of [['Raw', inside], ['Scored', result.join('')]]) {
      const name = document.createElement('div');
      name.className = 'tb-label';
      name.textContent = label;
      const row = document.createElement('div');
      row.className = 'tb-strip';
      drawPhaseStrip(row, 'A' + middle + 'C');
      traces.append(name, row);
    }
    return credited;
  });
  document.getElementById('tb-preview').textContent =
    `B frames credited · First ${counts[0]}/${w} · Mirror ${counts[1]}/${w}`;
  const gap = Math.abs(counts[0]-counts[1]);
  const difference = gap ? 'The scores differ by ' + gap + (gap === 1 ? ' frame.' : ' frames.')
    : q === w-q ? 'The two switch positions coincide.' : 'Both traces get equal credit.';
  document.getElementById('tb-reading').textContent =
    difference + ' The predictions still contain zero B frames. Only the scoring rule can add them here.';
}
tbWidth.addEventListener('input', compareBoundaries);
tbSwitch.addEventListener('input', compareBoundaries);
document.getElementById('tb-rule').addEventListener('change', compareBoundaries);
compareBoundaries();

// PX1. One illustrative layout from the fixed grid, with one-based display frames.
const pxMotion = [0,1,2,4,6,4,2,1,0];
const pxObserved = pxMotion.map((y,i) => i === 2 ? y + 10 : y);
const pxFiltered = pxObserved.map((v,i,a) =>
  [a[i-1] ?? v, v, a[i+1] ?? v].sort((x,y) => x-y)[1]);
const pxFrame = document.getElementById('px-frame');
const pxColumns = [];
for (let x = -28; x <= 28; x++) {
  const h = Math.floor(Math.sqrt(18**2 * (28**2-x**2)) / 28);
  pxColumns.push(`M${58+x} ${27-h}h1v${2*h+1}h-1Z`);
}
document.getElementById('px-oval').setAttribute('d', pxColumns.join(' '));

function renderPelvicPeak() {
  const genuine = document.querySelector('#px-truth :checked').value === 'genuine';
  const median = document.querySelector('#px-filter :checked').value === 'edge_median';
  const truth = genuine ? pxObserved : pxMotion;
  const estimate = median ? pxFiltered : pxObserved;
  const t = Number(pxFrame.value)-1;
  const X = i => 32 + 39*i;
  const Y = v => 142 - v*10;
  const points = a => a.map((v,i) => X(i)+','+Y(v)).join(' ');
  const chart = [];
  for (const y of [0,4,8,12]) {
    chart.push(`<path d="M25 ${Y(y)}h328" stroke="#a3b4c0"/><text x="12" y="${Y(y)+5}">${y}</text>`);
  }
  chart.push(`<path d="M${X(t)} 9V148" stroke="#314661" stroke-dasharray="3 3" stroke-width="2"/>
    <polyline points="${points(truth)}" fill="none" stroke="#12605e" stroke-width="5"/>
    <polyline points="${points(estimate)}" fill="none" stroke="#792957" stroke-dasharray="6 4" stroke-width="3"/>`);
  truth.forEach((v,i) => {
    chart.push(`<circle cx="${X(i)}" cy="${Y(v)}" r="6" fill="white" stroke="#12605e" stroke-width="2"/>
      <rect x="${X(i)-3.5}" y="${Y(estimate[i])-3.5}" width="7" height="7" fill="#792957"/>
      <text x="${X(i)}" y="167">${i+1}</text>`);
  });
  document.getElementById('px-chart').innerHTML = chart.join('');
  document.getElementById('px-position').textContent = (t+1) + ' of 9';
  const sample = `True motion ${truth[t]} px · Estimate ${estimate[t]} px`;
  document.getElementById('px-sample').textContent = sample;
  pxFrame.setAttribute('aria-valuetext', `Frame ${t+1} of 9. ${sample}`);
  const peak = Math.max(...truth), found = Math.max(...estimate);
  const score = genuine ? 1 : (2*1577)/(2*1577+10);
  document.getElementById('px-result').textContent =
    `Frame 3 mask overlap (Dice) is ${(100*score).toFixed(2)}%. The true peak is ${peak} px at frame ${truth.indexOf(peak)+1}. The estimate peaks at ${found} px at frame ${estimate.indexOf(found)+1}.`;
}
for (const group of ['px-truth','px-filter']) {
  document.getElementById(group).addEventListener('change', renderPelvicPeak);
}
pxFrame.addEventListener('input', renderPelvicPeak);
renderPelvicPeak();

// VL1 · indices into the 2D gallery, null where optimal pairings disagree.
const vlCases = ['Soft-2.9', 'Medium-2.9', 'Soft-4.4', 'Medium-4.4', 'Hard-4.4', 'Medium-5.4'];
const vlQueries = [0, 1, 3, 4, 5];
const vlLinks = {
  clock: {"joint": [0, 1, null, null, 5], "nearest": [0, 1, 4, 4, 5], "restricted": [0, 1, null, null, 5]},
  ordered: {"joint": [2, 0, 3, 4, 1], "nearest": [1, 1, 1, 0, 1], "restricted": [1, 0, 2, 4, 5]},
  shape: {"joint": [2, 5, 4, 0, 1], "nearest": [2, 2, 1, 1, 1], "restricted": [0, 1, 4, 3, 5]},
  sorted: {"joint": [0, 1, 2, 5, 4], "nearest": [1, 1, 1, 5, 2], "restricted": [0, 1, 2, 4, 5]},
};
const vlReader = document.querySelector('#vl-reader');
const vlRule = document.querySelector('#vl-rule');
const vlHint = {
  ordered: 'Compare 40 points in cycle order at each of three locations.',
  sorted: 'Sort the same samples by value at each location, removing timing.',
  clock: 'Use only the estimated cycle lengths. Both 4.4 queries have identical clocks.',
  shape: 'Center and scale each series to compare shape without its level or size.'
};
function showValveLinks() {
  const links = vlLinks[vlReader.value][vlRule.value];
  const ties = links.filter(x => x === null).length;
  const exact = links.filter((v, i) => v === vlQueries[i]).length;
  const map = document.querySelector('#vl-map svg');
  map.replaceChildren();
  document.querySelector('#vl-hint').textContent = vlHint[vlReader.value] +
    (vlRule.value === 'restricted' ? ' This control also reveals the output number.' : '');
  document.querySelector('#vl-left').replaceChildren(...vlQueries.map((q, i) => {
    const row = document.createElement('span');
    row.textContent = vlCases[q];
    const j = links[i];
    if (j === null) {
      row.className = 'tie';
      row.textContent += ' ?';
    } else {
      const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      const y = 42 * (i + 1), z = 42 * j + 21;
      path.setAttribute('d', 'M0 '+y+' C45 '+y+' 55 '+z+' 100 '+z);
      if (q !== j) path.classList.add('miss');
      map.append(path);
    }
    return row;
  }));
  document.querySelector('#vl-right').replaceChildren(...vlCases.map(name => {
    const row = document.createElement('span');
    row.textContent = name;
    return row;
  }));
  document.querySelector('#vl-text').replaceChildren(...links.map((v, i) => {
    const row = document.createElement('li');
    row.textContent = vlCases[vlQueries[i]] + (v === null ? ' unresolved' : ' paired with '+vlCases[v]);
    return row;
  }));
  document.querySelector('#vl-score').textContent =
    exact+' correct · '+(5-exact-ties)+' wrong · '+ties+' unresolved';
  document.querySelector('#vl-detail').textContent = ties ?
    'The two optimal pairings disagree on the ? links. Both use Soft-4.4 and leave Medium-4.4 unused.' :
    'Unused 2D settings — '+vlCases.filter((_, j) => !links.includes(j)).join(', ')+'.';
}
vlReader.addEventListener('change', showValveLinks);
vlRule.addEventListener('change', showValveLinks);
showValveLinks();

// BF1 · Cho et al., Table 2 (CC BY 4.0). Nominal columns 50, 150, 300 mL.
const bfTable = [
  ['Unknown', 50.89, 157.45, 317.34],
  ['Triangular prism', 46.57, 141.86, 289.66],
  ['Cylinder', 56.85, 171.06, 350.57],
  ['Cuboid', 61.69, 184.34, 402.86],
  ['Spherical', 37.84, 112.29, 233.06]
];
const bfRows = document.querySelector('#bf-rows');
bfTable.forEach(([name], i) => {
  const label = document.createElement('label');
  label.innerHTML = '<span><input type="radio" name="bf-reference" value="'+i+'">'+name+
    '</span><i aria-hidden="true"></i><b></b>';
  bfRows.append(label);
});
bfRows.querySelector('input').checked = true;

function updateBladderComparison() {
  const [a, b] = document.querySelector('#bf-pair :checked').value.split(',').map(Number);
  const k = Number(bfRows.querySelector(':checked').value);
  const ratios = bfTable.map(row => row[b+1] / row[a+1]);
  const min = Math.min(...ratios), max = Math.max(...ratios);
  const position = x => (6 + 88 * (x-min) / (max-min))+'%';
  bfRows.style.setProperty('--reference', position(ratios[k]));
  Array.from(bfRows.children).forEach((label, i) => {
    label.style.setProperty('--point', position(ratios[i]));
    label.querySelector('b').textContent = ratios[i].toFixed(4)+'×';
  });
  const row = bfTable[k];
  document.querySelector('#bf-equation').textContent =
    row[b+1].toFixed(2)+' ÷ '+row[a+1].toFixed(2)+' = '+ratios[k].toFixed(4)+'×';
  const other = ratios.indexOf(max-ratios[k] > ratios[k]-min ? max : min);
  const example = bfTable[other];
  const prediction = example[a+1]*ratios[k];
  document.querySelector('#bf-comparison').textContent =
    'Using the '+row[0]+' ratio for the '+example[0]+' row gives '+prediction.toFixed(2)+
    ' mL at the larger target. The table reports '+example[b+1].toFixed(2)+' mL. '+
    'This is the row whose ratio differs most from the one selected.';
}
document.querySelector('#bf-study').addEventListener('change', updateBladderComparison);
updateBladderComparison();

// AF1 · E/L are pump phase predictions in B00001, 6, 11, 16 order per phase.
// Hasler & Obrist, Zenodo 1163562 (CC BY 4.0), derived decisions only.
const afCalls = {
  S: {
    narrow: 'EEEEELEE',
    pooled: 'EEELELEE',
    projected: 'EEEEEEEE',
    rotated: 'EEEEELEE',
    slab: 'EEEEEEEE',
    speed: 'EEEELLLE',
    support: '--------',
    volume: 'EEEEELEE',
  },
  L: {
    narrow: 'LLEELLLL',
    pooled: 'LEEELLLL',
    projected: 'EELELLLL',
    rotated: 'ELLLLELL',
    slab: 'LLLELLLL',
    speed: 'LEEELLLL',
    support: '--------',
    volume: 'EEEELLLL',
  },
  NS: {
    narrow: 'EEEEELLL',
    pooled: 'LEEELLLL',
    projected: 'EEEEELLL',
    rotated: 'EEEELLLL',
    slab: 'EEEEELLL',
    speed: 'LEEELLLL',
    support: '--------',
    volume: 'EEEELLLL',
  },
};
const afDescriptions = {
  speed: ['Speed', 'Keep average speed alone. Discard direction and location.'],
  slab: ['Narrow · 2D', 'Keep the central fifth of the width and two in-plane components.'],
  projected: ['Full · 2D', 'Keep the full width but drop the out-of-plane component.'],
  narrow: ['Narrow · 3D', 'Keep all three components in the central fifth of the width.'],
  pooled: ['Average', 'Average the whole field into one vector and compare directions.'],
  rotated: ['Turned', 'Turn the narrow two-component test view upside down. Leave the references unchanged.'],
  support: ['Coverage', 'Keep only the share of valid points in each region. Both reference patterns are identical.']
};
const afMethod = document.getElementById('af-method');
function compareAorticFields() {
  const calls = afCalls[document.querySelector('#af-root :checked').value];
  const other = calls[afMethod.value];
  const [name, description] = afDescriptions[afMethod.value];
  document.getElementById('af-explain').textContent = description;
  const truth = 'EEEELLLL';
  const rows = document.getElementById('af-results');
  rows.replaceChildren();
  for (const [label, prediction] of [['Full · 3D', calls.volume], [name, other]]) {
    const group = document.createElement('div');
    const hit = Array.from(prediction).filter((v, i) => v === truth[i]).length;
    const heading = document.createElement('b');
    heading.textContent = label + ' · ' + hit + '/8';
    group.append(heading);
    const strip = document.createElement('div');
    strip.className = 'af-strip';
    Array.from(prediction).forEach((v, i) => {
      const tile = document.createElement('span');
      const correct = v === truth[i];
      tile.className = v === '-' ? 'af-tie' : correct ? 'af-hit' : 'af-miss';
      tile.textContent = v;
      tile.setAttribute('role', 'img');
      const outcome = v === '-' ? 'no call' : (v === 'E' ? 'early' : 'late') + (correct ? ', correct' : ', wrong');
      tile.setAttribute('aria-label', (i < 4 ? 'Early' : 'Late') + ' sample ' + (1+i%4) + ', ' + outcome);
      strip.append(tile);
    });
    group.append(strip);
    rows.append(group);
  }
  const disagreements = Array.from(other).filter((v, i) => v !== calls.volume[i]).length;
  document.getElementById('af-note').textContent = other === '--------' ?
    'The coverage comparison withheld all eight calls.' :
    'Different calls on ' + disagreements + ' of 8 measurements.';
}
document.getElementById('af-study').addEventListener('change', compareAorticFields);
compareAorticFields();

// FP1 · Derived pairing decisions, Alvarez et al., Figshare 27606642 (CC BY 4.0).
const fpPicks = {
  carry: [5, 10, 15, 20, 25, 30, 35, 40, 15],
  initial: [5, 10, 15, 20, 25, 30, 35, 10, 45],
  retuned: [5, 10, 15, 20, 25, 30, 35, 35, 15],
  reverse: [30, 10, 15, 25, 20, 30, 15, 25, 40],
  shift: [45, 10, 25, 20, 45, 30, 15, 20, 40],
  sorted: [5, 10, 15, 15, 15, 25, 25, 35, 45],
  zero: [5, 10, 5, 20, 45, 5, 10, 30, 25],
};
const fpOffsets = [[960, -40], [-310, 20], [870, -130], [580, 750], [400, -50], [140, 530], [-970, -110], [500, -710], [610, 760]];
const fpRules = {
  carry: 'Find the best offset for each candidate in seconds 1–3. Keep it fixed in seconds 5–7.',
  zero: 'Compare seconds 5–7 with the watch starting at the same file time.',
  reverse: 'Keep the early offset but run the later watch pattern backwards.',
  shift: 'Keep the early offset and wrap the last half second of the watch pattern around to the start.',
  sorted: 'Keep the early offset and sort both later patterns by energy, losing their order.',
  initial: 'Choose the strongest match in the same early window used to search for offsets.',
  retuned: 'Choose a new offset in the later window and score that same window.'
};
const fpMode = document.querySelector('#fp-mode');
const fpPair = document.querySelector('#fp-pair');
function inspectFlowPair() {
  const i = Number(fpPair.value), rate = (i+1)*5;
  const [early, late] = fpOffsets[i];
  const value = rate+' mL/s';
  fpPair.setAttribute('aria-valuetext', value);
  document.querySelector('#fp-setting').textContent = value;
  document.querySelector('#fp-reading').textContent =
    'Phone '+rate+' picked watch '+fpPicks[fpMode.value][i]+'. For the intended pair, the first window gave a watch offset of '+
    early+' ms. The second gave '+late+' ms. Positive offsets start the watch window later.';
  Array.from(document.querySelectorAll('#fp-matrix .fp-line')).forEach((row, index) =>
    row.classList.toggle('fp-selected', index === i));
}
function showFlowPairing() {
  const picks = fpPicks[fpMode.value];
  const correct = picks.filter((v, i) => v === (i+1)*5).length;
  document.querySelector('#fp-score').textContent = correct+' of 9 matched';
  document.querySelector('#fp-rule').textContent = fpRules[fpMode.value];
  const matrix = document.querySelector('#fp-matrix');
  const list = document.querySelector('#fp-list');
  matrix.replaceChildren();
  list.replaceChildren();
  for (let i=0; i<=9; i++) {
    const row = document.createElement('div');
    if (i) row.className = 'fp-line';
    for (let j=0; j<=9; j++) {
      const cell = document.createElement(i && j ? 'i' : 'span');
      if (!i || !j) cell.textContent = i+j ? (i+j)*5 : '';
      else {
        if (i === j) cell.classList.add('fp-true');
        if (picks[i-1] === j*5) cell.classList.add('fp-pick');
      }
      row.append(cell);
    }
    matrix.append(row);
    if (i) {
      const item = document.createElement('li');
      item.textContent = 'Phone '+i*5+' picked watch '+picks[i-1]+(picks[i-1] === i*5 ? ' · match' : ' · miss');
      list.append(item);
    }
  }
  inspectFlowPair();
}
fpMode.addEventListener('change', showFlowPairing);
fpPair.addEventListener('input', inspectFlowPair);
showFlowPairing();

// MR1 absolute errors, in Soft 2.9, Soft 4.4, Hard 4.4 order.
// The published receipt also includes every velocity permutation.
const mrErrors = {
  forward: [[2.672780739, 0.162287365, 1.32207815], [0.716480112, 0.229326582, 3.657035594]],
  coupled: [[0.003548252, 0.004198257, 0.002123731], [2.45, 0.27, 5.18]],
  opposite: [[7.495909962, 4.885457395, 1.350845713], [1.866261065, 4.906723274, 3.539962935]],
};
function compareReferences() {
  const ref = document.getElementById('mr-ref').value;
  const count = document.getElementById('mr-drop').checked ? 2 : 3;
  const errors = mrErrors[ref];
  const means = errors.map(row => row.slice(0, count).reduce((a, b) => a+b, 0) / count);
  const gain = means[1] - means[0];
  document.getElementById('mr-head').textContent =
    (gain > 0 ? 'Speed' : 'Lookup') + ' leads by ' + Math.abs(gain).toFixed(3) + ' mmHg';
  document.getElementById('mr-note').textContent =
    'Mean absolute error across ' + count + ' conditions is ' + means[0].toFixed(3) +
    ' for speed and ' + means[1].toFixed(3) + ' for lookup.' +
    (ref === 'coupled' ? ' Both the formula and reference use Doppler speed.' : '');
  const plot = document.getElementById('mr-bars');
  plot.replaceChildren();
  for (const [i, name] of ['Soft · 2.9', 'Soft · 4.4', 'Hard · 4.4'].slice(0, count).entries()) {
    const title = document.createElement('strong');
    title.textContent = name + ' L/min';
    plot.append(title);
    for (const [j, method] of ['Speed', 'Lookup'].entries()) {
      const value = errors[j][i];
      const row = document.createElement('div');
      const track = document.createElement('span');
      const bar = document.createElement('i');
      bar.style.width = (100 * value / 8) + '%';
      track.append(bar);
      const number = document.createElement('data');
      number.className = 'mr-value';
      number.value = value;
      number.textContent = value.toFixed(3);
      row.append(method, track, number);
      plot.append(row);
    }
  }
}
document.getElementById('mr-ref').addEventListener('change', compareReferences);
document.getElementById('mr-drop').addEventListener('change', compareReferences);
compareReferences();

// MX1 · Maurer et al., Table 2 (CC BY 4.0). Columns A–D in the linked report.
// The two scale factors are fixed medians from Table 3.
const mxMeasurements = {
  DMPRS: [19.9, 20.0, 13.1, 11.3],
  PE: [1.3, 1.2, 4.1, 3.2],
  Restorelle: [2.1, 1.8, 3.2, 2.5],
  UT: [4.5, 4.7, 11.8, 1.5],
};
const mxPick = document.getElementById('mx-pick');
function showMeshTest() {
  const values = mxMeasurements[mxPick.value];
  const [a, b, c, d] = values;
  values.forEach((v, i) => {
    document.getElementById('mx-' + 'abcd'[i]).textContent = v.toFixed(1);
  });
  const raw = c * b / a;
  const calibrated = raw * 55 / 28;
  const simple = c * 4 / 7;
  const chart = document.getElementById('mx-bars');
  chart.replaceChildren();
  for (const [label, x] of [['Measured', d], ['Raw estimate', raw],
    ['Calibrated · three inputs', calibrated], ['Calibrated · dry only', simple]]) {
    const row = document.createElement('div');
    const value = document.createElement('b');
    value.textContent = x.toFixed(2);
    const track = document.createElement('span');
    const bar = document.createElement('i');
    bar.style.width = 100 * x / 26 + '%';
    track.append(bar);
    row.append(label, value, track);
    chart.append(row);
  }
  document.getElementById('mx-result').textContent = mxPick.value +
    ' · The calibrated three-input rule is off by ' + Math.abs(calibrated-d).toFixed(2) +
    ' N/mm. The simpler rule misses by ' + Math.abs(simple-d).toFixed(2) + ' N/mm.';
}
mxPick.addEventListener('change', showMeshTest);
showMeshTest();

// RA1 · correct / eligible single-label rows. Same predictions, different units.
const raCounts = [
  ['Duration', [[6,7],[4,4]], [[1,1],[2,2],[4,4],[2,2],[0,1],[1,1]]],
  ['Vacuum level', [[7,7],[2,4]], [[1,1],[2,2],[2,4],[2,2],[1,1],[1,1]]],
  ['Table order', [[6,7],[4,4]], [[1,1],[2,2],[4,4],[2,2],[0,1],[1,1]]],
  ['Reversed order', [[3,7],[0,4]], [[1,1],[0,2],[0,4],[0,2],[1,1],[1,1]]]
];
const raWeight = document.getElementById('ra-weight');
function weighAirflow() {
  const grouped = raWeight.value === 'macro';
  const plot = document.getElementById('ra-scores');
  plot.replaceChildren();
  for (const [name, mechanisms, manufacturers] of raCounts) {
    const counts = grouped ? manufacturers : mechanisms;
    const rate = 100 * counts.reduce((sum, [hit, total]) => sum + hit / total, 0) / counts.length;
    const row = document.createElement('div');
    const score = document.createElement('b');
    score.textContent = rate.toFixed(1) + '%';
    const track = document.createElement('span');
    const bar = document.createElement('i');
    bar.style.width = rate + '%';
    track.append(bar);
    row.append(name, score, track);
    plot.append(row);
  }
  document.getElementById('ra-winner').textContent = grouped ?
    'Vacuum level leads across manufacturers' : 'Duration leads across mechanisms';
  document.getElementById('ra-why').textContent = grouped ?
    'Duration missed the sole scored row in one group. Vacuum level missed two of four in another. Averaging six group scores gives the first miss twice the weight of the other two combined.' :
    'Duration matched 6 of 7 emptying rows and all 4 bending rows. Vacuum level matched all 7 emptying rows but only 2 of 4 bending rows. Each mechanism supplies half the score.';
}
raWeight.addEventListener('change', weighAirflow);
weighAirflow();

// BT1 · mean excess error across all seven series, in mm.
const btMeans = {
  primary: {default: 2.024, first: 3.568, hindsight: 0.380},
  restricted: {default: 0.383, first: 1.045, hindsight: 0.121}
};
const btPool = document.getElementById('bt-pool');
const btPeek = document.getElementById('bt-peek');
function showTrackerChoices() {
  const means = btMeans[btPool.value];
  const category = btPeek.checked ? 'hindsight' : 'first';
  const label = btPeek.checked ? 'Using scoring answers' : 'Using part 0';
  const list = document.getElementById('bt-rows');
  list.replaceChildren();
  for (const [name, error] of [['Using six other series', means.default], [label, means[category]]]) {
    const item = document.createElement('li');
    const value = document.createElement('b');
    value.textContent = error.toFixed(3);
    const line = document.createElement('span');
    const mark = document.createElement('i');
    mark.style.width = (error * 25) + '%';
    line.append(mark);
    item.append(name, value, line);
    list.append(item);
  }
  const gain = means.default - means[category];
  document.getElementById('bt-summary').textContent = Math.abs(gain).toFixed(2) +
    ' mm ' + (gain < 0 ? 'more' : 'less') + ' error on average';
  document.getElementById('bt-warning').textContent = btPeek.checked ?
    'Hindsight control. The selector gets the same answers it is scored on.' :
    'The part 0 choice uses a reference measurement from the same numbered series.';
}
btPool.addEventListener('change', showTrackerChoices);
btPeek.addEventListener('change', showTrackerChoices);
showTrackerChoices();

// CM1 · Risch et al., Table 3, CC BY 4.0. Measured summaries in tenths.
// The other arrays are constructed examples in twentieths and pairing indices.
const cmData = {
  VNCconv: {
    published: [[68, 32], [103, 68]],
    low: [8, 72, 136, 136, 136, 168, 168, 168, 232],
    high: [70, 70, 138, 138, 138, 206, 274, 342, 478],
    few: [6, 7, 0, 1, 8, 2, 3, 4, 5],
    many: [0, 2, 3, 4, 5, 6, 7, 8, 1],
  },
  VNCpc: {
    published: [[334, 93], [482, 152]],
    low: [296, 482, 575, 668, 761, 761, 761, 854, 854],
    high: [660, 660, 660, 812, 812, 1116, 1268, 1268, 1420],
    few: [0, 1, 2, 3, 4, 5, 6, 7, 8],
    many: [5, 7, 6, 8, 0, 1, 2, 3, 4],
  },
};
const cmMode = document.getElementById('cm-mode');
const cmSwitch = document.getElementById('cm-switch');
function showMotionPairs() {
  const sample = cmData[cmMode.value];
  const rises = cmMode.value === 'VNCconv';
  const observed = document.getElementById('cm-measured');
  observed.replaceChildren();
  sample.published.forEach(([mean, sd], i) => {
    const item = document.createElement('span');
    item.textContent = (i ? '100' : '80') + ' bpm · ' + (mean/10).toFixed(1) + ' ± ' + (sd/10).toFixed(1);
    observed.append(item);
  });
  document.getElementById('cm-rule').textContent = 'The rule expects ' +
    (rises ? 'more' : 'less') + ' apparent volume at the faster setting.';
  const body = document.getElementById('cm-pairs');
  body.replaceChildren();
  let correct = 0;
  const pairing = cmSwitch.checked ? sample.many : sample.few;
  pairing.forEach((index, i) => {
    const a = sample.low[i], b = sample.high[index];
    const hit = rises ? b > a : b < a;
    if (hit) correct++;
    const row = body.insertRow();
    row.insertCell().textContent = (a/20).toFixed(2);
    row.insertCell().textContent = (b/20).toFixed(2);
    row.insertCell().textContent = hit ? 'Correct' : 'Miss';
    row.className = hit ? 'cm-hit' : 'cm-miss';
  });
  document.getElementById('cm-outcome').textContent = correct +
    ' of 9 correct · ' + (correct >= 5 ? 'Majority' : 'No majority');
}
cmMode.addEventListener('change', showMotionPairs);
cmSwitch.addEventListener('change', showMotionPairs);
showMotionPairs();
