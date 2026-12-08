'use strict';

const byId = id => document.getElementById(id);
const pageData = JSON.parse(byId('page-data').textContent);
const HC = {
  mathQueue: Promise.resolve(),
  retype(root) {
    const mathjax = window.MathJax;
    if (!mathjax?.typesetPromise) {
      HC.markWide(root);
      return;
    }
    return HC.mathQueue = HC.mathQueue
      .then(() => mathjax.startup.promise)
      .then(() => root.isConnected && mathjax.typesetPromise([root]))
      .then(() => HC.markWide(root))
      .catch(error => console.error('MathJax 排版失敗', error));
  },
  // 量測公式與表格：比容器寬才處理。區塊公式先縮字級（最小 70%）塞進容器，
  // （手機 55%）仍放不下才加 .is-wide（才會出現捲軸）；其餘一律不捲動。
  markWide(root = document) {
    const blockOf = el => {
      let node = el.parentElement;
      while (node && getComputedStyle(node).display.startsWith('inline')) node = node.parentElement;
      return node || document.body;
    };
    root.querySelectorAll('mjx-container, .table-scroll, .site-nav').forEach(el => {
      if (!el.getClientRects().length) return;
      el.classList.remove('is-wide');
      const display = el.getAttribute('display') === 'true';
      const minScale = innerWidth < 600 ? 0.55 : 0.7;
      if (el.matches('mjx-container')) el.style.fontSize = '';
      if (el.matches('mjx-container') && !display) {
        const room = blockOf(el).clientWidth;
        const width = el.getBoundingClientRect().width;
        if (width > room + 2 && room / width >= minScale) el.style.fontSize = `${Math.floor(room / width * 98)}%`;
        el.classList.toggle('is-wide', el.getBoundingClientRect().width > room + 2);
        return;
      }
      if (display && el.scrollWidth > el.clientWidth + 2) {
        const ratio = el.clientWidth / el.scrollWidth;
        if (ratio >= minScale) el.style.fontSize = `${Math.floor(ratio * 98)}%`;
      }
      el.classList.toggle('is-wide', el.scrollWidth > el.clientWidth + 2);
    });
  },
  saved(key) {
    try {
      const value = JSON.parse(localStorage.getItem(key));
      return new Set(Array.isArray(value) ? value : []);
    } catch {
      return new Set();
    }
  },
  save(key, values) {
    try {
      localStorage.setItem(key, JSON.stringify([...values]));
      return true;
    } catch {
      return false;
    }
  },
};

let wideTimer;
window.addEventListener('resize', () => {
  clearTimeout(wideTimer);
  wideTimer = setTimeout(() => HC.markWide(), 150);
});
window.addEventListener('load', () => {
  HC.markWide();
  const nav = document.querySelector('.site-nav.is-wide');
  const current = nav?.querySelector('[aria-current="page"]');
  if (current) {
    nav.scrollLeft = Math.max(0, current.getBoundingClientRect().right - nav.getBoundingClientRect().right + 12);
  }
});

function revealMath(details) {
  const content = details.querySelector(':scope > .lazy-math');
  if (content) {
    content.classList.remove('lazy-math');
    HC.retype(content);
  }
}

document.addEventListener('toggle', event => {
  if (event.target.tagName === 'DETAILS' && event.target.open) {
    revealMath(event.target);
    HC.markWide(event.target);
  }
}, true);

function revealHash() {
  let id;
  try {
    id = decodeURIComponent(location.hash.slice(1));
  } catch {
    return;
  }
  const target = byId(id);
  if (!target) return;
  const ancestors = [];
  for (let node = target; node; node = node.parentElement) {
    if (node.tagName === 'DETAILS') ancestors.unshift(node);
  }
  if (ancestors.length) {
    for (const details of ancestors) {
      details.open = true;
      revealMath(details);
    }
    requestAnimationFrame(() => {
      window.scrollTo(0, window.scrollY + target.getBoundingClientRect().top
        - parseInt(getComputedStyle(target).scrollMarginTop, 10));
    });
  }
}

window.addEventListener('hashchange', revealHash);
window.addEventListener('load', () => {
  HC.retype(byId('main'));
  revealHash();
}, { once: true });

const schoolKey = 'cs-grad-exam:schools';
const allSchools = Object.keys(pageData.schools);
const schoolInputs = [...byId('school-picker').querySelectorAll('input[type="checkbox"]')];
let pickedSchools = new Set();

HC.selectedSchools = () => pickedSchools.size ? [...pickedSchools] : allSchools;
HC.schoolCounts = topic => HC.selectedSchools().reduce(([hits, total], school) => {
  const [schoolHits, schoolTotal] = topic.counts[school] || [0, 0];
  return [hits + schoolHits, total + schoolTotal];
}, [0, 0]);
HC.rankTopics = (topics, fallback = false) => topics.map(topic => {
  const [hits, total] = HC.schoolCounts(topic);
  return { ...topic, hits, total, selectedRate: total ? hits / total : fallback ? topic.rate : 0 };
}).sort((a, b) => b.selectedRate - a.selectedRate || b.points - a.points || a.id.localeCompare(b.id));
HC.percent = rate => `${Math.round(rate * 100)}%`;

function updateSchools() {
  const selected = HC.selectedSchools();
  for (const input of schoolInputs) input.checked = pickedSchools.has(input.value);
  byId('school-count').textContent = pickedSchools.size && selected.length !== allSchools.length
    ? (selected.length === 1 ? pageData.schools[selected[0]] : `${selected.length} 校`) : '全部';
  for (const link of document.querySelectorAll('[data-nav-subject]')) {
    const hasExam = pageData.offered[link.dataset.navSubject].some(school => selected.includes(school));
    link.classList.toggle('no-exam', !hasExam);
    link.title = hasExam ? '' : '你選的學校不考這科';
  }
  document.dispatchEvent(new Event('schoolschange'));
}

function readSchools() {
  pickedSchools = new Set([...HC.saved(schoolKey)].filter(school => allSchools.includes(school)));
  updateSchools();
}

for (const input of schoolInputs) {
  input.addEventListener('change', () => {
    if (input.checked) pickedSchools.add(input.value);
    else pickedSchools.delete(input.value);
    HC.save(schoolKey, pickedSchools);
    updateSchools();
  });
}
byId('schools-reset').addEventListener('click', () => {
  pickedSchools.clear();
  HC.save(schoolKey, pickedSchools);
  updateSchools();
});
const picker = byId('school-picker');
document.addEventListener('click', event => {
  if (picker.open && !picker.contains(event.target)) picker.open = false;
});
picker.addEventListener('keydown', event => {
  if (event.key === 'Escape' && picker.open) {
    picker.open = false;
    picker.querySelector('summary').focus();
  }
});
readSchools();

const reviewKey = 'cs-grad-exam:review-v2';
const legacyKey = 'cs-grad-exam:wrong-v1';
const notesKey = 'cs-grad-exam:notes-v2';
const lastKey = 'cs-grad-exam:last-study';
const dayMs = 86400000;

function readLocal(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}

function writeLocal(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

function readReview(fallback = {}) {
  const saved = readLocal(reviewKey, fallback);
  const review = Object.assign(Object.create(null), saved && typeof saved === 'object' ? saved : {});
  const legacy = HC.saved(legacyKey);
  if (legacy.size) {
    for (const id of legacy) {
      if (!Object.hasOwn(review, id)) review[id] = { streak: 0, due: Date.now() };
    }
    if (writeLocal(reviewKey, review)) {
      try { localStorage.removeItem(legacyKey); } catch { /* Storage can be blocked. */ }
    }
  }
  return review;
}

let review = readReview();
let notes = Object.assign(Object.create(null), readLocal(notesKey, {}));
let last = readLocal(lastKey, null);
HC.review = id => review[id] || null;
HC.wrongCount = () => Object.keys(review).length;
HC.isDue = id => Boolean(review[id] && review[id].due <= Date.now());
HC.note = id => notes[id] || '';
HC.saveNote = (id, value) => {
  notes = Object.assign(Object.create(null), readLocal(notesKey, notes), { [id]: value });
  return writeLocal(notesKey, notes);
};
HC.lastStudy = () => last;
HC.remember = (href, label) => {
  last = { href, label };
  writeLocal(lastKey, last);
};
HC.markAnswer = (id, correct) => {
  review = readReview(review);
  if (correct) {
    if (review[id]) {
      const streak = review[id].streak + 1;
      const interval = [null, 3, 7][streak];
      if (interval) review[id] = { streak, due: Date.now() + dayMs * interval };
      else delete review[id];
    }
  } else {
    review[id] = { streak: 0, due: Date.now() + dayMs };
  }
  const stored = writeLocal(reviewKey, review);
  document.dispatchEvent(new Event('reviewchange'));
  return stored;
};

const dueFormat = new Intl.DateTimeFormat('zh-TW', {
  timeZone: 'Asia/Taipei', month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
});
HC.reviewButtons = (root, id) => {
  const wrong = el('button', '答錯', 'btn');
  const correct = el('button', '已熟', 'btn');
  const status = el('span', '', 'small muted');
  status.setAttribute('role', 'status');
  root.dataset.reviewId = id;
  root.replaceChildren(wrong, correct, status);
  for (const [button, success] of [[wrong, false], [correct, true]]) {
    button.type = 'button';
    button.addEventListener('click', () => {
      const stored = HC.markAnswer(id, success);
      if (!stored) status.textContent += ' · 此瀏覽器目前無法保存';
      if (success && !review[id]) status.textContent = stored ? '已熟' : '已熟 · 此瀏覽器目前無法保存';
      correct.disabled = success; // Each attempt can advance the schedule once.
    });
  }
  updateReviewButtons(root);
};

function updateReviewButtons(root) {
  const id = root.dataset.reviewId;
  const entry = review[id];
  root.querySelector('button').setAttribute('aria-pressed', String(Boolean(entry)));
  root.querySelector('[role="status"]').textContent = entry
    ? (HC.isDue(id) ? '錯題本 · 已到期' : `錯題本 · ${dueFormat.format(entry.due)} 到期`) : '';
}
document.querySelectorAll('[data-review-id]').forEach(root => HC.reviewButtons(root, root.dataset.reviewId));
document.addEventListener('reviewchange', () => {
  document.querySelectorAll('[data-review-id]').forEach(updateReviewButtons);
});
window.addEventListener('storage', event => {
  if (event.key === schoolKey || event.key === null) readSchools();
  if (event.key === reviewKey || event.key === legacyKey || event.key === null) {
    review = readReview();
    document.dispatchEvent(new Event('reviewchange'));
  }
  if (event.key === lastKey) {
    last = readLocal(lastKey, null);
    document.dispatchEvent(new Event('laststudychange'));
  }
});

function el(tag, value, className) {
  const node = document.createElement(tag);
  if (value !== undefined) node.textContent = value;
  if (className) node.className = className;
  return node;
}
