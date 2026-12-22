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
  // 本機紀錄的儲存鍵。各站同網域、共用 localStorage，所以 progressSite 有值的站用自己的鍵；
  // 第一次開啟時先複製一份原本共用的紀錄，之後各記各的。沒有舊紀錄就存 null，表示已經分開過。
  storageKey(name) {
    const shared = `cs-grad-exam:${name}`;
    if (!pageData.progressSite) return shared;
    const own = `cs-grad-exam-${pageData.progressSite}:${name}`;
    let old;
    try {
      if (localStorage.getItem(own) !== null) return own;
      old = localStorage.getItem(shared) ?? 'null';
    } catch {
      return own; // 瀏覽器禁止讀取：之後恢復時也不能寫進另一站的紀錄
    }
    try {
      localStorage.setItem(own, old);
      return own;
    } catch {
      return shared; // 空間不足而複製失敗：至少還讀得到舊紀錄
    }
  },
};
// 不論先開哪一頁，所有紀錄都在這時分開。
const guideKey = HC.storageKey('guide-v1');
const subjectKey = HC.storageKey('subject-v1');
const preparedKey = HC.storageKey('prepared-v1');
const schoolKey = HC.storageKey('schools');
const reviewKey = HC.storageKey('review-v2');
const legacyKey = HC.storageKey('wrong-v1');
const notesKey = HC.storageKey('notes-v2');
const lastKey = HC.storageKey('last-study');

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
    link.title = hasExam ? '' : '所選學校的收錄卷未見此科考次';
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

const dayMs = 86400000;

function readLocal(key, fallback, onReadError = fallback) {
  let raw;
  try {
    raw = localStorage.getItem(key);
  } catch {
    return onReadError;
  }
  try {
    return JSON.parse(raw) ?? fallback;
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

const readFailed = Symbol('localStorage read failed');
const unsavedReview = new Map();
const isSkipped = entry => Number.isFinite(entry?.skipped);

function readReview() {
  const saved = readLocal(reviewKey, {}, readFailed);
  const legacy = readLocal(legacyKey, [], readFailed);
  if (saved === readFailed || legacy === readFailed) return null;
  const review = Object.assign(Object.create(null), saved && typeof saved === 'object' ? saved : {});
  const now = Date.now();
  for (const [id, entry] of Object.entries(review)) {
    if (!isSkipped(entry) && !Number.isFinite(entry?.added)) {
      // Older review-v2 entries recorded the scheduled time as `due`.
      review[id] = { added: Number.isFinite(entry?.due) ? entry.due : now };
    }
  }
  for (const id of Array.isArray(legacy) ? legacy : []) {
    if (!Object.hasOwn(review, id)) review[id] = { added: now };
  }
  return review;
}

let storedReview = readReview() ?? Object.create(null);
let notes = Object.assign(Object.create(null), readLocal(notesKey, {}));
let last = readLocal(lastKey, null);

function reviewEntry(id) {
  return unsavedReview.has(id) ? unsavedReview.get(id) : storedReview[id] ?? null;
}

function reviewIds() {
  return [...new Set([...Object.keys(storedReview), ...unsavedReview.keys()])];
}

function refreshStoredReview() {
  const latest = readReview();
  if (latest === null) return false;
  storedReview = latest;
  return true;
}

HC.review = id => {
  const entry = reviewEntry(id);
  return isSkipped(entry) ? null : entry;
};
HC.skipped = id => isSkipped(reviewEntry(id));
// 紀錄裡可能有另一站才有的題目：資料保留，但不算進本站的錯題數
const siteQuestions = new Set(pageData.questionIds ?? pageData.questions?.map(question => question.id));
HC.wrongCount = () => reviewIds().filter(id => siteQuestions.has(id) && HC.review(id)).length;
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
function saveReviewEntry(id, { entry, saved = entry }, canRead) {
  const next = Object.assign(Object.create(null), storedReview);
  if (saved) next[id] = saved;
  else delete next[id];
  if (!canRead || !writeLocal(reviewKey, next)) {
    unsavedReview.set(id, entry);
    return false;
  }
  storedReview = next;
  unsavedReview.delete(id);
  // Undo can restore a page-only value over the restored saved value.
  if (entry?.added !== saved?.added || entry?.skipped !== saved?.skipped) unsavedReview.set(id, entry);
  try {
    // 有自己鍵的站留下 null，下次開啟才不會又把舊錯題複製回來
    if (pageData.progressSite) localStorage.setItem(`cs-grad-exam-${pageData.progressSite}:wrong-v1`, 'null');
    else localStorage.removeItem(legacyKey);
  } catch { /* Storage can be blocked. */ }
  return true;
}

function updateReview(id, change) {
  const update = () => {
    if (id === undefined) refreshStoredReview();
    const targets = id === undefined ? reviewIds().filter(HC.skipped) : [id];
    const ids = [];
    let stored = true;
    for (const target of targets) {
      const canRead = refreshStoredReview();
      const next = change({
        entry: reviewEntry(target),
        saved: storedReview[target] ?? null,
        pending: unsavedReview.has(target),
      });
      if (!next) continue;
      if (!saveReviewEntry(target, next, canRead)) stored = false;
      ids.push(target);
    }
    document.dispatchEvent(new CustomEvent('reviewchange', { detail: { ids } }));
    return stored;
  };
  // Serialize cross-tab updates where the browser provides Web Locks.
  return navigator.locks ? navigator.locks.request(reviewKey, update).catch(() => update()) : update();
}

HC.restoreSkipped = id => updateReview(id, ({ entry }) => isSkipped(entry) ? { entry: null } : null);

const reviewControls = new WeakMap();
const reviewWarning = '此瀏覽器目前無法保存';
HC.reviewButtons = (root, id) => {
  const wrong = el('button', '答錯', 'btn');
  const correct = el('button', '已熟', 'btn');
  const skip = el('button', '略過混題', 'btn');
  const feedbackRow = el('span', undefined, 'review-feedback');
  const status = el('span', '', 'small muted');
  const undoButton = el('button', '復原', 'btn');
  let undo = null;
  let state;
  status.setAttribute('role', 'status');
  root.dataset.reviewId = id;
  feedbackRow.append(status, undoButton);
  root.replaceChildren(wrong, correct, skip, feedbackRow);
  for (const button of [wrong, correct, skip, undoButton]) button.type = 'button';

  const feedback = (label, stored) => {
    status.textContent = stored ? label : [label, reviewWarning].filter(Boolean).join(' · ');
  };
  const sync = () => {
    if (undo && reviewEntry(id)?.skipped !== undo.mark.skipped) undo = null;
    undoButton.hidden = !undo;
    const label = HC.skipped(id) ? '已略過混題' : HC.review(id) ? '在錯題本中' : '';
    if (state === label) return;
    state = label;
    wrong.setAttribute('aria-pressed', String(Boolean(HC.review(id))));
    skip.setAttribute('aria-pressed', String(HC.skipped(id)));
    feedback(state, true);
  };
  wrong.addEventListener('click', async () => {
    const stored = await updateReview(id, ({ entry }) => ({
      entry: !entry || isSkipped(entry) ? { added: Date.now() } : entry,
    }));
    feedback(state, stored);
  });
  correct.addEventListener('click', async () => {
    const stored = await updateReview(id, () => ({ entry: null }));
    feedback(state || '已熟', stored);
  });
  skip.addEventListener('click', async () => {
    let transition;
    const stored = await updateReview(id, previous => {
      if (isSkipped(previous.entry)) return null;
      const mark = { skipped: Date.now() };
      transition = { previous, mark };
      return { entry: mark };
    });
    if (transition && reviewEntry(id) === transition.mark) undo = transition;
    sync();
    if (transition) feedback(state, stored);
  });
  undoButton.addEventListener('click', async () => {
    const { previous, mark } = undo;
    const stored = await updateReview(id, ({ entry, saved, pending }) => entry?.skipped === mark.skipped
      ? { entry: previous.entry, saved: pending ? saved : previous.saved }
      : null);
    sync();
    feedback(state || '已恢復抽題', stored);
    skip.focus();
  });
  reviewControls.set(root, sync);
  sync();
};
document.querySelectorAll('[data-review-id]').forEach(root => HC.reviewButtons(root, root.dataset.reviewId));
document.addEventListener('reviewchange', () => {
  document.querySelectorAll('[data-review-id]').forEach(root => reviewControls.get(root)?.());
});
window.addEventListener('storage', event => {
  if (event.key === schoolKey || event.key === null) readSchools();
  if (event.key === reviewKey || event.key === legacyKey || event.key === null) {
    if (refreshStoredReview()) {
      document.dispatchEvent(new CustomEvent('reviewchange', { detail: { remote: true } }));
    }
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
