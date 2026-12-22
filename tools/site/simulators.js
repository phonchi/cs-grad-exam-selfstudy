(() => {
  const tokens = text => text.trim().split(/[\s,，]+/).filter(Boolean);
  const validInteger = (text, max) => /^\d+$/.test(text) && Number(text) <= max;
  const format = new Intl.NumberFormat('zh-TW', { maximumFractionDigits: 2 });

  function setup(id, run, onChange, guessFirst = false) {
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
      HC.markWide(output);
    });
    if (onChange) {
      form.addEventListener('change', () => onChange(fields));
      onChange(fields);
    }
    if (guessFirst) {
      form.addEventListener('input', () => {
        output.replaceChildren();
        errors.textContent = '';
      });
    } else form.requestSubmit();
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
    if (fields.guess.value !== '') guessResult(output, Number(fields.guess.value) === hits, `命中 ${hits} 次`);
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

  // Build the solution after a guess, then reveal one calculation at a time.
  function steps(root, count, draw) {
    const controls = el('div', undefined, 'controls-bar');
    const previous = el('button', '上一步', 'btn');
    const next = el('button', '下一步', 'btn btn-step');
    const progress = el('span', undefined, 'small muted');
    const stage = el('div');
    progress.setAttribute('role', 'status');
    previous.type = next.type = 'button';
    controls.append(previous, next, progress);
    root.append(controls, stage);
    let index = 0;
    function render() {
      stage.replaceChildren();
      draw(stage, index);
      previous.disabled = index === 0;
      next.disabled = index === count - 1;
      progress.textContent = `第 ${index + 1}／${count} 步`;
      HC.markWide(stage);
    }
    previous.addEventListener('click', () => { index--; render(); });
    next.addEventListener('click', () => { index++; render(); });
    render();
  }

  function guessResult(root, correct, answer) {
    root.append(el('p', `${correct ? '猜對了' : '核對答案'} · ${answer}`, 'small muted'));
  }

  const registers = [
    'zero', 'at', 'v0', 'v1', 'a0', 'a1', 'a2', 'a3', 't0', 't1', 't2', 't3', 't4', 't5', 't6', 't7',
    's0', 's1', 's2', 's3', 's4', 's5', 's6', 's7', 't8', 't9', 'k0', 'k1', 'gp', 'sp', 'fp', 'ra',
  ];
  const instructionForms = [
    [/^(?:add|addu|sub|subu|and|or|xor|nor|slt|sltu)$/, ['reg', 'reg', 'reg'], 0, [1, 2]],
    [/^(?:addi|addiu|andi|ori|xori|slti|sltiu|sll|srl|sra)$/, ['reg', 'reg', 'imm'], 0, [1]],
    [/^lui$/, ['reg', 'imm'], 0, []],
    [/^lw$/, ['reg', 'mem'], 0, [1]],
    [/^sw$/, ['reg', 'mem'], -1, [1, 0]],
    [/^b(?:eq|ne)$/, ['reg', 'reg', 'target'], -1, [0, 1]],
    [/^nop$/, [], -1, []],
  ];
  const registerNumber = raw => {
    if (!/^\$(?:\d+|[a-z][a-z\d]*)$/i.test(raw)) return -1;
    const text = raw.slice(1).toLowerCase();
    if (/^\d+$/.test(text)) return Number(text) <= 31 ? Number(text) : -1;
    return text === 's8' ? 30 : registers.indexOf(text);
  };
  const immediate = /^[+-]?(?:\d+|0x[\da-f]+)$/i;

  function decodeInstruction(line) {
    const [, rawOp, rawOperands = ''] = line.match(/^(\w+)(?:\s+(.*))?$/) || [];
    const op = rawOp?.toLowerCase();
    const form = instructionForms.find(([pattern]) => pattern.test(op));
    if (!form) return null;
    const [, types, writes, sources] = form;
    const operands = rawOperands ? rawOperands.split(',').map(x => x.trim()) : [];
    if (operands.length !== types.length) return null;
    const values = operands.map((operand, i) => {
      if (types[i] === 'reg') return registerNumber(operand);
      if (types[i] === 'imm') return immediate.test(operand) ? 0 : -1;
      if (types[i] === 'target') return immediate.test(operand) || /^[\w.]+$/.test(operand) ? 0 : -1;
      const offset = operand.match(/^([^()]*)\(\s*([^() ]+)\s*\)$/);
      return offset && (!offset[1].trim() || immediate.test(offset[1].trim())) ? registerNumber(offset[2]) : -1;
    });
    if (values.includes(-1)) return null;
    return { line, op, destination: values[writes], sources: sources.map(i => values[i]),
      branch: op === 'beq' || op === 'bne' };
  }

  function runPipeline(fields, output, fail) {
    const lines = fields.instructions.value.split('\n').map(line => line.split('#')[0].trim()).filter(Boolean);
    if (lines.length < 3 || lines.length > 6) return fail('請輸入 3 到 6 道指令。');
    const instructions = lines.map(decodeInstruction);
    const invalid = instructions.indexOf(null);
    if (invalid !== -1) return fail(`第 ${invalid + 1} 道指令的格式有誤，或此操作未支援。`);
    const forwarding = fields.forwarding.value === 'yes';
    const guess = Number(fields.guess.value);
    const producers = new Map();
    const timeline = [];
    let dataStalls = 0;
    let branchStalls = 0;
    for (const instruction of instructions) {
      const previous = timeline.at(-1);
      // A stalled ID holds IF. A branch allows the next fetch only after its ID resolves.
      const firstIF = previous ? (previous.branch ? previous.id + 1 : previous.firstID) : 1;
      const lastIF = previous && !previous.branch ? previous.id : firstIF;
      const firstID = lastIF + 1;
      let id = firstID;
      if (previous?.branch) branchStalls++;
      instruction.sources.forEach((register, i) => {
        const producer = producers.get(register);
        if (!producer) return;
        const available = forwarding
          ? producer.id + (producer.op === 'lw' ? 3 : 2) : producer.id + 3;
        const needAfterID = !forwarding || instruction.branch ? 0
          : instruction.op === 'sw' && i === 1 ? 2 : 1;
        id = Math.max(id, available - needAfterID);
      });
      const step = { ...instruction, firstIF, firstID, id };
      dataStalls += id - firstID;
      timeline.push(step);
      if (instruction.destination > 0) producers.set(instruction.destination, step);
    }
    const cycles = timeline.at(-1).id + 3;
    const stalls = dataStalls + branchStalls;
    const cycleLabels = Array.from({ length: cycles }, (_, i) => i + 1);
    steps(output, timeline.length, (root, i) => {
      const visibleCycles = cycleLabels.slice(0, timeline[i].id + 3);
      const rows = timeline.slice(0, i + 1).map(step => {
        const stages = visibleCycles.map(cycle => {
          if (cycle >= step.firstIF && cycle < step.firstID) return cycle === step.firstIF ? 'IF' : 'IF*';
          if (cycle >= step.firstID && cycle < step.id) return 'ID*';
          return ['ID', 'EX', 'MEM', 'WB'][cycle - step.id] || '';
        });
        return [step.line, ...stages];
      });
      root.append(renderTable(['指令', ...visibleCycles], rows, '五級 MIPS 管線時序', 'pipeline-table'));
      root.append(el('p', 'IF* 表示取指等待，ID* 表示解碼階段停等。', 'small muted'));
      if (i === timeline.length - 1) {
        metric(root, `Stall ${stalls} 拍（資料 ${dataStalls}，分支 ${branchStalls}） · 共 ${cycles} 週期`,
          { stalls, cycles, dataStalls, branchStalls });
        guessResult(root, guess === cycles, `總週期數 ${cycles}`);
      }
    });
  }

  function unsigned(text) {
    const value = text.trim();
    return /^(?:\d{1,24}|0x[\da-f]{1,20})$/i.test(value) ? BigInt(value) : null;
  }

  function runPaging(fields, output, fail) {
    const size = unsigned(fields.size.value);
    const address = unsigned(fields.address.value);
    const guess = unsigned(fields.guess.value);
    if (!size || (size & (size - 1n)) || address === null || guess === null) {
      return fail('頁大小須為 2 的整數次方，位址須為非負十進位或十六進位整數。');
    }
    const pages = new Map();
    for (const line of fields.pages.value.trim().split('\n').filter(line => line.trim())) {
      const pair = tokens(line).map(unsigned);
      if (pair.length !== 2 || pair.includes(null) || pages.has(pair[0])) {
        return fail('每行須有頁號與頁框號，頁號不可重複。');
      }
      pages.set(...pair);
    }
    const page = address / size;
    const offset = address % size;
    const frame = pages.get(page);
    if (frame === undefined) return fail(`分頁表找不到頁號 ${page}，請補上對應頁框後再驗算。`);
    const physical = frame * size + offset;
    const hitRate = Number(fields.hitRate.value) / 100;
    const tlb = Number(fields.tlb.value);
    const memory = Number(fields.memory.value);
    const eat = tlb + (2 - hitRate) * memory;
    if (!Number.isFinite(eat)) return fail('存取時間過大。');
    steps(output, 3, (root, i) => {
      metric(root, `頁號 ${page} · 位移 ${offset}（${address} ÷ ${size} 的商與餘數）`, { page, offset });
      if (i >= 1) {
        metric(root, `頁框 ${frame} · 實體位址 ${frame} × ${size} ＋ ${offset} ＝ ${physical}`, { frame, physical });
        guessResult(root, guess === physical, `實體位址 ${physical}`);
      }
      if (i >= 2) {
        root.append(el('p', `TLB 命中需 ${tlb + memory} ns，未命中需 ${tlb + 2 * memory} ns。`));
        metric(root, `有效存取時間 ${format.format(eat)} ns（以命中率加權平均）`, { eat });
      }
    });
  }

  function runDijkstra(fields, output, fail) {
    const start = fields.start.value.trim();
    const target = fields.target.value.trim();
    const guess = fields.guess.value.trim();
    const vertex = /^[\p{L}\p{N}_-]{1,20}$/u;
    const lines = fields.edges.value.trim().split('\n').filter(line => line.trim());
    if (!vertex.test(start) || !vertex.test(target) || lines.length > 200
        || !guess || (guess !== '∞' && (!Number.isFinite(Number(guess)) || Number(guess) < 0))) {
      return fail('請輸入有效頂點與非負距離（或 ∞），邊數最多 200 條。');
    }
    const edges = new Map([[start, []], [target, []]]);
    for (const line of lines) {
      const [from, to, raw, extra] = tokens(line);
      const cost = Number(raw);
      if (extra !== undefined || !from || !to || !vertex.test(from) || !vertex.test(to)
          || !Number.isFinite(cost) || cost < 0 || cost > 1e12) {
        return fail('每行須為起點、終點、非負權重（最大 10^12）。');
      }
      if (!edges.has(from)) edges.set(from, []);
      if (!edges.has(to)) edges.set(to, []);
      edges.get(from).push([to, cost]);
    }
    const nodes = [...edges.keys()].sort((a, b) => a.localeCompare(b));
    const distance = new Map(nodes.map(node => [node, node === start ? 0 : Infinity]));
    const fixed = new Set();
    const trace = [{ node: null, fixed: [], distance: new Map(distance) }];
    for (let i = 0; i < nodes.length; i++) {
      let next;
      let best = Infinity;
      for (const node of nodes) {
        if (fixed.has(node) || distance.get(node) >= best) continue;
        next = node;
        best = distance.get(node);
      }
      if (next === undefined) break;
      fixed.add(next);
      for (const [to, cost] of edges.get(next)) {
        distance.set(to, Math.min(distance.get(to), best + cost));
      }
      trace.push({ node: next, fixed: [...fixed], distance: new Map(distance) });
    }
    const display = number => Number.isFinite(number) ? String(Number(number.toPrecision(15))) : '∞';
    steps(output, trace.length, (root, i) => {
      const step = trace[i];
      metric(root, `選中 ${step.node ?? '—'} · 已確定集合 {${step.fixed.join(', ')}}`, { vertex: step.node ?? '' });
      const table = renderTable(['頂點', 'dist', '已確定'], nodes.map(node =>
        [node, display(step.distance.get(node)), step.fixed.includes(node) ? '是' : '—']), '最短距離表');
      root.append(table);
      if (i === trace.length - 1) {
        const result = display(distance.get(target));
        metric(root, `從 ${start} 到 ${target} 的最短距離 ${result}`, { distance: result });
        guessResult(root, guess === result || (result !== '∞' && Number(guess) === Number(result)),
          `${target} 的最短距離 ${result}`);
      }
    });
  }

  function runSubnet(fields, output, fail) {
    const match = fields.network.value.trim().match(/^(\d{1,3}(?:\.\d{1,3}){3})\/(\d{1,2})$/);
    const octets = match?.[1].split('.').map(Number);
    const prefix = Number(match?.[2]);
    const count = Number(fields.count.value);
    const guess = Number(fields.guess.value);
    if (!octets || octets.some(octet => octet > 255) || prefix > 32 || !Number.isSafeInteger(count)
        || count < 1 || count > 2 ** (32 - prefix)) {
      return fail('請輸入有效 IPv4 位址與前綴，子網數不可超過原網段的位址數。');
    }
    const size = 2 ** (32 - prefix);
    const ip = octets.reduce((n, octet) => n * 256 + octet, 0);
    const base = Math.floor(ip / size) * size;
    const borrowed = Math.ceil(Math.log2(count));
    const newPrefix = prefix + borrowed;
    const block = 2 ** (32 - newPrefix);
    const dotted = number => [24, 16, 8, 0].map(shift => (number >>> shift) & 255).join('.');
    const mask = dotted(2 ** 32 - block);
    const pageSize = 8;
    steps(output, Math.ceil(count / pageSize) + 1, (root, step) => {
      metric(root, `借 ${borrowed} 位元 · 新前綴 /${newPrefix} · 子網遮罩 ${mask} · 每段 ${block} 個位址`,
        { prefix: newPrefix, mask, block });
      guessResult(root, newPrefix === guess, `新前綴 /${newPrefix}`);
      if (step === 0) return;
      const from = (step - 1) * pageSize;
      const rows = [];
      for (let i = from; i < Math.min(count, from + pageSize); i++) {
        const first = base + i * block;
        const last = first + block - 1;
        const network = `${dotted(first)}/${newPrefix}`;
        const range = newPrefix === 32 ? dotted(first)
          : newPrefix === 31 ? `${dotted(first)}–${dotted(last)}`
          : `${dotted(first + 1)}–${dotted(last - 1)}`;
        rows.push([i + 1, network, newPrefix >= 31 ? '—' : dotted(last), range]);
      }
      root.append(renderTable(['子網', '網路位址', '廣播位址', '可用範圍'], rows, '子網切割結果', 'subnet-table'));
    });
  }

  setup('pipeline', runPipeline, undefined, true);
  setup('paging', runPaging, undefined, true);
  setup('dijkstra', runDijkstra, undefined, true);
  setup('subnet', runSubnet, undefined, true);

  setup('scheduler', runScheduler, fields => {
    fields.quantum.disabled = fields.policy.value !== 'RR';
    fields.priorityMode.disabled = fields.policy.value !== 'Priority';
  });
  setup('replacement', runReplacement);
  setup('cache', runCache, fields => { fields.ways.disabled = fields.mode.value === 'direct'; });
})();
