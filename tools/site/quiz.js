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
  const drawn = new Set();
  const visits = [];
  let cursor = -1;
  let previous;
  let keepFamiliar = false;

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

  function wrongQuestions() {
    return questions.filter(question => HC.review(question.id))
      .sort((a, b) => HC.review(a.id).added - HC.review(b.id).added);
  }

  function reviewQueue(wrong) {
    return wrong.filter(question => eligible(question) && !drawn.has(question.id)).reverse();
  }

  function refill() {
    drawn.clear();
    if (reviewing) {
      queue = reviewQueue(wrongQuestions());
    } else {
      queue = questions.filter(eligible);
      for (let i = queue.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [queue[i], queue[j]] = [queue[j], queue[i]];
      }
    }
    if (queue.length > 1 && queue.at(-1) === visits[cursor]) {
      [queue[queue.length - 2], queue[queue.length - 1]] = [queue.at(-1), queue.at(-2)];
    }
  }

  function topicLink(question, suffix = '') {
    const link = el('a', question.title);
    link.href = `${question.subject}.html#${question.topic}${suffix}`;
    return link;
  }

  function updateStatus(wrong = wrongQuestions()) {
    byId('wrong-count').textContent = HC.wrongCount();
    mixedMode.setAttribute('aria-pressed', String(!reviewing));
    wrongMode.setAttribute('aria-pressed', String(reviewing));
    byId('quiz-status').textContent = reviewing
      ? `錯題本 · ${wrong.length} 題`
      : `符合條件 ${questions.filter(eligible).length} 題`;
    overview.hidden = !reviewing;
    byId('wrong-help').hidden = !reviewing;
    overview.replaceChildren();
    if (!reviewing) return;
    for (const [id, label] of Object.entries(subjects)) {
      const matches = wrong.filter(question => question.subject === id);
      const heading = `${label} · ${matches.length} 題`;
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
        practice.addEventListener('click', () => visit(question, true));
        item.append(topicLink(question), el('span', question.credit, 'small muted'), practice);
        list.append(item);
      }
      overview.append(group);
    }
  }

  function historyIndex(step) {
    for (let index = cursor + step; index >= 0 && index < visits.length; index += step) {
      if (!reviewing || HC.review(visits[index].id)) return index;
    }
    return -1;
  }

  function navigate(step, focus = true) {
    const index = historyIndex(step);
    if (index !== -1) {
      cursor = index;
      render(focus);
    } else if (step === 1) {
      draw(focus);
    }
  }

  function render(focus = false) {
    keepFamiliar = false;
    window.MathJax?.typesetClear?.([root]);
    root.replaceChildren();
    const question = visits[cursor];
    const params = new URLSearchParams();
    if (question) params.set('q', question.id);
    if (reviewing) params.set('mode', 'wrong');
    const href = `quiz.html${params.size ? '?' + params : ''}`;
    history.replaceState(history.state, '', href);

    previous = el('button', '上一題', 'btn');
    previous.type = 'button';
    previous.disabled = historyIndex(-1) === -1;
    previous.addEventListener('click', () => navigate(-1));
    if (!question) {
      const message = reviewing && HC.wrongCount() === 0 ? '錯題本目前是空的。' : '沒有符合條件的題目。';
      root.append(el('p', message, 'info-card empty-quiz'));
      if (!previous.disabled) root.append(previous);
      return;
    }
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
    next.addEventListener('click', () => navigate(1));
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
          if (question.hasConcept) {
            const related = el('p', '相關概念：');
            related.append(topicLink(question, '-concept'));
            explanation.append(related);
          }
          explanation.classList.remove('lazy-math');
        }
        HC.retype(explanation);
      }
    });

    controls.append(reveal, previous, next, marks);
    card.append(subjectName, title, credit, prompt, answerLabel, controls, explanation);
    root.append(card);
    HC.retype(prompt);
    HC.remember(href, question.title);
    if (focus) title.focus();
  }

  function visit(question, focus) {
    visits.splice(cursor + 1);
    visits.push(question);
    cursor = visits.length - 1;
    if (reviewing) drawn.add(question.id);
    queue = queue.filter(candidate => candidate !== question);
    render(focus);
  }

  function draw(focus = false) {
    if (!queue.length) refill();
    if (queue.length) {
      visit(queue.pop(), focus);
    } else {
      cursor = visits.length;
      render(focus);
    }
  }

  function refresh() {
    queue = [];
    visits.length = 0;
    cursor = -1;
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
  document.addEventListener('reviewchange', event => {
    const wrong = wrongQuestions();
    updateStatus(wrong);
    if (!reviewing) return;
    queue = reviewQueue(wrong);
    const current = visits[cursor];
    if (current && event.detail?.id === current.id) keepFamiliar = event.detail.correct;
    if (!current || (event.detail?.remote && !keepFamiliar && !HC.review(current.id))) {
      navigate(1, false);
    } else {
      previous.disabled = historyIndex(-1) === -1;
    }
  });
  updateStatus();
  const requested = questions.find(question => question.id === query.get('q')
    && (!reviewing || HC.review(question.id)));
  if (requested) {
    refill();
    visit(requested, false);
  } else draw();
})();
