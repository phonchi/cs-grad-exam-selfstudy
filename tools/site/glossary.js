(() => {
  // 名詞中英對照：搜尋、遮欄自測、列印。
  const root = document.querySelector('[data-glossary]');
  if (!root) return;
  const table = root.querySelector('.term-table');
  const rows = [...table.querySelectorAll('tbody tr:not(.term-group)')];
  const search = root.querySelector('[data-term-search]');
  const status = root.querySelector('[data-term-status]');
  const buttons = [...root.querySelectorAll('[data-term-hide]')];
  const hint = status.textContent;
  let hidden = '';

  const cell = row => hidden === 'zh' ? row.querySelector('.term-zh') : row.querySelector('th');

  function mask() {
    table.dataset.hidden = hidden;
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.termHide === hidden));
    for (const row of rows) {
      for (const node of row.querySelectorAll('.is-masked, .is-shown')) {
        node.classList.remove('is-masked', 'is-shown');
        node.removeAttribute('tabindex');
        node.removeAttribute('aria-label');
      }
      if (!hidden) continue;
      cell(row).classList.add('is-masked');
      cell(row).tabIndex = 0;
      cell(row).setAttribute('aria-label', '已遮住，按 Enter 看答案');
    }
  }
  function reveal(target) {
    const node = target.closest('.is-masked');
    if (!node) return;
    node.classList.replace('is-masked', 'is-shown');
    node.removeAttribute('aria-label');
  }
  for (const button of buttons) button.addEventListener('click', () => {
    hidden = hidden === button.dataset.termHide ? '' : button.dataset.termHide;
    mask();
  });
  table.addEventListener('click', event => reveal(event.target));
  table.addEventListener('keydown', event => {
    if (event.key !== 'Enter' && event.key !== ' ') return;
    if (!event.target.classList.contains('is-masked')) return;
    event.preventDefault();
    reveal(event.target);
  });
  search.addEventListener('input', () => {
    const query = search.value.trim().toLocaleLowerCase();
    let count = 0;
    for (const row of rows) {
      const words = `${row.querySelector('th').textContent} ${row.querySelector('.term-zh').textContent}`;
      row.hidden = !words.toLocaleLowerCase().includes(query);
      if (!row.hidden) count++;
    }
    for (const body of table.tBodies) body.hidden = !body.querySelector('tr:not(.term-group):not([hidden])');
    status.textContent = query ? `找到 ${count} 個詞` : hint;
  });
  root.querySelector('[data-term-print]').addEventListener('click', () => {
    document.body.classList.add('print-glossary');
    window.print();
  });
  window.addEventListener('afterprint', () => document.body.classList.remove('print-glossary'));
})();
