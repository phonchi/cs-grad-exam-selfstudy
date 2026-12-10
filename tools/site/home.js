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

  const firstExam = Date.parse(pageData.deadline);
  const taipeiDate = new Intl.DateTimeFormat('en', {
    timeZone: 'Asia/Taipei', year: 'numeric', month: 'numeric', day: 'numeric',
  });
  const examDates = [...document.querySelectorAll('#exam-timeline time')];
  const examSchools = [...document.querySelectorAll('[data-exam-school]')];

  function renderExamDates() {
    const parts = taipeiDate.formatToParts(new Date());
    const local = Object.fromEntries(parts.map(part => [part.type, Number(part.value)]));
    const today = Date.UTC(local.year, local.month - 1, local.day);
    const remaining = (firstExam - today) / dayMs;
    byId('days-left').textContent = Math.max(0, remaining);
    byId('countdown-label').textContent = remaining > 0 ? '距本站首場筆試'
      : remaining === 0 ? '本站首場筆試在今天' : '本站首場筆試已舉行';

    for (const exam of examDates) {
      const examDay = Date.parse(exam.dateTime);
      exam.closest('li').classList.toggle('exam-past', examDay < today);
      if (examDay === today) exam.setAttribute('aria-current', 'date');
      else exam.removeAttribute('aria-current');
    }
  }

  function markExamSchools() {
    const selected = HC.selectedSchools();
    const limited = selected.length < Object.keys(pageData.schools).length;
    for (const link of examSchools) {
      const marked = limited && selected.includes(link.dataset.examSchool);
      link.classList.toggle('exam-selected', marked);
      if (marked) link.setAttribute('aria-describedby', 'exam-target-label');
      else link.removeAttribute('aria-describedby');
    }
  }

  document.addEventListener('schoolschange', () => {
    renderTopics();
    markExamSchools();
  });
  window.addEventListener('pageshow', renderExamDates);
  document.addEventListener('reviewchange', renderShortcuts);
  document.addEventListener('laststudychange', renderShortcuts);
  renderTopics();
  renderShortcuts();
  renderExamDates();
  markExamSchools();
})();
