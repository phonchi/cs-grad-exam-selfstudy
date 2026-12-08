(() => {
  const yearFilter = byId('year-filter');
  const heatCells = [...byId('overview-heatmap').querySelectorAll('tbody .heat')];
  yearFilter.addEventListener('change', () => {
    const period = yearFilter.value;
    const [start, end] = pageData.periods[period];
    pageData.heatmap[period].flat().forEach((count, i) => {
      const ratio = count / (end - start + 1);
      heatCells[i].textContent = count;
      heatCells[i].dataset.level = Math.round(ratio * 5);
      heatCells[i].title = `${(ratio * 100).toFixed(0)}%`;
    });
    byId('heat-status').textContent = `目前顯示 ${start}–${end} 學年`;
  });
  yearFilter.dispatchEvent(new Event('change'));

  const key = 'cs-grad-exam:sprint-v2';
  const done = HC.saved(key);
  const day = 86400000;
  const deadline = Date.parse(pageData.deadline);
  const parts = new Intl.DateTimeFormat('en', {
    timeZone: 'Asia/Taipei', year: 'numeric', month: 'numeric', day: 'numeric',
  }).formatToParts(new Date());
  const local = Object.fromEntries(parts.map(part => [part.type, Number(part.value)]));
  const today = Date.UTC(local.year, local.month - 1, local.day);
  const remaining = Math.max(0, Math.round((deadline - today) / day));
  const weeks = Math.ceil(remaining / 7);
  const weeksRoot = byId('sprint-weeks');
  const status = byId('sprint-status');
  if (weeks === 0) {
    status.textContent = '已到衝刺終點。可到混題自測複習錯題。';
    return;
  }

  // 準備方向的排程區塊（第 1 週…第 9 週之後）對應到實際剩下的週數。
  // 週數不夠時：最後兩個區塊（模擬、錯題重做）各保留一週，前面的讀書區塊依序合併到其餘週。
  const blocks = pageData.schedule;
  const plan = Array.from({ length: weeks }, () => ({ titles: [], tasks: [] }));
  const tail = Math.min(2, blocks.length, Math.max(0, weeks - 1));
  const head = blocks.length - tail;
  const headWeeks = weeks - tail;
  blocks.forEach((block, b) => {
    let w;
    if (weeks >= blocks.length) w = b;
    else if (b < head) w = Math.floor(b * headWeeks / head);
    else w = weeks - tail + (b - head);
    plan[w].titles.push(block.title.replace(/^第\s*[0-9]+\s*週(之後)?[：:]\s*/, ''));
    block.items.forEach((text, i) => plan[w].tasks.push({ id: `b${b}-${i}`, text, href: null }));
  });
  // 週數多於排程時，多出的週沿用最後一個區塊（錯題與必考重做）。
  for (let w = blocks.length; w < weeks; w++) {
    plan[w].titles.push('錯題與必考重做');
    plan[w].tasks.push({ id: `extra-${weeks - w}`, text: '重做錯題，並把必考考點再驗收一次', href: 'quiz.html' });
  }

  const format = new Intl.DateTimeFormat('zh-TW', { timeZone: 'UTC', month: 'numeric', day: 'numeric' });
  const total = plan.flatMap(p => p.tasks).length;
  function showProgress(stored = true) {
    const completed = plan.flatMap(p => p.tasks).filter(task => done.has(task.id)).length;
    status.textContent = `還有 ${remaining} 天（${weeks} 週）・已完成 ${completed}／${total} 項`
      + (stored ? '' : '・此瀏覽器目前無法保存進度');
  }
  for (const [index, { titles, tasks }] of plan.entries()) {
    const finish = deadline - (weeks - 1 - index) * 7 * day;
    const start = Math.max(today, finish - 7 * day);
    const card = el('article', undefined, 'info-card');
    const heading = el('h3', `第 ${index + 1} 週`);
    heading.style.margin = '0';
    card.append(heading, el('p', `${format.format(start)}–${format.format(finish - day)}`, 'dates'));
    if (titles.length) card.append(el('p', titles.join('；'), 'muted'));
    const list = el('ul');
    for (const task of tasks) {
      const item = el('li');
      const input = el('input');
      input.type = 'checkbox';
      input.id = `task-${task.id}`;
      input.checked = done.has(task.id);
      input.addEventListener('change', () => {
        if (input.checked) done.add(task.id);
        else done.delete(task.id);
        showProgress(HC.save(key, done));
      });
      const label = el('label', task.text);
      label.htmlFor = input.id;
      const text = el('span');
      text.append(label);
      if (task.href) {
        const link = el('a', '前往 ↗');
        link.href = task.href;
        link.setAttribute('aria-label', `前往 ${task.text}`);
        text.append(link);
      }
      item.append(input, text);
      list.append(item);
    }
    card.append(list);
    weeksRoot.append(card);
  }
  showProgress();
})();
