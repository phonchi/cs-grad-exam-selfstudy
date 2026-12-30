(() => {
  // 可點的圖：聚焦某一格與相鄰的格子，並顯示它的說明；沒有 JavaScript 時整張圖照樣看得到。
  for (const figure of document.querySelectorAll('.fx')) {
    const source = figure.querySelector('script.tips');
    if (!source) continue;
    const tips = JSON.parse(source.textContent);
    const detail = figure.querySelector('.detail');
    const hint = detail.innerHTML;
    const parts = [...figure.querySelectorAll('[data-k]')];
    const buttons = [...figure.querySelectorAll('[data-pick]')];
    let current = '';
    detail.hidden = false;
    const pick = key => {
      current = current === key ? '' : key;
      figure.classList.toggle('focus', Boolean(current));
      const near = new Set([current]);
      for (const part of parts) {
        const keys = part.dataset.k.split(' ');
        if (keys.includes(current)) keys.forEach(k => near.add(k));
      }
      for (const part of parts) {
        const keys = part.dataset.k.split(' ');
        part.classList.toggle('on', keys.length > 1 ? keys.includes(current) : near.has(keys[0]));
      }
      for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.pick === current));
      detail.innerHTML = current ? tips[current] : hint;
    };
    for (const button of buttons) {
      button.addEventListener('click', () => pick(button.dataset.pick));
      button.addEventListener('keydown', event => {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        pick(button.dataset.pick);
      });
    }
  }
  for (const trace of document.querySelectorAll('.concept-trace')) {
    const controls = trace.querySelector('.trace-controls');
    const previous = controls.querySelector('[data-trace-previous]');
    const next = controls.querySelector('[data-trace-next]');
    const status = trace.querySelector('.trace-status');
    const steps = [...trace.querySelectorAll('.trace-step')];
    const dots = [...trace.querySelectorAll('.trace-dots li')];
    let current = 0;

    function show(index) {
      if (index < 0 || index >= steps.length) return;
      steps[current].hidden = true;
      current = index;
      steps[current].hidden = false;
      const description = steps[current].querySelector('.trace-description').textContent;
      status.textContent = `第 ${current + 1}／${steps.length} 步。${description}`;
      dots.forEach((dot, i) => { dot.className = i < index ? 'done' : i === index ? 'now' : ''; });
      previous.setAttribute('aria-disabled', String(current === 0));
      next.setAttribute('aria-disabled', String(current === steps.length - 1));
    }

    for (const step of steps) step.hidden = true;
    trace.classList.add('is-stepped');
    show(0);
    controls.hidden = status.hidden = false;
    previous.addEventListener('click', () => show(current - 1));
    next.addEventListener('click', () => show(current + 1));
    controls.querySelector('[data-trace-reset]').addEventListener('click', () => show(0));
  }
})();
