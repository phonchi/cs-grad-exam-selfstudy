(() => {
  const school = byId('paper-school');
  const year = byId('paper-year');
  const rows = [...document.querySelectorAll('[data-paper-id]')];
  function render() {
    let visible = 0;
    let search = false;
    for (const row of rows) {
      row.hidden = Boolean((school.value && school.value !== row.dataset.school)
        || (year.value && year.value !== row.dataset.year));
      if (!row.hidden) {
        visible++;
        search ||= row.dataset.search === '1';
      }
    }
    byId('paper-count').textContent = `${visible} 份考卷`;
    const down = document.getElementById('search-down');
    if (down) down.hidden = !search;
    HC.markWide(byId('papers'));
  }
  school.addEventListener('change', render);
  year.addEventListener('change', render);
  render();
})();
