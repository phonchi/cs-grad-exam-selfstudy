(() => {
  const questions = pageData.questions;
  const key = 'cs-grad-exam:wrong-v1';
  const saved = HC.saved(key);
  const wrong = new Set(questions.filter(question => saved.has(question.id)).map(question => question.id));
  const root = byId('quiz-question');
  const mixedMode = byId('mixed-mode');
  const wrongMode = byId('wrong-mode');
  const status = byId('quiz-status');
  let review = false;
  let queue = [];
  let current;

  function refill() {
    queue = questions.filter(question => !review || wrong.has(question.id));
    for (let i = queue.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [queue[i], queue[j]] = [queue[j], queue[i]];
    }
    if (queue.length > 1 && queue.at(-1).id === current?.id) {
      [queue[0], queue[queue.length - 1]] = [queue.at(-1), queue[0]];
    }
  }

  function updateStatus(stored = true) {
    byId('wrong-count').textContent = wrong.size;
    status.textContent = review ? `錯題本 · ${wrong.size} 題` : `跨科抽題 · ${questions.length} 題`;
    if (!stored) status.textContent += '・此瀏覽器目前無法保存錯題';
  }

  function render(focus = false) {
    window.MathJax?.typesetClear?.([root]);
    root.replaceChildren();
    if (!current) {
      root.append(el('p', '錯題本目前是空的。跨科練習時，核對詳解後可標記答錯。', 'info-card empty-quiz'));
      return;
    }
    const card = el('article', undefined, 'quiz-box');
    card.dataset.quizId = current.id;
    const title = el('h2', current.title, 'quiz-title');
    title.tabIndex = -1;
    const subject = el('p', pageData.subjects[current.subject], 'muted small');
    const credit = el('p', current.credit, 'provenance');
    credit.insertAdjacentHTML('beforeend', ' · ' + current.source);
    const prompt = el('div', undefined, 'markdown');
    prompt.innerHTML = current.question;
    const answerLabel = el('label', '作答筆記（選填）', 'quiz-answer-label');
    const note = el('textarea');
    note.rows = 3;
    answerLabel.append(note);

    const controls = el('div', undefined, 'controls-bar');
    const reveal = el('button', '查看詳解', 'btn btn-step');
    reveal.type = 'button';
    reveal.setAttribute('aria-expanded', 'false');
    reveal.setAttribute('aria-controls', 'quiz-explanation');
    const next = el('button', '下一題', 'btn');
    next.type = 'button';
    next.addEventListener('click', () => draw(true));
    const marked = el('input');
    marked.type = 'checkbox';
    marked.checked = wrong.has(current.id);
    const label = el('label', '答錯');
    label.prepend(marked);
    label.hidden = true;
    const explanation = el('div', undefined, 'markdown quiz-explanation lazy-math');
    explanation.id = 'quiz-explanation';
    explanation.hidden = true;

    reveal.addEventListener('click', () => {
      const open = explanation.hidden;
      explanation.hidden = !open;
      label.hidden = !open;
      reveal.setAttribute('aria-expanded', String(open));
      reveal.textContent = open ? '收合詳解' : '查看詳解';
      if (open && explanation.classList.contains('lazy-math')) {
        explanation.innerHTML = current.solution;
        explanation.classList.remove('lazy-math');
        HC.retype(explanation);
      }
    });
    marked.addEventListener('change', () => {
      if (marked.checked) wrong.add(current.id);
      else wrong.delete(current.id);
      updateStatus(HC.save(key, wrong));
    });

    controls.append(reveal, label, next);
    card.append(subject, title, credit, prompt, answerLabel, controls, explanation);
    root.append(card);
    HC.retype(prompt);
    if (focus) title.focus();
  }

  function draw(focus = false) {
    if (!queue.length) refill();
    current = queue.pop();
    render(focus);
  }

  function setMode(showWrong) {
    if (review === showWrong) return;
    review = showWrong;
    mixedMode.setAttribute('aria-pressed', String(!review));
    wrongMode.setAttribute('aria-pressed', String(review));
    queue = [];
    updateStatus();
    draw();
  }

  mixedMode.addEventListener('click', () => setMode(false));
  wrongMode.addEventListener('click', () => setMode(true));
  updateStatus();
  draw();
})();
