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
