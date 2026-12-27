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
