(() => {
  const topicLink = (topic, text = topic.name) => {
    const link = el('a', text);
    link.href = `${topic.subject}.html#${topic.id}`;
    return link;
  };

  function renderTopics() {
    const ranked = HC.rankTopics(pageData.topics).filter(topic => topic.total && topic.hits);
    const must = ranked.filter(topic => topic.selectedRate >= pageData.mustRate).slice(0, 20);
    const body = document.querySelector('#top-topics tbody');
    body.replaceChildren(...must.map(topic => {
      const row = el('tr');
      row.dataset.topicId = topic.id;
      const name = el('th');
      name.scope = 'row';
      name.append(topicLink(topic));
      row.append(name, el('td', pageData.short[topic.subject]), el('td', HC.percent(topic.selectedRate)),
        el('td', HC.percent(topic.points)));
      return row;
    }));
    body.closest('.table-scroll').hidden = !must.length;
    byId('top-empty').hidden = Boolean(must.length);
    // 期望得分：出現率 × 科內配分占比 × 這科在所選學校的平均總配分占比，避免考點少的加考科目排到最前面
    const selected = HC.selectedSchools();
    const weight = subject => selected.reduce((sum, school) => sum + (pageData.subjectShare[school]?.[subject] || 0), 0);
    const value = topic => topic.selectedRate * topic.points * weight(topic.subject);
    const today = [...ranked].sort((a, b) => value(b) - value(a)).slice(0, 3);
    byId('today-topics').replaceChildren(...today.map(topic => {
      const item = el('li');
      item.append(el('span', pageData.short[topic.subject], 'topic-subject'), topicLink(topic));
      return item;
    }));
    HC.markWide();
  }

  function renderShortcuts() {
    const last = HC.lastStudy();
    const resume = byId('resume-study');
    resume.href = last?.href || 'quiz.html';
    resume.textContent = last ? '繼續上次' : '開始自測';
    resume.title = last?.label || '';
    byId('redo-wrong').textContent = `重做錯題（${HC.wrongCount()}）`;
  }

  const key = 'cs-grad-exam:sprint-v2';
  const done = HC.saved(key);
  const deadline = Date.parse(pageData.deadline);
  const parts = new Intl.DateTimeFormat('en', {
    timeZone: 'Asia/Taipei', year: 'numeric', month: 'numeric', day: 'numeric',
  }).formatToParts(new Date());
  const local = Object.fromEntries(parts.map(part => [part.type, Number(part.value)]));
  const today = Date.UTC(local.year, local.month - 1, local.day);
  const remaining = Math.max(0, Math.round((deadline - today) / dayMs));
  byId('days-left').textContent = remaining;
  const blocks = pageData.schedule;
  // Keep the v1 eight-week plan on fixed dates so the current week advances with the calendar.
  const weeks = Math.max(1, blocks.length - 1);
  const weeksLeft = Math.min(weeks, Math.ceil(remaining / 7));
  const current = weeks - weeksLeft;
  const tail = Math.min(2, Math.max(0, weeks - 1));
  const head = blocks.length - tail;
  const format = new Intl.DateTimeFormat('zh-TW', { timeZone: 'UTC', month: 'numeric', day: 'numeric' });

  function taskText(task, prefix) {
    const text = el('span');
    task.parts.forEach(([label, href]) => {
      if (!href) {
        text.append(label);
        return;
      }
      const link = el('a', label);
      link.href = href;
      text.append(link);
    });
    if (prefix) text.id = prefix;
    return text;
  }

  function renderWeek() {
    const root = byId('sprint-weeks');
    const status = byId('sprint-status');
    root.replaceChildren();
    const selected = HC.selectedSchools();
    if (!weeksLeft) {
      status.textContent = '已到衝刺終點。可重做錯題，複習必考考點。';
      return;
    }
    const tasks = [];
    const titles = [];
    blocks.forEach((block, index) => {
      const week = index < head ? Math.floor(index * (weeks - tail) / head) : weeks - tail + index - head;
      if (week !== current) return;
      titles.push(block.title.replace(/^第\s*\d+\s*週(之後)?[：:]\s*/, ''));
      block.items.forEach((task, i) => {
        if (!task.subject || pageData.offered[task.subject]?.some(school => selected.includes(school))) {
          tasks.push({ ...task, id: `b${index}-${i}` });
        }
      });
    });

    const end = deadline - (weeksLeft - 1) * 7 * dayMs;
    const card = el('article');
    card.append(el('p', `第 ${current + 1} 週 · ${format.format(end - 7 * dayMs)}–${format.format(end - dayMs)}`, 'dates'),
      el('p', titles.join('、'), 'week-focus'));
    const list = el('ul');
    const progress = (stored = true) => {
      const completed = tasks.filter(task => done.has(task.id)).length;
      status.textContent = `已完成 ${completed}／${tasks.length} 項` + (stored ? '' : ' · 此瀏覽器目前無法保存');
    };
    for (const task of tasks) {
      const row = el('li');
      const input = el('input');
      const label = taskText(task, `task-${task.id}`);
      input.type = 'checkbox';
      input.setAttribute('aria-labelledby', label.id);
      input.checked = done.has(task.id);
      input.addEventListener('change', () => {
        if (input.checked) done.add(task.id);
        else done.delete(task.id);
        progress(HC.save(key, done));
      });
      row.append(input, label);
      list.append(row);
    }
    if (tasks.length) card.append(list);
    else card.append(el('p', '本週可練習目標學校的考古題。', 'muted'));
    root.append(card);
    progress();
  }

  byId('weekly-guide').hidden = !pageData.fixed.length;
  for (const task of pageData.fixed) {
    const item = el('li');
    item.append(taskText(task));
    byId('weekly-fixed').append(item);
  }
  document.addEventListener('schoolschange', () => {
    renderTopics();
    renderWeek();
  });
  document.addEventListener('reviewchange', renderShortcuts);
  document.addEventListener('laststudychange', renderShortcuts);
  renderTopics();
  renderShortcuts();
  renderWeek();
})();
