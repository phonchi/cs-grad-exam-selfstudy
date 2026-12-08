(() => {
  const { questions, subjects, schools } = pageData;
  const root = byId('quiz-question');
  const mixedMode = byId('mixed-mode');
  const wrongMode = byId('wrong-mode');
  const subject = byId('quiz-subject');
  const school = byId('quiz-school');
  const must = byId('quiz-must');
  const overview = byId('wrong-overview');
  const query = new URLSearchParams(location.search);
  let reviewing = query.get('mode') === 'wrong';
  let queue = [];
  let current;

  subject.append(new Option('全部科目', ''));
  school.append(new Option('全部學校', ''), new Option('我的學校', 'targets'));
  for (const [id, name] of Object.entries(subjects)) subject.append(new Option(name, id));
  for (const [id, name] of Object.entries(schools)) school.append(new Option(name, id));

  function eligible(question) {
    return (!subject.value || subject.value === question.subject)
      && (school.value === 'targets' ? HC.selectedSchools().includes(question.school)
        : !school.value || school.value === question.school)
      && (!must.checked || question.tier === 'must');
  }

  function refill() {
    queue = questions.filter(question => eligible(question) && (!reviewing || HC.review(question.id)));
    for (let i = queue.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [queue[i], queue[j]] = [queue[j], queue[i]];
    }
    if (reviewing) {
      queue.sort((a, b) => HC.review(b.id).due - HC.review(a.id).due);
    }
    if (queue.length > 1 && queue.at(-1).id === current?.id
        && (!reviewing || HC.isDue(queue.at(-2).id) === HC.isDue(current.id))) {
      [queue[queue.length - 2], queue[queue.length - 1]] = [queue.at(-1), queue.at(-2)];
    }
  }

  function topicLink(question) {
    const link = el('a', question.title);
    link.href = `${question.subject}.html#${question.topic}`;
    return link;
  }

  function updateStatus() {
    const wrong = questions.filter(question => HC.review(question.id));
    const due = wrong.filter(question => HC.isDue(question.id));
    byId('wrong-count').textContent = HC.wrongCount();
    mixedMode.setAttribute('aria-pressed', String(!reviewing));
    wrongMode.setAttribute('aria-pressed', String(reviewing));
    byId('quiz-status').textContent = reviewing
      ? `錯題本 · ${wrong.length} 題 · ${due.length} 題到期`
      : `符合條件 ${questions.filter(eligible).length} 題`;
    overview.hidden = !reviewing;
    overview.replaceChildren();
    if (!reviewing) return;
    for (const [id, label] of Object.entries(subjects)) {
      const matches = wrong.filter(question => question.subject === id);
      const heading = `${label} · ${matches.length} 題 · ${matches.filter(question => HC.isDue(question.id)).length} 題到期`;
      if (!matches.length) {
        overview.append(el('p', heading, 'wrong-empty small muted'));
        continue;
      }
      const group = el('details', undefined, 'reading wrong-group');
      const list = el('ul');
      group.append(el('summary', heading), list);
      for (const question of matches) {
        const item = el('li');
        const practice = el('button', '重做這題', 'btn');
        practice.type = 'button';
        practice.addEventListener('click', () => draw(true, question.id));
        item.append(topicLink(question), el('span', question.credit, 'small muted'), practice);
        list.append(item);
      }
      overview.append(group);
    }
  }

  function render(focus = false) {
    window.MathJax?.typesetClear?.([root]);
    root.replaceChildren();
    if (!current) {
      const message = reviewing && HC.wrongCount() === 0 ? '錯題本目前是空的。' : '沒有符合條件的題目。';
      root.append(el('p', message, 'info-card empty-quiz'));
      return;
    }
    const question = current;
    const card = el('article', undefined, 'quiz-box');
    card.dataset.quizId = question.id;
    const title = el('h2', question.title, 'quiz-title');
    title.tabIndex = -1;
    const subjectName = el('p', subjects[question.subject], 'muted small');
    const credit = el('p', question.credit, 'provenance');
    credit.insertAdjacentHTML('beforeend', ' · ' + question.source);
    const prompt = el('div', undefined, 'markdown');
    prompt.innerHTML = question.question;
    const answerLabel = el('label', '作答筆記（選填）', 'quiz-answer-label');
    const note = el('textarea');
    note.rows = 3;
    note.value = HC.note(question.id);
    note.addEventListener('input', () => HC.saveNote(question.id, note.value));
    answerLabel.append(note);

    const controls = el('div', undefined, 'controls-bar');
    const reveal = el('button', '查看詳解', 'btn btn-step');
    reveal.type = 'button';
    reveal.setAttribute('aria-expanded', 'false');
    reveal.setAttribute('aria-controls', 'quiz-explanation');
    const next = el('button', '下一題', 'btn');
    next.type = 'button';
    next.addEventListener('click', () => draw(true));
    const marks = el('div', undefined, 'review-actions');
    marks.hidden = true;
    HC.reviewButtons(marks, question.id);
    const explanation = el('div', undefined, 'markdown quiz-explanation lazy-math');
    explanation.id = 'quiz-explanation';
    explanation.hidden = true;

    reveal.addEventListener('click', () => {
      const open = explanation.hidden;
      explanation.hidden = marks.hidden = !open;
      reveal.setAttribute('aria-expanded', String(open));
      reveal.textContent = open ? '收合詳解' : '查看詳解';
      if (open) {
        if (explanation.classList.contains('lazy-math')) {
          explanation.innerHTML = question.solution;
          explanation.classList.remove('lazy-math');
        }
        HC.retype(explanation);
      }
    });

    controls.append(reveal, next, marks);
    card.append(subjectName, title, credit, prompt, answerLabel, controls, explanation);
    root.append(card);
    HC.retype(prompt);
    const params = new URLSearchParams({ q: question.id });
    if (reviewing) params.set('mode', 'wrong');
    HC.remember(`quiz.html?${params}`, question.title);
    if (focus) title.focus();
  }

  function draw(focus = false, id = '') {
    if (!queue.length) refill();
    const requested = id && questions.find(question => question.id === id && (!reviewing || HC.review(id)));
    current = requested || queue.pop();
    if (requested) queue = queue.filter(question => question !== requested);
    render(focus);
  }

  function refresh() {
    queue = [];
    updateStatus();
    draw();
  }
  function setMode(showWrong) {
    if (reviewing === showWrong) return;
    reviewing = showWrong;
    refresh();
  }
  mixedMode.addEventListener('click', () => setMode(false));
  wrongMode.addEventListener('click', () => setMode(true));
  byId('quiz-filters').addEventListener('change', refresh);
  document.addEventListener('schoolschange', () => {
    if (school.value === 'targets') refresh();
  });
  document.addEventListener('reviewchange', () => {
    if (reviewing) queue = [];
    updateStatus();
  });
  updateStatus();
  draw(false, query.get('q'));
})();
