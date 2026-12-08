(() => {
  const tokens = text => text.trim().split(/[\s,，]+/).filter(Boolean);
  const validInteger = (text, max) => /^\d+$/.test(text) && Number(text) <= max;
  const format = new Intl.NumberFormat('zh-TW', { maximumFractionDigits: 2 });

  function setup(id, run, onChange) {
    const panel = byId(id);
    if (!panel) return;
    const form = panel.querySelector('form');
    const errors = panel.querySelector('.sim-errors');
    const output = panel.querySelector('.sim-results');
    const fields = form.elements;
    form.addEventListener('submit', event => {
      event.preventDefault();
      output.replaceChildren();
      errors.textContent = '';
      run(fields, output, message => { errors.textContent = message; });
    });
    if (onChange) {
      form.addEventListener('change', () => onChange(fields));
      onChange(fields);
    }
    form.requestSubmit();
  }

  function metric(root, label, values) {
    const line = el('p', undefined, 'status-banner');
    line.setAttribute('role', 'status');
    line.textContent = label;
    for (const [key, value] of Object.entries(values)) line.dataset[key] = value;
    root.append(line);
  }

  function renderTable(headings, rows, label, className = '') {
    const wrapper = el('div', undefined, 'table-scroll');
    wrapper.tabIndex = 0;
    wrapper.setAttribute('role', 'region');
    wrapper.setAttribute('aria-label', label);
    const table = el('table', undefined, `cmp-table ${className}`);
    const head = table.createTHead().insertRow();
    for (const heading of headings) {
      const th = el('th', heading);
      th.scope = 'col';
      head.append(th);
    }
    const body = table.createTBody();
    for (const row of rows) {
      const tr = body.insertRow();
      for (const value of row) {
        const td = tr.insertCell();
        if (value instanceof HTMLElement) td.append(value);
        else td.textContent = value;
      }
    }
    wrapper.append(table);
    return wrapper;
  }

  function schedule(processes, algorithm, quantum, preemptive) {
    const pending = processes.slice().sort((a, b) => a.arrival - b.arrival || a.order - b.order);
    const ready = [];
    const timeline = [];
    let clock = 0;
    let next = 0;
    const canPreempt = algorithm === 'SRTF' || (algorithm === 'Priority' && preemptive);
    const rank = process => {
      if (algorithm === 'Priority') return process.priority;
      if (algorithm === 'SJF' || algorithm === 'SRTF') return process.remaining;
      return process.arrival;
    };
    const collect = () => {
      while (pending[next]?.arrival <= clock) ready.push(pending[next++]);
    };
    const addSegment = (name, end) => {
      const last = timeline.at(-1);
      if (canPreempt && last?.name === name) last.end = end;
      else timeline.push({ name, start: clock, end });
      clock = end;
    };
    while (next < pending.length || ready.length) {
      collect();
      if (!ready.length) {
        addSegment(null, pending[next].arrival);
        collect();
      }
      if (algorithm !== 'RR') ready.sort((a, b) => rank(a) - rank(b) || a.arrival - b.arrival || a.order - b.order);
      const active = ready.shift();
      let duration = active.remaining;
      if (canPreempt && pending[next]) duration = Math.min(duration, pending[next].arrival - clock);
      if (algorithm === 'RR') duration = Math.min(duration, quantum);
      addSegment(active.name, clock + duration);
      active.remaining -= duration;
      collect();
      if (active.remaining) ready.push(active);
      else active.finish = clock;
    }
    return timeline;
  }

  function runScheduler(fields, output, fail) {
    const lines = fields.processes.value.trim().split(/\n/).map(tokens).filter(row => row.length);
    const algorithm = fields.policy.value;
    const quantum = Number(fields.quantum.value);
    if (!lines.length || lines.length > 24) return fail('請輸入 1 到 24 個行程。');
    const names = new Set();
    const jobs = [];
    for (const [index, [name, arrival, burst, priority = '0', ...extra]] of lines.entries()) {
      if (!/^[\w-]{1,12}$/.test(name) || names.has(name) || !validInteger(arrival, 1000000)
          || !validInteger(burst, 1000000) || Number(burst) === 0 || !validInteger(priority, 1000000)
          || extra.length) {
        return fail(`第 ${index + 1} 筆行程格式有誤。名稱須唯一，可用英數、底線或連字號。時間與優先權須為非負整數，執行時間須大於零。`);
      }
      names.add(name);
      jobs.push({
        name, arrival: Number(arrival), burst: Number(burst), priority: Number(priority),
        remaining: Number(burst), order: index,
      });
    }
    if (algorithm === 'RR') {
      if (!Number.isInteger(quantum) || quantum < 1) return fail('RR 時間片須為正整數。');
      if (jobs.reduce((sum, job) => sum + Math.ceil(job.burst / quantum), 0) > 1000) {
        return fail('時間片總數超過 1000，請縮短行程或調大時間片。');
      }
    }
    const timeline = schedule(jobs, algorithm, quantum, fields.priorityMode.value === 'preemptive');
    const results = jobs.map(job => {
      const turnaround = job.finish - job.arrival;
      return { ...job, turnaround, waiting: turnaround - job.burst };
    });
    const average = key => results.reduce((sum, job) => sum + job[key], 0) / results.length;
    const waiting = average('waiting');
    const turnaround = average('turnaround');
    metric(output, `平均等待時間 ${format.format(waiting)} · 平均回轉時間 ${format.format(turnaround)}`, { waiting, turnaround });

    const chart = el('div', undefined, 'gantt');
    chart.setAttribute('aria-hidden', 'true');
    const intervals = el('ol', undefined, 'timeline-list');
    intervals.setAttribute('aria-label', '甘特圖時間區間');
    const total = timeline.at(-1).end;
    for (const { name, start, end } of timeline) {
      const description = `${start}–${end} ${name ?? '閒置'}`;
      const segment = el('span', name ?? '閒置', `gantt-segment${name === null ? ' idle' : ''}`);
      segment.style.flexBasis = `${(end - start) * 100 / total}%`;
      segment.title = description;
      chart.append(segment);
      intervals.append(el('li', description));
    }
    output.append(el('h5', '甘特圖'), chart, intervals, renderTable(
      ['行程', '到達', '執行', '完成', '等待', '回轉'],
      results.map(job => [job.name, job.arrival, job.burst, job.finish, job.waiting, job.turnaround]),
      '各行程的等待與回轉時間',
    ));
  }

  function replacePages(references, capacity, algorithm) {
    const frames = Array(capacity).fill(null);
    const lastUsed = Array(capacity).fill(-1);
    let faults = 0;
    let first = 0;
    return references.map((page, i) => {
      let position = frames.indexOf(page);
      const hit = position !== -1;
      let evicted = null;
      if (!hit) {
        faults++;
        position = frames.indexOf(null);
        if (position === -1) {
          if (algorithm === 'FIFO') position = first;
          else if (algorithm === 'LRU') position = lastUsed.indexOf(Math.min(...lastUsed));
          else {
            const nextUse = frames.map(value => {
              const next = references.indexOf(value, i + 1);
              return next === -1 ? Infinity : next;
            });
            position = nextUse.indexOf(Math.max(...nextUse));
          }
          evicted = frames[position];
        }
        if (algorithm === 'FIFO') first = (first + 1) % capacity;
        frames[position] = page;
      }
      lastUsed[position] = i;
      return { page, frames: [...frames], position, hit, faults, evicted };
    });
  }

  function runReplacement(fields, output, fail) {
    const pages = tokens(fields.references.value);
    const frames = Number(fields.frames.value);
    if (!pages.length || pages.length > 256 || pages.some(value => !validInteger(value, 1000000000))) {
      return fail('請輸入 1 到 256 個非負整數頁碼，每個頁碼須小於或等於十億。');
    }
    if (!Number.isInteger(frames) || frames < 1 || frames > 16) return fail('頁框數須介於 1 到 16。');
    const trace = replacePages(pages.map(Number), frames, fields.policy.value);
    const faults = trace.at(-1).faults;
    metric(output, `總缺頁 ${faults} 次 · 命中 ${trace.length - faults} 次`, { faults });
    const controls = el('div', undefined, 'controls-bar');
    const previous = el('button', '上一步', 'btn');
    const next = el('button', '下一步', 'btn btn-step');
    const step = el('p');
    step.setAttribute('role', 'status');
    step.className = 'replacement-step';
    const frameList = el('ol', undefined, 'frame-list');
    frameList.setAttribute('aria-label', '目前頁框內容');
    let index = 0;
    function show() {
      const state = trace[index];
      step.textContent = `第 ${index + 1}／${trace.length} 步 · 存取 ${state.page} · ${state.hit ? '命中' : '缺頁'}`
        + (state.evicted === null ? '' : ` · 淘汰 ${state.evicted}`) + ` · 累計缺頁 ${state.faults}`;
      frameList.replaceChildren(...state.frames.map((value, position) => {
        const item = el('li', value ?? '空', position === state.position ? 'current' : '');
        item.setAttribute('aria-label', `頁框 ${position + 1}：${value ?? '空'}`);
        return item;
      }));
      previous.disabled = index === 0;
      next.disabled = index === trace.length - 1;
    }
    previous.addEventListener('click', () => { index--; show(); });
    next.addEventListener('click', () => { index++; show(); });
    controls.append(previous, next);
    output.append(controls, step, frameList);
    show();
  }

  function cacheAccess(addresses, bytes, block, ways) {
    const count = bytes / (block * ways);
    const sets = new Map();
    return addresses.map(address => {
      const blockId = address / BigInt(block);
      const index = blockId % BigInt(count);
      const tag = blockId / BigInt(count);
      const offset = address % BigInt(block);
      if (!sets.has(index)) sets.set(index, new Set());
      const set = sets.get(index);
      const hit = set.delete(tag);
      let evicted = null;
      if (set.size === ways) {
        evicted = set.values().next().value;
        set.delete(evicted);
      }
      set.add(tag);
      return { address, tag, index, offset, hit, evicted };
    });
  }

  function runCache(fields, output, fail) {
    const addresses = tokens(fields.addresses.value);
    const bits = Number(fields.bits.value);
    const bytes = Number(fields.capacity.value);
    const block = Number(fields.block.value);
    const ways = fields.mode.value === 'direct' ? 1 : Number(fields.ways.value);
    const powerOfTwo = number => Number.isInteger(number) && number >= 1 && Number.isInteger(Math.log2(number));
    if (!Number.isInteger(bits) || bits < 1 || bits > 64 || !powerOfTwo(block) || !Number.isInteger(ways)
        || ways < 1 || !powerOfTwo(bytes / (block * ways))) {
      return fail('區塊大小與集合數須為 2 的整數次方。集合數＝快取容量 ÷ 區塊大小 ÷ 關聯度。');
    }
    const offsetBits = Math.log2(block);
    const indexBits = Math.log2(bytes / (block * ways));
    const tagBits = bits - offsetBits - indexBits;
    if (tagBits < 0) return fail('位址寬度不足以容納 index 和 offset。');
    if (!addresses.length || addresses.length > 256 || addresses.some(
      value => !/^(?:\d{1,20}|0x[0-9a-f]{1,16})$/i.test(value) || BigInt(value) >= (1n << BigInt(bits)),
    )) {
      return fail('請輸入 1 到 256 個有效位址，且每個位址都須在設定的寬度之內。');
    }
    const trace = cacheAccess(addresses.map(value => BigInt(value)), bytes, block, ways);
    const hits = trace.filter(step => step.hit).length;
    const misses = trace.length - hits;
    metric(output, `命中 ${hits} 次 · 失誤 ${misses} 次 · 命中率 ${format.format(hits * 100 / trace.length)}%`, { hits, misses });
    const bitField = (number, width) => {
      const cell = el('span', width ? number.toString(2).padStart(width, '0') : '—');
      cell.title = `十進位 ${number}`;
      return cell;
    };
    output.append(renderTable(
      ['步驟', '位址', `Tag\n${tagBits} bit`, `Index\n${indexBits} bit`, `Offset\n${offsetBits} bit`, '結果'],
      trace.map(({ address, tag, index, offset, hit, evicted }, i) => {
        const outcome = el('span', hit ? '命中' : '失誤', hit ? 'hit' : 'miss');
        if (evicted !== null) outcome.append(el('small', `淘汰 tag ${evicted.toString(2).padStart(tagBits, '0')}`));
        return [i + 1, `0x${address.toString(16).toUpperCase()}`, bitField(tag, tagBits),
          bitField(index, indexBits), bitField(offset, offsetBits), outcome];
      }),
      '快取存取與位址位元切分', 'cache-table',
    ));
  }

  setup('scheduler', runScheduler, fields => {
    fields.quantum.disabled = fields.policy.value !== 'RR';
    fields.priorityMode.disabled = fields.policy.value !== 'Priority';
  });
  setup('replacement', runReplacement);
  setup('cache', runCache, fields => { fields.ways.disabled = fields.mode.value === 'direct'; });
})();
