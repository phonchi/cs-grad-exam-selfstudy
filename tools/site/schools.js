(() => {
  const filter = byId('year-filter');
  const cells = [...byId('overview-heatmap').querySelectorAll('tbody .heat')];
  filter.addEventListener('change', () => {
    const period = filter.value;
    const [start, end] = pageData.periods[period];
    pageData.heatmap[period].flat().forEach((count, i) => {
      cells[i].textContent = count;
      cells[i].dataset.level = Math.round(count / (end - start + 1) * 5);
      cells[i].title = `${Math.round(count / (end - start + 1) * 100)}%`;
    });
    byId('heat-status').textContent = `目前顯示 ${start}–${end} 學年`;
  });
})();
