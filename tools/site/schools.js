(() => {
  const filter = byId('year-filter');
  const cells = [...byId('overview-heatmap').querySelectorAll('tbody .heat')];
  filter.addEventListener('change', () => {
    const period = filter.value;
    const [start, end] = pageData.periods[period];
    pageData.heatmap[period].flat().forEach((count, i) => {
      cells[i].textContent = count;
      cells[i].dataset.level = Math.round(count / (end - start + 1) * 5);
      cells[i].title = `${Math.round(count / (end - start + 1) * 100)}%`;
    });
    byId('heat-status').textContent = `目前顯示 ${start}–${end} 學年`;
  });
})();

(() => {
  // 選校導覽：各校攻略進度，以及「我已經準備的科目」篩選（都只存在本機）。
  const grid = byId('pick-grid');
  if (!grid) return;
  const cards = [...grid.children];
  const done = HC.saved('cs-grad-exam:guide-v1');
  const prepKey = 'cs-grad-exam:prepared-v1';
  const prepared = HC.saved(prepKey);
  const boxes = [...document.querySelectorAll('.prep-chip input')];
  const names = pageData.subjectNames || {};

  for (const card of cards) {
    const progress = card.querySelector('[data-pick-progress]');
    if (!progress) continue;
    const total = Number(card.dataset.stops);
    let lit = 0;
    for (let i = 1; i <= total; i += 1) if (done.has(`${card.dataset.school}:${i}`)) lit += 1;
    if (lit) {
      progress.textContent = lit === total ? `全線點亮 · ${total} 站` : `已點亮 ${lit}／${total} 站`;
      progress.classList.add('is-lit');
    }
  }

  function render() {
    const picked = new Set(boxes.filter(box => box.checked).map(box => box.value));
    const ranked = cards.map((card, index) => {
      const missing = list => (list || '').split(' ').filter(s => s && !picked.has(s));
      const need = missing(card.dataset.subjects);
      const extra = missing(card.dataset.minor);
      const label = list => list.map(s => names[s] || s).join('、');
      const gap = card.querySelector('[data-pick-gap]');
      if (gap) {
        gap.hidden = !picked.size;
        gap.classList.toggle('is-clear', !need.length);
        gap.textContent = need.length
          ? `還能補：${label(need)}` + (extra.length ? `（零星：${label(extra)}）` : '')
          : '主力科目你都準備了，直接開打！' + (extra.length ? `零星會碰到：${label(extra)}` : '');
      }
      return { card, index, need: picked.size ? need.length : 0 };
    });
    ranked.sort((a, b) => a.need - b.need || a.index - b.index);
    for (const { card } of ranked) grid.appendChild(card);
  }

  for (const box of boxes) {
    box.checked = prepared.has(box.value);
    box.addEventListener('change', () => {
      HC.save(prepKey, boxes.filter(item => item.checked).map(item => item.value));
      render();
    });
  }
  render();
})();
