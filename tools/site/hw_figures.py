"""作業系統與計算機組織的共用繪圖元件。網站與整卷詳解 PDF 用同一份。

- 樣式只有 HW_CSS 一份，不依賴網站的 CSS 變數；網站與 build_pdf.py 各自引用。
- 箭頭 id 自動編號，同一張圖在一頁出現幾次都不會重複。
- 元件只負責畫：甘特圖吃「區段」，不替題目排程。範例要用的排程器與置換器另外寫，數字由程式算出。
- 版寬一律 340（手機實寬約 300px），中文字不小於 12.5。
"""
from contextlib import contextmanager
from fractions import Fraction
from html import escape
from itertools import count

W = 340
_ids = count(1)


@contextmanager
def page_width(width):
    """PDF 版面較寬：with page_width(520): …，圖裡的字相對變小，放得下更多格。"""
    global W
    old, W = W, width
    try:
        yield
    finally:
        W = old


# 新樣式的意義（灰階也要分得出來，所以每一類另外有粗細、虛線或斜線）：
#   線 n 一般（深灰）、r 重點或出事（橘、最粗）、g 好結果（橄欖綠）、m 背景（淺灰、最細）
#   塊 run 執行中（深色底白字）、ready 在等（斜線）、io 等 I/O（灰底）、idle 沒人用（虛線框）、none 空格
#      own 主角（米底深框）、shared 共用或成功（綠底綠框）、warn 重點或出錯（橘底粗橘框）、soft 背景、box 一般
#   run 到 run5 是五個行程的顏色，格子裡一定同時寫名字
HW_CSS = """
.hw { display: block; width: min(100%, 36rem); height: auto; margin: .3rem auto; break-inside: avoid; }
.hw text { font: 500 12.5px 'Noto Sans TC', 'Noto Sans CJK TC', system-ui, sans-serif; fill: #1f1e1b; }
.hw .b { font-weight: 700; }
.hw .big { font-size: 15px; font-weight: 700; }
.hw .mute { fill: #55524b; }
.hw .red { fill: #a8482a; font-weight: 700; }
.hw .green { fill: #465633; font-weight: 700; }
.hw .blue { fill: #1f1e1b; font-weight: 700; }
.hw .on { fill: #fff; font-weight: 700; }
.hw .dk { fill: #1f1e1b; font-weight: 700; }
.hw .halo { paint-order: stroke; stroke: #fff; stroke-width: 5px; stroke-linejoin: round; }
.hw .code { font-family: 'JetBrains Mono', 'DejaVu Sans Mono', 'Noto Sans TC', 'Noto Sans CJK TC', monospace; font-size: 12.5px; }
.hw .box { fill: #fff; stroke: #8a867b; stroke-width: 1.3; }
.hw .soft { fill: #f3f0e8; stroke: #d9d5ca; }
.hw .frame { fill: none; stroke: #4a4841; stroke-width: 1.8; }
.hw .shared { fill: #edf0e4; stroke: #5d7044; stroke-width: 1.6; }
.hw .own { fill: #f3f0e8; stroke: #4a4841; stroke-width: 1.5; }
.hw .warn { fill: #fbe9df; stroke: #d97757; stroke-width: 2.4; }
.hw .run { fill: #3d3b36; stroke: #fff; }
.hw .run2 { fill: #dcd7ca; stroke: #8a867b; }
.hw .run3 { fill: #b5532f; stroke: #fff; }
.hw .run4 { fill: #b9c6a1; stroke: #5d7044; }
.hw .run5 { fill: #7c776b; stroke: #fff; }
.hw .idle { fill: #fff; stroke: #a49f92; stroke-dasharray: 3 2; }
.hw .ready { fill: #fff; stroke: #8a867b; }
.hw .io { fill: #dcd7ca; stroke: #8a867b; }
.hw .none { fill: none; stroke: #e6e2d8; }
.hw .grid { stroke: #cfcabd; stroke-width: 1; }
.hw .ln { fill: none; stroke: #4a4841; stroke-width: 1.8; stroke-linejoin: round; }
.hw .ln.r { stroke: #a8482a; stroke-width: 2.8; }
.hw .ln.g { stroke: #5d7044; stroke-width: 2.2; }
.hw .ln.m { stroke: #a49f92; stroke-width: 1.6; }
.hw .ln.dash { stroke-dasharray: 5 4; }
.hw a:hover rect { stroke: #a8482a; stroke-width: 2.8; }
.hw .hn { fill: #4a4841; } .hw .hr { fill: #a8482a; } .hw .hg { fill: #5d7044; } .hw .hm { fill: #a49f92; }
.hw-tight .hw { width: 100%; }
.narrow .hw { width: min(100%, 30rem); }
@media print { .hw, .hw * { print-color-adjust: exact; -webkit-print-color-adjust: exact; } }
"""


# ---- 基本筆畫 ----
INK = {"run2": "dk", "run4": "dk"}   # 淺色底的格子用深色字


def svg(label, height, body, width=None, cls=""):
    """body 裡用 {m} 代表本圖的 id 前綴。width 預設為當下的版寬 W。"""
    width = width or W
    uid = f"hw{next(_ids)}"
    defs = "".join(f'<marker id="{uid}-{c}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="{3.8 if c == "r" else 5}" markerHeight="{3.8 if c == "r" else 5}" orient="auto-start-reverse">'
                   f'<path class="h{c}" d="M0 0 8 4 0 8z"/></marker>' for c in "nrgm" if f"{{m}}-{c}" in body)
    hatch = (f'<pattern id="{uid}-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             '<path d="M0 0V6" stroke="#a9a498" stroke-width="1.8"/></pattern>') if "{m}-hatch" in body else ""
    return (f'<svg class="hw {cls}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            + (f"<defs>{defs}{hatch}</defs>" if defs or hatch else "") + body.replace("{m}", uid) + "</svg>")


def t(x, y, value, cls="", anchor="middle"):
    return f'<text class="{cls}" x="{x:g}" y="{y:g}" text-anchor="{anchor}">{escape(str(value))}</text>'


def r(x, y, w, h, cls="box", rx=5):
    """cls 是 ready 時自動加斜線；上面有字的話，字要用 halo。"""
    place = f'x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}"'
    return f'<rect class="{cls}" {place}/>' + (f'<rect fill="url(#{{m}}-hatch)" {place}/>' if cls == "ready" else "")


def ln(points, color="n", dash=False, arrow=True, both=False):
    """color：n 一般、r 重點、g 好結果、m 背景。"""
    path = " ".join(f"{x:g},{y:g}" for x, y in points)
    return (f'<polyline class="ln {color}{" dash" if dash else ""}" points="{path}"'
            + (f' marker-end="url(#{{m}}-{color})"' if arrow else "") + (f' marker-start="url(#{{m}}-{color})"' if both else "") + "/>")


def node(x, y, w, h, lines, cls="box", text=""):
    """方塊加置中文字：第一行粗體，其餘一般。"""
    lines = lines if isinstance(lines, (list, tuple)) else (lines,)
    top = y + h / 2 + 4.5 - (len(lines) - 1) * 7.5
    text = (text + " halo" if cls == "ready" else INK.get(cls) if text == "on" and cls in INK else text)
    return r(x, y, w, h, cls) + "".join(t(x + w / 2, top + i * 15, s, f'{"b " if i == 0 else ""}{text}') for i, s in enumerate(lines))


def frac(value):
    value = Fraction(value).limit_denominator(1000)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def responsive(draw, wide=880, mid=600):
    """同一張圖依寬度各排一次版：draw 不帶參數，畫的時候用當下的版寬 hw.W。"""
    out = ""
    for name, width in (("wide", wide), ("mid", mid), ("narrow", 340)):
        with page_width(width):
            out += f'<div class="{name} hw-tight">{draw()}</div>'
    return out


# ---- 排程：範例用的排程器與統計 ----
def schedule(jobs, policy, quantum=2):
    """jobs：[(名稱, 到達, 執行)]。回傳 (區段, 事件)；區段為 (名稱, 起, 迄)，名稱 None 表示閒置。

    平手規則與網站模擬器一致：先看到達時刻，再看輸入順序；RR 先放新到的，再放被換下的。
    事件為每次挑人時的 (時刻, 選中的人, 就緒佇列中其他人)，供逐步播放。
    """
    left = {n: b for n, _, b in jobs}
    order = {n: (a, i) for i, (n, a, _) in enumerate(jobs)}
    pending, ready, segs, events, clock = sorted(jobs, key=lambda j: j[1]), [], [], [], 0

    def collect():
        while pending and pending[0][1] <= clock:
            ready.append(pending.pop(0)[0])

    while pending or ready:
        collect()
        if not ready:
            segs.append((None, clock, pending[0][1]))
            clock = pending[0][1]
            collect()
        if policy in ("SJF", "SRTF"):
            ready.sort(key=lambda n: (left[n], order[n]))
        name = ready.pop(0)
        events.append((clock, name, tuple(ready), dict(left)))
        run = left[name]
        if policy == "SRTF" and pending:
            run = min(run, pending[0][1] - clock)
        if policy == "RR":
            run = min(run, quantum)
        if segs and segs[-1][0] == name and policy == "SRTF":
            segs[-1] = (name, segs[-1][1], clock + run)
        else:
            segs.append((name, clock, clock + run))
        clock += run
        left[name] -= run
        collect()
        if left[name]:
            ready.append(name)
    return segs, events


def stats(jobs, segs, io=()):
    """由區段算每個行程的周轉、等待、回應。io：[(名稱, 起, 迄)]。"""
    out = {}
    for name, arrive, burst in jobs:
        mine = [s for s in segs if s[0] == name]
        ran = sum(e - s for _, s, e in mine)
        if ran != burst:
            raise ValueError(f"{name}：區段合計 {ran}，不等於執行時間 {burst}")
        done = max([e for _, _, e in mine] + [e for n, _, e in io if n == name])
        blocked = sum(e - s for n, s, e in io if n == name)
        out[name] = {"turnaround": done - arrive, "waiting": done - arrive - burst - blocked, "response": min(s for _, s, _ in mine) - arrive}
    return out


def average(result, key):
    return Fraction(sum(Fraction(v[key]) for v in result.values()), len(result))


RUN = ("run", "run2", "run3", "run4", "run5")


def colors(rows):
    names = {s[0] for row in rows for s in row[1] if s[0]}
    return {n: RUN[i % 5] for i, n in enumerate(sorted(names))}


def check_segments(segs):
    for (_, _, end), (_, start, _) in zip(segs, segs[1:]):
        if start < end:
            raise ValueError(f"甘特圖區段重疊：{segs}")
    if any(e <= s for _, s, e in segs):
        raise ValueError(f"甘特圖區段長度有誤：{segs}")


def gantt(rows, arrivals=None, label="甘特圖", palette=None, end=None, unit=""):
    """rows：[(列名, 區段, 右側說明的各行)]。各列共用時間軸，時刻標在格線上。"""
    for row in rows:
        check_segments(row[1])
    palette = palette or colors(rows)
    start = min([s for row in rows for _, s, _ in row[1]] + [0])
    end = end or max(e for row in rows for _, _, e in row[1])
    left = 8 + max(13 * sum(1 if ord(c) > 127 else .62 for c in row[0]) for row in rows)
    if arrivals:
        first = '、'.join(n for n, a in arrivals if a == min(v for _, v in arrivals))
        left = max(left, 32 + 6.5 * sum(1 if ord(c) > 127 else .62 for c in first))   # 「到達」不要和第一個到達的名字疊在一起
    note = max([7.4 * sum(1.7 if ord(c) > 127 else 1 for c in s) for row in rows for s in (row[2] if len(row) > 2 else ())] + [0])
    span = W - left - note - 12
    x = lambda v: left + (v - start) * span / (end - start)
    body, y = "", 6
    if arrivals:
        by_time = {}
        for n, a in arrivals:
            by_time.setdefault(a, []).append(n)
        body += t(2, 15, "到達", "mute", "start")
        for a, names in by_time.items():
            body += t(x(a), 15, "、".join(names), "b") + ln(((x(a), 19), (x(a), 31)), "m")
        y = 34
    for row in rows:
        segs, last, dropped = row[1], -99, False
        body += t(2, y + 18, row[0], "b", "start")
        for name, s, e in segs:
            wide = x(e) - x(s)
            body += r(x(s), y, wide, 26, "idle" if name is None else palette[name], 2)
            shown = "閒置" if name is None else name
            if wide >= 7.2 * sum(1.7 if ord(c) > 127 else 1 for c in shown):
                body += t((x(s) + x(e)) / 2, y + 17.5, shown, "mute" if name is None else INK.get(palette[name], "on"))
        for v in sorted({v for _, s, e in segs for v in (s, e)}):
            text = f"{v:g}"
            low = x(v) - last < 7.5 * len(text)   # 太擠就往下放一行
            body += f'<path class="grid" d="M{x(v):g} {y + 26}v{16 if low else 4}"/>' + t(x(v), y + (53 if low else 41), text, "mute")
            last = -99 if low else x(v)
            dropped |= low
        for i, s in enumerate(row[2] if len(row) > 2 else ()):
            body += t(W - 2, y + 11 + i * 15, s, "b" if i == 0 else "", "end")
        y += 58 if dropped else 48
    if unit:
        body += t(W - 2, y + 9, f"時間單位：{unit}", "mute", "end")
        y += 15
    return svg(label, y, body)


LEGEND = {"ready": "就緒（在排隊）", "run": "執行", "io": "等 I/O", "cs": "在臨界區", "want": "想進、在等", "rest": "不想進", "hold": "保留"}


def legend(kinds, y):
    body, x = "", 6
    for kind, cls in kinds:
        body += r(x, y, 16, 13, cls, 2)
        body += t(x + 21, y + 11, LEGEND.get(kind, kind), "", "start")
        x += 34 + 12.5 * len(LEGEND.get(kind, kind))
    return body


def state_lanes(jobs, segs, io=(), label="每個行程在每個時刻的狀態", unit_mark=True):
    """每個行程一條：就緒（斜線）、執行（深色）、等 I/O（灰）。等待時間＝斜線的長度。"""
    result = stats(jobs, segs, io)
    end = max([e for _, _, e in segs] + [e for _, _, e in io])
    left = 12 + max(13 * sum(1 if ord(c) > 127 else .62 for c in n) for n, _, _ in jobs)
    texts = [f"等 {result[n]['waiting']:g}" + '＋00' * max(0, sum(1 for m, _, _ in list(segs) + list(io) if m == n) - 1) for n, _, _ in jobs]
    right = max(78, min(W * .32, max(8.2 * sum(1.6 if ord(c) > 127 else 1 for c in s) for s in texts)))
    x = lambda v: left + v * (W - left - right) / end
    body, y = "", 6
    for name, arrive, _ in jobs:
        done = arrive + result[name]["turnaround"]
        body += t(4, y + 18, name, "b", "start") + r(x(0), y, x(end) - x(0), 26, "none", 2)
        busy = sorted([(s, e, "run") for n, s, e in segs if n == name] + [(s, e, "io") for n, s, e in io if n == name])
        clock, blocks = arrive, []
        for s, e, kind in busy + [(done, done, None)]:
            if s > clock:
                blocks.append((clock, s, "ready"))
            if kind:
                blocks.append((s, e, kind))
            clock = max(clock, e)
        waits = [e - s for s, e, k in blocks if k == "ready"]
        for s, e, kind in blocks:
            body += r(x(s), y, x(e) - x(s), 26, kind, 2)
            if kind == "ready" and x(e) - x(s) > 11:
                mid = (x(s) + x(e)) / 2
                body += f'<circle cx="{mid:g}" cy="{y + 13}" r="8.5" fill="#fff" stroke="#8a867b"/>' + t(mid, y + 17.5, f"{e - s:g}", "b")
        total = result[name]["waiting"]
        body += t(W - 2, y + 18, f"等 {'＋'.join(f'{w:g}' for w in waits)}＝{total:g}" if len(waits) > 1 else f"等 {total:g}", "b", "end")
        y += 32
    step = next(k for k in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 5000) if x(k) - x(0) >= 7.5 * len(f"{end:g}") + 4)
    for v in range(0, int(end) + 1, step):
        body += f'<path class="grid" d="M{x(v):g} {y - 4}v4"/>' + t(x(v), y + 12, v, "mute")
    y += 22
    kinds = [("ready", "ready"), ("run", "run")] + ([("io", "io")] if io else [])
    return svg(label, y + 18, body + legend(kinds, y))


# ---- 執行緒交錯 ----
def cells(rows, notes=(), label="", kinds=None, left=30):
    """rows：[(名稱, 狀態字串)]，一字一格：C 在臨界區、W 想進在等、- 不想進。數字代表「第幾次插隊的臨界區」。"""
    n = max(len(s) for _, s in rows)
    size = (W - left - 6) / n
    body, y = "", 4
    for name, states in rows:
        body += t(2, y + 17, name, "b", "start")
        i = 0
        while i < len(states):
            j = i
            while j + 1 < len(states) and states[j + 1] == states[i] and (states[i] in "CW-" or states[i].isdigit()):
                j += 1
            s, wide, x = states[i], size * (j - i + 1), left + i * size
            cls = {"W": "ready", "-": "none"}.get(s, "warn" if s.isdigit() else "run")
            body += r(x, y, wide, 24, cls, 2)
            if s == "C":
                body += t(x + wide / 2, y + 16.5, "在裡面" if wide > 42 else "在", "on")
            if s.isdigit():
                body += t(x + wide / 2, y + 16.5, "①②③④⑤"[int(s) - 1], "red")
            i = j + 1
        y += 29
    for text, cls in notes:   # 有 ✓ ✗ 的結論逐項上色，整行一起變橘會看成全錯
        line = t(2, y + 13, text, "b" if "✗" in text or "✓" in text else cls, "start")
        for part in text.split("　") if "✗" in text or "✓" in text else ():
            line = line.replace(part, f'<tspan class="{"red" if "✗" in part else "green"}">{part}</tspan>', 1)
        body += line
        y += 17
    return svg(label, y + 4, body)


def interleave(names, steps, shared, label="", shown=None, extra=()):
    """兩條（或三條）執行緒由上往下交錯執行，最右欄是共用變數。steps：[(第幾條, 文字, 共用值, 樣式)]。
    樣式：'' 一般、cs 進入臨界區、wait 被擋住、bad 出錯。shown：只強調到第幾步。"""
    k, right = len(names), 92
    col = (W - right - 8) / k
    body = ""
    for i, name in enumerate(names):
        body += node(4 + i * col, 4, col - 6, 24, name, "own") + f'<path class="grid" d="M{4 + i * col + (col - 6) / 2:g} 28V{34 + 32 * len(steps)}"/>'
    body += t(W - right / 2, 21, shared, "green")
    y = 38
    for i, (who, text, value, style) in enumerate(steps):
        if shown is not None and i >= shown:
            body += r(4 + who * col, y, col - 6, 26, "idle", 4)
        else:
            cls, tone = {"cs": ("run", "on"), "wait": ("ready", "b halo"), "bad": ("warn", "red")}.get(style, ("box", ""))
            size = 7.2 * sum(1.75 if ord(c) > 127 else 1 for c in text)
            fit = f' textLength="{col - 14:g}" lengthAdjust="spacingAndGlyphs"' if size > col - 10 else ""
            body += r(4 + who * col, y, col - 6, 26, cls, 4)
            body += t(4 + who * col + (col - 6) / 2, y + 17.5, text, tone).replace("<text", f"<text{fit}")
            if value is not None:
                body += r(W - right + 4, y, right - 8, 26, "shared", 4) + t(W - right / 2, y + 17.5, value, "b")
        y += 32
    for text, cls in extra:
        body += t(4, y + 13, text, cls, "start")
        y += 18
    return svg(label, y + 4, body)


# ---- fork：每個行程一條線，往右是時間 ----
def fork_lanes(columns, births, notes=None, label="fork 行程圖"):
    """columns：時間點名稱。births：[(父, 子, 第幾欄)]，依畫面由上到下的順序。notes：{行程: 右側說明}。"""
    names = ["P0"] + [b[1] for b in births]
    if len(set(names)) != len(names) or any(p not in names for p, _, _ in births):
        raise ValueError(f"行程名稱有誤：{births}")
    notes = notes or {}
    side = 8 + max([12.8 * sum(1 if ord(c) > 127 else .6 for c in s) for s in notes.values()] + [0])
    x = lambda c: 62 + (c + .5) * (W - 66 - side) / len(columns)
    y = {n: 48 + i * 38 for i, n in enumerate(names)}
    end = W - side
    body = "".join(t(x(i), 14, c, "code b") + f'<path class="grid" stroke-dasharray="3 3" d="M{x(i):g} 20V{y[names[-1]] + 14}"/>' for i, c in enumerate(columns))
    born = {"P0": None} | {c: k for _, c, k in births}
    for n in names:
        begin = 34 if born[n] is None else x(born[n]) + 42
        if end - 4 > begin + 8:
            body += ln(((begin, y[n]), (end - 4, y[n])), "m")
        body += node(begin - 30, y[n] - 11, 30, 22, n, "own" if born[n] is None else "shared")
        if n in notes:
            body += t(W - 2, y[n] + 4.5, notes[n], "", "end")
    for p, c, k in births:
        peers = list(dict.fromkeys(q for q, _, j in births if j == k))   # 同一欄有好幾個父行程時，直線錯開
        at = x(k) - 9 * (len(peers) - 1 - peers.index(p))
        body += ln(((at, y[p]), (at, y[c]), (x(k) + 11, y[c])), "gnr"[peers.index(p) % 3]) + f'<circle class="h{"gnr"[peers.index(p) % 3]}" cx="{at:g}" cy="{y[p]}" r="4.5"/>'
    return svg(label, y[names[-1]] + 24, body)
