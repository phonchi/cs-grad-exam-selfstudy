'use strict';

// Run with NODE_PATH=<含 playwright 的 node_modules 路徑> node tools/browser_check.js
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { existsSync, readFileSync } = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const readJSON = name => JSON.parse(readFileSync(path.join(root, name), 'utf8'));
const { slots } = readJSON('analysis/summary.json');
const subjects = readJSON('data/taxonomy.json').subjects.filter(({ id }) => slots[id]).map(({ id }) => id);
const pages = ['index', ...subjects, 'schools', 'quiz', 'sources'];
const widths = [1280, 390];
const mathPrefix = 'https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/';
const restrictedNetwork = process.env.CODEX_SANDBOX_NETWORK_DISABLED === '1';
const mathCache = path.resolve(process.env.SITE_MATHJAX_CACHE || path.join(
  os.homedir(), '.cache/selfstudy-offline/mathjax@3.2.2/package/es5',
));
const mirrorCDN = Boolean(process.env.SITE_MATHJAX_CACHE || restrictedNetwork);
const screenshots = process.env.SITE_SCREENSHOTS === '1';

async function routePages(context, base) {
  await context.route(`${base}/**`, async route => {
    const pathname = new URL(route.request().url()).pathname;
    if (pathname === '/favicon.ico') return route.fulfill({ status: 204 });
    if (pathname === '/subnet-test.html') {
      const subject = await fs.readFile(path.join(root, 'algo.html'), 'utf8');
      const panel = await fs.readFile(path.join(root, 'tools/site/subnet.html'), 'utf8');
      return route.fulfill({ body: subject.replace('</main>', `${panel}</main>`),
        contentType: 'text/html; charset=utf-8' });
    }
    const page = pathname === '/' ? 'index' : pathname.slice(1).replace(/\.html$/, '');
    if (!pages.includes(page)) return route.fulfill({ status: 404 });
    return route.fulfill({
      path: path.join(root, `${page}.html`), contentType: 'text/html; charset=utf-8',
    });
  });
}

async function setCDN(context, fallback = false) {
  if (!mirrorCDN && !fallback) return;
  await context.route('https://fonts.googleapis.com/**', route => route.fulfill({
    status: 200, contentType: 'text/css', body: '',
  }));
  await context.route(`${mathPrefix}**`, async route => {
    const relative = route.request().url().slice(mathPrefix.length);
    const localFile = !fallback && path.resolve(mathCache, relative);
    if (!localFile || !localFile.startsWith(mathCache + path.sep) || !existsSync(localFile)) {
      if (!fallback) throw new Error(`缺少與 CDN 同版的 MathJax 3.2.2 資源：${relative}`);
      return route.fulfill({
        status: 200, contentType: 'application/javascript',
        body: '',
      });
    }
    return route.fulfill({ path: localFile });
  });
}

async function checkLayout(page, label) {
  await page.waitForLoadState('load');
  const dimensions = await page.evaluate(async () => {
    await window.MathJax?.startup?.promise;
    await HC.mathQueue;
    await document.fonts.ready;
    HC.markWide();
    const viewport = document.documentElement.clientWidth;
    const overflow = [...document.querySelectorAll('body *')].filter(node =>
      node.clientWidth && node.scrollWidth > node.clientWidth + 2 &&
      node.checkVisibility({ contentVisibilityAuto: true }) &&
      !node.closest('details:not([open]) > :not(summary)') &&
      !node.classList.contains('is-wide') && !node.closest('mjx-container mjx-math, mjx-assistive-mml')
      && !node.matches('input, select, textarea'),
    ).map(node => [node.tagName, node.id, String(node.className), node.scrollWidth, node.clientWidth]).slice(0, 20);
    return { viewport, html: document.documentElement.scrollWidth, body: document.body.scrollWidth, overflow };
  });
  assert.ok(dimensions.html <= dimensions.viewport && dimensions.body <= dimensions.viewport,
    `${label} 水平溢出：${JSON.stringify(dimensions)}`);
  assert.deepEqual(dimensions.overflow, [], `${label} 含未受控的水平溢出`);
}

async function checkMath(container) {
  await container.locator('mjx-container').first().waitFor({ state: 'visible' });
  assert.equal(await container.locator('mjx-merror').count(), 0, '發現 MathJax 公式錯誤');
  await container.locator('mjx-container').first().evaluate(node => {
    if (node.getBoundingClientRect().height < 5) throw new Error('公式未產生可見字形');
  });
}

async function capture(page, name, width) {
  if (!screenshots) return;
  const directory = path.join(root, 'work/v2/sol/screenshots');
  await fs.mkdir(directory, { recursive: true });
  await page.screenshot({ path: path.join(directory, `${name}-${width}.png`), timeout: 10000 });
}

const fixedTime = new Date('2026-12-08T04:00:00Z');
const day = 86400000;

async function checkIndex(page, base, width) {
  assert.equal(await page.locator('#days-left').textContent(), '55');
  assert.equal(await page.locator('#today-topics li').count(), 3);
  const checkbox = page.locator('#sprint-weeks input').first();
  await checkbox.focus();
  assert.notEqual(await checkbox.evaluate(node => getComputedStyle(node).outlineStyle), 'none');
  await page.keyboard.press('Space');
  assert.equal(await checkbox.isChecked(), true);
  assert.match(await page.locator('#sprint-status').textContent(), /已完成 1／/);
  await page.reload();
  assert.equal(await checkbox.isChecked(), true, '重載後衝刺勾選遺失');
  assert.ok(await page.locator('#sprint-weeks a[href^="co.html"]').count());
  await page.clock.setFixedTime(new Date('2026-12-15T04:00:00Z'));
  await page.reload();
  assert.match(await page.locator('#sprint-weeks .dates').textContent(), /第 2 週/);
  await page.clock.setFixedTime(new Date('2027-01-31T16:00:00Z'));
  await page.reload();
  assert.equal(await page.locator('#days-left').textContent(), '0');
  assert.match(await page.locator('#sprint-status').textContent(), /已到衝刺終點/);
  await page.clock.setFixedTime(fixedTime);
  await page.goto(`${base}/schools.html`);
  const firstCell = page.locator('#overview-heatmap tbody .heat').first();
  const data = await page.locator('#page-data').evaluate(node => JSON.parse(node.textContent));
  for (const period of ['recent', 'early', 'all']) {
    await page.locator('#year-filter').selectOption(period);
    assert.equal(await firstCell.textContent(), String(data.heatmap[period][0][0]));
    assert.match(await page.locator('#heat-status').textContent(), new RegExp(data.periods[period].join('–')));
  }
  await page.goto(`${base}/sources.html`);
  await page.locator('#paper-school').selectOption('nccu');
  await page.locator('#paper-year').selectOption('115');
  const rows = page.locator('[data-paper-id]:visible');
  assert.ok(await rows.count());
  assert.equal(await rows.count(), await rows.and(page.locator('[data-school=nccu][data-year="115"]')).count());
  await checkLayout(page, `考古題篩選 ${width}`);
}

async function checkSchoolsAndTopics(page, base, width) {
  await page.goto(`${base}/index.html`);
  const ranked = page.locator('#top-topics [data-topic-id]');
  const order = () => ranked.evaluateAll(nodes => nodes.map(node => node.dataset.topicId));
  const all = await order();
  await page.locator('#school-picker summary').click();
  await page.locator('#school-picker').getByLabel('政大').check();
  assert.notDeepEqual(await order(), all, '首頁前 20 必考應重算');
  assert.equal(await page.locator('[data-nav-subject=co]').evaluate(node => node.classList.contains('no-exam')), true);
  await page.goto(`${base}/ds.html`);
  assert.deepEqual(await page.evaluate(() => JSON.parse(localStorage.getItem('cs-grad-exam:schools'))), ['nccu']);
  const cards = page.locator('.topic');
  assert.equal(await cards.first().getAttribute('id'), 'ds.tree.heap');
  const card = page.locator('[id="ds.sort.compare"]');
  assert.equal(await card.locator('.selected-hits').textContent(), '所選學校命中 5/10');
  await card.locator(':scope > summary').click();
  const tabs = card.getByRole('tab');
  await tabs.first().focus();
  await page.keyboard.press('ArrowRight');
  assert.equal(await card.getByRole('tab', { name: '概念' }).getAttribute('aria-selected'), 'true');
  await checkMath(card.locator('[id="ds.sort.compare-concept"]'));
  await page.keyboard.press('ArrowRight');
  const history = card.getByRole('tabpanel', { name: '歷年怎麼考' });
  const rows = history.locator('.history-results li');
  assert.ok(await rows.count());
  assert.ok((await rows.locator('.provenance').allTextContents()).every(text => text.startsWith('政大')));
  await history.getByLabel('學校').selectOption('');
  assert.equal(await rows.count(), 8);
  await history.getByRole('button', { name: '顯示全部' }).click();
  assert.ok(await rows.count() > 8);
  await history.getByLabel('學年').selectOption('115');
  assert.ok((await rows.locator('.provenance').allTextContents()).every(text => text.includes('115 學年')));
  await history.getByLabel('學校').selectOption('ntu');
  assert.ok(await rows.count());
  assert.ok((await rows.locator('.provenance').allTextContents()).every(text => text.startsWith('臺大')));
  await tabs.nth(2).focus();
  await page.keyboard.press('End');
  assert.equal(await card.getByRole('tab', { name: '代表題' }).getAttribute('aria-selected'), 'true');
  await page.keyboard.press('Home');
  assert.equal(await tabs.first().getAttribute('aria-selected'), 'true');
  await page.locator('#topic-search').fill('比較式排序');
  const visible = page.locator('.topic:visible .topic-name');
  assert.ok(await visible.count());
  assert.ok((await visible.allTextContents()).every(name => name.includes('比較式排序')));
  await checkLayout(page, `搜尋與展開考點 ${width}`);
  await capture(page, 'topic', width);
  await page.goto(`${base}/co.html`);
  assert.equal(await page.locator('#subject-unavailable').isVisible(), true);
  await page.locator('#school-picker summary').click();
  await page.locator('#schools-reset').click();
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#subject-unavailable').isVisible(), false);
  await page.goto(`${base}/index.html`);
  assert.equal(await page.locator('#resume-study').getAttribute('href'), 'ds.html#ds.sort.compare');
}


async function checkReview(page, base, width) {
  const id = 'ds.sort.compare-1';
  const migrated = 'ds.sort.compare-2';
  await page.evaluate(id => localStorage.setItem('cs-grad-exam:wrong-v1', JSON.stringify([id])), migrated);
  await page.goto(`${base}/ds.html#q-${id}`);
  const article = page.locator(`[id="q-${id}"]`);
  const details = article.locator('details.solution');
  assert.equal(await details.evaluate(node => node.open), false);
  await checkMath(article.locator('.exercise-question'));
  await details.locator('summary').focus();
  await page.keyboard.press('Enter');
  assert.equal(await details.evaluate(node => node.open), true);
  assert.match(await details.locator('h4').last().textContent(), /常見錯誤/);
  await checkMath(details);
  await checkLayout(page, `展開詳解 ${width}`);
  await capture(page, 'solution', width);

  const state = () => page.evaluate(() => JSON.parse(localStorage.getItem('cs-grad-exam:review-v2')));
  assert.equal((await state())[migrated].due, +fixedTime);
  await article.getByRole('button', { name: '答錯' }).click();
  assert.deepEqual((await state())[id], { streak: 0, due: +fixedTime + day });

  const quiz = `${base}/quiz.html?mode=wrong`;
  await page.goto(quiz);
  assert.match(await page.locator('#quiz-status').textContent(), /2 題 · 1 題到期/);
  assert.equal(await page.locator('.quiz-box').getAttribute('data-quiz-id'), migrated);
  assert.equal(await page.locator('#wrong-overview a').first().getAttribute('href'), 'ds.html#ds.sort.compare');

  await page.clock.setFixedTime(new Date(+fixedTime + day));
  await page.goto(`${quiz}&q=${id}`);
  assert.match(await page.locator('#quiz-status').textContent(), /2 題 · 2 題到期/);
  await page.getByLabel('作答筆記').fill('先寫出推導');
  const reveal = page.getByRole('button', { name: '查看詳解' });
  await reveal.click();
  await page.getByRole('button', { name: '已熟' }).click();
  assert.deepEqual((await state())[id], { streak: 1, due: +fixedTime + 4 * day });
  await page.reload();
  assert.equal(await page.getByLabel('作答筆記').inputValue(), '先寫出推導');

  await page.clock.setFixedTime(new Date(+fixedTime + 4 * day));
  await page.goto(`${base}/ds.html#q-${id}`);
  await article.getByRole('button', { name: '已熟' }).click();
  assert.deepEqual((await state())[id], { streak: 2, due: +fixedTime + 11 * day });
  await page.clock.setFixedTime(new Date(+fixedTime + 11 * day));
  await page.goto(`${quiz}&q=${id}`);
  await reveal.click();
  await page.getByRole('button', { name: '已熟' }).click();
  assert.equal((await state())[id], undefined);
  assert.equal(await page.locator('#wrong-count').textContent(), '1');
  const filter = page.locator('#quiz-filters');
  await page.getByRole('button', { name: '跨科混題' }).click();
  await filter.getByLabel('科目').selectOption('ds');
  await filter.getByLabel('學校').selectOption('nchu');
  await filter.getByLabel('只看必考考點').check();
  const filteredId = await page.locator('.quiz-box').getAttribute('data-quiz-id');
  const filtered = await page.locator('#page-data').evaluate((node, id) =>
    JSON.parse(node.textContent).questions.find(question => question.id === id), filteredId);
  assert.deepEqual([filtered.subject, filtered.school, filtered.tier], ['ds', 'nchu', 'must']);
  await checkLayout(page, `自測錯題與篩選 ${width}`);
  await capture(page, 'quiz-review', width);
  await page.clock.setFixedTime(fixedTime);
}

async function checkScheduler(page, base, width) {
  await page.goto(`${base}/os.html#scheduler`);
  const panel = page.locator('#scheduler');
  const policy = panel.getByLabel('演算法');
  const calculate = panel.getByRole('button', { name: '計算排程' });
  const metrics = panel.locator('[data-waiting]');
  const segmentText = () => panel.locator('.timeline-list li').allTextContents();
  const cases = [
    ['FCFS', 10 / 3, 19 / 3, ['0–5 P1', '5–8 P2', '8–9 P3']],
    ['SJF', 8 / 3, 17 / 3, ['0–5 P1', '5–6 P3', '6–9 P2']],
    ['SRTF', 5 / 3, 14 / 3, ['0–1 P1', '1–2 P2', '2–3 P3', '3–5 P2', '5–9 P1']],
    ['RR', 10 / 3, 19 / 3, ['0–2 P1', '2–4 P2', '4–5 P3', '5–7 P1', '7–8 P2', '8–9 P1']],
    ['Priority', 10 / 3, 19 / 3, ['0–5 P1', '5–8 P2', '8–9 P3']],
  ];
  for (const [name, waiting, turnaround, segments] of cases) {
    await policy.selectOption(name);
    await calculate.click();
    assert.equal(Number(await metrics.getAttribute('data-waiting')), waiting, name);
    assert.equal(Number(await metrics.getAttribute('data-turnaround')), turnaround, name);
    assert.deepEqual(await segmentText(), segments, name);
  }
  await panel.getByLabel('Priority 模式').selectOption('preemptive');
  await calculate.click();
  assert.equal(Number(await metrics.getAttribute('data-waiting')), 3);
  assert.equal(Number(await metrics.getAttribute('data-turnaround')), 6);
  assert.deepEqual(await segmentText(), ['0–1 P1', '1–4 P2', '4–8 P1', '8–9 P3']);
  await checkLayout(page, `排程結果 ${width}`);
  await capture(page, 'scheduler', width);
  await panel.getByLabel('行程清單').fill('Z 3 1');
  await calculate.click();
  assert.deepEqual(await segmentText(), ['0–3 閒置', '3–4 Z']);
  await panel.getByLabel('行程清單').fill('Z 0');
  await calculate.click();
  assert.match(await panel.getByRole('alert').textContent(), /行程格式有誤/);
}

async function checkReplacement(page, base, width) {
  await page.goto(`${base}/os.html#replacement`);
  const panel = page.locator('#replacement');
  const policy = panel.getByLabel('置換策略');
  const calculate = panel.getByRole('button', { name: '模擬置換' });
  for (const [name, faults] of [['FIFO', 10], ['LRU', 9], ['OPT', 7]]) {
    await policy.selectOption(name);
    await calculate.click();
    assert.equal(Number(await panel.locator('[data-faults]').getAttribute('data-faults')), faults, name);
  }
  const step = panel.locator('.replacement-step');
  assert.match(await step.textContent(), /第 1／13 步 · 存取 7 · 缺頁/);
  const next = panel.getByRole('button', { name: '下一步' });
  const previous = panel.getByRole('button', { name: '上一步' });
  assert.equal(await previous.isDisabled(), true);
  for (let i = 0; i < 4; i++) await next.click();
  assert.match(await step.textContent(), /第 5／13 步 · 存取 0 · 命中/);
  await previous.click();
  assert.match(await step.textContent(), /第 4／13 步 · 存取 2 · 缺頁 · 淘汰 7/);
  assert.deepEqual(await panel.locator('.frame-list li').allTextContents(), ['2', '0', '1']);
  await checkLayout(page, `頁面置換結果 ${width}`);
  await capture(page, 'replacement', width);
}

async function checkCache(page, base, width) {
  await page.goto(`${base}/co.html#cache`);
  const panel = page.locator('#cache');
  const calculate = panel.getByRole('button', { name: '計算快取命中' });
  const metrics = panel.locator('[data-hits]');
  const bits = async row => (await panel.locator('.cache-table tbody tr').nth(row).locator('td').allTextContents()).slice(2, 5);
  assert.equal(Number(await metrics.getAttribute('data-hits')), 1);
  assert.equal(Number(await metrics.getAttribute('data-misses')), 5);
  assert.deepEqual(await bits(1), ['0000', '00', '01']);
  assert.deepEqual(await bits(2), ['0001', '00', '00']);
  await panel.getByLabel('映射方式').selectOption('set');
  await calculate.click();
  assert.equal(Number(await metrics.getAttribute('data-hits')), 2);
  assert.equal(Number(await metrics.getAttribute('data-misses')), 4);
  assert.deepEqual(await bits(2), ['00010', '0', '00']);
  assert.match(await panel.locator('.cache-table tbody tr').nth(4).textContent(), /淘汰 tag 00010/);
  await checkLayout(page, `快取結果 ${width}`);
  await capture(page, 'cache', width);
  await panel.getByLabel('區塊大小').fill('32');
  await calculate.click();
  assert.match(await panel.getByRole('alert').textContent(), /集合數須為/);
}

async function checkNewSimulators(page, base, width) {
  async function open(url, id, label, guess) {
    await page.goto(`${base}/${url}`);
    const panel = page.locator(`#${id}`);
    assert.equal(await panel.locator('.sim-results > *').count(), 0);
    await panel.getByLabel(label).fill(guess);
    await panel.locator('button[type=submit]').click();
    return panel;
  }

  const pipeline = await open('co.html#pipeline', 'pipeline', '先猜總週期數', '11');
  const pipelineNext = pipeline.getByRole('button', { name: '下一步' });
  for (let i = 0; i < 3; i++) await pipelineNext.click();
  const pipelineMetric = pipeline.locator('[data-stalls]');
  assert.equal(await pipelineMetric.getAttribute('data-cycles'), '11');
  assert.equal(await pipelineMetric.getAttribute('data-data-stalls'), '2');
  assert.equal(await pipelineMetric.getAttribute('data-branch-stalls'), '1');
  assert.deepEqual((await pipeline.locator('tbody tr').nth(1).locator('td').allTextContents()).filter(Boolean).slice(1),
    ['IF', 'ID*', 'ID', 'EX', 'MEM', 'WB']);
  await checkLayout(page, `管線時序 ${width}`);
  await capture(page, 'pipeline', width);
  await pipeline.getByLabel('Forwarding').selectOption('no');
  await pipeline.getByLabel('先猜總週期數').fill('13');
  await pipeline.locator('button[type=submit]').click();
  for (let i = 0; i < 3; i++) await pipelineNext.click();
  assert.equal(await pipelineMetric.getAttribute('data-cycles'), '13');
  assert.equal(await pipelineMetric.getAttribute('data-stalls'), '5');

  const paging = await open('os.html#paging', 'paging', '先猜實體位址', '7620');
  assert.equal(await paging.locator('[data-page]').getAttribute('data-page'), '2');
  assert.equal(await paging.locator('[data-offset]').getAttribute('data-offset'), '452');
  const pagingNext = paging.getByRole('button', { name: '下一步' });
  await pagingNext.click();
  assert.equal(await paging.locator('[data-physical]').getAttribute('data-physical'), '7620');
  await pagingNext.click();
  assert.equal(await paging.locator('[data-eat]').getAttribute('data-eat'), '130');
  await checkLayout(page, `分頁與 EAT ${width}`);

  const graph = await open('algo.html#dijkstra', 'dijkstra', '先猜最短距離', '4');
  const graphNext = graph.getByRole('button', { name: '下一步' });
  for (const vertex of ['A', 'C', 'B', 'D']) {
    await graphNext.click();
    assert.equal(await graph.locator('[data-vertex]').getAttribute('data-vertex'), vertex);
  }
  assert.equal(await graph.locator('[data-distance]').getAttribute('data-distance'), '4');
  assert.deepEqual(await graph.locator('tbody tr').nth(3).locator('td').allTextContents(), ['D', '4', '是']);
  await checkLayout(page, `Dijkstra ${width}`);

  const subnetURL = pages.includes('net') ? 'net.html#subnet' : 'subnet-test.html#subnet';
  const subnet = await open(subnetURL, 'subnet', '先猜新前綴長度', '26');
  assert.equal(await subnet.locator('[data-mask]').getAttribute('data-mask'), '255.255.255.192');
  await subnet.getByRole('button', { name: '下一步' }).click();
  assert.deepEqual(await subnet.locator('tbody tr').nth(1).locator('td').allTextContents(),
    ['2', '192.168.1.64/26', '192.168.1.127', '192.168.1.65–192.168.1.126']);
  await checkLayout(page, `子網切割 ${width}`);
}

function listenForErrors(page, errors) {
  page.on('pageerror', error => errors.push(`${page.url()} · ${error.message}`));
  page.on('console', message => {
    if (message.type() === 'error') errors.push(`${page.url()} · ${message.text()}`);
  });
}

async function checkViewport(browser, base, width) {
  const context = await browser.newContext({ viewport: { width, height: width === 390 ? 844 : 820 } });
  try {
    await routePages(context, base);
    await setCDN(context);
    const page = await context.newPage();
    page.setDefaultTimeout(10000);
    await page.clock.setFixedTime(new Date('2026-12-08T04:00:00Z'));
    const errors = [];
    listenForErrors(page, errors);
    for (const name of pages) {
      const response = await page.goto(`${base}/${name}.html`);
      assert.equal(response.status(), 200);
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() => Boolean(window.MathJax?.typesetPromise));
      await checkLayout(page, `${name}.html ${width}`);
      assert.deepEqual(errors, [], `${name}.html ${width} console errors`);
      await capture(page, name, width);
      console.log(`  ${name}.html ${width}px：載入、console、寬度通過`);
    }
    await page.goto(base);
    await checkIndex(page, base, width);
    await checkSchoolsAndTopics(page, base, width);
    await checkReview(page, base, width);
    await checkScheduler(page, base, width);
    await checkReplacement(page, base, width);
    await checkCache(page, base, width);
    await checkNewSimulators(page, base, width);
    assert.deepEqual(errors, [], `${width}px 操作時出現 console errors`);
    console.log(`  ${width}px 互動通過：衝刺、個人化、歷年索引、鍵盤分頁、錯題間隔、MathJax、七個模擬器`);
  } finally {
    await context.close();
  }
}

async function main() {
  if (mirrorCDN) {
    assert.ok(existsSync(path.join(mathCache, 'tex-chtml.js')), `找不到 MathJax 3.2.2：${mathCache}`);
    console.log('以本機同版 MathJax 3.2.2 回應 CDN 請求，Google Fonts 採後備字型。');
  }
  const base = 'http://p6.test';
  const browser = await chromium.launch();
  try {
    for (const width of widths) await checkViewport(browser, base, width);
    const offline = await browser.newContext({ viewport: { width: 390, height: 844 } });
    try {
      await routePages(offline, base);
      await setCDN(offline, true);
      const page = await offline.newPage();
      const errors = [];
      listenForErrors(page, errors);
      await page.goto(`${base}/ds.html#q-ds.sort.compare-1`);
      const prompt = page.locator('[id="q-ds.sort.compare-1"] .exercise-question');
      assert.match(await prompt.textContent(), /給定整數陣列.*\$/);
      await prompt.waitFor({ state: 'visible' });
      assert.equal(await page.locator('mjx-container').count(), 0);
      await checkLayout(page, 'CDN 無資源時');
      assert.deepEqual(errors, []);
      console.log('CDN 無資源時的題目、原始公式與手機版面通過。');
    } finally {
      await offline.close();
    }
    console.log(`瀏覽器驗收通過：${pages.length} 頁 × 2 寬度。`);
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
