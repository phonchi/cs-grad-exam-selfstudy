(() => {
  for (const trace of document.querySelectorAll('.concept-trace')) {
    const controls = trace.querySelector('.trace-controls');
    const previous = controls.querySelector('[data-trace-previous]');
    const next = controls.querySelector('[data-trace-next]');
    const status = trace.querySelector('.trace-status');
    const steps = [...trace.querySelectorAll('.trace-step')];
    let current = 0;

    function show(index) {
      if (index < 0 || index >= steps.length) return;
      steps[current].hidden = true;
      current = index;
      steps[current].hidden = false;
      const description = steps[current].querySelector('.trace-description').textContent;
      status.textContent = `第 ${current + 1}／${steps.length} 步。${description}`;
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
