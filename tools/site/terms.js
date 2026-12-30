(() => {
  // 內文縮寫：點一下看英文全名、中文與一句說明。
  const terms = pageData.terms || {};
  const box = document.createElement('div');
  box.className = 'term-pop';
  box.id = 'term-pop';
  box.setAttribute('role', 'status');
  box.hidden = true;
  document.body.append(box);
  let owner = null;

  function close(focus) {
    if (!owner) return;
    owner.setAttribute('aria-expanded', 'false');
    owner.removeAttribute('aria-describedby');
    if (focus) owner.focus();
    owner = null;
    box.hidden = true;
  }
  function open(button) {
    close();
    const [en, zh, note] = terms[button.dataset.term];
    const head = document.createElement('p');
    const name = document.createElement('strong');
    name.textContent = zh;
    const full = document.createElement('span');
    full.lang = 'en';
    full.textContent = en;
    head.append(name, ' ', full);
    const text = document.createElement('p');
    text.textContent = note;
    box.replaceChildren(head, text);
    box.hidden = false;
    owner = button;
    button.setAttribute('aria-expanded', 'true');
    button.setAttribute('aria-describedby', box.id);
    const at = button.getBoundingClientRect();
    const room = document.documentElement.clientWidth;
    box.style.left = `${Math.max(8, Math.min(at.left, room - box.offsetWidth - 8)) + scrollX}px`;
    const above = at.bottom + box.offsetHeight + 12 > innerHeight && at.top > box.offsetHeight + 12;
    box.style.top = `${(above ? at.top - box.offsetHeight - 6 : at.bottom + 6) + scrollY}px`;
  }
  for (const button of document.querySelectorAll('button.term')) button.setAttribute('aria-expanded', 'false');
  document.addEventListener('click', event => {
    const button = event.target.closest('button.term');
    if (button) button === owner ? close() : open(button);
    else if (!box.contains(event.target)) close();
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') close(true); });
  addEventListener('resize', () => close());
})();
