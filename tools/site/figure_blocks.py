"""詳解原稿裡的圖塊：```fig-gantt 之類的 fenced 區塊，內容是參數，由 hw_figures 畫成 SVG。

build_pdf.py（整卷詳解）與 build_site.py（代表題）共用。不認得的圖型或參數一律中止，不把參數印給學生。
共同欄位：title（必填，一句話結論，重點可用 **…** 標成橘色）、caption（可省，圖說）、terms（可省，這張圖的名詞，如 os/PCB, os/TLB）。其餘每種圖型各自的寫法見 KINDS 內各函式的說明。
"""
import re
from html import escape

import fx
import hw_figures as hw

FENCE = re.compile(r"^```fig-([a-z]+)[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)
FIG_CSS = hw.HW_CSS + fx.FX_CSS + """
.sol-fig.fx { margin: .9rem 0; padding: .8rem 1rem .9rem; border-radius: 10px; font-size: .95rem; }
.sol-fig.fx > h5 { margin-bottom: .5rem; font-size: 1.12rem; }
.sol-fig .hw { width: auto; max-width: 100%; }
.sol-fig.fx > figcaption { margin-top: .6rem; padding: .4rem .7rem; font-size: .92em; line-height: 1.6; }
.sol-fig .terms { margin-top: .7rem; padding-top: .5rem; }
.sol-fig .terms dl { gap: .2rem 1.2rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr)); }
.sol-fig .terms dl > div { grid-template-columns: 4.6rem 1fr; gap: .4rem; }
"""


def num(text):
    value = float(text)
    return int(value) if value.is_integer() else value


def pairs(text):
    """「P1 0, P2 1」→ [("P1", 0), ("P2", 1)]"""
    return [(p.strip().rsplit(None, 1)[0], num(p.rsplit(None, 1)[1])) for p in text.split(",") if p.strip()]


def segments(text):
    """「P1 0-2, 閒置 2-3」→ [("P1", 0, 2), (None, 2, 3)]"""
    out = []
    for part in filter(str.strip, text.split(",")):
        name, span = part.strip().rsplit(None, 1)
        start, end = span.split("-")
        out.append((None if name in ("閒置", "idle") else name, num(start), num(end)))
    return out


def gantt(fields, rows):
    """arrive: P1 0, P2 1（可省）；unit: ms（可省）
    其餘每行一列：列名 | P1 0-2, P2 2-4, 閒置 4-5 | 右側說明（可省，用 / 分行）"""
    data = []
    for row in rows:
        cells = [c.strip() for c in row.split("|")]
        data.append((cells[0], segments(cells[1]), tuple(s.strip() for s in cells[2].split("/")) if len(cells) > 2 else ()))
    return hw.gantt(data, pairs(fields["arrive"]) if "arrive" in fields else None, fields["title"], unit=fields.get("unit", ""))


def lanes(fields, rows):
    """每個行程一條，斜線是排隊。arrive 必填；列：cpu | P1 0-2, …　io | P1 3-5, …（io 可省）
    等待時間由區段算出：到最後一段結束為止，扣掉執行與等 I/O。"""
    data = {k.strip(): segments(v) for k, v in (row.split("|", 1) for row in rows)}
    if set(data) - {"cpu", "io"}:
        raise ValueError(f"fig-lanes 只有 cpu、io 兩列：{list(data)}")
    segs, io = [s for s in data["cpu"] if s[0]], [s for s in data.get("io", []) if s[0]]
    hw.check_segments(segs)
    jobs = [(n, a, sum(e - s for m, s, e in segs if m == n)) for n, a in pairs(fields["arrive"])]
    if {n for n, _, _ in jobs} != {s[0] for s in segs}:
        raise ValueError("fig-lanes 的 arrive 與 cpu 行程對不上")
    return hw.state_lanes(jobs, segs, io, fields["title"])


def turns(fields, rows):
    """有限等待：一字一格，C 在臨界區、W 想進在等、- 不想進、1–5 第幾次插隊。列：P0 | -WWWCC
    note: 文字（可省）"""
    data = [tuple(c.strip() for c in row.split("|")) for row in rows]
    return hw.cells(data, ((fields["note"], "b"),) if "note" in fields else (), fields["title"])


def swim(fields, rows):
    """交錯執行，由上往下。cols: T1, T2；shared: 右欄名稱；列：T1 | 動作 | 右欄的值 | 樣式（可省：cs 進臨界區、wait 被擋、bad 出錯）
    note: 文字（可省）"""
    names, steps = [c.strip() for c in fields["cols"].split(",")], []
    for row in rows:
        cells = [c.strip() for c in row.split("|")]
        if len(cells) < 3 or (len(cells) > 3 and cells[3] not in ("cs", "wait", "bad", "")):
            raise ValueError(f"fig-swim 這列看不懂：{row}")
        steps.append((names.index(cells[0]), cells[1], cells[2] or None, cells[3] if len(cells) > 3 else ""))
    return hw.interleave(names, steps, fields.get("shared", ""), fields["title"], extra=((fields["note"], "red"),) if "note" in fields else ())


def fork(fields, rows):
    """cols: 第1個, 第2個（每次 fork 的時間點）；列：P0 > P1 | 第幾欄（1 起算）　或　P1 = 右側說明。最上面固定是 P0。"""
    births, notes = [], {}
    for row in rows:
        if ">" in row:
            who, col = row.split("|")
            parent, child = (s.strip() for s in who.split(">"))
            births.append((parent, child, int(col) - 1))
        else:
            name, note = row.split("=", 1)
            notes[name.strip()] = note.strip()
    return hw.fork_lanes([c.strip() for c in fields["cols"].split(",")], births, notes, fields["title"])


def width_of(text):
    return 13 * sum(1 if ord(c) > 127 else .6 for c in str(text))


def disk(fields, rows):
    """range: 0-199；列：演算法 | 53, 65, 67, …（磁頭真的走過的磁柱，含端點） | 共走幾個（可省，會核對）
    跳回起點不計距離的 C-SCAN 題，在該數字前加 ~，例如 199, ~0"""
    low, high = map(num, fields["range"].split("-"))
    out = ""
    for row in rows:
        cells = [c.strip() for c in row.split("|")]
        path = [(num(p.strip().lstrip("~")), p.strip().startswith("~")) for p in cells[1].split(",")]
        total = sum(abs(b - a) for (a, _), (b, free) in zip(path, path[1:]) if not free)
        if len(cells) > 2 and num(cells[2]) != total:
            raise ValueError(f"fig-disk {cells[0]}：路線合計 {total}，寫的是 {cells[2]}")
        if not all(low <= c <= high for c, _ in path):
            raise ValueError(f"fig-disk {cells[0]}：磁柱超出範圍")
        x = lambda c: 60 + (c - low) * (hw.W - 120) / (high - low)
        y = lambda i: 52 + i * 19
        body = hw.t(4, 16, cells[0], "big", "start") + hw.t(hw.W - 4, 16, f"共走 {total:g}", "blue", "end")
        body += f'<path class="grid" d="M{x(low):g} 30v8M{x(low):g} 34H{x(high):g}M{x(high):g} 30v8"/>' + hw.t(x(low) - 6, 38, f"{low:g}", "mute", "end") + hw.t(x(high) + 6, 38, f"{high:g}", "mute", "start")
        for i, ((a, _), (b, free)) in enumerate(zip(path, path[1:])):
            body += hw.ln(((x(a), y(i)), (x(b), y(i + 1))), "m" if free else "n", dash=free, arrow=False)
        for i, (c, _) in enumerate(path):
            came = 0 if i == 0 else (1 if c > path[i - 1][0] else -1)
            goes = came if i == len(path) - 1 else (1 if path[i + 1][0] > c else -1)
            side = came or -goes
            body += f'<circle class="h{"n" if i else "r"}" cx="{x(c):g}" cy="{y(i):g}" r="4"/>'
            body += hw.t(x(c) + 8 * side, y(i) + (4 if came != goes else -3) + (0 if i else 4), f"{c:g}" if i else f"起點 {c:g}", "halo" if i else "red halo", "start" if side > 0 else "end")
        out += hw.svg(f"{cells[0]}：{'、'.join(f'{c:g}' for c, _ in path)}，共走 {total:g}", y(len(path) - 1) + 12, body)
    return out


STAGE = {"IF": "own", "ID": "soft", "EX": "shared", "MEM": "io", "WB": "box"}


def pipe(fields, rows):
    """管線時序。列：指令 | 起始拍 | IF ID - EX MEM WB（- 是停住的一拍；沖掉寫 x）
    前遞：fwd 1.EX > 2.EX（第 1 列 EX 那格尾端，到第 2 列 EX 那格開頭；同名格取最後一個）"""
    lines, forwards = [], []
    for row in rows:
        if row.startswith("fwd "):
            forwards.append([(int(p.split(".")[0]) - 1, p.split(".")[1].strip()) for p in row[4:].split(">")])
        else:
            name, start, stages = (c.strip() for c in row.split("|"))
            lines.append((name, int(start), stages.split()))
    first, end = min(s for _, s, _ in lines), max(s + len(k) - 1 for _, s, k in lines)
    left = 10 + max(width_of(n) for n, _, _ in lines)
    size = min(44, (hw.W - left - 4) / (end - first + 1))
    if size < 17:
        raise ValueError("fig-pipe 太多拍，拆成兩張或縮短指令文字")
    x, y = lambda c: left + (c - first) * size, lambda i: 24 + i * 32
    body = hw.t(2, 15, "拍", "mute", "start") + "".join(hw.t(x(c) + size / 2, 15, c, "mute") for c in range(first, end + 1))
    where = {}
    for i, (name, start, stages) in enumerate(lines):
        body += hw.t(2, y(i) + 17, name, "code", "start")
        for k, stage in enumerate(stages):
            cls = "ready" if stage == "-" else "warn" if stage == "x" else STAGE.get(stage, "box")
            body += hw.r(x(start + k), y(i), size - 2, 24, cls, 3)
            shown = {"-": "停", "x": "✗"}.get(stage, stage)
            tight = f'<text textLength="{size - 5:g}" lengthAdjust="spacingAndGlyphs"' if width_of(shown) > size - 5 else "<text"
            body += hw.t(x(start + k) + size / 2 - 1, y(i) + 16.5, shown, "red" if stage == "x" else "b halo" if stage == "-" else "").replace("<text", tight)
            where[i, stage] = start + k
    for (i, a), (j, b) in forwards:
        if where[j, b] <= where[i, a]:
            raise ValueError(f"前遞往回走了：第 {i + 1} 列 {a} 在第 {where[i, a]} 拍才算完，第 {j + 1} 列 {b} 在第 {where[j, b]} 拍就要用")
        body += hw.ln(((x(where[i, a] + 1) - 4, y(i) + 22), (x(where[j, b]) + 3, y(j) + 3)), "r")
    return hw.svg(fields["title"], y(len(lines)) - 4, body)


def bits(fields, rows):
    """位址欄位。列：名稱 | 標記 20, 索引 2, 位移 10 | 每欄的值（可省，逗號分隔）；全圖等比例太擠時依文字調寬。"""
    left = 10 + max(width_of(row.split("|")[0].strip()) for row in rows)
    body, y = "", 6
    for row in rows:
        cells = [c.strip() for c in row.split("|")]
        parts = pairs(cells[1])
        values = [v.strip() for v in cells[2].split(",")] if len(cells) > 2 else [""] * len(parts)
        if len(values) != len(parts):
            raise ValueError(f"fig-bits 值的數量不對：{row}")
        need = [max(width_of(f"{n}"), width_of(f"{b} 位元"), width_of(v)) + 10 for (n, b), v in zip(parts, values)]
        room = hw.W - left - 4 - sum(need)
        if room < 0:
            raise ValueError(f"fig-bits 太擠：{row}")
        whole, x = sum(b for _, b in parts), left
        body += hw.t(2, y + 24, cells[0], "b", "start")
        for k, ((n, b), v, w) in enumerate(zip(parts, values, need)):
            wide = w + room * b / whole
            body += hw.node(x, y, wide, 38, (n, f"{b} 位元"), ("own", "shared", "soft", "io")[k % 4]) + (hw.t(x + wide / 2, y + 54, v, "code b") if v else "")
            x += wide
        y += 66 if any(values) else 50
    return hw.svg(fields["title"], y - 4, body)


def grid(fields, rows):
    """逐步表。cols: 欄名, …（可省）；列：列名 | 值, 值*, 值!, …（* 綠底：命中／可以，! 橘底粗框：失誤／出錯，_ 空格）"""
    heads = [c.strip() for c in fields["cols"].split(",")] if "cols" in fields else []
    data = [(row.split("|")[0].strip(), [c.strip() for c in row.split("|")[1].split(",")]) for row in rows]
    n = max(len(c) for _, c in data)
    if any(len(c) != n for _, c in data) or (heads and len(heads) != n):
        raise ValueError("fig-grid 每列格數不同")
    left = 10 + max(width_of(a) for a, _ in data)
    size = min(64, (hw.W - left - 4) / n)
    if max([width_of(c.rstrip("*!")) for _, cs in data for c in cs] + [width_of(h) for h in heads]) > size - 1:
        raise ValueError("fig-grid 太擠，縮短文字或拆成兩張")
    body, y = "".join(hw.t(left + (i + .5) * size, 15, h, "b") for i, h in enumerate(heads)), 22 if heads else 4
    for name, values in data:
        body += hw.t(2, y + 17, name, "b", "start")
        for i, v in enumerate(values):
            cls = "warn" if v.endswith("!") else "shared" if v.endswith("*") else "none" if v == "_" else "box"
            body += hw.r(left + i * size, y, size - 3, 24, cls, 3) + ("" if v == "_" else hw.t(left + (i + .5) * size - 1.5, y + 16.5, v.rstrip("*!"), "red" if v.endswith("!") else ""))
        y += 29
    return hw.svg(fields["title"], y, body)


def seq(fields, rows):
    """時序，由上往下。cols: 父行程, 核心, 子行程；列：父行程 > 核心 | fork() | 樣式　或　核心 | 這段在做什麼 | 樣式
    箭頭樣式：n 一般、r 重點、g 好結果、m 背景，加 dash 是虛線。方塊樣式：box、own、shared、warn、ready、io。"""
    names = [c.strip() for c in fields["cols"].split(",")]
    col = hw.W / len(names)
    x = lambda n: (names.index(n) + .5) * col
    body, y = "", 40
    for row in rows:
        cells = [c.strip() for c in row.split("|")]
        style = cells[2] if len(cells) > 2 else ""
        if ">" in cells[0]:
            a, b = (x(n.strip()) for n in cells[0].split(">"))
            if width_of(cells[1]) > abs(b - a) + col * .8:
                raise ValueError(f"fig-seq 箭頭文字太長：{cells[1]}")
            body += hw.t((a + b) / 2, y + 12, cells[1], "halo b") + hw.ln(((a, y + 18), (b, y + 18)), (style.split() or ["n"])[0], dash="dash" in style)
            y += 30
        else:
            lines = [s.strip() for s in cells[1].split("/")]
            wide = max(width_of(s) for s in lines) + 14
            if wide > col * (1 if len(names) > 1 else 1) + 2:
                raise ValueError(f"fig-seq 方塊文字太長，用 / 換行：{cells[1]}")
            body += hw.node(x(cells[0]) - wide / 2, y, wide, 10 + 15 * len(lines), lines, style or "box")
            y += 18 + 15 * len(lines)
    head = "".join(hw.node(x(n) - col / 2 + 4, 4, col - 8, 24, n, "own") + f'<path class="grid" d="M{x(n):g} 28V{y}"/>' for n in names)
    return hw.svg(fields["title"], y + 4, head + body)


def graph(fields, rows):
    """節點與箭頭，座標自己排。PDF 版寬 520（網站 340），height: 200 必填。
    節點：n 代號 | x, y, 寬, 高 | 第一行 / 第二行 | 樣式（box own shared warn ready io soft run frame idle，加 o 變橢圓）
    箭頭：e a > b | 文字（可省） | n r g m，可加 dash、both、line（不要箭頭） | 折點 x y, x y（可省）
    文字：t x, y | 內容 | b red green blue mute start end"""
    nodes, body, edges, words = {}, "", "", ""
    for row in rows:
        kind, rest = row.split(None, 1)
        cells = [c.strip() for c in rest.split("|")] + ["", "", ""]
        if kind == "n":
            x, y, w, h = (float(v) for v in cells[1].split(","))
            lines, style = [s.strip() for s in cells[2].split("/")], cells[3].split() or ["box"]
            if max(width_of(s) for s in lines) > w + 1 or 15 * len(lines) > h + 1:
                raise ValueError(f"fig-graph 節點放不下文字：{row}")
            shape = hw.node(x, y, w, h, lines, style[0], "on" if style[0].startswith("run") else "")
            if "o" in style[1:]:
                shape = shape.replace('rx="5"', f'rx="{h / 2:g}"', 1)
            nodes[cells[0]] = (x, y, w, h)
            body += shape
        elif kind == "e":
            a, b = (s.strip() for s in cells[0].split(">"))
            via = [tuple(float(v) for v in p.split()) for p in cells[3].split(",") if p.strip()]
            ends = [nodes[a], nodes[b]]
            mids = [(x + w / 2, y + h / 2) for x, y, w, h in ends]

            def edge(box, toward):
                """從方塊中心往 toward 走到邊上；toward 正對著方塊時走水平或垂直線。"""
                x, y, w, h = box
                tx, ty = toward
                if x < tx < x + w:
                    return (tx, y - 2 if ty < y else y + h + 2)
                if y < ty < y + h:
                    return (x - 2 if tx < x else x + w + 2, ty)
                cx, cy = x + w / 2, y + h / 2
                k = min((w / 2 + 2) / abs(tx - cx), (h / 2 + 2) / abs(ty - cy))
                return (cx + (tx - cx) * k, cy + (ty - cy) * k)
            if via:
                points = [edge(ends[0], via[0]), *via, edge(ends[1], via[-1])]
            else:
                (ax, ay, aw, ah), (bx, by, bw, bh) = ends
                lo, hi = max(ax, bx), min(ax + aw, bx + bw)
                lo2, hi2 = max(ay, by), min(ay + ah, by + bh)
                if hi - lo > 6:      # 上下相疊：走垂直線
                    mids = [((lo + hi) / 2, mids[0][1]), ((lo + hi) / 2, mids[1][1])]
                elif hi2 - lo2 > 6:  # 左右相鄰：走水平線
                    mids = [(mids[0][0], (lo2 + hi2) / 2), (mids[1][0], (lo2 + hi2) / 2)]
                points = [edge(ends[0], mids[1]), edge(ends[1], mids[0])]
            style = cells[2].split()
            edges += hw.ln(points, next((s for s in style if s in "nrgm"), "n"), "dash" in style, "line" not in style, "both" in style)
            if cells[1]:
                spans = list(zip(points, points[1:]))
                (x1, y1), (x2, y2) = max(spans, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
                level = abs(y1 - y2) < abs(x1 - x2) * .35
                words += hw.t((x1 + x2) / 2 + (0 if level else 6), (y1 + y2) / 2 + (-6 if level else 4), cells[1], "halo", "middle" if level else "start")
        elif kind == "t":
            x, y = (float(v) for v in cells[0].split(","))
            style = cells[2].split()
            words += hw.t(x, y, cells[1], " ".join(s for s in style if s not in ("start", "end")) + " halo", next((s for s in style if s in ("start", "end")), "middle"))
        else:
            raise ValueError(f"fig-graph 每行以 n、e、t 開頭：{row}")
    width = max([x + w for x, _, w, _ in nodes.values()] + [0])
    height = float(fields["height"])
    if width > hw.W or any(y + h > height for _, y, _, h in nodes.values()):
        raise ValueError(f"fig-graph 節點超出版面：版寬 {hw.W}、高 {height:g}")
    return hw.svg(fields["title"], height, edges + body + words)


KINDS = {"gantt": (gantt, {"arrive", "unit"}), "lanes": (lanes, {"arrive"}), "turns": (turns, {"note"}),
         "swim": (swim, {"cols", "shared", "note"}), "fork": (fork, {"cols"}), "disk": (disk, {"range"}), "pipe": (pipe, set()),
         "bits": (bits, set()), "grid": (grid, {"cols"}), "seq": (seq, {"cols"}), "graph": (graph, {"height"})}


def split(kind, text):
    """圖塊內文 → (欄位, 各列)"""
    if kind not in KINDS:
        raise ValueError(f"不認得的圖型 fig-{kind}")
    fields, rows = {}, []
    for line in filter(str.strip, text.splitlines()):
        key, sep, value = line.partition(":")
        if sep and key.strip() in KINDS[kind][1] | {"title", "caption", "terms"}:
            fields[key.strip()] = value.strip()
        else:
            rows.append(line.strip())
    if not fields.get("title"):
        raise ValueError(f"fig-{kind} 缺 title")
    return fields, rows


def blocks(path, qno):
    """給 _check.py 用：取出某題的圖塊 [(圖型, 欄位, 各列)]，核對圖上的數字和答案一致。"""
    from pathlib import Path
    text = Path(path).read_text(encoding="utf-8")
    part = re.search(rf"^## {re.escape(qno)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return [(m[1], *split(m[1], m[2])) for m in FENCE.finditer(part[1])]


def render(kind, text):
    fields, rows = split(kind, text)
    title = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(fields["title"]))
    fields["title"] = fields["title"].replace("**", "")
    body = KINDS[kind][0](fields, rows)
    return fx.card(title, body, escape(fields.get("caption", "")), fields.get("terms", ""), cls="sol-fig")


def with_figures(text, convert, width=340):
    """width：版寬，網站 340、PDF 520。先抽出圖塊，用 convert 轉其餘 Markdown，再把圖放回。"""
    figures = []

    def hold(match):
        with hw.page_width(width):
            figures.append(render(match[1], match[2]))
        return f"\n\nHWFIGURE{len(figures) - 1}X\n\n"

    out = convert(FENCE.sub(hold, text))
    if "```fig-" in text and not figures or "fig-" in "".join(re.findall(r'class="(fig-[a-z]+)', out)):
        raise ValueError("有圖塊沒有被處理")
    for i, figure in enumerate(figures):
        mark = f"<p>HWFIGURE{i}X</p>"
        if out.count(mark) != 1:
            raise ValueError(f"第 {i + 1} 個圖塊放不回去（圖塊不能放在清單或引言裡）")
        out = out.replace(mark, figure)
    return out
