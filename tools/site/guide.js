(() => {
  // 攻略頁：建議攻略順序的過關勾選（進度只存在本機）。
  const boxes = [...document.querySelectorAll('[data-guide-key]')];
  if (!boxes.length) return;
  const key = 'cs-grad-exam:guide-v1';
  const done = HC.saved(key);
  const counter = document.querySelector('[data-guide-count]');
  const cta = document.querySelector('[data-guide-cta]');
  const mini = document.querySelector('[data-guide-mini]');
  const bossHere = !!byId('boss');
  let warned = false;

  function render() {
    let lit = 0;
    for (const box of boxes) {
      box.checked = done.has(box.dataset.guideKey);
      const card = box.closest('.stop-card');
      const stop = document.querySelector(`.metro-stop[data-stop="${card.dataset.stop}"]`);
      card.classList.toggle('is-done', box.checked);
      stop?.classList.toggle('is-done', box.checked);
      if (box.checked) lit += 1;
    }
    if (counter) counter.textContent = lit;
    const next = boxes.find(box => !box.checked);
    if (!cta) return;
    if (!next) {
      cta.textContent = bossHere ? '全部完成！去挑戰 Boss →' : '全部完成！再複習一輪 ↺';
      cta.href = bossHere ? '#boss' : '#route';
    } else if (lit) {
      const card = next.closest('.stop-card');
      cta.textContent = `接著練：第 ${card.dataset.stop} 步 →`;
      cta.href = `#${card.id}`;
    } else {
      cta.textContent = '出發，開始主線 ↓';
      cta.href = '#route';
    }
    if (mini) {
      mini.hidden = !lit;
      mini.textContent = `已完成 ${lit}／${boxes.length} 步`;
    }
  }

  for (const box of boxes) {
    box.addEventListener('change', () => {
      if (box.checked) done.add(box.dataset.guideKey);
      else done.delete(box.dataset.guideKey);
      if (!HC.save(key, done) && !warned) {
        warned = true;
        const tip = document.querySelector('.metro-tip');
        if (tip) tip.textContent = '這個瀏覽器不能存進度，這次先在本頁打勾。';
      }
      render();
    });
  }
  render();
})();
