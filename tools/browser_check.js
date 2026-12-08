'use strict';

// Run with NODE_PATH=<含 playwright 的 node_modules 路徑> node tools/browser_check.js
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { existsSync } = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const pages = ['index', 'ds', 'algo', 'co', 'os', 'dm', 'la', 'schools', 'quiz', 'sources'];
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
  const dimensions = await page.evaluate(() => ({
    viewport: document.documentElement.clientWidth,
    html: document.documentElement.scrollWidth,
    body: document.body.scrollWidth,
  }));
  if (dimensions.html > dimensions.viewport || dimensions.body > dimensions.viewport) {
    console.error(await page.evaluate(() => [...document.querySelectorAll('body *')].filter(node => {
      const rect = node.getBoundingClientRect();
      if (rect.right <= document.documentElement.clientWidth + 1) return false;
      for (let ancestor = node.parentElement; ancestor; ancestor = ancestor.parentElement) {
        if (getComputedStyle(ancestor).overflowX !== 'visible') return false;
      }
      return true;
    }).slice(0, 20).map(node => [node.tagName, String(node.className), node.getBoundingClientRect().right])));
  }
  assert.ok(dimensions.html <= dimensions.viewport && dimensions.body <= dimensions.viewport,
    `${label} 水平溢出：${JSON.stringify(dimensions)}`);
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
  const directory = path.join(root, 'work/site_sol/screenshots');
  await fs.mkdir(directory, { recursive: true });
  await page.screenshot({ path: path.join(directory, `${name}-${width}.png`), timeout: 10000 });
}

async function checkIndex(page) {
  const firstCell = page.locator('#overview-heatmap tbody .heat').first();
  const data = await page.locator('#page-data').evaluate(node => JSON.parse(node.textContent));
  for (const period of ['recent', 'early', 'all']) {
    await page.locator('#year-filter').selectOption(period);
    assert.equal(await firstCell.textContent(), String(data.heatmap[period][0][0]));
    assert.match(await page.locator('#heat-status').textContent(), new RegExp(data.periods[period].join('–')));
  }
  assert.equal(await page.locator('#sprint-weeks article').count(), 8);
  assert.match(await page.locator('#sprint-status').textContent(), /還有 55 天/);
  const checkbox = page.locator('#sprint-weeks input[type="checkbox"]').first();
  await checkbox.focus();
  assert.notEqual(await checkbox.evaluate(node => getComputedStyle(node).outlineStyle), 'none');
  await page.keyboard.press('Space');
  assert.equal(await checkbox.isChecked(), true);
  assert.match(await page.locator('#sprint-status').textContent(), /已完成 1／/);
  await page.reload();
  assert.equal(await checkbox.isChecked(), true, '重載後衝刺勾選遺失');
  await page.clock.setFixedTime(new Date('2027-01-31T16:00:00Z'));
  await page.reload();
  assert.equal(await page.locator('#sprint-weeks article').count(), 0);
  assert.match(await page.locator('#sprint-status').textContent(), /已到衝刺終點/);
  await page.clock.setFixedTime(new Date('2026-12-08T04:00:00Z'));
  await page.reload();
}

async function checkSolution(page, base) {
  const url = `${base}/ds.html#q-ds.sort.compare-1`;
  await page.goto(url);
  const article = page.locator('#q-ds\\.sort\\.compare-1');
  const details = article.locator('details.solution');
  assert.equal(await details.evaluate(node => node.open), false);
  await checkMath(article.locator('.exercise-question'));
  const summary = details.locator('summary');
  await summary.focus();
  await page.keyboard.press('Enter');
  assert.equal(await details.evaluate(node => node.open), true);
  assert.match(await details.locator('h4').last().textContent(), /常見錯誤/);
  await checkMath(details);
  assert.equal(await page.locator('mjx-merror').count(), 0);
}

async function checkQuiz(page) {
  const card = page.locator('.quiz-box');
  const id = await card.getAttribute('data-quiz-id');
  assert.equal(await page.locator('#quiz-explanation').isVisible(), false);
  await page.getByLabel('作答筆記').fill('先寫出推導');
  await page.getByRole('button', { name: '查看詳解' }).click();
  assert.equal(await page.locator('#quiz-explanation').isVisible(), true);
  await page.getByRole('checkbox', { name: '答錯' }).check();
  assert.equal(await page.locator('#wrong-count').textContent(), '1');
  await page.getByRole('button', { name: '下一題' }).click();
  assert.notEqual(await card.getAttribute('data-quiz-id'), id);
  assert.equal(await page.locator('#quiz-explanation').isVisible(), false);
  await page.reload();
  await page.locator('#wrong-mode').click();
  assert.equal(await card.getAttribute('data-quiz-id'), id, '錯題本未復原已標記題目');
  assert.match(await page.locator('#quiz-status').textContent(), /錯題本 · 1 題/);
  await page.getByRole('button', { name: '查看詳解' }).click();
  await page.getByRole('checkbox', { name: '答錯' }).uncheck();
  await page.getByRole('button', { name: '下一題' }).click();
  assert.match(await page.locator('#quiz-question').textContent(), /錯題本目前是空的/);
  await page.getByRole('button', { name: '跨科混題' }).click();
  await card.waitFor();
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
    await checkIndex(page);
    await checkSolution(page, base);
    await checkLayout(page, `展開詳解 ${width}`);
    await capture(page, 'solution', width);
    await page.goto(`${base}/quiz.html`);
    await checkQuiz(page);
    await checkLayout(page, `自測 ${width}`);
    await checkScheduler(page, base, width);
    await checkReplacement(page, base, width);
    await checkCache(page, base, width);
    assert.deepEqual(errors, [], `${width}px 操作時出現 console errors`);
    console.log(`  ${width}px 互動通過：學年篩選、衝刺表、詳解與 MathJax、混題與錯題本、三個模擬器`);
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
      const prompt = page.locator('.exercise-question').first();
      assert.match(await prompt.textContent(), /給定整數陣列.*\$/);
      await prompt.waitFor({ state: 'visible' });
      assert.equal(await page.locator('mjx-container').count(), 0);
      await checkLayout(page, 'CDN 無資源時');
      assert.deepEqual(errors, []);
      console.log('CDN 無資源時的題目、原始公式與手機版面通過。');
    } finally {
      await offline.close();
    }
    console.log('瀏覽器驗收通過：10 頁 × 2 寬度。');
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
