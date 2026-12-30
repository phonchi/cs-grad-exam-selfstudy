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
const examSchools = Object.values(readJSON('data/exam_schedule.json').schools);
const examDates = [...new Set(examSchools.map(({ date }) => date))].sort();
const pages = ['index', ...subjects, 'schools', 'quiz', 'tips', 'sources'];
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
    if (!pages.includes(page) && !/^school-[a-z]+$/.test(page)) return route.fulfill({ status: 404 });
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
    // 溢出全部來自看不見的部分才放過：行尾全形標點空白的那半格、MathJax 給朗讀軟體的隱藏文字。
    const onlyInvisible = node => {
      const limit = node.getBoundingClientRect().left + node.clientLeft + node.clientWidth + 1;
      const hidden = [...node.querySelectorAll('mjx-assistive-mml')];
      let explained = hidden.some(item => item.getBoundingClientRect().right > limit);
      const texts = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
      const range = document.createRange();
      while (texts.nextNode()) {
        const text = texts.currentNode;
        if (text.parentElement.closest('mjx-container')) continue;
        range.selectNodeContents(text);
        if (![...range.getClientRects()].some(rect => rect.right > limit)) continue;
        for (let i = 0; i < text.length; i += 1) {
          range.setStart(text, i);
          range.setEnd(text, i + 1);
          for (const rect of range.getClientRects()) {
            if (!rect.width || rect.right <= limit) continue;
            if (!/[）」』】》〉，。、；：]/.test(text.data[i]) || rect.right - limit > rect.width / 2) return false;
            explained = true;
          }
        }
      }
      return explained && ![...node.querySelectorAll('*')].some(item =>
        !item.closest('mjx-assistive-mml') && !getComputedStyle(item).display.startsWith('inline')
        && item.getBoundingClientRect().right > limit)
        && ![...node.querySelectorAll('mjx-container, svg, img, button, input, select')].some(item =>
          item.getBoundingClientRect().right > limit);
    };
    const overflow = [...document.querySelectorAll('body *')].filter(node =>
      node.clientWidth && node.scrollWidth > node.clientWidth + 2 &&
      node.checkVisibility({ contentVisibilityAuto: true }) &&
      !node.closest('details:not([open]) > :not(summary)') &&
      !node.classList.contains('is-wide') && !node.closest('mjx-container mjx-math, mjx-assistive-mml')
      && !node.matches('input, select, textarea') && !node.closest('svg')  // SVG 內文字隨圖縮放，clientWidth 不準
      && !['auto', 'scroll'].includes(getComputedStyle(node).overflowX) && !onlyInvisible(node),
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
  const directory = process.env.SITE_SCREENSHOT_DIR || path.join(root, 'work/v2/sol/screenshots');
  await fs.mkdir(directory, { recursive: true });
  await page.screenshot({ path: path.join(directory, `${name}-${width}.png`), timeout: 10000 });
}

const fixedTime = new Date('2026-12-08T04:00:00Z');
const quizId = 'ds.sort.compare-1';
const conceptHash = '#ds.sort.compare-concept';

async function checkIndex(page, base, width) {
  await page.clock.setFixedTime(new Date('2026-12-10T04:00:00Z'));
  await page.reload();
  assert.equal(await page.locator('#days-left').textContent(), '47');
  assert.equal(await page.locator('.countdown-date time').getAttribute('datetime'), '2027-01-26');
  assert.equal(await page.locator('#today-topics li').count(), 3);
  assert.deepEqual(await page.locator('#exam-timeline time').evaluateAll(times => times.map(time => time.dateTime)),
    examDates);
  assert.equal(await page.locator('[data-exam-school][href^="https://"]').count(), examSchools.length);
  assert.match(await page.locator('.exam-gap').textContent(), /相隔 18 天/);
  await page.locator('#school-picker summary').click();
  await page.locator('#school-picker input[value="ntut"]').check();
  const northTech = page.locator('[data-exam-school="ntut"]');
  assert.equal(await northTech.getAttribute('aria-describedby'), 'exam-target-label');
  assert.equal(await page.locator('#exam-timeline .exam-selected').count(), 1);
  assert.equal(await page.locator('#days-left').textContent(), '47');
  await page.reload();
  assert.equal(await page.locator('#exam-timeline .exam-selected').count(), 1);
  await page.locator('#school-picker summary').click();
  await page.locator('#schools-reset').click();
  assert.equal(await page.locator('#exam-timeline .exam-selected').count(), 0);
  await northTech.focus();
  await page.keyboard.press('Tab');
  await page.keyboard.press('Shift+Tab');
  assert.equal(await northTech.evaluate(node => node === document.activeElement), true);
  assert.notEqual(await northTech.evaluate(node => getComputedStyle(node).outlineStyle), 'none');
  await checkLayout(page, `首頁筆試時間軸 ${width}`);
  await capture(page, 'exam-timeline', width);
  await page.clock.setFixedTime(new Date('2027-01-25T15:59:59Z'));
  await page.reload();
  assert.equal(await page.locator('#days-left').textContent(), '1');
  await page.clock.setFixedTime(new Date('2027-01-25T16:00:00Z'));
  await page.reload();
  assert.equal(await page.locator('#days-left').textContent(), '0');
  assert.match(await page.locator('#countdown-label').textContent(), /在今天/);
  assert.equal(await page.locator('#exam-timeline time[aria-current="date"]').getAttribute('datetime'), '2027-01-26');
  await page.clock.setFixedTime(new Date('2027-02-20T16:00:00Z'));
  await page.reload();
  assert.equal(await page.locator('#days-left').textContent(), '0');
  assert.match(await page.locator('#countdown-label').textContent(), /已舉行/);
  assert.equal(await page.locator('#exam-timeline time[aria-current="date"]').getAttribute('datetime'), '2027-02-21');
  assert.equal(await page.locator('.exam-event.exam-past').count(), examDates.length - 1);
  await page.clock.setFixedTime(fixedTime);
  await page.goto(`${base}/schools.html`);
  await page.locator('#coverage details.appendix > summary').click();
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
  assert.ok(await page.locator('#search-down').isHidden(), '沒有中興卷時不顯示維護提示');
  await checkLayout(page, `考古題篩選 ${width}`);
  // 中興 ShowPdf 不能直連：改連查詢頁、附步驟；篩到中興時顯示維護提示
  await page.locator('#paper-school').selectOption('nchu');
  const nchu = page.locator('[data-paper-id="nchu-115-co_os-A"]');
  assert.equal(await nchu.locator('a[href$="/PastExamsSearch"]').count(), 1);
  assert.match(await nchu.textContent(), /資訊工程學系 → 碩士班 → 115 學年 → 計算機組織與作業系統-甲組/);
  if (await page.locator('#search-down').count()) assert.ok(await page.locator('#search-down').isVisible(), '篩到中興卷時要顯示維護提示');
  await checkLayout(page, `中興查詢步驟 ${width}`);
}

async function checkSchoolsAndTopics(page, base, width) {
  await page.goto(`${base}/index.html`);
  const ranked = page.locator('#top-data [data-topic-id]');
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
  // 有白話導讀的卡先看概念，速查排第二
  assert.equal(await card.getByRole('tab', { name: '概念' }).getAttribute('aria-selected'), 'true');
  await checkMath(card.locator('[id="ds.sort.compare-concept"]'));
  await tabs.first().focus();
  await page.keyboard.press('ArrowRight');
  assert.equal(await card.getByRole('tab', { name: '速查' }).getAttribute('aria-selected'), 'true');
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

function quizControls(page) {
  return {
    current: () => page.locator('.quiz-box').getAttribute('data-quiz-id'),
    previous: page.getByRole('button', { name: '上一題', exact: true }),
    next: page.getByRole('button', { name: '下一題', exact: true }),
    reveal: page.getByRole('button', { name: '查看詳解' }),
    note: page.getByLabel('作答筆記'),
  };
}

async function checkQuiz(page, base, width) {
  const quiz = `${base}/quiz.html`;
  await page.goto(`${quiz}?q=${quizId}`);
  const { current, previous, next, reveal, note } = quizControls(page);
  const historyLength = await page.evaluate(() => history.length);
  assert.equal(await current(), quizId);
  assert.equal(await previous.isDisabled(), true);
  await note.fill('先寫出推導');
  await reveal.click();
  await next.click();
  const second = await current();
  assert.notEqual(second, quizId);
  assert.equal(new URL(page.url()).searchParams.get('q'), second);
  assert.equal(await previous.isEnabled(), true);
  await next.click();
  const third = await current();
  assert.notEqual(third, second);
  await previous.click();
  assert.equal(await current(), second);
  await previous.click();
  assert.equal(await current(), quizId);
  assert.equal(await previous.isDisabled(), true);
  assert.equal(await note.inputValue(), '先寫出推導');
  assert.equal(await page.locator('#quiz-explanation').isHidden(), true);
  await next.click();
  assert.equal(await current(), second);
  await next.click();
  assert.equal(await current(), third);
  await previous.click();
  await previous.click();
  assert.equal(await page.evaluate(() => history.length), historyLength);

  await reveal.click();
  const related = page.locator('#quiz-explanation p').last();
  const link = related.getByRole('link');
  assert.equal(await related.textContent(), `相關概念：${await page.locator('.quiz-title').textContent()}`);
  assert.equal(await link.getAttribute('href'), `ds.html${conceptHash}`);
  await checkLayout(page, `自測詳解與概念連結 ${width}`);
  await capture(page, 'quiz-concept-link', width);
  await link.click();
  assert.equal(page.url(), `${base}/ds.html${conceptHash}`);
  const card = page.locator('[id="ds.sort.compare"]');
  const panel = card.getByRole('tabpanel', { name: '概念' });
  async function checkConcept() {
    await panel.waitFor({ state: 'visible' });
    assert.equal(await card.evaluate(node => node.open), true);
    assert.equal(await card.getByRole('tab', { name: '概念' }).getAttribute('aria-selected'), 'true');
    await checkMath(panel);
    await page.waitForFunction(id => {
      const target = document.getElementById(id);
      return Math.abs(target.getBoundingClientRect().top - parseInt(getComputedStyle(target).scrollMarginTop, 10)) < 3;
    }, conceptHash.slice(1));
  }
  await checkConcept();
  await capture(page, 'concept-from-quiz', width);
  await page.goBack();
  assert.equal(page.url(), `${quiz}?q=${quizId}`);
  assert.equal(await current(), quizId);
  assert.equal(await previous.isDisabled(), true);
  assert.equal(await note.inputValue(), '先寫出推導');

  const filters = page.locator('#quiz-filters');
  for (const filter of [
    () => filters.getByLabel('科目').selectOption('ds'),
    () => filters.getByLabel('學校').selectOption('nchu'),
    () => filters.getByLabel('只看必考考點').check(),
  ]) {
    await next.click();
    assert.equal(await previous.isEnabled(), true);
    await filter();
    assert.equal(await previous.isDisabled(), true);
  }
  const filtered = await page.locator('#page-data').evaluate((node, id) =>
    JSON.parse(node.textContent).questions.find(question => question.id === id), await current());
  assert.deepEqual([filtered.subject, filtered.school, filtered.tier], ['ds', 'nchu', 'must']);

  await page.goto(`${base}/ds.html`);
  const unit = page.locator('#unit-filter');
  const otherUnit = await unit.locator('option').evaluateAll((options, target) =>
    options.find(option => option.value && option.value !== target).value, await card.getAttribute('data-unit'));
  await unit.selectOption(otherUnit);
  await page.locator('#topic-search').fill('找不到此考點');
  assert.equal(await card.isHidden(), true);
  await page.evaluate(hash => { location.hash = hash; }, conceptHash);
  await checkConcept();
  await checkLayout(page, `篩選中的概念卡連結 ${width}`);
}

async function checkReview(page, base, width) {
  const migrated = 'ds.sort.compare-2';
  const legacy = 'ds.tree.heap-1';
  const newest = 'ds.tree.heap-2';
  await page.goto(`${base}/index.html`);
  await page.evaluate(({ migrated, legacy, newest, time }) => {
    localStorage.setItem('cs-grad-exam:review-v2', JSON.stringify({
      [migrated]: { streak: 0, due: time - 1000 },
      [newest]: { streak: 2, due: time + 10000 },
    }));
    localStorage.setItem('cs-grad-exam:wrong-v1', JSON.stringify([legacy]));
  }, { migrated, legacy, newest, time: +fixedTime });
  // 自測頁的詳解圖：要載到樣式（沒有時方塊會全黑），也不可超出畫面
  await page.goto(`${base}/quiz.html?q=os.process.process-1`);
  await page.locator('#quiz-reveal, .quiz-box button[aria-controls="quiz-explanation"]').first().click();
  const figure = await page.locator('#quiz-explanation svg.hw').first().evaluate((svg) => {
    const fills = [...svg.querySelectorAll('rect')].map((node) => getComputedStyle(node).fill);
    return { boxes: fills.length, black: fills.filter((fill) => fill === 'rgb(0, 0, 0)').length, wide: svg.getBoundingClientRect().right > innerWidth };
  });
  assert.ok(figure.boxes > 0 && figure.black === 0 && !figure.wide, `自測頁詳解圖不正常：${JSON.stringify(figure)}`);
  await page.goto(`${base}/ds.html#q-${quizId}`);
  const article = page.locator(`[id="q-${quizId}"]`);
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
  assert.deepEqual(await state(), {
    [migrated]: { streak: 0, due: +fixedTime - 1000 },
    [newest]: { streak: 2, due: +fixedTime + 10000 },
  });
  assert.deepEqual(await page.evaluate(() => JSON.parse(localStorage.getItem('cs-grad-exam:wrong-v1'))), [legacy]);
  await page.locator(`[id="q-${migrated}"]`).getByRole('button', { name: '答錯' }).click();
  await page.waitForFunction(() => localStorage.getItem('cs-grad-exam:wrong-v1') === null);
  const wrong = article.getByRole('button', { name: '答錯' });
  await page.clock.setFixedTime(new Date(+fixedTime + 1000));
  await wrong.click();
  await article.getByText('在錯題本中', { exact: true }).waitFor();
  assert.deepEqual(await state(), {
    [migrated]: { added: +fixedTime - 1000 },
    [newest]: { added: +fixedTime + 10000 },
    [legacy]: { added: +fixedTime },
    [quizId]: { added: +fixedTime + 1000 },
  });
  assert.equal(await page.evaluate(() => localStorage.getItem('cs-grad-exam:wrong-v1')), null);
  assert.equal(await article.getByRole('status').textContent(), '在錯題本中');
  await page.clock.setFixedTime(new Date(+fixedTime + 2000));
  await wrong.click();
  assert.deepEqual((await state())[quizId], { added: +fixedTime + 1000 });
  await page.clock.setFixedTime(fixedTime);

  await page.goto(`${base}/index.html`);
  const redo = page.locator('#redo-wrong');
  assert.equal(await redo.textContent(), '重做錯題（4）');
  await redo.click();
  const { current, previous, next, reveal } = quizControls(page);
  const overview = page.locator('#wrong-overview');
  assert.equal(await page.locator('#quiz-status').textContent(), '錯題本 · 4 題');
  assert.equal(await overview.locator('summary').textContent(), '資料結構 · 4 題');
  assert.equal(await page.locator('.quiz-help').isVisible(), true);
  assert.equal(await current(), migrated);
  assert.equal(await previous.isDisabled(), true);
  assert.deepEqual(Object.fromEntries(new URL(page.url()).searchParams), { q: migrated, mode: 'wrong' });

  await next.click();
  assert.equal(await current(), legacy);
  await reveal.click();
  await page.getByRole('button', { name: '已熟' }).click();
  await page.locator('.review-actions [role="status"]').filter({ hasText: /^已熟$/ }).waitFor();
  assert.equal(await current(), legacy);
  assert.equal((await state())[legacy], undefined);
  assert.equal(await page.locator('#quiz-status').textContent(), '錯題本 · 3 題');
  assert.equal(await overview.getByRole('button', { name: '重做這題', includeHidden: true }).count(), 3);
  await next.click();
  assert.equal(await current(), quizId);
  await previous.click();
  assert.equal(await current(), migrated);
  await next.click();
  assert.equal(await current(), quizId);
  await next.click();
  assert.equal(await current(), newest);
  await previous.click();
  await previous.click();
  assert.equal(await current(), migrated);
  await overview.locator('summary').click();
  await overview.getByRole('button', { name: '重做這題' }).last().click();
  assert.equal(await current(), newest);
  await previous.click();
  assert.equal(await current(), migrated);
  await next.click();
  assert.equal(await current(), newest);
  await next.click();
  assert.equal(await current(), migrated);
  await checkLayout(page, `錯題本與瀏覽歷史 ${width}`);
  await capture(page, 'quiz-review', width);

  await page.getByRole('button', { name: '跨科混題' }).click();
  assert.equal(await previous.isDisabled(), true);
  assert.equal(await page.locator('.quiz-help').isVisible(), true);
  assert.equal(new URL(page.url()).searchParams.has('mode'), false);
  await page.goto(`${base}/index.html`);
  assert.equal(await redo.textContent(), '重做錯題（3）');
}

async function checkReviewTabs(page, base, width, errors) {
  const editor = await page.context().newPage();
  try {
    editor.setDefaultTimeout(10000);
    listenForErrors(editor, errors);
    await editor.clock.setFixedTime(fixedTime);
    // Keep the editor's in-memory list stale when testing the read before a mark.
    await editor.addInitScript(() => window.addEventListener('storage', event => {
      if (window.pauseReviewSync && event.key === 'cs-grad-exam:review-v2') {
        event.stopImmediatePropagation();
      }
    }));
    const standby = 'ds.sort.compare-2';
    const stored = { [quizId]: { streak: 1, due: +fixedTime - 1000 } };
    const storage = () => page.evaluate(() => ({
      review: JSON.parse(localStorage.getItem('cs-grad-exam:review-v2')),
      legacy: JSON.parse(localStorage.getItem('cs-grad-exam:wrong-v1')),
    }));
    await page.evaluate(({ stored, standby }) => {
      localStorage.setItem('cs-grad-exam:review-v2', JSON.stringify(stored));
      localStorage.setItem('cs-grad-exam:wrong-v1', JSON.stringify([standby]));
    }, { stored, standby });
    const quizURL = id => `${base}/quiz.html?${id ? `q=${id}&` : ''}mode=wrong`;
    await page.goto(quizURL(quizId));
    await editor.goto(`${base}/ds.html#q-${quizId}`);
    assert.equal(await editor.evaluate(() => Boolean(navigator.locks)), true);
    const historyLength = await page.evaluate(() => history.length);
    assert.deepEqual(await storage(), { review: stored, legacy: [standby] });
    assert.equal(await page.locator('#quiz-status').textContent(), '錯題本 · 2 題');
    const article = editor.locator(`[id="q-${quizId}"]`);
    const familiar = article.getByRole('button', { name: '已熟' });
    assert.equal(await article.getByRole('status').textContent(), '在錯題本中');
    await familiar.click();
    await page.waitForURL(quizURL(standby));
    const { current, reveal } = quizControls(page);
    assert.equal(await current(), standby, '另一分頁移除目前題目後應自動換題');
    assert.deepEqual(await storage(), { review: { [standby]: { added: +fixedTime } }, legacy: null });

    await editor.evaluate(() => { window.pauseReviewSync = true; });
    await reveal.click();
    await page.getByRole('button', { name: '已熟' }).click();
    await page.locator('.review-actions [role="status"]').filter({ hasText: /^已熟$/ }).waitFor();
    assert.equal(await current(), standby, '本分頁按已熟應停留在原題');
    assert.deepEqual(await storage(), { review: {}, legacy: null });
    assert.equal(await editor.evaluate(id => Boolean(HC.review(id)), standby), true);

    await article.getByRole('button', { name: '答錯' }).click();
    await page.getByText('錯題本 · 1 題', { exact: true }).waitFor();
    assert.deepEqual(await storage(), { review: { [quizId]: { added: +fixedTime } }, legacy: null });
    assert.equal(await current(), standby, '另一分頁加入無關題目時，應保留本頁已標記已熟的題卡');
    assert.equal(page.url(), quizURL(standby));
    assert.equal(await page.locator('#quiz-explanation').isVisible(), true);
    assert.equal(await page.locator('.review-actions [role="status"]').textContent(), '已熟');
    await page.getByRole('button', { name: '答錯', exact: true }).click();
    await page.getByText('錯題本 · 2 題', { exact: true }).waitFor();
    assert.equal(await current(), standby);
    await editor.locator(`[id="q-${standby}"]`).getByRole('button', { name: '已熟' }).click();
    await page.waitForURL(quizURL(quizId));
    assert.equal(await current(), quizId);
    assert.equal(page.url(), quizURL(quizId));
    await familiar.click();
    await page.waitForURL(quizURL());
    await page.getByText('錯題本目前是空的。', { exact: true }).waitFor();
    assert.equal(await page.locator('.quiz-box').count(), 0);
    assert.equal(await page.evaluate(() => history.length), historyLength);
    await checkLayout(page, `跨分頁移除後的錯題本空狀態 ${width}`);
    await capture(page, 'quiz-review-empty', width);

    const queued = 'ds.tree.heap-1';
    await page.evaluate(ids => localStorage.setItem('cs-grad-exam:review-v2', JSON.stringify(
      Object.fromEntries(ids.map((id, index) => [id, { added: index }])),
    )), [quizId, standby, queued]);
    await page.goto(quizURL(quizId));
    await editor.goto(`${base}/ds.html#q-${standby}`);
    const { previous, next } = quizControls(page);
    await next.click();
    assert.equal(await current(), standby);
    await previous.click();
    assert.equal(await current(), quizId);
    await editor.locator(`[id="q-${standby}"]`).getByRole('button', { name: '略過混題' }).click();
    await page.getByText('錯題本 · 2 題', { exact: true }).waitFor();
    await next.click();
    assert.equal(await current(), standby, '手動下一題仍可回看略過題');
    await previous.click();
    assert.equal(await current(), quizId);
    await familiar.click();
    await page.waitForURL(quizURL(queued));
    assert.equal(await current(), queued, '遠端移除當前錯題應自動跳過歷史中的略過題');
    await editor.evaluate(() => localStorage.setItem('cs-grad-exam:review-v2', '{}'));
  } finally {
    await editor.close();
  }
}

async function checkReviewWithoutStorage(editor, base, width, errors) {
  const page = await editor.context().newPage();
  try {
    page.setDefaultTimeout(10000);
    listenForErrors(page, errors);
    await page.addInitScript(() => {
      const { getItem, setItem } = Storage.prototype;
      Storage.prototype.getItem = function (key) {
        if (this !== localStorage || window.allowStorageReads) return getItem.call(this, key);
        throw new DOMException('Storage read blocked by test', 'SecurityError');
      };
      Storage.prototype.setItem = function (key, value) {
        if (this !== localStorage || window.allowStorageWrites) return setItem.call(this, key, value);
        throw new DOMException('Storage write blocked by test', 'SecurityError');
      };
    });
    await page.goto(`${base}/quiz.html?q=${quizId}`);
    const { current, next, reveal } = quizControls(page);
    const wrong = page.getByRole('button', { name: '答錯', exact: true });
    const feedback = page.getByText('在錯題本中 · 此瀏覽器目前無法保存', { exact: true });
    await reveal.click();
    await wrong.click();
    await feedback.waitFor();
    assert.equal(await page.locator('#wrong-count').textContent(), '1');
    const original = await page.evaluate(id => HC.review(id), quizId);
    await page.getByRole('button', { name: '略過混題', exact: true }).click();
    await page.getByText('已略過混題 · 此瀏覽器目前無法保存', { exact: true }).waitFor();
    assert.equal(await page.locator('#wrong-count').textContent(), '0');
    await page.getByRole('button', { name: '復原', exact: true }).click();
    await feedback.waitFor();
    assert.deepEqual(await page.evaluate(id => HC.review(id), quizId), original);
    await checkLayout(page, `localStorage 封鎖時的題卡 ${width}`);
    await capture(page, 'quiz-storage-blocked', width);

    await next.click();
    const second = await current();
    assert.notEqual(second, quizId);
    await reveal.click();
    await wrong.click();
    await feedback.waitFor();
    assert.equal(await page.locator('#wrong-count').textContent(), '2');
    assert.equal(await page.evaluate(ids => ids.every(id => HC.review(id)), [quizId, second]), true);

    await page.evaluate(() => { window.allowStorageReads = true; });
    await page.getByRole('button', { name: '已熟', exact: true }).click();
    await page.getByText('已熟 · 此瀏覽器目前無法保存', { exact: true }).waitFor();
    assert.equal(await page.locator('#wrong-count').textContent(), '1');
    assert.equal(await page.evaluate(id => Boolean(HC.review(id)), quizId), true);

    // Changes in the other tab must not discard or persist this tab's failed mark.
    await page.evaluate(() => {
      window.remoteReviewChanges = 0;
      document.addEventListener('reviewchange', event => {
        if (event.detail?.remote) window.remoteReviewChanges++;
      });
    });
    await editor.goto(`${base}/ds.html#q-${quizId}`);
    const article = editor.locator(`[id="q-${quizId}"]`);
    await article.getByRole('button', { name: '答錯' }).click();
    await page.waitForFunction(() => window.remoteReviewChanges === 1);
    await article.getByRole('button', { name: '已熟' }).click();
    await page.waitForFunction(() => window.remoteReviewChanges === 2);
    assert.equal(await page.evaluate(id => Boolean(HC.review(id)), quizId), true);
    assert.deepEqual(await editor.evaluate(() => JSON.parse(localStorage.getItem('cs-grad-exam:review-v2'))), {});

    await page.evaluate(() => { window.allowStorageWrites = true; });
    await wrong.click();
    await page.getByText('在錯題本中', { exact: true }).waitFor();
    assert.deepEqual(await page.evaluate(id => HC.review(id), quizId), original,
      '成功寫入一題後，另一題的暫存與加入時間應留在本頁');
    assert.deepEqual(await editor.evaluate(() => Object.keys(
      JSON.parse(localStorage.getItem('cs-grad-exam:review-v2')),
    )), [second]);
  } finally {
    await page.close();
  }
}

async function checkSkipRecoveryWithoutWrites(editor, base, errors) {
  const original = { [quizId]: { added: +fixedTime - 1000 } };
  const reviewKey = 'cs-grad-exam:review-v2';
  await editor.evaluate(({ reviewKey, original }) => {
    localStorage.setItem(reviewKey, JSON.stringify(original));
  }, { reviewKey, original });
  const page = await editor.context().newPage();
  try {
    page.setDefaultTimeout(10000);
    listenForErrors(page, errors);
    await page.clock.setFixedTime(fixedTime);
    await page.addInitScript(key => {
      const { setItem } = Storage.prototype;
      Storage.prototype.setItem = function (name, value) {
        if (this === localStorage && name === key && !window.allowReviewWrites) {
          throw new DOMException('Review write blocked by test', 'QuotaExceededError');
        }
        return setItem.call(this, name, value);
      };
    }, reviewKey);
    const persisted = () => editor.evaluate(key => JSON.parse(localStorage.getItem(key)), reviewKey);
    await page.goto(`${base}/quiz.html`);
    await page.locator('#quiz-subject').selectOption('ds');
    await page.locator('#quiz-school').selectOption('ncu');
    const { current, next, reveal } = quizControls(page);
    const mark = name => page.locator('.quiz-box').getByRole('button', { name, exact: true });
    const skipped = page.getByText('已略過混題 · 此瀏覽器目前無法保存', { exact: true });
    const list = page.locator('#skipped-overview');
    const count = value => page.getByText(`符合條件 ${value} 題`, { exact: true });
    await count(2).waitFor();
    const first = await current();
    await reveal.click();
    await mark('略過混題').click();
    await skipped.waitFor();
    await next.click();
    const second = await current();
    assert.notEqual(second, first);
    await reveal.click();
    await mark('略過混題').click();
    await skipped.waitFor();
    await count(0).waitFor();
    assert.deepEqual(await persisted(), original);
    await next.click();
    await page.locator('.empty-quiz').waitFor();
    await list.locator('summary').click();
    await list.locator(`[data-question="${first}"]`).getByRole('button', { name: '恢復抽題' }).click();
    await count(1).waitFor();
    assert.equal(await current(), first);
    assert.equal(await list.locator('summary').textContent(), '已略過 1 題');
    page.once('dialog', dialog => dialog.accept());
    await list.getByRole('button', { name: '全部恢復' }).click();
    await count(2).waitFor();
    assert.equal(await list.locator('summary').textContent(), '已略過 0 題');
    await next.click();
    assert.equal(await current(), second);
    assert.deepEqual(await persisted(), original);

    await reveal.click();
    await mark('答錯').click();
    await page.getByText('在錯題本中 · 此瀏覽器目前無法保存', { exact: true }).waitFor();
    const localWrong = () => page.evaluate(id => HC.review(id), second);
    assert.deepEqual(await localWrong(), { added: +fixedTime });
    assert.deepEqual(await persisted(), original);
    await page.clock.setFixedTime(new Date(+fixedTime + 1000));
    await page.evaluate(() => { window.allowReviewWrites = true; });
    await mark('略過混題').click();
    await page.getByText('已略過混題', { exact: true }).waitFor();
    assert.deepEqual(await persisted(), { ...original, [second]: { skipped: +fixedTime + 1000 } });
    await mark('復原').click();
    await page.getByText('在錯題本中', { exact: true }).waitFor();
    assert.deepEqual(await localWrong(), { added: +fixedTime });
    assert.equal(await page.locator('#wrong-count').textContent(), '2');
    assert.deepEqual(await persisted(), original);

    await editor.evaluate(key => localStorage.setItem(key, '{}'), reviewKey);
    await page.waitForFunction(id => !HC.review(id), quizId);
    assert.deepEqual(await localWrong(), { added: +fixedTime });
    assert.deepEqual(await persisted(), {});

    const oldSkip = { skipped: +fixedTime - 2000 };
    const both = { [first]: { added: +fixedTime - 3000 }, [second]: oldSkip };
    await editor.evaluate(({ reviewKey, both }) => {
      localStorage.setItem(reviewKey, JSON.stringify(both));
    }, { reviewKey, both });
    await page.goto(`${base}/quiz.html?q=${first}`);
    await page.locator('#quiz-subject').selectOption('ds');
    await page.locator('#quiz-school').selectOption('ncu');
    assert.equal(await current(), first);
    await reveal.click();
    await mark('略過混題').click();
    await skipped.waitFor();
    await count(0).waitFor();
    assert.deepEqual(await persisted(), both);
    await page.evaluate(() => { window.allowReviewWrites = true; });
    await list.locator('summary').click();
    page.once('dialog', dialog => dialog.accept());
    await list.getByRole('button', { name: '全部恢復' }).click();
    await count(2).waitFor();
    assert.equal(await list.locator('summary').textContent(), '已略過 0 題');
    assert.equal(await page.locator('#wrong-count').textContent(), '0');
    assert.deepEqual(await persisted(), {});

    await editor.evaluate(({ reviewKey, second, oldSkip }) => {
      localStorage.setItem(reviewKey, JSON.stringify({ [second]: oldSkip }));
    }, { reviewKey, second, oldSkip });
    await page.goto(`${base}/quiz.html?q=${second}`);
    const total = await page.evaluate(() => pageData.questions.length);
    const familiar = page.getByText('已熟 · 此瀏覽器目前無法保存', { exact: true });
    await count(total - 1).waitFor();
    await reveal.click();
    await mark('已熟').click();
    await familiar.waitFor();
    await count(total).waitFor();
    await mark('略過混題').click();
    await skipped.waitFor();
    await count(total - 1).waitFor();
    assert.deepEqual(await persisted(), { [second]: oldSkip });

    await mark('已熟').click();
    await familiar.waitFor();
    await page.evaluate(() => { window.allowReviewWrites = true; });
    await mark('略過混題').click();
    await page.getByText('已略過混題', { exact: true }).waitFor();
    await count(total - 1).waitFor();
    assert.deepEqual(await persisted(), { [second]: { skipped: +fixedTime + 1000 } });
    await mark('復原').click();
    await count(total).waitFor();
    assert.equal(await list.locator('summary').textContent(), '已略過 0 題');
    assert.deepEqual(await persisted(), { [second]: oldSkip });
  } finally {
    await editor.clock.setFixedTime(fixedTime);
    await page.close();
  }
}

async function checkSkipMarks(page, base, width, errors) {
  const other = 'ds.sort.compare-2';
  const oldest = +fixedTime - 3600000;
  const quiz = `${base}/quiz.html`;
  const direct = (id, wrong = false) => `${quiz}?q=${id}${wrong ? '&mode=wrong' : ''}`;
  const reviewKey = 'cs-grad-exam:review-v2';
  await page.evaluate(({ reviewKey, quizId, other, oldest }) => {
    localStorage.setItem(reviewKey, JSON.stringify({
      [quizId]: { added: oldest }, [other]: { streak: 1, due: oldest + 1000 },
    }));
  }, { reviewKey, quizId, other, oldest });
  const state = () => page.evaluate(key => JSON.parse(localStorage.getItem(key)), reviewKey);
  await page.goto(direct(quizId, true));
  const { current, previous, next, reveal } = quizControls(page);
  const explanation = page.locator('#quiz-explanation');
  const marks = page.locator('.quiz-box .review-actions');
  const status = marks.getByRole('status');
  const undo = marks.getByRole('button', { name: '復原', exact: true });
  const summary = page.locator('#skipped-overview > summary');
  const wrongCount = page.locator('#wrong-count');

  async function mark(label, result, count) {
    await marks.getByRole('button', { name: label, exact: true }).click();
    await status.getByText(result, { exact: true }).waitFor();
    assert.equal(await current(), quizId);
    assert.equal(await explanation.isVisible(), true);
    assert.equal(await wrongCount.textContent(), String(count));
    for (const [button, active] of [['答錯', '在錯題本中'], ['略過混題', '已略過混題']]) {
      assert.equal(await marks.getByRole('button', { name: button, exact: true }).getAttribute('aria-pressed'),
        String(result === active));
    }
  }

  await reveal.click();
  assert.equal(await status.textContent(), '在錯題本中');
  assert.equal(await page.locator('.quiz-help li').count(), 3);
  assert.equal(await page.getByText('錯題與略過紀錄只存在這台裝置的瀏覽器。').isVisible(), true);
  await mark('略過混題', '已略過混題', 1);
  assert.deepEqual((await state())[quizId], { skipped: +fixedTime });
  assert.deepEqual((await state())[other], { added: oldest + 1000 });
  assert.equal(await summary.textContent(), '已略過 1 題');
  assert.equal(await page.locator('#quiz-status').textContent(), '錯題本 · 1 題');
  await checkLayout(page, `略過目前錯題並顯示復原 ${width}`);
  await capture(page, 'quiz-skip-undo', width);
  await undo.click();
  await status.getByText('在錯題本中', { exact: true }).waitFor();
  assert.deepEqual((await state())[quizId], { added: oldest });
  assert.equal(await wrongCount.textContent(), '2');
  assert.equal(await current(), quizId);
  assert.equal(await explanation.isVisible(), true);

  await mark('略過混題', '已略過混題', 1);
  await mark('答錯', '在錯題本中', 2);
  assert.deepEqual((await state())[quizId], { added: +fixedTime });
  assert.equal(await undo.isHidden(), true);
  await mark('已熟', '已熟', 1);
  await mark('答錯', '在錯題本中', 2);
  await mark('已熟', '已熟', 1);
  await mark('略過混題', '已略過混題', 1);
  await mark('已熟', '已熟', 1);
  assert.equal((await state())[quizId], undefined);
  await mark('略過混題', '已略過混題', 1);
  await undo.click();
  await status.getByText('已恢復抽題', { exact: true }).waitFor();
  assert.equal((await state())[quizId], undefined);
  assert.equal(await wrongCount.textContent(), '1');
  await mark('略過混題', '已略過混題', 1);

  await next.click();
  assert.equal(await current(), other);
  await previous.click();
  assert.equal(await current(), quizId);
  await next.click();
  assert.equal(await current(), other);
  await next.click();
  assert.equal(await current(), other, '從錯題本抽新題時仍須排除略過題');
  await page.goto(`${base}/index.html`);
  assert.equal(await page.locator('#redo-wrong').textContent(), '重做錯題（1）');
  await page.goto(direct(quizId, true));
  assert.equal(page.url(), direct(quizId));
  assert.equal(await current(), quizId);
  await reveal.click();
  assert.equal(await status.textContent(), '已略過混題');
  await mark('已熟', '已熟', 1);
  await page.goto(direct(quizId, true));
  assert.equal(page.url(), direct(quizId));
  assert.equal(await current(), quizId);

  const editor = await page.context().newPage();
  try {
    editor.setDefaultTimeout(10000);
    listenForErrors(editor, errors);
    await editor.clock.setFixedTime(fixedTime);
    await page.goto(direct(other, true));
    await reveal.click();
    await editor.goto(`${base}/ds.html#q-${other}`);
    const article = editor.locator(`[id="q-${other}"]`);
    const button = name => article.getByRole('button', { name, exact: true });
    await button('略過混題').click();
    await status.getByText('已略過混題', { exact: true }).waitFor();
    assert.equal(await current(), other);
    assert.equal(await explanation.isVisible(), true);
    assert.equal(await button('復原').isVisible(), true);
    assert.equal(await article.getByRole('status').textContent(), '已略過混題');
    assert.equal(await page.locator('#quiz-status').textContent(), '錯題本 · 0 題');
    await next.click();
    await page.getByText('錯題本目前是空的。', { exact: true }).waitFor();
    await previous.click();
    assert.equal(await current(), other);
    await button('已熟').click();
    await summary.getByText('已略過 0 題', { exact: true }).waitFor();
    assert.equal(await article.getByRole('status').textContent(), '已熟');
    assert.equal(await button('略過混題').getAttribute('aria-pressed'), 'false');
    assert.equal((await state())[other], undefined);
  } finally {
    await editor.close();
  }
}

async function checkMixedSkip(page, base, width, errors) {
  const quiz = `${base}/quiz.html`;
  await page.goto(quiz);
  await page.evaluate(() => { Math.random = () => 0; });
  await page.locator('#quiz-subject').selectOption('ds');
  await page.locator('#quiz-school').selectOption('ncu');
  const matches = await page.evaluate(() => pageData.questions.filter(q => q.subject === 'ds' && q.school === 'ncu')
    .map(q => q.id));
  assert.equal(matches.length, 2, '混題略過測試需要剛好兩題');
  const [first, second] = matches;
  const { current, previous, next, reveal } = quizControls(page);
  const status = page.locator('#quiz-status');
  const skip = page.getByRole('button', { name: '略過混題', exact: true });
  const list = page.locator('#skipped-overview');
  const summary = list.locator('summary');
  assert.equal(await current(), first);
  assert.equal(await status.textContent(), '符合條件 2 題');

  const editor = await page.context().newPage();
  try {
    editor.setDefaultTimeout(10000);
    listenForErrors(editor, errors);
    await editor.goto(`${quiz}?q=${second}`);
    await quizControls(editor).reveal.click();
    await editor.getByRole('button', { name: '略過混題', exact: true }).click();
    await status.getByText('符合條件 1 題', { exact: true }).waitFor();
    await next.click();
    assert.equal(await current(), first, '另一分頁略過佇列中的題目後，新抽題應跳過它');
  } finally {
    await editor.close();
  }

  await reveal.click();
  await skip.click();
  await status.getByText('符合條件 0 題', { exact: true }).waitFor();
  assert.equal(await current(), first);
  assert.equal(await page.locator('#quiz-explanation').isVisible(), true);
  await next.click();
  const empty = page.locator('.empty-quiz');
  assert.match(await empty.textContent(), /符合篩選條件的題目都已略過/);
  await empty.getByRole('link', { name: '已略過清單' }).click();
  assert.equal(await list.evaluate(details => details.open), true);
  assert.equal(await summary.textContent(), '已略過 2 題');
  await checkLayout(page, `混題空狀態與展開略過清單 ${width}`);
  await capture(page, 'quiz-skip-list', width);

  const row = id => list.locator(`[data-question="${id}"]`);
  assert.equal(await row(second).getByRole('link').getAttribute('href'), `quiz.html?q=${second}`);
  await row(second).getByRole('button', { name: '恢復抽題', exact: true }).click();
  await status.getByText('符合條件 1 題', { exact: true }).waitFor();
  assert.equal(await current(), second);
  assert.equal(await summary.textContent(), '已略過 1 題');
  assert.equal(await row(second).count(), 0);
  assert.equal(await row(first).count(), 1);
  await reveal.click();
  await skip.click();
  await summary.getByText('已略過 2 題', { exact: true }).waitFor();

  const restoreAll = list.getByRole('button', { name: '全部恢復', exact: true });
  let confirmation;
  page.once('dialog', dialog => {
    confirmation = [dialog.type(), dialog.message()];
    return dialog.dismiss();
  });
  await restoreAll.click();
  assert.deepEqual(confirmation, ['confirm', '要恢復所有已略過的題目嗎？']);
  assert.equal(await summary.textContent(), '已略過 2 題');
  page.once('dialog', dialog => dialog.accept());
  await restoreAll.click();
  await summary.getByText('已略過 0 題', { exact: true }).waitFor();
  assert.equal(await status.textContent(), '符合條件 2 題');
  assert.equal(await list.getByRole('button', { name: '恢復抽題', exact: true }).count(), 0);
  assert.equal(await current(), second);
  assert.equal(await page.locator('#quiz-explanation').isVisible(), true);
  assert.equal(await page.locator('#wrong-count').textContent(), '0');

  await skip.click();
  await status.getByText('符合條件 1 題', { exact: true }).waitFor();
  await previous.click();
  assert.equal(await current(), first);
  await next.click();
  assert.equal(await current(), second, '下一題應能先回到歷史中已略過的題目');
  await next.click();
  assert.equal(await current(), first, '用完瀏覽歷史後，新抽題應再次排除略過題');
}

async function checkQuizRefill(page, base) {
  const older = quizId;
  const middle = 'ds.sort.compare-2';
  const newest = 'ds.tree.heap-1';
  const { current, next } = quizControls(page);
  const quiz = `${base}/quiz.html`;
  async function seedWrong(ids) {
    await page.evaluate(ids => localStorage.setItem('cs-grad-exam:review-v2', JSON.stringify(
      Object.fromEntries(ids.map((id, index) => [id, { added: index }])),
    )), ids);
    await page.goto(`${quiz}?q=${ids.at(-1)}&mode=wrong`);
  }
  async function expectDraws(ids) {
    for (const id of ids) {
      await next.click();
      assert.equal(await current(), id);
    }
  }

  await seedWrong([older, middle]);
  assert.equal(await current(), middle);
  await expectDraws([older, middle, older]);

  await seedWrong([older, middle, newest]);
  assert.equal(await current(), newest);
  const overview = page.locator('#wrong-overview');
  await overview.locator('summary').click();
  await overview.getByRole('button', { name: '重做這題' }).nth(1).click();
  assert.equal(await current(), middle);
  await expectDraws([older, middle, older, newest]);

  await page.getByRole('button', { name: '跨科混題' }).click();
  await page.evaluate(() => { Math.random = () => 0; });
  await page.locator('#quiz-subject').selectOption('ds');
  await page.locator('#quiz-school').selectOption('ncu');
  const matches = await page.evaluate(() => pageData.questions.filter(q => q.subject === 'ds' && q.school === 'ncu')
    .map(q => q.id));
  assert.equal(matches.length, 2, '混題連續出題測試需要剛好兩題');
  const [first, second] = matches;
  assert.equal(await current(), first);
  await expectDraws([second]);
  // This shuffle would put the just-shown question first without the refill guard.
  await page.evaluate(() => { Math.random = () => 0.999; });
  await expectDraws([first, second]);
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

async function checkConceptVisuals(page, base, width) {
  const figures = [
    'ds.sort.compare', 'ds.tree.avl', 'ds.graph.traversal', 'algo.graph.traversal',
    'algo.analysis.asymp', 'algo.analysis.recurrence', 'co.datapath.pipeline', 'co.memory.cache',
    'os.process.process', 'os.sched.sched', 'os.sync.cs', 'os.process.thread', 'dm.set.relation', 'la.ortho.ls', 'prog.memory.pointers',
    'net.basic.performance', 'sec.crypto.publickey', 'prob.event.conditional',
    'sec.crypto.integrity', 'sec.crypto.trust', 'sec.threat.implementation', 'sec.basic.identity',
    'sec.crypto.symmetric', 'sec.threat.attacks', 'net.internet.routing', 'net.basic.layers', 'net.link.access',
    'net.basic.switching', 'net.internet.config', 'net.link.error_detection', 'net.transport.reliability',
    'net.physical.signal', 'net.transport.tcp_udp', 'net.link.ethernet',
  ];
  const simulatorLinks = new Map([
    ['algo.graph.sssp', 'dijkstra'], ['co.datapath.pipeline', 'pipeline'], ['co.memory.cache', 'cache'],
    ['os.memory.alloc', 'paging'], ['os.sched.sched', 'scheduler'], ['os.memory.replacement', 'replacement'],
    ['net.internet.addressing', 'subnet'],
  ]);

  for (const id of new Set([...figures, ...simulatorLinks.keys()])) {
    await page.goto(`${base}/${id.split('.')[0]}.html#${id}-concept`);
    const panel = page.locator(`[id="${id}-concept"]`);
    await panel.waitFor({ state: 'visible' });
    await page.evaluate(() => HC.mathQueue);
    assert.equal(await panel.locator('mjx-merror').count(), 0, id);
    const figure = panel.locator('.concept-figure');
    if (figures.includes(id)) await figure.first().waitFor({ state: 'visible' });

    const trace = figure.locator('.concept-trace');
    if (await trace.count()) {
      const previous = trace.getByRole('button', { name: '上一步' });
      const next = trace.getByRole('button', { name: '下一步' });
      const reset = trace.getByRole('button', { name: '重設' });
      const status = trace.getByRole('status');
      const frame = trace.locator('.trace-step:visible');
      assert.equal(await previous.getAttribute('aria-disabled'), 'true');
      const length = await trace.locator('.trace-step').count();
      for (let i = 1; i <= length; i++) {
        if (i > 1) await next.press('Space');
        assert.equal(await frame.count(), 1);
        assert.match(await status.textContent(), new RegExp(`第 ${i}／${length} 步`));
        if (id === 'ds.tree.avl') assert.match(await frame.textContent(), /中序走訪\s*10\s*20\s*30/);
        if (id.endsWith('graph.traversal')) {
          const expected = ['A', 'B → C', 'C → D', 'D', '空'][i - 1];
          assert.match(await frame.textContent(), new RegExp(`佇列（深色為下一個）\\s*${expected.replace(' → ', '\\s*')}\\s*✓ 已展開`));
          if (i >= 3) assert.match(await frame.textContent(), /D\s*2／B/);
        }
      }
      assert.equal(await next.getAttribute('aria-disabled'), 'true');
      if (id === 'ds.sort.compare') {
        const panes = frame.locator('.pane:visible');
        assert.match(await panes.first().textContent(), /1\s*2a\s*2b\s*✓ 2a 仍在 2b 前/);
        assert.match(await panes.last().textContent(), /1\s*2b\s*2a\s*✗ 2a 跑到 2b 後/);
      }
      if (id === 'ds.tree.avl') await frame.getByRole('img', { name: /20 成為根/ }).waitFor();
      await previous.press('Space');
      assert.match(await status.textContent(), new RegExp(`第 ${length - 1}／${length} 步`));
      await reset.press('Space');
      assert.match(await status.textContent(), /^第 1／/);
    }

    await checkLayout(page, `${id} 概念圖解 ${width}`);
    if (screenshots && figures.includes(id)) {
      const directory = process.env.SITE_SCREENSHOT_DIR || path.join(root, 'work/v2/sol/screenshots');
      await fs.mkdir(directory, { recursive: true });
      await figure.first().screenshot({ path: path.join(directory, `concept-${id}-${width}.png`) });
    }
    const target = simulatorLinks.get(id);
    if (target) {
      const link = panel.locator('.concept-simulator a');
      assert.equal(await link.getAttribute('href'), `#${target}`);
      await link.click();
      assert.equal(new URL(page.url()).hash, `#${target}`);
      await page.locator(`#${target}`).waitFor({ state: 'visible' });
    }
  }
  console.log(`  ${width}px 概念圖解通過：${figures.length} 個考點有圖、7 個模擬器入口`);
}

// 內文縮寫：滑鼠、鍵盤都能打開，Esc 與點外面會關，說明不超出畫面。
async function checkTermPopup(page, url, label) {
  await page.goto(url);
  const handles = await page.locator('button.term').elementHandles();
  assert.ok(handles.length, `${label} 沒有可點的縮寫`);
  const undefinedTerms = await page.evaluate(() => [...document.querySelectorAll('button.term')]
    .map(b => b.dataset.term).filter(name => !(pageData.terms[name] || []).every(Boolean) || !pageData.terms[name]));
  assert.deepEqual(undefinedTerms, [], `${label} 縮寫沒有說明`);
  const seen = [];
  for (const handle of handles) if (await handle.isVisible()) seen.push(handle);
  if (!seen.length) return;
  const popup = page.locator('#term-pop');
  await seen[0].click();
  assert.equal(await popup.isVisible(), true, `${label} 點縮寫沒有反應`);
  assert.equal(await seen[0].getAttribute('aria-expanded'), 'true');
  const edge = await popup.evaluate(node => { const r = node.getBoundingClientRect(); return [r.left, innerWidth - r.right]; });
  assert.ok(edge.every(gap => gap >= 0), `${label} 縮寫說明超出畫面`);
  await page.keyboard.press('Escape');
  assert.equal(await popup.isHidden(), true, `${label} Esc 沒有關閉`);
  const last = seen[seen.length - 1];
  await last.focus();
  await page.keyboard.press('Enter');
  assert.equal(await popup.isVisible(), true, `${label} 鍵盤打不開縮寫`);
  await page.locator('h1').first().click();
  assert.equal(await popup.isHidden(), true, `${label} 點外面沒有關閉`);
}

async function checkGlossaryAndPacing(page, base, width) {
  for (const subject of subjects) {
    await page.goto(`${base}/${subject}.html#glossary-list`);
    const box = page.locator('[data-glossary]');
    await box.locator('.term-table').waitFor({ state: 'visible' });
    await page.evaluate(() => HC.mathQueue);
    assert.equal(await box.locator('mjx-merror').count(), 0, `${subject} 對照表公式`);
    await checkLayout(page, `${subject} 對照表 ${width}`);
    const rows = box.locator('tbody tr:not(.term-group)');
    const total = await rows.count();
    assert.equal(Number(await box.locator('[data-term-total]').textContent()), total);
    assert.ok(total >= 40, `${subject} 對照表只有 ${total} 詞`);

    const english = (await rows.nth(3).locator('th .term-word').textContent()).trim();
    await box.locator('[data-term-search]').fill(english.toUpperCase());
    assert.equal(await rows.nth(3).isVisible(), true);
    assert.match(await box.locator('[data-term-status]').textContent(), /^找到 \d+ 個詞/);
    await box.locator('[data-term-search]').fill('查無此詞');
    assert.equal(await box.locator('tbody:visible').count(), 0);
    await box.locator('[data-term-search]').fill('');
    assert.equal(await box.locator('tbody tr:not(.term-group):visible').count(), total);

    await box.getByRole('button', { name: '遮中文' }).click();
    assert.equal(await box.locator('.term-zh.is-masked').count(), total);
    await rows.first().locator('.term-zh').click();
    await rows.nth(1).locator('.term-zh').press('Enter');
    assert.equal(await box.locator('.term-zh.is-masked').count(), total - 2);
    await box.getByRole('button', { name: '遮英文' }).click();
    assert.equal(await box.locator('.term-zh.is-masked').count(), 0);
    assert.equal(await box.locator('th.is-masked').count(), total);
    await box.getByRole('button', { name: '遮英文' }).click();
    assert.equal(await box.locator('.is-masked').count(), 0);
    await checkTermPopup(page, `${base}/${subject}.html`, `${subject} ${width}`);
  }
  for (const subject of ['net', 'sec'].filter(s => subjects.includes(s))) {
    await page.goto(`${base}/${subject}.html#who`);
    await page.locator('#who summary').click();
    await page.locator('#who .who-table').waitFor({ state: 'visible' });
  }
  await page.goto(`${base}/school-nsysu.html`);
  assert.match(await page.locator('#exam-change').textContent(), /線性代數/);
  for (const school of Object.keys(readJSON('data/exam_schedule.json').schools).filter(s => s !== 'nycu')) {
    await page.goto(`${base}/school-${school}.html#pace`);
    await page.locator('#pace .pace-drill').waitFor({ state: 'visible' });
    await checkLayout(page, `${school} 作答節奏 ${width}`);
  }
  // 全局圖：不展開任何卡片就看得到，手機上的字不小於 11px，每一格都連得到步驟。
  for (const [subject, figures] of [['net', 10], ['sec', 7], ['os', 26], ['co', 11]]) {
    await page.goto(`${base}/${subject}.html`);
    await page.evaluate(() => document.fonts.ready);
    const seen = await page.evaluate(() => {
      const figures = [...document.querySelectorAll('#map .concept-figure, .stop-card .concept-figure')];
      const small = figures.flatMap(figure => [...figure.querySelectorAll('*')])
        .filter(node => node.checkVisibility() && [...node.childNodes].some(child => child.nodeType === 3 && child.data.trim()))
        .filter(node => {
          const drawing = node.closest('svg');
          const scale = drawing ? drawing.getBoundingClientRect().width / drawing.viewBox.baseVal.width : 1;
          return parseFloat(getComputedStyle(node).fontSize) * scale < 11;
        }).map(node => node.textContent.trim());
      const spill = figures.flatMap(figure => [...figure.querySelectorAll('svg.ov-svg rect.ov-box, svg.hw rect.box, svg.hw rect.own, svg.hw rect.shared, svg.hw rect.warn, svg.hw rect.ready, svg.hw rect.io, svg.hw rect.idle, svg.fxs rect')]).filter(rect => {
        const outer = rect.getBoundingClientRect();
        let text = rect.nextElementSibling;
        for (; text?.matches('text'); text = text.nextElementSibling) {
          const inner = text.getBoundingClientRect();
          const inside = inner.top >= outer.top - 1 && inner.bottom <= outer.bottom + 1;
          if (inside && inner.left < outer.right && inner.right > outer.left && (inner.left < outer.left || inner.right > outer.right)) return true;
        }
        return false;
      }).length;
      const overlap = figures.flatMap(figure => [...figure.querySelectorAll('svg.hw, svg.fxs')]).filter(drawing => drawing.checkVisibility()).flatMap(drawing => {
        const words = [...drawing.querySelectorAll('text')].map(node => [node.textContent, node.getBoundingClientRect()]);
        return words.flatMap(([word, a], i) => words.slice(i + 1).filter(([, b]) =>
          Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2
          && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > a.height * .35).map(([other]) => `${word}×${other}`));
      });
      const ids = [...document.querySelectorAll('[id]')].map(node => node.id);
      return { overlap, visible: figures.filter(figure => figure.checkVisibility()).length, small, spill,
        broken: [...document.querySelectorAll('#map a[href^="#"], a.map-place')].filter(link => !document.querySelector(link.getAttribute('href'))).length,
        repeated: ids.filter((id, i) => ids.indexOf(id) !== i) };
    });
    assert.ok(seen.visible >= figures, `${subject} 只看得到 ${seen.visible} 張圖`);
    assert.deepEqual(seen.small, [], `${subject} ${width} 圖中有太小的字`);
    // 逐步播放：預設第 1 步，可以往下走
    for (const trace of await page.locator('.stop-card .concept-trace').all()) {
      await trace.getByRole('button', { name: '下一步' }).click();
      assert.match(await trace.getByRole('status').textContent(), /^第 2／/);
    }
    assert.equal(seen.spill, 0, `${subject} ${width} 圖中有字超出方框`);
    assert.deepEqual(seen.overlap, [], `${subject} ${width} 圖中有字疊在一起`);
    assert.equal(seen.broken, 0);
    assert.deepEqual(seen.repeated, []);
    await checkLayout(page, `${subject} 全局圖 ${width}`);
  }
  // 116 新考線代的中山：線代頁不可變灰，並說明還沒有題目。
  await page.goto(`${base}/la.html`);
  const saved = await page.evaluate(() => HC.selectedSchools());
  await page.locator('#school-picker summary').click();
  await page.locator('#school-picker').getByLabel('中山', { exact: true }).check();
  assert.equal(await page.locator('#subject-unavailable').isVisible(), saved.length === 0);
  assert.match(await page.locator('#subject-added').textContent(), /中山 116 學年起改考/);
  assert.equal(await page.locator('#subject-added').isVisible(), true);
  assert.equal(await page.locator('[data-nav-subject=la]').evaluate(node => node.classList.contains('no-exam')), false);
  await page.locator('#schools-reset').click();
  // 列印只留對照表
  await page.goto(`${base}/net.html#glossary-list`);
  await page.evaluate(() => { window.print = () => {}; });
  await page.getByRole('button', { name: '列印這張表' }).click();
  await page.emulateMedia({ media: 'print' });
  assert.equal(await page.locator('.term-table').isVisible(), true);
  assert.equal(await page.locator('#route').isVisible(), false);
  await page.emulateMedia({ media: null });
  await page.evaluate(() => window.dispatchEvent(new Event('afterprint')));
  assert.equal(await page.locator('#route').isVisible(), true);
  console.log(`  ${width}px 對照表、學校考點表、作答節奏通過`);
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
    await checkQuiz(page, base, width);
    await checkReview(page, base, width);
    await checkReviewTabs(page, base, width, errors);
    await checkReviewWithoutStorage(page, base, width, errors);
    await checkSkipRecoveryWithoutWrites(page, base, errors);
    await checkSkipMarks(page, base, width, errors);
    await checkMixedSkip(page, base, width, errors);
    await checkQuizRefill(page, base);
    await checkScheduler(page, base, width);
    await checkReplacement(page, base, width);
    await checkCache(page, base, width);
    await checkNewSimulators(page, base, width);
    await checkConceptVisuals(page, base, width);
    await checkGlossaryAndPacing(page, base, width);
    assert.deepEqual(errors, [], `${width}px 操作時出現 console errors`);
    console.log(`  ${width}px 互動通過：衝刺、個人化、歷年索引、鍵盤分頁、自測歷史、概念連結、錯題本跨分頁與重填、略過混題與復原、MathJax、七個模擬器`);
  } finally {
    await context.close();
  }
}

async function main() {
  if (mirrorCDN) {
    assert.ok(existsSync(path.join(mathCache, 'tex-chtml.js')), `找不到 MathJax 3.2.2：${mathCache}`);
    console.log('以本機同版 MathJax 3.2.2 回應 CDN 請求，Google Fonts 採後備字型。');
  }
  const base = 'https://p6.test';
  const browser = await chromium.launch();
  try {
    await Promise.all(widths.map(width => checkViewport(browser, base, width)));  // 各用獨立的 context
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
