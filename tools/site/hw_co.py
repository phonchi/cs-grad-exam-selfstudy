"""計算機組織的圖。筆畫與樣式來自 hw_figures；本檔的模型只算不畫，數字都由模型算出，selftest() 對照概念卡與步驟。

給 PDF 詳解重用的元件：pipe(rows, arrows)，rows 為 [(名稱, 各拍階段)]，階段後加 * 表示停頓。
題目若用五級 MIPS，可先呼叫 mips(程式, forwarding) 得到同樣的 rows 與 arrows。
"""
import re
from math import log2

import fx
import hw_figures as hw
from fig_base import figure, trace
from fx import by_width, card, legend, svg
from fx_hero import pipeline_time
from hw_figures import ln, r, t

STAGES = ("IF", "ID", "EX", "MEM", "WB")
LOOK = {"IF": ("own", ""), "ID": ("soft", ""), "EX": ("run", "on"), "MEM": ("run3", "on"), "WB": ("run2", "on")}
PS = dict(zip(STAGES, (200, 100, 200, 200, 100)))
CIRCLED = "①②③④⑤⑥⑦⑧"


# ---- 筆畫小工具：文字放不下就中止，不縮字 ----
B, T, L, H, fw = fx.box, fx.text, fx.line, fx.hatch, fx.width


def tag(x, y, text, cls="t13 m", anchor="start", back="#faf9f5", size=13):
    """壓在線或斜線上的字，墊一塊底色。"""
    wide = fw(text, size) + 8
    left = x - 4 if anchor == "start" else x - wide / 2 if anchor == "middle" else x - wide + 4
    return f'<rect x="{left:g}" y="{y - size - 1:g}" width="{wide:g}" height="{size + 6}" rx="4" fill="{back}"/>' + T(x, y, text, cls, anchor)


def cell(x, y, w, h, lines, cls="box", mono=False):
    """方塊加兩行字：第一行粗體，第二行小字。"""
    for i, s in enumerate(lines):
        if fw(str(s), 13 if i else 14) > w - 1:
            raise ValueError(f"方塊寬 {w:g} 放不下「{s}」")
    white = cls == "dark"
    return ("<g>" + B(x, y, w, h, cls) + T(x + w / 2, y + h / 2 - 4, lines[0], ("mono " if mono else "") + ("w" if white else "b"))
            + T(x + w / 2, y + h / 2 + 15, lines[1], "t13 w" if white else "t13 m") + "</g>")


def pane(title, note, body, big="", tone="", small="", after=""):
    """一個小情境：左上標題與小字，右上大數字，圖，下面一句結論。"""
    right = f'<p class="big {tone}">{big}{f"<small>{small}</small>" if small else ""}</p>' if big else ""
    return (f'<div class="pane"><div class="head"><p>{title}<small>{note}</small></p>{right}</div>{body}' + (f'<p class="verdict">{after}</p>' if after else "") + "</div>")


# ---- 管線格（pipe）用的筆畫 ----
def tw(text, code=False):
    return sum(12.5 if ord(c) > 255 else 7.25 if code else 7.4 for c in str(text))


def draw_svg(label, height, body, width=None):
    """圖裡有 $t0 這種字，加上網站設定的 ignoreHtmlClass，免得 MathJax 把兩個 $ 之間當成公式。"""
    return hw.svg(label, height, body, width=width, cls="lazy-math mathjax_ignore")


def hatch(x, y, w, h, rx=3):
    """排隊等、停頓：斜線。"""
    return r(x, y, w, h, "ready", rx)


# ---- 模型：五級 MIPS（規則同 simulators.js 的 runPipeline） ----
def decode(line):
    op, _, rest = line.strip().partition(" ")
    if op == "nop":
        return op, None, []
    regs = re.findall(r"\$\w+", rest)
    if op in ("sw", "beq", "bne"):
        return op, None, regs          # sw 的 regs[0] 是要存的值
    return op, regs[0], regs[1:]


def mips(program, forwarding):
    """回傳 rows、arrows、cycles、stalls。暫存器同一拍先寫後讀；分支在 ID 判定，判定後才取下一道。"""
    writers, steps, stalls = {}, [], 0
    for line in program:
        op, dest, sources = decode(line)
        prev = steps[-1] if steps else None
        first_if = 1 if not prev else prev["id"] + 1 if prev["branch"] else prev["first_id"]
        first_id = (first_if if not prev or prev["branch"] else prev["id"]) + 1
        now, branch, uses = first_id, op in ("beq", "bne"), []
        stalls += bool(prev and prev["branch"])
        for i, reg in enumerate(sources):
            if reg not in writers or reg == "$zero":
                continue
            src = writers[reg]
            ready = src["id"] + (2 if forwarding and src["op"] != "lw" else 3)
            late = 0 if not forwarding or branch else 2 if op == "sw" and i == 0 else 1
            now = max(now, ready - late)
            uses.append((reg, src, late))
        stalls += now - first_id
        me = {"op": op, "first_if": first_if, "first_id": first_id, "id": now, "branch": branch, "uses": uses, "row": len(steps)}
        steps.append(me)
        if dest:
            writers[dest] = me
    cycles = steps[-1]["id"] + 3
    rows, arrows = [], []
    for me, line in zip(steps, program):
        states = [""] * cycles
        for c in range(me["first_if"], me["first_id"]):
            states[c - 1] = "IF" if c == me["first_if"] else "IF*"
        for c in range(me["first_id"], me["id"] + 1):
            states[c - 1] = "ID" if c == me["first_id"] else "ID*"
        for k, s in enumerate(("EX", "MEM", "WB"), 1):
            states[me["id"] + k - 1] = s
        rows.append((me["op"], states))
        for reg, src, late in me["uses"]:
            written = src["id"] + 3
            if me["id"] > written:
                continue
            if me["id"] == written:
                arrows.append((src["row"], written, me["row"], written, reg))
                continue
            need = me["id"] + late
            if need - 1 >= written:      # 值已在 MEM/WB，EX 就接得到
                need = me["id"] + 1
            arrows.append((src["row"], need - 1, me["row"], need, reg))
    return {"rows": rows, "arrows": arrows, "cycles": cycles, "stalls": stalls}


# ---- 元件：管線時序格 ----
def pipe(rows, arrows=(), label="管線時序圖", cycles=None, width=None, head=None):
    """rows：[(名稱, [第 1 拍的階段, 第 2 拍…])]，空字串＝還沒開始或已做完，IF*、ID* ＝停在原級。
    arrows：[(來源列, 來源拍, 使用列, 使用拍, 暫存器名)]，列從 0 起算。
      使用拍 > 來源拍：前遞，由來源拍的結尾指到使用拍的開頭。
      使用拍 = 來源拍：只允許 WB 到 ID，表示同一拍先寫後讀。使用拍較早代表時間倒流，直接中止。
    cycles：固定畫幾拍，讓上下兩張對齊。width：版寬，預設為目前版寬；16 拍需要約 465 以上。"""
    wide = width or hw.W
    n = cycles or max(len(s) for _, s in rows)
    if any(len(s) > n for _, s in rows):
        raise ValueError("階段清單比指定的拍數長")
    left = 8 + max(tw(name, True) for name, _ in rows)
    size = (wide - left - 3) / n
    if size < 27:
        raise ValueError(f"{n} 拍需要版寬至少 {left + 3 + 27 * n:.0f}，目前是 {wide}")
    high, gap = 32, 21 if arrows else 6
    body, y = "", 4
    if head:
        body += t(2, y + 12, head, "b", "start")
        y += 20
    x = lambda c: left + (c - 1) * size
    top = lambda i: y + 18 + i * (high + gap)
    body += t(2, y + 12, "拍", "mute", "start") + "".join(t(x(c) + size / 2, y + 12, c, "mute") for c in range(1, n + 1))
    for i, (name, states) in enumerate(rows):
        body += t(2, top(i) + 20, name, "code b", "start")
        for c in range(1, n + 1):
            s = states[c - 1] if c <= len(states) else ""
            if not s:
                body += r(x(c) + 1, top(i), size - 2, high, "none", 3)
            elif s.endswith("*"):
                body += hatch(x(c) + 1, top(i), size - 2, high)
                body += t(x(c) + size / 2, top(i) + 14, s[:-1], "code b") + t(x(c) + size / 2, top(i) + 28, "保留")
            else:
                cls, tone = LOOK.get(s, ("box", ""))
                body += r(x(c) + 1, top(i), size - 2, high, cls, 3) + t(x(c) + size / 2, top(i) + 20, s, f"code b {tone}")
    taken = {}      # 每個列間空隙已被箭頭或字占住的範圍，放不下的標籤就省略
    for a, start, b, end, *_ in arrows:
        ends = (x(start + 1) - 9, x(end) + 9) if end > start else (x(start) + size / 2 - 4, x(start) + size / 2 + 4)
        rail = x(end) if end > start else x(start + 1)
        for row in range(a, b):
            taken.setdefault(row, []).append(ends if row in (a, b - 1) else (rail - 4, rail + 4))
    for a, start, b, end, *name in arrows:
        came, used = rows[a][1][start - 1], rows[b][1][end - 1]
        if a >= b or end < start or (end == start and (came != "WB" or used.rstrip("*") != "ID")):
            raise ValueError(f"箭頭往回指：第 {a + 1} 道第 {start} 拍 {came} → 第 {b + 1} 道第 {end} 拍 {used}")
        low, up = top(a) + high, top(b)
        if end > start:
            x1, x2, mid, tone = x(start + 1) - 6, x(end) + 6, x(end), "g"
        else:
            x1 = x2 = x(start) + size / 2
            mid, tone = x(start + 1), "m"
        points = [(x1, low), (x2, up - 1)] if b == a + 1 else [(x1, low), (mid, low + 6), (mid, up - 8), (x2, up - 1)]
        body += ln(points, tone, dash=end == start)
        if name and name[0]:
            text = name[0] + (" 前遞" if end > start else " 同拍先寫後讀")
            long = tw(text, True)
            for at, anchor, zone in ((x2 + 7, "start", (x2 + 6, x2 + 11 + long)), (x1 - 7, "end", (x1 - 11 - long, x1 - 6))):
                clear = [z for z in taken[b - 1] if not (z[0] <= x2 <= z[1] or z[0] <= x1 <= z[1])]
                if 0 < zone[0] and zone[1] < wide and all(zone[1] <= z[0] or zone[0] >= z[1] for z in clear):
                    body += t(at, up - 6, text, "green" if end > start else "mute", anchor)
                    taken[b - 1].append(zone)
                    break
    return draw_svg(label, top(len(rows) - 1) + high + 5, body, width=wide)


LOAD_USE = ("lw $t0, 0($s0)", "add $t1, $t0, $s1", "sub $t2, $t1, $s2")
NO_HAZARD = ("lw $t0, 0($s0)", "add $t1, $s1, $s2", "sub $t2, $s3, $s4")


# ---- 單週期與管線 ----
def spans(op):
    """每種指令用到的階段。"""
    return {"add": ("IF", "ID", "EX", "WB"), "sub": ("IF", "ID", "EX", "WB"), "lw": STAGES,
            "sw": ("IF", "ID", "EX", "MEM"), "beq": ("IF", "ID", "EX")}[op]


def need(op):
    return sum(PS[s] for s in spans(op))


def compare_blocks():
    """[(列, 起, 迄, 階段)]，階段為 None 是空等、"空過" 是走過但沒做事。單位 ps。"""
    clock, beat = max(map(need, ("add", "lw", "sw", "beq"))), max(PS.values())
    run, single, piped = mips(NO_HAZARD, True), [], []
    for i, line in enumerate(NO_HAZARD):
        op, at = decode(line)[0], clock * i
        for s in spans(op):
            single.append((i, at, at + PS[s], s))
            at += PS[s]
        if at < clock * (i + 1):
            single.append((i, at, clock * (i + 1), None))
        for c, s in enumerate(run["rows"][i][1]):
            if s and s not in spans(op):
                piped.append((i, c * beat, (c + 1) * beat, "空過"))
            elif s:
                piped.append((i, c * beat, c * beat + PS[s], s))
                if PS[s] < beat:
                    piped.append((i, c * beat + PS[s], (c + 1) * beat, None))
    return clock, beat, single, piped, clock * len(NO_HAZARD), beat * run["cycles"]


def time_cell(x, y, w, h, stage):
    if stage in (None, "空過"):
        word = "空過" if stage else "空等"
        return H(x, y, w, h, 4) + (tag(x + w / 2, y + h / 2 + 5, word, "t13 m", "middle", "#fff") if w > 34 and h > 24 else "")
    return B(x, y, w, h, "box", 4) + T(x + w / 2, y + h / 2 + 5, stage, "mono b t13")


def compare_wide(w, blocks, end, total, own, saved=0):
    left, high, step = 44, 30, 38
    x = lambda v: left + v * (w - left - 14) / total
    top, bottom = 8, 8 + step * len(NO_HAZARD)
    body = "".join(f'<path class="tick" d="M{x(v):g} {top}V{bottom + 4}"/>' + ("" if abs(v - end) < 250 else T(x(v), bottom + 20, v, "m t13")) for v in range(0, total + 1, 400))
    body += "".join(T(2, top + i * step + 20, decode(line)[0], "mono b", "start") for i, line in enumerate(NO_HAZARD))
    for i, a, b, s in blocks:
        body += "<g>" + time_cell(x(a) + .8, top + i * step, x(b) - x(a) - 1.6, high, s) + "</g>"
    body += tag(x(own) + 10, top + 20, f"{'單獨一道 ' if w > 700 else ''}lw：{own} ps", "t13 b")
    body += f'<path class="tick hot2" d="M{x(end):g} {top}V{bottom + 6}"/>' + T(min(x(end), w - 34), bottom + 20, f"{end} 做完", "c t13")
    if saved:
        y = top + 2 * step + 15
        body += L([(x(total) - 2, y), (x(end) + 6, y)], True) + tag((x(end) + x(total)) / 2, y + 5, f"早 {saved} ps 做完", "c", "middle")
    return svg(w, bottom + 28, f"三道指令，{end} ps 做完", body)


def compare_tall(clock, beat, single, piped, end1, end2):
    w, gut, half, top, k = 330, 36, 143, 64, .17
    y = lambda v: top + v * k
    body = ""
    for v in range(0, end1 + 1, 400):
        body += f'<path class="tick" d="M{gut - 2} {y(v):g}H{w}"/>' + T(gut - 6, y(v) + 4.5, v, "m t13", "end")
    for side, (name, note, blocks) in enumerate((("單週期", f"每道都給 {clock} ps", single), ("管線", f"每級都給 {beat} ps", piped))):
        x0 = gut + side * (half + 8)
        body += T(x0 + half / 2, 17, name, "b t16") + T(x0 + half / 2, 35, note, "m t13")
        body += "".join(T(x0 + (i + .5) * half / 3, 55, decode(line)[0], "mono b t13") for i, line in enumerate(NO_HAZARD))
        for i, a, b, s in blocks:
            body += "<g>" + time_cell(x0 + i * half / 3 + 1, y(a) + .6, half / 3 - 2, y(b) - y(a) - 1.2, s) + "</g>"
    x2 = gut + half + 8
    body += f'<path class="tick hot2" d="M{x2} {y(end2):g}H{w}M{gut} {y(end1):g}H{gut + half}"/>'
    body += tag(x2 + half / 2, y(end2) + 20, f"{end2} ps 做完", "c", "middle", "#fff") + T(gut + half / 2, y(end1) + 20, f"{end1} ps 做完", "c")
    body += L([(x2 + half / 2, y(end1) - 2), (x2 + half / 2, y(end2) + 32)], True) + tag(x2 + half / 2, (y(end1) + y(end2)) / 2 + 20, f"早 {end1 - end2} ps", "c", "middle", "#fff")
    return svg(w, y(end1) + 28, f"由上往下是時間：單週期 {end1} ps，管線 {end2} ps", body)


def single_vs_pipe():
    clock, beat, single, piped, end1, end2 = compare_blocks()
    own = beat * len(STAGES)
    wide = lambda w: '<div class="stack">' + "".join((
        pane("單週期：一道做完才換下一道", f"每道都給 {clock} ps，提早做完也只能空等", compare_wide(w, single, end1, end1, clock), f"{end1} ps", after=f"再多一道，就再加 {clock} ps。"),
        pane("管線：重疊著做", f"每 {beat} ps 換一級，每一級都遷就最慢的", compare_wide(w, piped, end2, end1, own, end1 - end2), f"{end2} ps", "ok", after=f"再多一道，只再加 {beat} ps。"))) + "</div>"
    short = "、".join(s for s in STAGES if PS[s] < beat)
    narrow = f'<p class="given">管線的每一級都給 {beat} ps：{short} 不用那麼久，做完也得等，就是那些斜線。</p>' + compare_tall(clock, beat, single, piped, end1, end2) + f'<p class="verdict">再多一道：單週期加 {clock} ps，管線只加 {beat} ps。單獨一道 lw：單週期 {clock} ps，管線反而要 {own} ps。</p>'
    code = '<ul class="code lazy-math mathjax_ignore">' + "".join(f"<li><span>{line}</span></li>" for line in NO_HAZARD) + "</ul>"
    given = f'<p class="given">題目條件：五段依序要 {"、".join(str(PS[s]) for s in STAGES)} ps；三道互不相依，誰都不用等誰的結果。</p>'
    key = legend(((fx.KEY_WAIT(), "空等或空過，沒有做事"),))
    return figure(f"管線重疊著做，三道指令從 {end1} 縮到 <b>{end2} ps</b>；單獨一道並沒有變快", given + code + key + by_width(wide(960), wide(620), narrow),
                  "管線加快的是整批指令的產出，不是單一道的時間。add、sub 不碰記憶體，但在管線裡還是要走過 MEM 那一級。",
                  ["co/single-cycle", "co/pipeline", "co/clock cycle", "co/IF", "co/ID", "co/EX", "co/MEM", "co/WB", "!ps|皮秒=一兆分之一秒"], "計算機組織・管線")


# ---- 資料路徑五格 ----
DOING = {"add": {"EX": "相加", "WB": "寫暫存器"}, "lw": {"EX": "算位址", "MEM": "讀資料", "WB": "寫暫存器"},
         "sw": {"EX": "算位址", "MEM": "寫資料"}, "beq": {"EX": "相減比較"}}
MEANS = {"add": "兩數相加", "lw": "讀記憶體", "sw": "寫記憶體", "beq": "相等就跳"}
SHORT = {"讀暫存器": "讀值", "寫暫存器": "寫值", "取指令": "取指"}


def path_lanes(w):
    clock, tall = max(map(need, DOING)), w < 400
    left, right, gap = (0, 6, 5) if tall else (74, 100, 8) if w < 700 else (100, 130, 20)
    k, high, at = (w - left - right) / clock, 46, 0
    x, wide = {}, {}
    for s in STAGES:
        x[s], wide[s] = left + at * k, PS[s] * k - gap
        at += PS[s]
    edge, y = left + clock * k - gap / 2 + 2, 26
    body = "".join(T(x[s] + wide[s] / 2, 14, f"{PS[s]}" + (" ps" if wide[s] > 50 else ""), "m t13") for s in STAGES)
    lanes = ""
    for op, doing in DOING.items():
        used, spare, slow = spans(op), clock - need(op), need(op) == clock
        if tall:
            lanes += T(0, y + 14, op, "mono b t16", "start") + T(38, y + 14, MEANS[op], "m t13", "start")
            lanes += T(edge - 8, y + 14, f"要 {need(op)}" + (f"，白等 {spare}" if spare else "，最慢"), "c" if slow else "b t13", "end")
            y += 24 + (16 if op == "add" else 0)
        else:
            y += 14
            lanes += T(2, y + 20, op, "mono b t16", "start") + T(2, y + 39, MEANS[op], "m t13", "start")
            cx = (edge + w) / 2 + 3
            if slow:
                lanes += B(edge + 9, y, w - edge - 11, high, "hot")
            lanes += T(cx, y + 20, f"{need(op)} ps", "c" if slow else "b") + T(cx, y + 38, "最慢的一道" if slow and w > 700 else "最慢" if slow else f"白等 {spare}", "c t13" if slow else "m t13")
        for s in STAGES:
            action = {"IF": "取指令", "ID": "讀暫存器"}.get(s) or doing.get(s)
            if s not in used:
                lanes += H(x[s], y, wide[s], high, 6) + tag(x[s] + wide[s] / 2, y + high / 2 + 5, "空著", "t13 m", "middle", "#fff")
                continue
            if fw(action, 13) > wide[s] - 2:
                action = SHORT[action]
            lanes += cell(x[s], y, wide[s], high, (s, action))
        for a, b in zip(used, used[1:]):
            if STAGES.index(b) == STAGES.index(a) + 1:
                if gap >= 14:
                    lanes += L([(x[a] + wide[a], y + high / 2), (x[b] - 1, y + high / 2)])
            else:      # 沒用到的那格從上面繞過去
                lanes += L([(x[a] + wide[a] - 14, y), (x[a] + wide[a] - 14, y - 16), (x[b] + wide[b] / 2, y - 16), (x[b] + wide[b] / 2, y - 1)])
        y += high
        if op == "beq":
            a = x["EX"] + wide["EX"] / 2      # 往下指出去：影響的是下一道，不是回頭重跑自己
            lanes += L([(a, y), (a, y + 24)]) + T(a - 11, y + 19, ("" if tall else "相等就") + "改 PC，下一道從目標抓", "t13 b", "end")
            y += 26
        y += 10
    body += f'<path class="tick hot2" d="M{edge:g} 20V{y}"/>' + lanes + T(edge + (0 if tall else 4), y + 16, f"一拍的長度：{clock} ps", "c t13", "end" if tall else "middle" if w > 700 else "end")
    return svg(w, y + 22, "四種指令經過的階段。寬度照時間畫，斜線是沒用到的階段", body)


def datapath_four():
    clock, slow = max(map(need, DOING)), max(DOING, key=need)
    given = '<p class="given">題目條件：五段的時間寫在最上面，寬度照時間畫；只算這五段，其他電路先不計。</p>'
    return figure(f"四種指令走的格子不一樣，單週期的一拍只能遷就<b>最慢的 {slow}：{clock} ps</b>",
                  given + legend(((fx.KEY_WAIT(), "空著：這道指令沒用到，時間白等"),)) + by_width(path_lanes(960), path_lanes(620), path_lanes(330)),
                  "最常多算的是 sw 和 beq：sw 不寫暫存器，beq 比完就結束。",
                  ["co/datapath", "co/single-cycle", "co/critical path=最慢的那條路，決定一拍要多長", "co/IF", "co/ID", "co/EX", "co/MEM", "co/WB", "co/PC", "!ps|皮秒=一兆分之一秒"], "計算機組織・資料路徑")


# ---- 分支預測 ----
OUTCOMES = (1, 1, 1, 0) * 2
STATE = ("強不跳", "弱不跳", "弱跳", "強跳")


def predict(outcomes, bits, state):
    """回傳 [(猜之前的狀態, 猜跳嗎, 猜對嗎)]。"""
    top, out = 2 ** bits - 1, []
    for taken in outcomes:
        guess = state > top // 2
        out.append((state, guess, guess == bool(taken)))
        state = min(top, state + 1) if taken else max(0, state - 1)
    return out


def counter_svg(w):
    """2 位元飽和計數器：四個狀態排成一列，中線兩邊猜的方向不同。"""
    wide = 58 if w < 400 else 100 if w < 700 else 140
    pad = 5 if w < 400 else 24
    gap, y = (w - 2 * pad - 4 * wide) / 3, 66
    x = lambda i: pad + i * (wide + gap)
    mid, reach = w / 2, 14 if w < 400 else 30
    body = B(0, 0, mid - 3, 152, "band", 9) + B(mid + 3, 0, mid - 3, 152, "band", 9) + T(mid / 2, 19, "這兩格都猜「不跳」", "b") + T(mid * 1.5, 19, "這兩格都猜「跳」", "b")
    for i in range(3):
        a, b = x(i) + wide - reach, x(i + 1) + reach
        hot = i == 2
        body += L([(a, y), (a, y - 19), (b, y - 19), (b, y - 1)]) + T((a + b) / 2, y - 24, "跳", "t13 m")
        body += L([(b, y + 46), (b, y + 65), (a, y + 65), (a, y + 47)], hot, True) + T((a + b) / 2, y + 81, "不跳", "t13 " + ("c" if hot else "m"))
    a, b = x(3) + wide - 24, x(3) + wide - 4      # 兩端到底就停在原地
    body += L([(a, y), (a, y - 19), (b, y - 19), (b, y - 1)]) + T((a + b) / 2, y - 24, "跳", "t13 m")
    a, b = x(0) + 24, x(0) + 4
    body += L([(a, y + 46), (a, y + 65), (b, y + 65), (b, y + 47)], False, True) + T((a + b) / 2 + 2, y + 81, "不跳", "t13 m")
    for i, name in enumerate(STATE):
        body += cell(x(i), y, wide, 46, (f"{i:02b}", name), mono=True)
    return svg(w, 152, "2 位元飽和計數器：跳就往右一格，不跳就往左一格，到底就停住", body)


def guess_svg(w, rows, bits, focus):
    left, n = 40, len(rows)
    size = (w - left - 2) / n
    x = lambda i: left + i * size
    body = f'<rect class="band" x="{x(focus):g}" y="22" width="{size:g}" height="216" rx="7"/>'
    for k in range(0, n, 4):
        body += T(x(k + 2), 15, f"第 {k // 4 + 1} 輪", "m t13") + (f'<path class="tick" d="M{x(k):g} 4V238"/>' if k else "")
    body += T(2, 44, "實際", "b t13", "start") + "".join("<g>" + B(x(i) + 2, 27, size - 4, 26, "box" if v else "dark", 5) + T(x(i) + size / 2, 45, "跳" if v else "不跳", "t13 b" if v else "t13 w") + "</g>" for i, v in enumerate(OUTCOMES))
    top, high, levels = 72, 84, 2 ** bits
    y = lambda s: top + high * (levels - 1 - s) / (levels - 1)
    border = (y(levels // 2) + y(levels // 2 - 1)) / 2
    body += f'<path class="e dash" d="M{left} {border:g}H{w - 2}"/>'
    body += "".join(T(left - 8, y(s) + 5, f"{s:0{bits}b}", "mono b t13", "end") for s in range(levels))
    points = [(x(i) + size / 2, y(s)) for i, (s, *_) in enumerate(rows)]
    body += '<path class="e" d="M' + "L".join(f"{a:g} {b:g}" for a, b in points) + '"/>'
    for i, ((a, b), (_, _, ok)) in enumerate(zip(points, rows)):
        body += f'<circle cx="{a:g}" cy="{b:g}" r="6" class="{"dark" if ok else "hot"}"/>'
    body += T(2, 193, "猜", "b t13", "start") + T(2, 226, "對嗎", "b t13", "start")
    for i, (_, guess, ok) in enumerate(rows):
        body += "<g>" + B(x(i) + 2, 176, size - 4, 26, "box" if ok else "hot", 5) + T(x(i) + size / 2, 194, "跳" if guess else "不跳", "t13 b" if ok else "t13 c") + "</g>" + T(x(i) + size / 2, 228, "✓" if ok else "✗", "o t16" if ok else "c t20")
    return svg(w, 240, f"{bits} 位元預測器逐次的狀態、猜測與對錯", body)


def predictor():
    one, two = predict(OUTCOMES, 1, 1), predict(OUTCOMES, 2, 3)
    focus = next(i for i, (a, b) in enumerate(zip(one, two)) if a[2] != b[2])
    miss = lambda rows: sum(not ok for *_, ok in rows)
    kept = two[focus][0]
    draw = lambda rows, bits: by_width(*(guess_svg(w, rows, bits, focus) for w in (440, 306, 306)))
    body = ('<p class="given">題目條件：分支結果是「跳、跳、跳、不跳」，重複兩輪；1 位元從「跳」開始，2 位元從強跳 11 開始。</p><div class="stack">'
            + pane("2 位元怎麼記：跳就往右一格，不跳就往左一格", "到底就停在原地", by_width(*map(counter_svg, (960, 620, 306))))
            + '</div><div class="grid two" style="margin-top:.9rem">'
            + pane("1 位元：照抄上一次", "虛線以上猜跳，以下猜不跳", draw(one, 1), f"錯 {miss(one)} 次", after=f"第 {focus} 次的「不跳」馬上把它帶走，第 {focus + 1} 次跟著猜錯。")
            + pane("2 位元：要連錯兩次才改口", "虛線以上猜跳，以下猜不跳", draw(two, 2), f"錯 {miss(two)} 次", "ok", after=f"第 {focus} 次只從 {two[focus - 1][0]:02b} 退到 {kept:02b}，還在虛線上面，第 {focus + 1} 次猜對。") + "</div>")
    return figure(f"2 位元從強跳開始，<b>錯一次還不改口</b>，所以少錯 {miss(one) - miss(two)} 次", body,
                  "圖上的狀態是「猜之前」的狀態：先用它猜，看到實際結果之後才移動。",
                  ["co/branch", "co/taken", "co/branch prediction", "co/branch predictor", "!飽和計數器|saturating counter=加到頂或減到底就停住的計數器；2 位元從 00 到 11"], "計算機組織・分支預測")


# ---- 快取 ----
ADDRESSES, BLOCK, SLOTS, ADDRESS_BITS = (0x04, 0x06, 0x14, 0x04), 4, 4, 8


def cache_run(addresses, ways, block=BLOCK, slots=SLOTS, bits=ADDRESS_BITS):
    """LRU。每筆回傳位址欄位、命中與否、放在哪個槽、存取後的內容。規則同 simulators.js 的 cacheAccess。"""
    sets = slots // ways
    off, idx = int(log2(block)), int(log2(sets))
    held, used, out = [None] * slots, [-1] * slots, []
    for now, a in enumerate(addresses):
        number = a // block
        index, tag = number % sets, number // sets
        mine = range(index * ways, index * ways + ways)
        slot = next((s for s in mine if held[s] and held[s][0] == tag), None)
        hit, old = slot is not None, None
        if not hit:
            slot = min(mine, key=lambda s: used[s])
            old = held[slot]
            held[slot] = (tag, number)
        used[slot] = now
        whole = f"{a:0{bits}b}"
        out.append({"address": a, "block": number, "index": index, "tag": tag, "offset": a % block, "hit": hit, "slot": slot, "old": old,
                    "fields": (whole[:bits - off - idx], whole[bits - off - idx:bits - off], whole[bits - off:]), "held": tuple(held)})
    return out


def rate(run):
    return f"{sum(s['hit'] for s in run)}/{len(run)}"


def fields_svg(x, y, fields, unit, pad, high=26):
    """位址切三段，索引用深色。回傳圖、索引的中心、右緣。"""
    out, center = "", 0
    for i, bits in enumerate(fields):
        wide = max(28, len(bits) * unit + pad)
        out += "<g>" + B(x, y, wide, high, "dark" if i == 1 else "box", 4) + T(x + wide / 2, y + high / 2 + 5, bits, "mono t13 " + ("w" if i == 1 else "b")) + "</g>"
        center = x + wide / 2 if i == 1 else center
        x += wide + 1.5
    return out, center, x


def place_svg(w, ways):
    run, sets = cache_run(ADDRESSES, ways), SLOTS // ways
    if len({s["index"] for s in run}) != 1:
        raise ValueError("這張圖的四筆要落在同一組")
    big = w > 400
    first, unit, pad = (74, 10, 14) if big else (54, 8, 10)
    cache = w - (152 if big else 108)
    index_x = cache - 9
    body, ends, right, x = "", [], 0, first
    for name, bits in zip(("標籤", "索引", "偏移"), run[0]["fields"]):
        wide = max(28, len(bits) * unit + pad)
        body += T(x + wide / 2, 15, name, "m t13")
        x += wide + 1.5
    for k, s in enumerate(run):
        y = 24 + k * 50
        body += T(0, y + 14, f"{CIRCLED[k]} 0x{s['address']:02X}", "t13 b", "start") + T(16 if big else 1, y + 31, "✓ 命中" if s["hit"] else "✗ 失誤", "t13 " + ("o" if s["hit"] else "c"), "start")
        drawn, center, right = fields_svg(first, y, s["fields"], unit, pad)
        body += drawn
        ends.append((center, y + 26, y + 36))
    events = [[] for _ in range(SLOTS)]
    for k, s in enumerate(run):
        events[s["slot"]].append((f"{CIRCLED[k]} " + ("命中" if s["hit"] else f"{'換成' if s['old'] else '放'}區塊 {s['block']}"), "o" if s["hit"] else "c" if s["old"] else "b"))
    y, tops = 24, {}
    for g in range(sets):
        start, inner = y, ""
        for slot in range(g * ways, g * ways + ways):
            high = max(28, 19 * len(events[slot]) + 10)
            lost = any(c == "c" for _, c in events[slot])
            inner += "<g>" + B(cache, y, w - cache - 4, high, "hot" if lost else "good" if events[slot] else "ghost", 5)
            inner += "".join(T(cache + 9, y + 19 + i * 19, e, f"t13 {c}", "start") for i, (e, c) in enumerate(events[slot])) or T(cache + 9, y + 19, "空", "s t13", "start")
            inner += "</g>"
            y += high + 4
        if ways > 1:
            body += B(cache - 4, start - 4, w - cache + 3, y - start + 4, "band", 7)
        body += inner
        tops[g] = (start + y - 4) / 2
        body += T(index_x, tops[g] + 5, f"{g:0{int(log2(sets))}b}", "mono b t13", "end")
        y += 10 if ways > 1 else 2
    bus, goal = right + 6, tops[run[0]["index"]]
    for center, low, turn in ends:
        body += f'<path class="e" d="M{center:g} {low}V{turn}H{bus:g}"/>'
    turns = [e[2] for e in ends]
    body += f'<path class="e" d="M{bus:g} {min(turns[0], goal):g}V{max(turns[-1], goal):g}"/>'
    body += L([(bus, goal), (index_x - 9 * int(log2(sets)) - 3, goal)])
    return svg(w, max(y, turns[-1] + 4), f"四筆位址依序存取，命中 {rate(run)}", body)


def place_step(w, k):
    """逐步圖的一格：左右是兩種快取在第 k 筆之後的內容。"""
    tall, half, body = w < 400, (w - (12 if w < 400 else 40)) / 2, ""
    for side, ways in enumerate((1, 2)):
        x0, sets, run = side * (w - half), SLOTS // ways, cache_run(ADDRESSES, ways)
        s, digits = run[k], int(log2(SLOTS // ways))
        body += T(x0 + half / 2 if tall else x0, 16, "直接映射" if ways == 1 else "2 路集合關聯", "b", "middle" if tall else "start")
        unit, pad = (8, 9) if w < 700 else (10, 16)
        x = x0 + (18 if tall else 0)
        for name, bits in zip(("標籤", "索引", "偏移"), s["fields"]):
            wide = max(28, len(bits) * unit + pad)
            body += T(x + wide / 2, 36, name, "m t13")
            x += wide + 1.5
        drawn, center, _ = fields_svg(x0 + (18 if tall else 0), 42, s["fields"], unit, pad)
        body += drawn
        left, top, step = (x0 + 32, 92, 32) if tall else (x0 + (140 if w < 700 else 200), 28, 34)
        goal, cells = 0, ""
        for slot in range(SLOTS):
            g, n = divmod(slot, ways)
            y, held, mine = top + slot * step + (g * 8 if ways > 1 else 0), s["held"][slot], slot == s["slot"]
            if n == 0:
                middle = y + (step * ways - 4) / 2
                if ways > 1:
                    body += B(left - 3, y - 3, x0 + half - left + 3, step * 2 + 2, "band", 6)
                if g == s["index"]:      # 和位址裡的索引同樣用深色，一眼對得上
                    body += B(left - 11 - 9 * digits, middle - 11, 9 * digits + 6, 22, "dark", 4)
                body += T(left - 8, middle + 5, f"{g:0{digits}b}", "mono t13 " + ("w" if g == s["index"] else "b"), "end")
                goal = middle if g == s["index"] else goal
            text = f"標籤 {held[0]:0{len(s['fields'][0])}b} 區塊 {held[1]}" if held else "空"
            cells += "<g>" + B(left, y, x0 + half - left - 3, step - 4, ("good" if s["hit"] else "hot") if mine else "box" if held else "ghost", 5)
            cells += T((left + x0 + half - 3) / 2, y + step / 2 + 3, text, "t13 " + ("b" if mine else "" if held else "s")) + "</g>"
        body += cells
        stop = left - 13 - 9 * digits
        if not tall:
            body += L([(center, 68), (center, goal), (stop, goal)])
        says = "✓ 標籤相同，命中" if s["hit"] else f"✗ 擠掉區塊 {s['old'][1]}" if s["old"] else "✗ 還沒有，失誤"
        done = sum(d["hit"] for d in run[:k + 1])
        low = top + SLOTS * step + 24
        body += T(x0 + (half / 2 + 10 if tall else 0), low, says, "o" if s["hit"] else "c", "middle" if tall else "start")
        body += T(x0 + (half / 2 + 10 if tall else half - 3), low + (20 if tall else 0), f"目前命中 {done}/{k + 1}", "b", "middle" if tall else "end")
    return svg(w, low + (28 if tall else 8), f"第 {k + 1} 筆存取後，兩種快取的內容", body)


def cache_place():
    one, two = cache_run(ADDRESSES, 1), cache_run(ADDRESSES, 2)
    says = ("第一次用到區塊 1，兩邊都沒有。", "0x06 和 0x04 同一個區塊，只是偏移不同，兩邊都命中。",
            "區塊 5 也要去同一組。直接映射只有一格，只好擠掉區塊 1；2 路還有空格。", "再讀 0x04。直接映射剛把區塊 1 擠掉了，2 路還留著。")
    frames = []
    for k, line in enumerate(says):
        a = ADDRESSES[k]
        rest = f" 餘 {a % BLOCK}" if a % BLOCK else ""
        frames.append((f"{CIRCLED[k]} 讀 0x{a:02X}＝{a}，{a}÷{BLOCK}＝{a // BLOCK}{rest}，是區塊 {a // BLOCK}。{line}", by_width(*(place_step(w, k) for w in (960, 620, 330)))))
    draw = lambda ways: by_width(*(place_svg(w, ways) for w in (440, 306, 306)))
    body = (f'<p class="given">題目條件：位址 {ADDRESS_BITS} 位元，每塊 {BLOCK} 個位元組，快取共 {SLOTS} 格，換掉最久沒用的（LRU）；一開始是空的。</p>'
            + f'<p class="given"><b>區塊編號＝位址÷{BLOCK}，只取商</b>（0x 開頭是十六進位）：' + "；".join(f"0x{a:02X}＝{a}，{a}÷{BLOCK}＝區塊 {a // BLOCK}" for a in ADDRESSES[:3:2]) + '。</p><div class="grid two">'
            + pane("直接映射", "每個索引只有 1 格", draw(1), f"命中 {rate(one)}") + pane("2 路集合關聯", "每個索引有 2 格", draw(2), f"命中 {rate(two)}", "ok")
            + '</div><p class="verdict" style="margin:1.1rem 0 .5rem">一筆一筆看：</p>' + trace(frames))
    return figure("區塊 1 和區塊 5 要去同一組：<b>只有 1 格就互相擠掉</b>，有 2 格就都留得住", body,
                  "找到那一組還不算命中，標籤也要相同。改成 2 路後組數減半，索引少 1 位、標籤多 1 位，位址要重切。",
                  ["co/cache", "co/block", "co/tag", "co/index", "co/block offset", "co/hit", "co/miss", "co/direct-mapped", "co/set associative", "co/LRU", "co/conflict miss"], "計算機組織・快取")


def allowed(block, ways, slots=SLOTS):
    g = block % (slots // ways)
    return list(range(g * ways, g * ways + ways))


def ways_svg(w):
    block, tall = 5, w < 400
    size = min(64, (w - 4) / 8)
    start = 2 if tall else (w - 8 * size) / 2
    body = T(w / 2 if not tall else 2, 16, "主記憶體的區塊（編號）", "b", "start" if tall else "middle")
    for i in range(8):
        body += "<g>" + B(start + i * size + 1.5, 23, size - 3, 30, "dark" if i == block else "box", 5) + T(start + (i + .5) * size, 43, i, "w" if i == block else "b") + "</g>"
    source, bus = start + (block + .5) * size, 72
    col = w if tall else (w - 2 * (20 if w < 700 else 36)) / 3
    names = (("直接映射", 1), ("2 路集合關聯", 2), ("全關聯", SLOTS))
    lines, y0 = "", 84
    for c, (name, ways) in enumerate(names):
        x0, sets, good = 0 if tall else c * (col + (20 if w < 700 else 36)), SLOTS // ways, allowed(block, ways)
        rail, room = x0 + 5, (col - 16) / SLOTS
        x = lambda s: x0 + 16 + s * room
        lines += T(x0 + 18, y0 + 14, name, "b t16", "start")
        spread, top = y0 + 28, y0 + 44
        if ways == 2:
            lines += "".join(B(x(g * 2) - 1, top - 4, room * 2, 58, "band", 7) for g in range(sets))
        for s in good:
            lines += L([(rail, bus), (rail, spread), (x(s) + room / 2, spread), (x(s) + room / 2, top - 1)])
        for s in range(SLOTS):
            ok = s in good
            lines += "<g>" + B(x(s) + 2, top, room - 6, 32, "good" if ok else "ghost", 5) + T(x(s) + room / 2 - 1, top + 21, "可放" if ok else "✗", "b t13" if ok else "s t13") + "</g>"
            if ways == 1:
                lines += T(x(s) + room / 2 - 1, top + 48, s, "mono m t13")
        lines += "".join(T(x(g * 2) + room - 1, top + 48, f"第 {g} 組", "m t13") for g in range(sets) if ways == 2)
        for s in good:
            cx = x(s) + room / 2 - 1
            lines += L([(cx, top + (56 if ways < SLOTS else 34)), (cx, top + 69)]) + f'<circle class="hot" cx="{cx:g}" cy="{top + 83}" r="13"/>' + T(cx, top + 88, "＝", "c")
        rule = {1: f"{block}÷{sets} 餘 {block % sets}，只能去第 {block % sets} 格", 2: f"{block}÷{sets} 餘 {block % sets}，去第 {block % sets} 組"}.get(ways, "不用算，哪一格都行")
        lines += T(x0 + 18, top + 118, rule, "t13 m", "start") + T(x0 + 18, top + 138, f"要比對 {ways} 個標籤", "c", "start")
        bottom = top + 138
        y0 = bottom + 22 if tall else y0
    rails = f'<path class="e" d="M{source:g} 53V{bus}M5 {bus}H{source if tall else max(source, 5 + 2 * (col + (20 if w < 700 else 36))):g}"/>'
    if tall:      # 直排時左邊的線一路往下接到三種放法
        rails += f'<path class="e" d="M5 {bus}V{bottom - 138 - 16 - 9}"/>'
    return svg(w, bottom + 8, "同一個記憶體區塊在三種映射方式下能放的位置，以及要比對幾個標籤", body + rails + lines)


def mapping_ways():
    return figure("區塊能放的格子越多，越不會被擠掉，但<b>每次要比對的標籤也越多</b>",
                  f'<p class="given">題目條件：三個快取都是 {SLOTS} 格，要放的都是區塊 5。圓圈是比對標籤的電路。</p>' + by_width(ways_svg(960), ways_svg(620), ways_svg(330)),
                  "2 路是先算出去哪一組，再從那組的兩格選一格；餘數要除以「組數」，不是除以格數。",
                  ["co/block", "co/tag", "co/direct-mapped", "co/set associative", "co/fully associative", "!組|set=索引指到的那一群格子；直接映射每組只有 1 格"], "計算機組織・快取")


# ---- 記憶體階層與 AMAT ----
HIT, MISS_PERCENT, PENALTY = 1, 5, 100


def amat(hit, percent, penalty):
    return hit + percent * penalty / 100


def layers_svg(w):
    c, grow = w / 2 - (0 if w > 400 else 8), 1.3 if w > 400 else 1
    layers = (("CPU", "要資料", 84), ("快取", f"{100 - MISS_PERCENT} 次在這裡命中", 140), ("主記憶體", f"{MISS_PERCENT} 次來這裡拿", 190), ("磁碟", "缺頁才用到，不算在式子裡", 236))
    body, high, gap = "", 46, 42
    y = lambda i: 2 + i * (high + gap)
    for i, (name, note, wide) in enumerate(layers):
        body += cell(c - wide * grow / 2, y(i), wide * grow, high, (name, note))
    for i, (word, hot) in enumerate(((f"100 次都先查，各 {HIT} 拍", False), (f"{MISS_PERCENT} 次失誤，各加 {PENALTY} 拍", True))):
        low, up = y(i) + high, y(i + 1)
        body += L([(c - 16, up), (c - 16, low + 1)]) + T(c - 25, (low + up) / 2 + 5, "送回", "m t13", "end")
        body += L([(c + 10, low), (c + 10, up - 1)], hot) + T(c + 20, (low + up) / 2 + 5, word, "t13 " + ("c" if hot else "b"), "start")
    low, up = y(2) + high, y(3)      # 缺頁在查位址時就處理，核心先把頁搬進主記憶體
    body += L([(c - 16, up), (c - 16, low + 1)], False, True) + T(c - 4, (low + up) / 2 + 5, "核心先把頁搬上來", "m t13", "start")
    return svg(w, y(3) + high + 3, "CPU、快取、主記憶體、磁碟四層，失誤才往下走", body)


def cost_svg(w):
    hits, misses = 100 * HIT, MISS_PERCENT * PENALTY
    total, body = hits + misses, T(0, 14, "100 次存取，一格是一次", "m t13", "start")
    size = w / 20
    for i in range(100):
        bad = i >= 100 - MISS_PERCENT
        body += B((i % 20) * size + 1.5, 22 + (i // 20) * size + 1.5, size - 3, size - 3, "hot" if bad else "box", 3)
    y = 22 + 5 * size + 22
    body += T(w, y - 4, f"↑ {MISS_PERCENT} 次失誤", "c t13", "end") + T(0, y + 22, "換成花掉的時間", "m t13", "start")
    y += 32
    cut = (w - 2) * hits / total
    body += "<g>" + B(1, y, cut - 2, 40, "box", 5) + T(1 + cut / 2, y + 25, hits, "b") + "</g><g>" + B(cut + 1, y, w - cut - 3, 40, "hot", 5) + T((cut + w) / 2, y + 25, f"失誤多花 {MISS_PERCENT}×{PENALTY}＝{misses} 拍", "c") + "</g>"
    body += T(1, y + 57, f"命中時間 100×{HIT}", "t13 b", "start")
    y += 80
    room = w - 2 * 20 - 50
    x, widths = 1, (room * .36, room * .28, room * .36)
    for (name, value), wide, sign in zip((("命中時間", HIT), ("失誤率", f"{MISS_PERCENT}%"), ("失誤代價", PENALTY)), widths, ("＋", "×", "")):
        body += cell(x, y, wide, 46, (value, name)) + (T(x + wide + 10, y + 28, sign, "b t16") if sign else "")
        x += wide + 20
    body += T(w - 2, y + 30, f"＝{amat(HIT, MISS_PERCENT, PENALTY):g} 拍", "c t16", "end")
    return svg(w, y + 50, f"100 次存取共花 {total} 拍，平均 {total / 100:g} 拍", body)


def hierarchy():
    total = amat(HIT, MISS_PERCENT, PENALTY)
    spent = 100 * HIT + MISS_PERCENT * PENALTY
    if spent != 100 * total:
        raise ValueError("兩種算法不一致")
    body = (f'<p class="given">舉例的數字：命中時間 {HIT} 拍，失誤率 {MISS_PERCENT}%，失誤代價 {PENALTY} 拍。</p><div class="grid two">'
            + pane("哪幾次要往下走", "越往下越大，也越慢", by_width(*map(layers_svg, (440, 306, 306))))
            + pane("時間花在哪", f"100 次共 {spent} 拍", by_width(*map(cost_svg, (440, 306, 306))), f"{total:g} 拍", small="AMAT") + "</div>")
    return figure(f"100 次只失誤 {MISS_PERCENT} 次，卻占掉大半時間：<b>平均每次 {total:g} 拍</b>", body,
                  "失誤代價是「額外」多花的時間，命中時間不要再扣掉。缺頁和快取失誤是兩回事。",
                  ["co/memory hierarchy", "co/cache", "co/hit", "co/miss", "co/miss rate", "co/miss penalty", "!命中時間|hit time=查快取本身要花的時間，命中或失誤都要付", "co/AMAT", "co/page fault", "os/kernel"], "計算機組織・快取")


# ---- 亂序執行 ----
OOO = (("div", "$t0", ("$s0", "$s1"), 20), ("add", "$t1", ("$s2", "$s3"), 1), ("sub", "$t2", ("$t0", "$t1"), 1), ("or", "$t3", ("$s4", "$s5"), 1))


def out_of_order(program):
    """每拍依序發出一道；下一拍起運算元到齊就做，執行單元夠用；做完的下一拍起依序提交，每拍一道。"""
    ready, out, last = {}, [], 0
    for i, (op, dest, sources, long) in enumerate(program, 1):
        begin = max([i + 1] + [ready.get(s, 0) + 1 for s in sources])
        done = begin + long - 1
        last = max(done, last) + 1
        ready[dest] = done
        out.append({"op": op, "issue": i, "begin": begin, "done": done, "commit": last})
    return out


def rob_at(run, clock):
    """某一拍結束前，還在重排序緩衝區裡的指令與狀態。"""
    return [(s["op"], "做完" if s["done"] < clock else "在算" if s["begin"] <= clock else "等運算元") for s in run if s["issue"] <= clock <= s["commit"]]


EARLY = 6      # 第一個快照：add、or 都做完了，div 還在算


def ooo_svg(w, run):
    end, left, top, high, step = run[-1]["commit"], 40, 34, 30, 40
    x = lambda c: left + (c - 1) * (w - left - 4) / end
    bottom = top + step * len(run)
    body = ""
    for c, name, hot in ((EARLY, "甲", False), (run[0]["commit"], "乙", True)):
        cx = (x(c) + x(c + 1)) / 2
        body += f'<path class="tick{" hot2" if hot else ""}" d="M{cx:g} 22V{bottom}"/>' + T(min(cx, w - 62), 15, f"{name}：第 {c} 拍" + ("，div 提交" if hot and w > 400 else ""), "t13 " + ("c" if hot else "b"))
    for i, s in enumerate(run):
        y = top + i * step
        body += T(2, y + 20, s["op"], "mono b", "start")
        for a, b, kind in ((s["issue"], s["issue"] + 1, "issue"), (s["issue"] + 1, s["begin"], "need"), (s["begin"], s["done"] + 1, "run"),
                           (s["done"] + 1, s["commit"], "wait"), (s["commit"], s["commit"] + 1, "commit")):
            if b <= a:
                continue
            wide, word = x(b) - x(a) - 1.2, {"run": f"執行 {b - a} 拍", "wait": "早就做完，等前面先提交", "need": "等 div 算出 $t0"}.get(kind, "")
            fits = word and wide > fw(word, 13) + 10
            body += "<g>" + (H(x(a), y, wide, high, 4) if kind == "wait" else B(x(a), y, wide, high, {"issue": "box", "need": "p2", "run": "dark", "commit": "good"}[kind], 4))
            if fits:
                body += tag((x(a) + x(b)) / 2, y + 20, word, "t13 b", "middle", "#fff") if kind == "wait" else T((x(a) + x(b)) / 2, y + 20, word, "t13 " + ("w" if kind == "run" else "b"))
            body += "</g>"
    body += T(2, bottom + 12, "拍", "m t13", "start") + "".join(T((x(c) + x(c + 1)) / 2, bottom + 12, c, "m t13") for c in [1, *range(5, end + 1, 5)])
    return svg(w, bottom + 18, "四道指令發出、執行、提交的時間軸", body)


def rob_svg(w, queue):
    go, size = queue[0][1] == "做完", (w - 80) / 4
    body = cell(0, 4, 54, 48, ("正式", "暫存器"), "good" if go else "box")
    for i, (op, state) in enumerate(queue):
        x = 80 + i * size
        body += cell(x + 1, 4, size - 3, 48, (op, state if fw(state, 13) < size - 5 else "在等"), {"做完": "good", "在算": "dark", "等運算元": "p2"}[state], mono=True)
    if go:
        body += L([(80, 28), (56, 28)])
    else:
        body += f'<path class="e hotln" d="M67 8v40"/>'
    body += T(80 + size / 2, 72, "隊頭", "b t13") + L([(w - 34, 67), (80 + size / 2 + 20, 67)]) + T(w - 2, 72, "後到", "m t13", "end")
    return svg(w, 78, "重排序緩衝區的隊伍：" + "、".join(f"{a} {b}" for a, b in queue), body)


def ooo_rob():
    run = out_of_order(OOO)
    add, first = run[1], run[0]["commit"]
    show = lambda clock: by_width(*(rob_svg(w, rob_at(run, clock)) for w in (440, 306, 306)))
    code = '<ul class="code lazy-math mathjax_ignore" style="grid-template-columns:repeat(auto-fit,minmax(15.5rem,1fr))">' + "".join(      # 四張：電腦一排，中寬兩排
        f"<li><span>{op} {dest}, {', '.join(src)}</span><small>算 {long} 拍{'，要等 div 的 $t0' if '$t0' in src else ''}</small></li>" for op, dest, src, long in OOO) + "</ul>"
    small = lambda cls, hatched=False: svg(34, 18, "", H(1, 1, 32, 16) if hatched else B(1, 1, 32, 16, cls, 4))
    key = legend(((small("box"), "發出"), (small("p2"), "等運算元"), (small("dark"), "執行"), (small("", True), "做完了，等提交"), (small("good"), "提交，正式生效")))
    body = ('<p class="given">題目條件：每拍依序發出一道、依序提交一道，執行單元夠用。指令的第一個暫存器存結果，後兩個拿來算。</p>' + code + key + '<div class="lazy-math mathjax_ignore">' + by_width(*(ooo_svg(w, run) for w in (960, 620, 330)))
            + f'</div><p class="given" style="margin:.5rem 0 0">sub 第 {run[2]["done"]} 拍算完，第 {run[2]["done"] + 1} 拍那一小格斜線是在等 add 先提交。</p>'
            + '<div class="grid two" style="margin-top:1rem">'
            + pane(f"甲：第 {EARLY} 拍的 ROB", "div 還在算，擋在隊頭", show(EARLY), after="✗ add、or 做完了，也不能插隊。")
            + pane(f"乙：第 {first} 拍的 ROB", "div 做完，可以離開", show(first), after="✓ 隊頭先提交，後面每拍再走一道。") + "</div>")
    return figure(f"add 第 {add['done']} 拍就算完，<b>卻要等 div 先提交</b>，第 {add['commit']} 拍才生效", body,
                  "照順序提交，前面的指令出錯時，後面先算好的結果才能作廢。所以叫「亂序執行、依序提交」。",
                  ["co/out-of-order execution", "co/ROB", "!發出|issue=把指令送進等待區，並在 ROB 排一個位子", "!運算元|operand=要拿來算的值", "!提交|commit=把結果正式寫進暫存器，之後不能反悔"], "計算機組織・亂序執行")


NAMES = (("add", "$t0", ("$s0", "$s1")), ("sub", "$t1", ("$t0", "$s2")), ("or", "$t0", ("$s3", "$s4")))


def dependences(program):
    """[(種類, 前, 後, 暫存器)]。只看最近一次寫入造成的 RAW。"""
    out = []
    for j, (_, dest, sources) in enumerate(program):
        for s in dict.fromkeys(sources):
            writer = next((i for i in range(j - 1, -1, -1) if program[i][1] == s), None)
            if writer is not None:
                out.append(("RAW", writer, j, s))
        for i in range(j):
            if dest in program[i][2]:
                out.append(("WAR", i, j, dest))
            if program[i][1] == dest:
                out.append(("WAW", i, j, dest))
    return out


def rename(program):
    """每次寫入換一個新的實體暫存器；後面的讀取跟著換名。"""
    now, out = {}, []
    for k, (op, dest, sources) in enumerate(program, 1):
        sources = tuple(now.get(s, s) for s in sources)
        now[dest] = f"p{k}"
        out.append((op, f"p{k}", sources))
    return out


def deps_svg(w, program, before):
    """before：改名前的相依，用來標出哪些消失了。"""
    wide, high, step = 160, 48, 92
    links = dependences(program)
    kinds = {k for k, *_ in links}
    word = {"RAW": "寫後讀", "WAR": "讀後寫", "WAW": "寫後寫"}
    body = ""
    for i, (op, dest, src) in enumerate(program):
        y = 2 + i * step
        body += B(1, y, wide, high, "box", 6) + f'<text class="mono b t13" x="{1 + wide / 2:g}" y="{y + 19}" text-anchor="middle">{op} '
        names = (dest, *src)
        body += ", ".join(f'<tspan class="{"c" if n == "$t0" else "o"}">{n}</tspan>' if n == "$t0" or n[0] == "p" else n for n in names) + "</text>"
        line = f"{op} {', '.join(names)}"
        for k, n in enumerate(names):      # 重複用到的名字下面寫清楚是寫還是讀
            if n == "$t0" or n[0] == "p":
                at = len(f"{op} ") + sum(len(m) + 2 for m in names[:k]) + len(n) / 2
                body += T(1 + wide / 2 + (at - len(line) / 2) * 7.8, y + 39, "讀" if k else "寫", "t13 b" if k else "t13 " + ("c" if n == "$t0" else "o"))
    far = 1 + wide + (60 if w > 400 else 34)
    for kind, a, b, reg in before:
        low, up, gone, real = 2 + a * step + high, 2 + b * step, kind not in kinds, kind == "RAW"
        name = f"{kind} {word[kind]}"
        if b - a > 1:
            if not gone:
                body += L([(1 + wide, low - high / 2), (far, low - high / 2), (far, up + high / 2), (wide + 3, up + high / 2)], True, True)
            at = (far + 9, (low + up) / 2) if not gone else (wide + 16, (low + up) / 2)
            body += T(at[0], at[1] - 3, kind if not gone else f"✓ {kind} 消失", "o" if gone else "c", "start") + T(at[0], at[1] + 16, "只是撞名" if not gone else "名字不同了", "m t13", "start")
        else:
            if not gone:
                body += L([(34, low), (34, up - 1)], not real, not real)
            says = f"✓ {kind} 消失" if gone else f"{name if w > 400 else kind}：" + ("真的要等" if real else "只是撞名")
            body += T(46, (low + up) / 2 + 5, says, "o" if gone else "b" if real else "c", "start")
    return svg(w, 2 * step + high + 4, "三道指令之間的相依：" + "、".join(k for k, *_ in links), body)


def rename_deps():
    new, before = rename(NAMES), dependences(NAMES)
    if any(b == 2 for _, _, b, _ in dependences(new)):
        raise ValueError("改名後 or 不應該再等別人")
    draw = lambda program: '<div class="lazy-math mathjax_ignore">' + by_width(*(deps_svg(w, program, before) for w in (440, 306, 306))) + "</div>"
    key = legend(((fx.KEY_LINE(), "真相依：要等值算出來"), (svg(34, 12, "", L([(0, 6), (33, 6)], True, True)), "假相依：只是用到同一個名字")))
    body = '<p class="given">指令的第一個暫存器存結果（寫），後兩個拿來算（讀）。</p>' + key + '<div class="grid two lazy-math mathjax_ignore">' + pane("改名前：$t0 被寫了兩次", "or 想提早做，會蓋掉 sub 還要讀的 $t0", draw(NAMES), after="✗ or 得排在 add、sub 後面。") + \
        pane("改名後：每次寫入換一個新名字", "後面要讀這個值的指令，也跟著換名", draw(new), after="✓ or 不用等，可以先做；sub 還是要等 add 的 p1。") + "</div>"
    return figure("改名之後，WAR 和 WAW 都消失，<b>只剩 RAW 真的要等</b>", body,
                  "RAW 等的是「值」，換名字也省不掉；WAR、WAW 撞的是「名字」，換掉就好。",
                  ["co/register renaming", "co/RAW", "co/WAR", "co/WAW", "!p1、p2、p3|實體暫存器=硬體裡真正存值的格子，數量比程式看得到的暫存器多"], "計算機組織・亂序執行")


# ---- 輪詢、中斷、DMA ----
def io_run(way, words=3, prepare=4, move=1, enter=1, setup=1, finish=1):
    """回傳 CPU 泳道、裝置泳道、箭頭。每段為 (起, 迄, 種類)。數字是示意的格數。"""
    cpu, device, arrows, clock = [], [], [], 0
    if way == "DMA":
        cpu.append((0, setup, "設定"))
        clock = setup
        for _ in range(words):
            device += [(clock, clock + prepare, "準備"), (clock + prepare, clock + prepare + move, "搬")]
            clock += prepare + move
        cpu += [(setup, clock, "別的事"), (clock, clock + finish, "確認")]
        return cpu, device, [(setup, "下"), (clock, "上")]
    for _ in range(words):
        device.append((clock, clock + prepare, "準備"))
        cpu.append((clock, clock + prepare, "問" if way == "輪詢" else "別的事"))
        if way == "輪詢":
            arrows += [(clock + i + .5, "問") for i in range(prepare)]
        clock += prepare
        if way == "中斷":
            arrows.append((clock, "上"))
            cpu.append((clock, clock + enter, "中斷"))
            clock += enter
        cpu.append((clock, clock + move, "搬"))
        clock += move
    return cpu, device, arrows


def held_time(cpu):
    return sum(b - a for a, b, kind in cpu if kind != "別的事")


def cpu_cost(words, each=10, setup=500, finish=500):
    """概念卡 co.io.io：CPU 自己搬，和交給 DMA。"""
    return words * each, setup + finish


def io_svg(w, way, end):
    cpu, device, arrows = io_run(way)
    left, high, low = 40, 32, 66
    x = lambda v: left + v * (w - left - 4) / end
    body = T(2, 22, "CPU", "b t13", "start") + T(2, low + 21, "DMA" if way == "DMA" else "裝置", "b t13", "start")
    look = {"問": "", "搬": "dark", "中斷": "hot", "設定": "dark", "確認": "dark", "別的事": "ghost", "準備": "p2"}
    for v, kind in arrows:
        if kind == "問":
            body += L([(x(v), high + 1), (x(v), low - 1)])
    for lane, y in ((cpu, 1), (device, low)):
        for a, b, kind in lane:
            wide, word = x(b) - x(a) - 1.4, {"問": "一直問好了沒", "別的事": "空出來做別的事", "準備": "裝置準備" if way == "DMA" else "準備資料"}.get(kind, kind)
            word = next((s for s in (word, "一直問" if kind == "問" else "別的事" if kind == "別的事" else "準備" if kind == "準備" else kind) if fw(s, 13) <= wide - 1), "")
            cls = "good" if kind == "搬" and lane is device else look[kind]
            body += "<g>" + (H(x(a), y, wide, high, 5) if kind == "問" else B(x(a), y, wide, high, cls, 5))
            if word:
                body += tag(x(a) + wide / 2, y + 21, word, "t13 b", "middle", "#fff") if kind == "問" else T(x(a) + wide / 2, y + 21, word, "t13 " + {"dark": "w", "ghost": "m", "hot": "c"}.get(cls, "b"))
            body += "</g>"
    for v, kind in arrows:
        if kind == "上":
            body += L([(x(v), low), (x(v), high + 3)], True) + T(x(v) - 8, low - 11, "好了" if way == "中斷" else "整批好了", "c t13", "end")
        elif kind == "下":
            body += L([(x(v), high + 1), (x(v), low - 1)]) + T(x(v) + 8, low - 11, "去搬 3 個字組", "b t13", "start")
    return svg(w, low + high + 3, f"{way}：CPU 被占住 {held_time(cpu)} 格", body)


def cost_bars(w):
    mine, dma = cpu_cost(1000)
    left, right = 74, 56
    body = ""
    for i, (name, v) in enumerate((("自己搬", mine), ("交給 DMA", dma))):
        wide = v * (w - left - right) / mine
        body += T(0, 21 + i * 38, name, "b t13", "start") + B(left, 2 + i * 38, wide, 28, ("dark", "good")[i], 5) + T(left + wide + 8, 21 + i * 38, v, "b", "start")
    return svg(w, 72, f"搬 1000 個字組，CPU 自己搬 {mine} 拍，用 DMA {dma} 拍", body)


def dma_time():
    runs = {way: io_run(way)[0] for way in ("輪詢", "中斷", "DMA")}
    end = max(cpu[-1][1] for cpu in runs.values())
    mine, dma = cpu_cost(1000)
    says = {"輪詢": ("一直問好了沒，再自己搬", "等的時候也走不開。"), "中斷": ("好了才叫 CPU，仍由 CPU 搬", "省下等待，但每個字組都要被打斷一次。"),
            "DMA": ("CPU 交代一次，整批由 DMA 搬", "中間整段都空出來。")}
    panes = "".join(pane(f"{way}：{a}", b, by_width(*(io_svg(w, way, end) for w in (960, 620, 306))), f"{held_time(runs[way])} 格", "ok" if way == "DMA" else "", small="CPU 被占住") for way, (a, b) in says.items())
    panes += pane("換成 1000 個字組，CPU 花幾拍", "自己搬每個字組 10 拍；DMA 設定、確認各 500 拍", by_width(*map(cost_bars, (960, 620, 306))))
    key = legend(((fx.KEY_WAIT(), "一直問，走不開"), (fx.KEY_DARK(), "CPU 在搬、設定、確認"), (svg(34, 18, "", B(1, 1, 32, 16, "hot", 4)), "進出中斷"), (svg(34, 18, "", B(1, 1, 32, 16, "good", 4)), "DMA 在搬")))
    given = '<p class="given">示意：搬 3 個字組，每個準備 4 格、搬 1 格；進出中斷 1 格；DMA 設定 1 格，最後確認 1 格（已含進出中斷）。</p>'
    return figure(f"輪詢把 CPU 從頭占到尾，<b>DMA 只占頭尾 {held_time(runs['DMA'])} 格</b>", given + key + f'<div class="stack">{panes}</div>',
                  "中斷省下的是等待，資料還是 CPU 自己搬，所以不一定比輪詢早做完。DMA 才是換人搬。",
                  ["co/CPU", "co/DMA", "os/interrupt", "!輪詢|polling=CPU 一直去問裝置好了沒", "!字組|word=一次搬的一小份資料，常見是 4 個位元組", "!裝置|device=磁碟、網路卡這類輸入輸出設備"], "計算機組織・輸入輸出")


# ---- 整科全貌圖 ----
STEPS = ("time", "bits", "isa", "path", "pipe", "branch", "cache", "tlb", "last")
FORMULA = ("指令數", "CPI", "週期時間")
MAP_LINKS = {"A": (("bits", "位元"), ("isa", "讀懂指令"), ("path", "走完一道"), ("pipe", "管線危障"), ("last", "浮點數")),
             "B": (("tlb", "位址轉譯"), ("cache", "快取")),
             "C": (("time", "算時間"), ("pipe", "停頓"), ("branch", "分支預測"), ("cache", "快取失誤"), ("last", "亂序執行"))}
MAP_TIPS = {
    "_": "A、B 照號碼讀，C 看誰讓哪一項變大。點任何一格，看它在做什麼。",
    "a1": "人寫的 C 程式，例如 x = a[i] + 1。", "a2": "編譯器翻成指令。先認得 add、lw、sw、beq、sll 五個就夠開始。",
    "a3": "指令和資料最後都是 0 和 1。整數用二補數，小數用浮點數。", "a4": "一道指令走五段：取指、解碼、執行、存取記憶體、寫回。",
    "a5": "下一道不等前一道走完，晚一段就出發，這就是管線。",
    "b1": "CPU 拿的是虛擬位址，還不是記憶體真正的位址。", "b2": "TLB 記著最近查過的分頁，把虛擬位址換成實體位址。沒查到才去記憶體查分頁表。",
    "b3": "快取放最近用過的資料。有就直接拿，這叫命中。", "b4": "快取沒有才到主記憶體拿，CPU 要多等很多拍，這叫失誤。", "b5": "頁不在主記憶體叫缺頁，核心先把它從磁碟搬上來，再重做那道指令。",
    "c1": "執行了幾道指令，由程式、編譯器和指令集決定。", "c2": "平均一道指令花幾拍。理想的管線接近 1。", "c3": "一拍有多長，要遷就最慢的那一段。",
    "c4": "前一道的值還沒好，後面只能停頓。前遞可以省下一部分。", "c5": "分支猜錯，先抓進來的指令要作廢。", "c6": "快取沒有，就得多等主記憶體。", "c7": "能做的先做，不要全部卡在同一道後面。", "c8": "把一道指令切成幾段，每一段都短，一拍就短。"}


def spot(key, x, y, w, h, lines, no="", cls="box"):
    """全貌圖的一格：可以點。no 是步驟號碼。"""
    name, note = lines
    x1 = x + (30 if no else 0)
    size = "t13" if cls == "tiny" else "b"
    for s, room, big in ((name, w - (x1 - x) - 4, 14), (note, w - 8, 13)):
        if fw(s, big) > room:
            raise ValueError(f"全貌圖的格子寬 {w:g} 放不下「{s}」")
    body = B(x, y, w, h, cls, 8)
    if no:
        body += f'<circle cx="{x + 16:g}" cy="{y + 18:g}" r="10" class="dark"/>' + T(x + 16, y + 23, no, "w t13") + T(x1, y + 23, name, "b", "start") + T(x + 9, y + 42, note, "m t13", "start")
    else:
        body += T(x + w / 2, y + 20, name, size) + T(x + w / 2, y + 38, note, "m t13")
    return fx.group(key, body, key, f"{name}：{note}")


def join(keys, points, label="", at=None, hot=False, dash=False, anchor="start"):
    return fx.group(keys, L(points, hot, dash) + (tag(*at, label, "t13 " + ("c" if hot else "m"), anchor) if label else ""))


def map_code(w=318, h=318):
    body = join("a1 a2", [(98, 30), (109, 30)]) + join("a2 a3", [(206, 30), (217, 30)])
    body += spot("a1", 0, 4, 98, 52, ("C 程式", "人寫的"), 1) + spot("a2", 110, 4, 96, 52, ("指令", "add、lw"), 2) + spot("a3", 218, 4, 100, 52, ("位元", "0 和 1"), 3)
    body += B(0, 86, w, h - 90, "band", 10) + join("a3 a4", [(268, 56), (268, 72), (24, 72), (24, 133)])
    body += T(40, 110, "處理器：一道指令走五段", "b", "start")
    size, notes = (w - 14) / 6, ("取指", "解碼", "運算", "記憶體", "寫回")
    for row, key in enumerate(("a4", "a5")):
        y, inner = 134 + row * 92, ""
        for i, (s, note) in enumerate(zip(STAGES, notes)):
            x = 7 + (i + row) * size
            inner += B(x + 1.5, y, size - 3, 46, "box", 6) + T(x + size / 2, y + 20, s, "mono b t13") + T(x + size / 2, y + 38, note, "m t13")
        body += fx.group(key, inner, key, ("一道指令走五段", "下一道晚一段就出發")[row])
    body += fx.group("a4 a5", tag(7 + size + 4, 210, "下一道晚一段就出發＝管線", "c", "start", "#f3f0e8", 14))
    body += T(w / 2, 298, "時間往右 →", "m t13")
    return svg(w, h, "指令怎麼走：C 程式變成指令，指令是位元，在處理器裡走五段；下一道晚一段出發", body, "group")


def map_data(w=318, h=318):
    body = ""
    for y, high, name in ((0, 154, "處理器"), (164, 72, "記憶體"), (246, 72, "磁碟")):
        body += B(0, y, w, high, "band", 9) + "".join(T(17, y + high / 2 + 5 + (i - (len(name) - 1) / 2) * 17, c, "m t13 b") for i, c in enumerate(name))
    left, right, wide = 36, 184, 128
    body += join("b1 b2", [(left + wide, 34), (right - 1, 34)]) + join("b2 b3", [(right + 64, 60), (right + 64, 91)])
    body += join("b3 b1", [(right, 118), (left + 58, 118), (left + 58, 61)], "有：命中", (left + 66, 98))
    body += join("b3 b4", [(right + 64, 144), (right + 64, 173)], hot=True) + fx.group("b3 b4", tag(right + 54, 164, "沒有：失誤", "t13 c", "end", "#fff"))
    body += join("b4 b1", [(right, 200), (left + 24, 200), (left + 24, 61)], "多等很多拍", (left + 32, 192))
    body += join("b5 b4", [(right + 64, 256), (right + 64, 227)], dash=True) + fx.group("b5 b4", tag(right + 54, 250, "先把頁搬上來", "t13 m", "end", "#fff"))
    body += spot("b1", left, 8, wide, 52, ("CPU 要資料", "拿著虛擬位址"), 1) + spot("b2", right, 8, wide, 52, ("TLB", "換成實體位址"), 2)
    body += spot("b3", right, 92, wide, 52, ("快取", "小而快"), 3) + spot("b4", right, 174, wide, 52, ("主記憶體", "大而慢"), 4) + spot("b5", right, 257, wide, 52, ("磁碟", "缺頁才用到"), 5)
    return svg(w, h, "資料怎麼拿：先換位址，再找快取，失誤才到主記憶體，缺頁才用到磁碟", body, "group")


def map_time(w=318, h=318):
    gap = 22
    col = (w - 2 * gap) / 3
    x = lambda i: i * (col + gap)
    body = T(0, 15, "時間＝三個數相乘", "b", "start")
    for i, (key, name, note) in enumerate(zip(("c1", "c2", "c3"), FORMULA, ("做幾道", "一道幾拍", "一拍多久"))):
        body += f'<g>{B(x(i) - 5, 22, col + 10, h - 26, "band", 9)}</g>' if i == 1 else ""
        body += (T(x(i) - gap / 2, 54, "×", "b t16") if i else "")
    causes = ((0, "c1", 0, "程式、指令集", "決定要幾道", ""), (1, "c4", 0, "停頓", "值還沒好", "＋"), (1, "c5", 1, "分支猜錯", "作廢重抓", "＋"), (1, "c6", 2, "快取失誤", "多等記憶體", "＋"),
              (1, "c7", 3, "亂序執行", "少停幾拍", "－"), (2, "c8", 0, "切成管線", "每段都短", "－"))
    top, step = 106, 50
    for i, key, row, name, note, sign in causes:
        y = top + row * step + (10 if key == "c7" else 0)
        if key == "c1":      # 不是另一個方塊，只是說明
            body += "".join(T(x(0) + col / 2, y + 14 + k * 18, s, "m t13") for k, s in enumerate(("由程式和", "指令集決定")))
            continue
        body += spot(key, x(i), y, col, 45, (name, note), cls="hot" if sign == "＋" else "good")
    body += join("c4 c5 c6 c2", [(x(1) + 20, top - 1), (x(1) + 20, 77)], hot=True) + fx.group("c4 c5 c6 c2", T(x(1) + 29, 97, "變大", "c t13", "start"))
    rail, low = x(1) + col + gap / 2, top + 3 * step + 10 + 22      # 亂序執行走右邊的線，和上面三個變大的分開
    body += join("c7 c2", [(x(1) + col, low), (rail, low), (rail, 92), (x(1) + col - 13, 92), (x(1) + col - 13, 77)]) + fx.group("c7 c2", T(rail + 9, low + 5, "變小", "o t13", "start"))
    body += join("c8 c3", [(x(2) + col / 2, top - 1), (x(2) + col / 2, 77)]) + fx.group("c8 c3", T(x(2) + col / 2 + 9, 97, "變短", "o t13", "start"))
    for i, (key, name, note) in enumerate(zip(("c1", "c2", "c3"), FORMULA, ("做幾道", "一道幾拍", "一拍多久"))):
        body += spot(key, x(i), 28, col, 48, (name, note))
    return svg(w, h, "時間＝指令數×CPI×週期時間：停頓、猜錯、快取失誤讓 CPI 變大，亂序執行讓它變小，管線讓週期變短", body, "group")


def co_map():
    say = {"A": ("指令怎麼走", "從一行程式到處理器裡的五段"), "B": ("資料怎麼拿", "先換位址，再一層一層往下找"), "C": ("時間公式", "每學一種設計，就問它動到哪一項")}
    draw = {"A": map_code, "B": map_data, "C": map_time}

    def part(key, w=318, style=""):
        links = "、".join(f'<a href="#step-{code}">{name}</a>' for code, name in MAP_LINKS[key])
        return f'<div class="pane"{style}><p><span class="no">{key}</span>{say[key][0]}<small>{say[key][1]}</small></p>{draw[key](w)}<p class="links">細看：{links}</p></div>'
    whole = ' style="grid-column:1/-1"'
    three = lambda: '<div class="grid three">' + "".join(map(part, "ABC")) + "</div>"
    mid = '<div class="grid two">' + part("A") + part("B") + part("C", 620, whole) + "</div>"
    key = legend(((fx.KEY_HOT(), "讓程式變慢"), (fx.KEY_LINE(), "一般的走向")), True)
    return card("程式跑多久＝指令數 × CPI × 週期時間；<b>停頓、猜錯、快取失誤都讓 CPI 變大</b>", by_width(three(), mid, three()) + key,
                "同一個設計常常一項變好、另一項變差，例如管線讓一拍變短，卻多出停頓。比快慢要看乘起來的結果。",
                ["co/CPU", "co/instruction count", "co/CPI", "co/clock cycle", "co/pipeline", "co/stall", "co/branch prediction", "co/cache", "co/miss", "co/TLB", "co/out-of-order execution",
                 "!add、lw|指令的例子=add 把兩數相加；lw 從記憶體讀一個字組到暫存器", "!IF～WB|五個階段=取指、解碼、執行、存取記憶體、寫回，一道指令依序走過"],
                "計算機組織・整科全貌", MAP_TIPS)


STEP = {"pipeline_time": pipeline_time, "single_vs_pipe": single_vs_pipe, "datapath_four": datapath_four, "predictor": predictor,
        "cache_place": cache_place, "mapping_ways": mapping_ways, "hierarchy": hierarchy, "ooo_rob": ooo_rob, "rename_deps": rename_deps,
        "dma_time": dma_time, "co_map": co_map}
CARD = {"co.datapath.pipeline": pipeline_time, "co.datapath.single": datapath_four, "co.datapath.branch": predictor,
        "co.memory.cache": cache_place, "co.datapath.ilp": ooo_rob, "co.io.io": dma_time}


def selftest():
    from pathlib import Path
    fast, slow = mips(LOAD_USE, True), mips(LOAD_USE, False)
    assert (fast["cycles"], fast["stalls"], slow["cycles"], slow["stalls"]) == (8, 1, 11, 4)
    # 概念卡完整例題的時序表
    assert [" ".join(s or "-" for s in states) for _, states in fast["rows"]] == [
        "IF ID EX MEM WB - - -", "- IF ID ID* EX MEM WB -", "- - IF IF* ID EX MEM WB"]
    assert fast["arrows"] == [(0, 4, 1, 5, "$t0"), (1, 5, 2, 6, "$t1")]
    assert slow["arrows"] == [(0, 5, 1, 5, "$t0"), (1, 8, 2, 8, "$t1")]
    # 概念卡的停頓數表：ALU 間隔 0、1、2，lw 後接 ALU，分支在 ID
    pad = ["or $s7, $s5, $s6", "and $s4, $s5, $s6"]
    for gap, (no, yes) in enumerate(((2, 0), (1, 0), (0, 0))):
        code = ["add $t0, $s0, $s1", *pad[:gap], "sub $t1, $t0, $s2"]
        assert (mips(code, False)["stalls"], mips(code, True)["stalls"]) == (no, yes)
        pipe(mips(code, True)["rows"], mips(code, True)["arrows"])
    assert mips(["lw $t0, 0($s0)", "add $t1, $t0, $s1"], False)["stalls"] == 2
    assert mips(["add $t0, $s0, $s1", "beq $t0, $s2, L"], True)["stalls"] == 1
    assert mips(["lw $t0, 0($s0)", "beq $t0, $s2, L"], True)["stalls"] == 2
    assert mips(["lw $t0, 0($s0)", "sw $t0, 4($s0)"], True)["stalls"] == 0   # 模擬器有 MEM/WB 到 MEM 的前遞
    for bad in ((0, 4, 1, 4, "x"), (0, 5, 1, 4, "x")):
        try:
            pipe(fast["rows"], [bad])
        except ValueError:
            continue
        raise AssertionError("往回指的箭頭沒有被擋下")
    rows16 = [("lw", [""] * 11 + list(STAGES))]
    assert "viewBox=\"0 0 520 " in pipe(rows16, width=520)
    try:
        pipe(rows16, width=340)
        raise AssertionError("340 放不下 16 拍，應該中止")
    except ValueError:
        pass
    assert {op: need(op) for op in DOING} == {"add": 600, "lw": 800, "sw": 700, "beq": 500}
    assert mips(NO_HAZARD, False)["stalls"] == 0 and mips(NO_HAZARD, True)["cycles"] * 200 == 1400
    one, two = predict(OUTCOMES, 1, 1), predict(OUTCOMES, 2, 3)
    assert [i for i, s in enumerate(one, 1) if not s[2]] == [4, 5, 8] and [i for i, s in enumerate(two, 1) if not s[2]] == [4, 8]
    assert [s[0] for s in two] == [3, 3, 3, 3, 2, 3, 3, 3]
    direct, assoc = cache_run(ADDRESSES, 1), cache_run(ADDRESSES, 2)
    assert [(s["block"], s["index"], s["tag"], s["offset"], s["hit"]) for s in direct] == [(1, 1, 0, 0, False), (1, 1, 0, 2, True), (5, 1, 1, 0, False), (1, 1, 0, 0, False)]
    assert (rate(direct), rate(assoc)) == ("1/4", "2/4") and [s["hit"] for s in assoc] == [False, True, False, True]
    assert assoc[2]["fields"] == ("00010", "1", "00") and assoc[2]["tag"] == 2
    assert [allowed(5, w) for w in (1, 2, 4)] == [[1], [2, 3], [0, 1, 2, 3]]
    assert amat(HIT, MISS_PERCENT, PENALTY) == 6
    run = out_of_order(OOO)
    assert [(s["begin"], s["done"], s["commit"]) for s in run] == [(2, 21, 22), (3, 3, 23), (22, 22, 24), (5, 5, 25)]
    assert rob_at(run, 6) == [("div", "在算"), ("add", "做完"), ("sub", "等運算元"), ("or", "做完")]
    assert sorted(d[0] for d in dependences(NAMES)) == ["RAW", "WAR", "WAW"] and [d[0] for d in dependences(rename(NAMES))] == ["RAW"]
    assert [held_time(io_run(w)[0]) for w in ("輪詢", "中斷", "DMA")] == [15, 6, 2] and cpu_cost(1000) == (10000, 1000)
    codes = re.findall(r"^代號：(\w+)", (Path(__file__).parents[2] / "content/subjects/co.md").read_text(), re.M)
    assert set(STEPS) <= set(codes) and {code for links in MAP_LINKS.values() for code, _ in links} == set(STEPS)
    page = co_map()
    for part in re.split(r'<div class="(?:wide|mid|narrow)">', page)[1:]:      # 三種寬度各自都要連得到每一步
        assert all(f'href="#step-{s}"' in part for s in STEPS)
    assert set(re.findall(r'data-pick="(\w+)"', page)) == set(MAP_TIPS) - {"_"}
    for name, draw in STEP.items():
        assert draw().startswith("<figure"), name


if __name__ == "__main__":
    selftest()
    print("OK")
