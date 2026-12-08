(() => {
  const { subject, topics, history, papers, schools } = pageData;
  const cards = new Map(topics.map(topic => [topic.id, byId(topic.id)]));
  const tiers = [...document.querySelectorAll('.topic-tier')];
  const search = byId('topic-search');
  const unit = byId('unit-filter');
  const historyFilters = new Map();

  function updateRanking() {
    const unavailable = !pageData.offered[subject].some(school => HC.selectedSchools().includes(school));
    byId('subject-unavailable').hidden = !unavailable;
    byId('subject-body').classList.toggle('unavailable', unavailable);
    const score = HC.rankTopics(topics, unavailable);
    for (const tier of tiers) {
      const group = tier.querySelector('.tier-cards');
      const ordered = score.filter(topic => cards.get(topic.id).parentElement === group);
      ordered.forEach((topic, index) => {
        const card = cards.get(topic.id);
        card.querySelector('[data-rate]').textContent = HC.percent(topic.selectedRate);
        card.querySelector('.selected-hits').textContent = `所選學校命中 ${topic.hits}/${topic.total}`;
        if (group.children[index] !== card) group.insertBefore(card, group.children[index]);
      });
    }
  }

  function filterTopics() {
    const query = search.value.trim().toLocaleLowerCase();
    let count = 0;
    for (const topic of topics) {
      const card = cards.get(topic.id);
      card.hidden = Boolean((unit.value && unit.value !== card.dataset.unit)
        || !topic.name.toLocaleLowerCase().includes(query));
      if (!card.hidden) count++;
    }
    for (const tier of tiers) {
      const visible = tier.querySelectorAll('.topic:not([hidden])').length;
      tier.hidden = visible === 0;
      tier.querySelector('.tier-count').textContent = visible;
    }
    const rare = document.querySelector('.rare-tier');
    if ((query || unit.value) && rare && !rare.hidden) rare.open = true;
    byId('topics-empty').hidden = count > 0;
  }
  search.addEventListener('input', filterTopics);
  unit.addEventListener('change', filterTopics);

  function filterSelect(label, choices) {
    const field = el('label', label);
    const select = el('select');
    for (const [value, text] of choices) select.append(new Option(text, value));
    field.append(select);
    return [field, select];
  }

  function openHistory(card) {
    if (historyFilters.has(card)) return;
    const root = card.querySelector('.history-index');
    const entries = history[card.id];
    if (!entries.length) {
      root.replaceChildren(el('p', '目前沒有此考點的歷年題目。', 'muted'));
      return;
    }

    const controls = el('div', undefined, 'controls-bar');
    const years = [...new Set(entries.map(([pid]) => papers[pid][1]))];
    const [schoolLabel, school] = filterSelect('學校', [
      ['targets', '我的學校'], ['', '全部學校'], ...Object.entries(schools),
    ]);
    const [yearLabel, year] = filterSelect('學年', [['', '全部學年'], ...years.map(year => [year, year])]);
    controls.append(schoolLabel, yearLabel);
    const status = el('p', undefined, 'small muted');
    status.setAttribute('role', 'status');
    const list = el('ol', undefined, 'history-results');
    const more = el('button', '顯示全部', 'btn');
    more.type = 'button';
    let expanded = false;

    function render() {
      const selected = HC.selectedSchools();
      const matching = entries.filter(([pid]) => {
        const [code, examYear] = papers[pid];
        return (school.value === 'targets' ? selected.includes(code) : !school.value || school.value === code)
          && (!year.value || Number(year.value) === examYear);
      });
      const visible = expanded ? matching : matching.slice(0, 8);
      list.replaceChildren(...visible.map(([pid, number, type, summary, points]) => {
        const [code, year, url] = papers[pid];
        const item = el('li');
        const meta = el('div', undefined, 'provenance');
        const score = points === null ? '配分未標示' : `${points} 分`;
        meta.append(`${schools[code]} ${year} 學年 · 題號 ${number} · ${type} · ${score} · `);
        if (url) {
          const link = el('a', '原卷');
          link.href = url;
          meta.append(link);
        } else meta.append('未提供公開連結');
        item.append(el('p', summary), meta);
        return item;
      }));
      status.textContent = matching.length ? `顯示 ${visible.length}／${matching.length} 題` : '沒有符合條件的歷年題目。';
      more.hidden = matching.length <= 8;
      more.textContent = expanded ? '收合至 8 題' : '顯示全部';
      more.setAttribute('aria-expanded', String(expanded));
      HC.markWide(root);
    }
    more.addEventListener('click', () => {
      expanded = !expanded;
      render();
    });
    controls.addEventListener('change', () => {
      expanded = false;
      render();
    });
    root.replaceChildren(controls, status, list, more);
    historyFilters.set(card, () => {
      if (school.value === 'targets') render();
    });
    render();
  }

  function activate(card, tab, focus = false) {
    for (const button of card.querySelectorAll('[role="tab"]')) {
      const panel = byId(button.getAttribute('aria-controls'));
      const active = button === tab;
      button.setAttribute('aria-selected', String(active));
      button.tabIndex = active ? 0 : -1;
      panel.hidden = !active;
      if (active) {
        if (panel.querySelector('.history-index')) openHistory(card);
        panel.classList.remove('lazy-math');
        HC.retype(panel);
        HC.markWide(panel);
      }
    }
    if (focus) tab.focus();
  }

  for (const [id, card] of cards) {
    const tabs = [...card.querySelectorAll('[role="tab"]')];
    tabs.forEach((tab, i) => {
      tab.addEventListener('click', () => activate(card, tab));
      tab.addEventListener('keydown', event => {
        const next = { ArrowRight: (i + 1) % tabs.length, ArrowLeft: (i + tabs.length - 1) % tabs.length,
          Home: 0, End: tabs.length - 1 }[event.key];
        if (next === undefined) return;
        event.preventDefault();
        activate(card, tabs[next], true);
      });
    });
    card.addEventListener('toggle', () => {
      if (!card.open) return;
      const hashTarget = location.hash.startsWith('#q-') && byId(location.hash.slice(1));
      const linkedPanel = hashTarget && card.contains(hashTarget) && hashTarget.closest('[role="tabpanel"]');
      const tab = linkedPanel ? byId(linkedPanel.getAttribute('aria-labelledby')) :
        tabs.find(button => button.getAttribute('aria-selected') === 'true');
      if (tab) activate(card, tab);
      else openHistory(card);
      HC.remember(`${subject}.html#${id}`, card.querySelector('.topic-name').textContent);
    });
  }

  function followLink() {
    const target = byId(location.hash.slice(1));
    const card = target?.closest('.topic');
    if (!card) return;
    if (card.hidden) {
      unit.value = search.value = '';
      filterTopics();
    }
    revealHash();
    const panel = target.closest('[role="tabpanel"]');
    if (panel) activate(card, byId(panel.getAttribute('aria-labelledby')));
  }
  window.addEventListener('hashchange', followLink);
  document.addEventListener('schoolschange', () => {
    updateRanking();
    for (const refresh of historyFilters.values()) refresh();
  });
  updateRanking();
  followLink();
})();
