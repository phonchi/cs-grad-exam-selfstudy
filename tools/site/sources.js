(() => {
  const school = byId('paper-school');
  const year = byId('paper-year');
  const rows = [...document.querySelectorAll('[data-paper-id]')];
  function render() {
    let visible = 0;
    for (const row of rows) {
      row.hidden = Boolean((school.value && school.value !== row.dataset.school)
        || (year.value && year.value !== row.dataset.year));
      if (!row.hidden) visible++;
    }
    byId('paper-count').textContent = `${visible} 份考卷`;
    HC.markWide(byId('papers'));
  }
  school.addEventListener('change', render);
  year.addEventListener('change', render);
  render();
})();
