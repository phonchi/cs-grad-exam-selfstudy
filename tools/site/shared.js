'use strict';

const byId = id => document.getElementById(id);
const pageData = JSON.parse(byId('page-data').textContent);
const HC = {
  mathQueue: Promise.resolve(),
  retype(root) {
    const mathjax = window.MathJax;
    if (!mathjax?.typesetPromise) return;
    HC.mathQueue = HC.mathQueue
      .then(() => mathjax.startup.promise)
      .then(() => root.isConnected && mathjax.typesetPromise([root]))
      .catch(error => console.error('MathJax 排版失敗', error));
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

function revealMath(details) {
  const content = details.querySelector(':scope > .lazy-math');
  if (content) {
    content.classList.remove('lazy-math');
    HC.retype(content);
  }
}

document.addEventListener('toggle', event => {
  if (event.target.tagName === 'DETAILS' && event.target.open) revealMath(event.target);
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
      window.scrollTo(0, window.scrollY + target.getBoundingClientRect().top - 16);
    });
  }
}

window.addEventListener('hashchange', revealHash);
window.addEventListener('load', () => HC.retype(byId('main')), { once: true });
revealHash();

function el(tag, value, className) {
  const node = document.createElement(tag);
  if (value !== undefined) node.textContent = value;
  if (className) node.className = className;
  return node;
}
