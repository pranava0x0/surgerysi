'use strict';
for (const group of document.querySelectorAll('.sp-switch')) {
  const buttons = Array.from(group.querySelectorAll('button'));
  for (const button of buttons) {
    button.addEventListener('click', () => {
      for (const option of buttons) {
        option.setAttribute('aria-pressed', String(option === button));
        document.getElementById(option.getAttribute('aria-controls')).hidden = option !== button;
      }
    });
  }
}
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
