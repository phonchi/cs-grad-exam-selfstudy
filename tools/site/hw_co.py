"""計算機組織的圖。筆畫與樣式來自 hw_figures；本檔的模型只算不畫，數字都由模型算出，selftest() 對照概念卡與步驟。

給 PDF 詳解重用的元件：pipe(rows, arrows)，rows 為 [(名稱, 各拍階段)]，階段後加 * 表示停頓。
題目若用五級 MIPS，可先呼叫 mips(程式, forwarding) 得到同樣的 rows 與 arrows。
"""
import re
from math import log2

import hw_figures as hw
from concept_visuals import figure, trace
from hw_figures import ln, r, t

STAGES = ("IF", "ID", "EX", "MEM", "WB")
LOOK = {"IF": ("own", ""), "ID": ("soft", ""), "EX": ("run", "on"), "MEM": ("run3", "on"), "WB": ("run2", "on")}
PS = dict(zip(STAGES, (200, 100, 200, 200, 100)))
CIRCLED = "①②③④⑤⑥⑦⑧"


# ---- 筆畫小工具：文字放不下就中止，不縮字 ----
def tw(text, code=False):
    return sum(12.5 if ord(c) > 255 else 7.25 if code else 7.4 for c in str(text))


def draw_svg(label, height, body, width=None):
    """圖裡有 $t0 這種字，加上網站設定的 ignoreHtmlClass，免得 MathJax 把兩個 $ 之間當成公式。"""
    return hw.svg(label, height, body, width=width, cls="lazy-math mathjax_ignore")


def box(x, y, w, h, lines, cls="box", text=""):
    lines = lines if isinstance(lines, (list, tuple)) else (lines,)
    for s in lines:
        if tw(s, "code" in text) > w - 2:
            raise ValueError(f"方塊寬 {w:g} 放不下「{s}」（約 {tw(s):g}）")
    return hw.node(x, y, w, h, lines, cls, text)


def hatch(x, y, w, h, rx=3):
    """排隊等、停頓：黃底斜線。"""
    return r(x, y, w, h, "ready", rx) + r(x, y, w, h, "", rx).replace('class=""', 'fill="url(#{m}-hatch)" opacity=".38"')


def plate(x, y, text, cls="b"):
    """斜線上的字墊一塊底色。"""
    w = tw(text) + 8
    return f'<rect x="{x - w / 2:g}" y="{y - 13:g}" width="{w:g}" height="18" rx="4" fill="#fffdf7"/>' + t(x, y, text, cls)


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


def pipeline_time():
    fast, slow = mips(LOAD_USE, True), mips(LOAD_USE, False)
    code = ""
    for i, line in enumerate(LOAD_USE):
        op, dest, src = decode(line)
        code += t(4, 16 + i * 18, line, "code b", "start") + t(170, 16 + i * 18, f"讀 {'、'.join(src)}，寫 {dest}", "", "start")
    listing = draw_svg("三道指令各讀寫哪些暫存器", 58, code)
    n = slow["cycles"]
    total = lambda p: f"5＋(3－1)＋停頓 {p['stalls']}＝{p['cycles']} 拍"
    drawing = "".join(pipe(p["rows"], p["arrows"], f"{name}的時序，共 {p['cycles']} 拍", n, head=f"{name}：{total(p)}")
                      for name, p in (("有前遞", fast), ("沒有前遞", slow)))
    return figure(f"同三道指令：有前遞 {fast['cycles']} 拍，沒有前遞 {n} 拍", listing + drawing,
                  "黃色斜線是停頓：指令留在原來那一級，後面的也跟著卡住，同一拍上下都黃只算一拍。綠箭頭從算出值的那一拍結尾，指到要用的那一拍開頭，"
                  "只能往右下。沒有前遞時，要等前一道寫回，暫存器同一拍先寫後讀才拿得到。")


# ---- 單週期與管線 ----
def spans(op):
    """每種指令用到的階段。"""
    return {"add": ("IF", "ID", "EX", "WB"), "sub": ("IF", "ID", "EX", "WB"), "lw": STAGES,
            "sw": ("IF", "ID", "EX", "MEM"), "beq": ("IF", "ID", "EX")}[op]


def need(op):
    return sum(PS[s] for s in spans(op))


def single_vs_pipe():
    clock, beat = max(map(need, ("add", "lw", "sw", "beq"))), max(PS.values())
    run = mips(NO_HAZARD, True)
    single, piped = clock * len(NO_HAZARD), beat * run["cycles"]
    left, body = 32, t(2, 14, f"先看一道 lw：五段共 {clock} ps", "b", "start")
    x = lambda v: left + v * (hw.W - left - 12) / single
    at, k = 2, (hw.W - 4) / clock
    for s in STAGES:
        body += box(at, 21, PS[s] * k - 2, 36, (s, f"{PS[s]}"), *LOOK[s])
        at += PS[s] * k
    y = 68
    body += t(2, y + 12, "三道互不相依：沒有誰要等誰的結果", "b", "start")
    for i, line in enumerate(NO_HAZARD):
        body += t(2, y + 31 + i * 17, line, "code", "start")
    y += 78
    body += t(2, y + 12, f"單週期：一道做完才換下一道，每道都給 {clock} ps", "b", "start")
    y += 20
    first = y
    for i, line in enumerate(NO_HAZARD):
        op, clk = decode(line)[0], clock * i
        body += t(2, y + 18, op, "code b", "start")
        for s in spans(op):
            wide = x(clk + PS[s]) - x(clk)
            body += r(x(clk), y, wide, 26, LOOK[s][0], 2)
            if wide > tw(s, True) + 1:
                body += t(x(clk) + wide / 2, y + 17.5, s, "code b " + LOOK[s][1])
            clk += PS[s]
        if clk < clock * (i + 1):
            body += r(x(clk), y, x(clock * (i + 1)) - x(clk), 26, "idle", 2) + t((x(clk) + x(clock * (i + 1))) / 2, y + 17.5, "等", "mute")
        y += 31
    y += 10
    body += t(2, y + 12, f"管線：重疊著做，每 {beat} ps 換一級", "b", "start")
    y += 20
    for op, states in run["rows"]:
        body += t(2, y + 18, op, "code b", "start")
        for c, s in enumerate(states):
            if s:
                body += r(x(c * beat), y, x(beat) - x(0), 26, LOOK[s][0], 2) + t(x((c + .5) * beat), y + 17.5, s, "code b " + LOOK[s][1])
        y += 31
    body += ln(((x(piped), y - 5), (x(piped), y + 3)), "g", arrow=False) + ln(((x(single), first + 88), (x(single), y + 3)), "r", dash=True, arrow=False)
    for v in range(0, single + 1, clock // 2):
        body += f'<path class="grid" d="M{x(v):g} {y - 2}v5"/>'
        if abs(v - piped) >= 300 and single - v > 400:
            body += t(x(v), y + 16, v, "mute")
    body += t(x(piped), y + 16, f"{piped} 做完", "green") + t(hw.W - 1, y + 16, f"{single} 做完", "red", "end")
    body += t(2, y + 36, f"再多一道：單週期加 {clock} ps，管線只加 {beat} ps", "b", "start")
    return figure(f"三道互不相依的指令：單週期 {single} ps，管線 {piped} ps", draw_svg("單週期與管線在同一條時間軸上的比較", y + 43, body),
                  f"兩邊共用同一條時間軸（單位 ps）。管線裡 add、sub 不碰記憶體，也要空過 MEM 一拍。管線每一級都要遷就最慢的 {beat} ps，所以單獨一道 lw 反而變成 5×{beat}＝{5 * beat} ps。"
                  "變快的是整批指令，不是單一道。沒寫字的窄格是 ID 和 WB。")


# ---- 資料路徑五格 ----
DOING = {"add": {"EX": "相加", "WB": "寫暫存器"}, "lw": {"EX": "算位址", "MEM": "讀資料", "WB": "寫暫存器"},
         "sw": {"EX": "算位址", "MEM": "寫資料"}, "beq": {"EX": "相減比較"}}


def datapath_four():
    clock = max(map(need, DOING))
    wide, gap = 56, 13
    x = lambda i: 4 + i * (wide + gap)
    body, y = "", 2
    for op, doing in DOING.items():
        used, high = spans(op), 40
        body += t(4, y + 13, op, "code b", "start") + t(38, y + 13, f"{'＋'.join(str(PS[s]) for s in used)}＝{need(op)} ps", "", "start")
        spare = clock - need(op)
        body += t(hw.W - 4, y + 13, f"白等 {spare}" if spare else "最慢", "red" if not spare else "mute", "end")
        y += 30
        for i, s in enumerate(STAGES):
            action = {"IF": "取指令", "ID": "讀暫存器"}.get(s) or doing.get(s)
            body += box(x(i), y, wide, high, (s, action or "沒用到"), LOOK[s][0] if action else "idle", LOOK[s][1] if action else "mute")
        for a, b in zip(used, used[1:]):
            i, j, mid = STAGES.index(a), STAGES.index(b), y + high / 2
            if j == i + 1:
                body += ln(((x(i) + wide, mid), (x(j) - 1, mid)))
            else:                              # 跳過中間那格，從上面繞過去
                body += ln(((x(i) + wide, mid), (x(i) + wide + 6, mid), (x(i) + wide + 6, y - 8), (x(j) - 7, y - 8), (x(j) - 7, mid), (x(j) - 1, mid)))
        y += high
        if op == "beq":
            body += ln(((x(2) + wide / 2, y), (x(2) + wide / 2, y + 14), (x(0) + wide / 2, y + 14), (x(0) + wide / 2, y + 1)), "g")
            body += t(x(2) + wide / 2 + 10, y + 19, "相等就改下一拍的 PC", "green", "start")
            y += 24
        y += 12
    body += t(4, y + 12, f"單週期的一拍要等最慢的 lw，所以是 {clock} ps", "b", "start")
    return figure("add、lw、sw、beq 各走哪幾格？", draw_svg("四種指令經過的資料路徑", y + 20, body),
                  "五格依序要 200、100、200、200、100 ps。跟著箭頭走，虛線框是這道指令沒用到的格子。sw 沒有寫回，beq 比完就結束，這兩個最常被多算。"
                  "這裡只加五段主要延遲，多工器和算目標位址的加法器先不計。")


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


def predictor():
    wide, gap, y = 62, 28, 58
    x = lambda i: 4 + i * (wide + gap)
    body = box(4, 2, 152, 22, "這兩格都猜不跳", "soft") + box(184, 2, 152, 22, "這兩格都猜跳", "own")
    for i, name in enumerate(STATE):
        body += box(x(i), y, wide, 44, (f"{i:02b}", name), "box" if i < 2 else "run", "" if i < 2 else "on")
    for i in range(3):
        a, b = x(i) + wide - 14, x(i + 1) + 14
        body += ln(((a, y), (a, y - 13), (b, y - 13), (b, y - 1))) + t((a + b) / 2, y - 18, "跳", "blue")
        body += ln(((b, y + 44), (b, y + 57), (a, y + 57), (a, y + 45)), "r", dash=True) + t((a + b) / 2, y + 72, "不跳", "red")
    end = x(3) + wide
    body += ln(((end - 8, y), (end - 8, y - 13), (end - 30, y - 13), (end - 30, y - 1))) + t(end - 19, y - 18, "跳", "blue")
    body += ln(((x(0) + 8, y + 44), (x(0) + 8, y + 57), (x(0) + 30, y + 57), (x(0) + 30, y + 45)), "r", dash=True) + t(x(0) + 19, y + 72, "不跳", "red")
    machine = draw_svg("2 位元飽和計數器的四個狀態。跳就往右一格，不跳就往左一格，到底就停住", 138, body)

    one, two = predict(OUTCOMES, 1, 1), predict(OUTCOMES, 2, 3)
    size = (hw.W - 4) / len(OUTCOMES)
    cx = lambda i: 2 + i * size
    body = "".join(f'<path class="ln m" d="M{cx(k) + 3:g} 22v-4H{cx(k + 4) - 3:g}v4"/>' + t(cx(k + 2), 13, f"第 {k // 4 + 1} 輪", "b") for k in (0, 4))
    body += t(2, 39, "實際結果", "b", "start")
    for i, v in enumerate(OUTCOMES):
        body += box(cx(i) + 1, 45, size - 2, 24, "跳" if v else "不跳", "own" if v else "warn")
    y = 88
    for title, rows, bits in ((f"1 位元：從「跳」開始，照抄上一次，錯 {sum(not ok for *_, ok in one)} 次", one, 1),
                              (f"2 位元：從 11 開始，錯 {sum(not ok for *_, ok in two)} 次", two, 2)):
        body += t(2, y, title, "b", "start")
        for i, (state, guess, ok) in enumerate(rows):
            lines = ([f"{state:02b}"] if bits == 2 else []) + ["跳" if guess else "不跳", "猜對" if ok else "猜錯"]
            high = 15 * len(lines) + 8
            body += box(cx(i) + 1, y + 7, size - 2, high, lines, "box" if ok else "warn", "" if ok else "red")
        y += high + 27
    return figure("2 位元從強跳開始，錯一次還不改口", machine + draw_svg("跳跳跳不跳跑兩輪，兩種預測器逐次的猜測", y - 14, body),
                  "上圖：每次看實際結果移動一格，跳往右、不跳往左，到底就停住。下圖每格由上往下是猜之前的狀態、猜什麼、對不對，紅框是猜錯。"
                  "差在第 5 次：1 位元被上一輪的「不跳」帶走，2 位元只從 11 退到 10，還是猜跳。")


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


def place_panel(ways):
    run, sets = cache_run(ADDRESSES, ways), SLOTS // ways
    name = "直接映射：每個索引只有 1 格" if ways == 1 else f"{ways} 路集合關聯：每組有 {ways} 格"
    body = t(2, 14, name, "b", "start") + t(hw.W - 2, 14, f"命中 {rate(run)}", "green", "end")
    xs = (82, 125, 152, 179)
    for a, b, s in zip(xs, xs[1:], ("標籤", "索引", "偏移")):
        body += t((a + b) / 2, 34, s, "mute")
    bus, cache = 187, 222
    # 右邊：每一格寫下它經歷了什麼
    events = [[] for _ in range(SLOTS)]
    for k, s in enumerate(run):
        events[s["slot"]].append(f"{CIRCLED[k]} " + ("命中" if s["hit"] else f"{'換成' if s['old'] else '放'}區塊 {s['block']}"))
    y, tops = 40, {}
    for g in range(sets):
        start = y
        for slot in range(g * ways, g * ways + ways):
            high = max(24, 15.5 * len(events[slot]) + 8)
            body += r(cache, y, hw.W - cache - 2, high, "shared" if events[slot] else "idle", 3)
            if events[slot]:
                body += "".join(t(cache + 8, y + 17 + i * 15.5, e, "green" if "命中" in e else "", "start") for i, e in enumerate(events[slot]))
            else:
                body += t(cache + 8, y + 16.5, "空", "mute", "start")
            y += high + 3
        body += t(cache - 5, (start + y - 3) / 2 + 4.5, f"{g:0{int(log2(sets))}b}", "code b", "end")
        tops[g] = (start + y - 3) / 2
        if ways > 1:
            body += r(cache - 3, start - 3, hw.W - cache + 2, y - start + 3, "frame", 5)
        y += 7 if ways > 1 else 0
    for k, s in enumerate(run):
        row = 40 + k * 34
        body += t(2, row + 16, CIRCLED[k], "b", "start") + t(17, row + 16, f"0x{s['address']:02X}", "code b", "start") + t(49, row + 16, "命中" if s["hit"] else "失誤", "green" if s["hit"] else "red", "start")
        for i, (a, b, bits) in enumerate(zip(xs, xs[1:], s["fields"])):
            body += r(a, row, b - a - 1, 23, ("soft", "run", "box")[i], 2) + t((a + b) / 2, row + 16, bits, "code b" + (" on" if i == 1 else ""))
        mid = (xs[1] + xs[2]) / 2
        body += ln(((mid, row + 23), (mid, row + 28), (bus, row + 28)), arrow=False)
    ends = [40 + k * 34 + 28 for k in range(len(run))]
    goal = tops[run[0]["index"]]
    if len({s["index"] for s in run}) != 1:
        raise ValueError("這張圖的四筆要落在同一組")
    body += ln(((bus, min(ends[0], goal)), (bus, max(ends[-1], goal))), arrow=False) + ln(((bus, goal), (cache - 7 - tw("0" * int(log2(sets)), True), goal)))
    return draw_svg(f"{name}，四筆位址依序存取，命中 {rate(run)}", max(y, ends[-1]) + 5, body)


def place_frame(k):
    body, x0 = "", 0
    half = hw.W / 2 - 6
    a = ADDRESSES[k]
    whole = f"{a:08b}"
    body += t(hw.W / 2, 16, f"{CIRCLED[k]} 讀 0x{a:02X}＝{whole[:4]} {whole[4:]}，是區塊 {a // BLOCK}", "b")
    for ways in (1, 2):
        run = cache_run(ADDRESSES, ways)
        s, sets = run[k], SLOTS // ways
        body += t(x0 + half / 2, 40, "直接映射" if ways == 1 else "2 路集合關聯", "blue")
        x, centers = x0 + 22, []
        for i, (name, bits) in enumerate(zip(("標籤", "索引", "偏移"), s["fields"])):
            wide = max(30, tw(bits, True) + 8)
            body += t(x + wide / 2, 58, name, "mute") + r(x, 63, wide, 23, ("soft", "run", "box")[i], 2) + t(x + wide / 2, 79, bits, "code b" + (" on" if i == 1 else ""))
            centers.append(x + wide / 2)
            x += wide + 1
        top = 104
        for slot in range(SLOTS):
            g, w = divmod(slot, ways)
            y = top + slot * 27 + (g * 6 if ways > 1 else 0)
            held = s["held"][slot]
            mine = slot == s["slot"]
            body += r(x0 + 32, y, half - 37, 24, ("shared" if s["hit"] else "warn") if mine else "box" if held else "idle", 3)
            tag_bits = len(s["fields"][0])
            body += t(x0 + 32 + (half - 35) / 2, y + 16.5, f"標籤 {held[0]:0{tag_bits}b} 區塊 {held[1]}" if held else "空", "b" if mine else "" if held else "mute")
            if w == 0:
                mid = y + (24 if ways == 1 else 51) / 2
                if ways > 1:
                    body += r(x0 + 29, y - 3, half - 31, 57, "frame" if g == s["index"] else "none", 5)
                body += t(x0 + 19, mid + 4.5, f"{g:0{int(log2(sets))}b}", "code b")
                if g == s["index"]:
                    goal = mid
        body += ln(((centers[1], 86), (centers[1], 94), (x0 + 2, 94), (x0 + 2, goal), (x0 + (10 if ways == 1 else 14), goal)))
        verdict = "標籤相同，命中" if s["hit"] else f"擠掉區塊 {s['old'][1]}，失誤" if s["old"] else "還沒有，失誤"
        done = run[:k + 1]
        body += t(x0 + half / 2 + 8, 236, verdict, "green" if s["hit"] else "red") + t(x0 + half / 2 + 8, 254, f"目前命中 {sum(d['hit'] for d in done)}/{k + 1}", "b")
        x0 += hw.W / 2 + 6
    return draw_svg(f"第 {k + 1} 筆存取後，兩種快取的內容", 262, body)


def cache_place():
    one, two = cache_run(ADDRESSES, 1), cache_run(ADDRESSES, 2)
    says = ("第一次用到區塊 1，兩邊都沒有。", "0x06 和 0x04 同一個區塊，只是偏移不同，兩邊都命中。",
            "區塊 5 也要去同一組。直接映射只有一格，只好擠掉區塊 1；2 路還有空格。", "再讀 0x04。直接映射剛把區塊 1 擠掉了，2 路還留著。")
    return figure(f"同四筆位址：直接映射命中 {rate(one)}，2 路命中 {rate(two)}",
                  place_panel(1) + place_panel(2) + trace([(says[k], place_frame(k)) for k in range(4)]),
                  "位址 8 位元，每塊 4 個位元組，快取共 4 格。把快取想成置物櫃：索引選幾號櫃，標籤認出是哪一盒，偏移是盒子裡第幾個位元組。盒子對了才算命中。"
                  "改成 2 路後組數減半，索引少 1 位、標籤多 1 位，別沿用原來的切法。")


def allowed(block, ways, slots=SLOTS):
    g = block % (slots // ways)
    return list(range(g * ways, g * ways + ways))


def mapping_ways():
    block, body = 5, t(2, 14, "主記憶體的區塊", "b", "start")
    size = (hw.W - 4) / 8
    for i in range(8):
        body += box(2 + i * size, 21, size - 2, 26, i, "run" if i == block else "box", "on" if i == block else "")
    source, wide = 2 + (block + .5) * size - 1, 104
    body += f'<path class="ln" d="M{source:g} 47V62M9 62H245"/>'
    for c, (name, ways) in enumerate((("直接映射", 1), ("2 路", 2), ("全關聯", 4))):
        x, sets, good = c * 118, SLOTS // ways, allowed(block, ways)
        rail, slot_x = x + 9, x + 42
        body += t(x + 58, 84, name, "b")
        y = lambda s: 96 + s * 30 + (s // ways) * (6 if ways == 2 else 0)
        for s in range(SLOTS):
            ok = s in good
            body += box(slot_x, y(s), wide - 42, 26, "可以放" if ok else "不行", "shared" if ok else "idle", "" if ok else "mute")
            if ways == 1 or ways == 2 and s % 2 == 0:
                body += t(x + 27, y(s) + (17 if ways == 1 else 32), s // ways, "code b")
        for s in good:
            stop = slot_x - 1 if ways == 4 else x + 18 if ways == 1 else slot_x - 1
            level = y(s) + (13 if ways != 2 else 8 if s % 2 == 0 else 18)
            body += ln(((rail, 62), (rail, level), (stop, level)))
        foot = 96 + 4 * 30 + 6
        body += t(x + 56, foot + 16, {1: f"{block}÷4 餘 {block % 4}", 2: f"{block}÷2 餘 {block % 2}", 4: "不用算索引"}[ways])
        body += t(x + 56, foot + 34, f"比 {ways} 個標籤", "b")
    return figure(f"區塊 {block} 能放哪裡：1 格、2 格，或 4 格都行", draw_svg("同一個記憶體區塊在三種映射方式下能放的位置", 264, body),
                  "三個快取都是 4 格，左邊數字是索引。能放的格子越多越不容易互相擠掉，但每次要同時比對的標籤也越多。"
                  "2 路是先算出去哪一組，再從那組兩格選一格。")


# ---- 記憶體階層與 AMAT ----
HIT, MISS_PERCENT, PENALTY = 1, 5, 100


def amat(hit, percent, penalty):
    return hit + percent * penalty / 100


def hierarchy():
    total, mid = amat(HIT, MISS_PERCENT, PENALTY), 150
    layers = (("CPU", None, 100, 6, 30), ("快取", f"{100 - MISS_PERCENT} 次在這裡命中", 134, 84, 42),
              ("主記憶體", f"{MISS_PERCENT} 次來這裡拿", 152, 174, 42), ("磁碟", "缺頁時才用到", 170, 264, 42))
    body = ""
    for name, note, wide, y, high in layers:
        body += box(mid - wide / 2, y, wide, high, (name, note) if note else name, "box")
    for (a, b), text, tone in zip(zip(layers, layers[1:]), ("100 次都先查", f"{MISS_PERCENT} 次失誤", ""), "nrm"):
        low, up = a[3] + a[4], b[3]
        if tone == "m":   # 缺頁在查位址時就發生，核心先把頁搬進主記憶體，不是快取失誤後才往磁碟找
            body += ln(((mid, up), (mid, low + 1)), "m") + t(mid + 8, (low + up) / 2 + 5, "核心先把頁搬上來", "mute", "start")
            continue
        body += ln(((mid - 22, low), (mid - 22, up - 1)), tone) + t(mid - 30, (low + up) / 2 + 5, text, {"n": "", "r": "red", "m": "mute"}[tone], "end")
        body += ln(((mid + 26, up), (mid + 26, low + 1)), "g" if tone != "m" else "m") + t(mid + 34, (low + up) / 2 + 5, "送回", "mute", "start")
    for y1, y2, one, two, tone, cls in ((21, 102, "命中時間", f"{HIT} 拍", "g", "green"), (108, 195, "失誤代價", f"再加 {PENALTY} 拍", "n", "blue")):
        body += ln(((239, y1), (248, y1), (248, y2), (239, y2)), tone, arrow=False) + t(255, (y1 + y2) / 2 - 2, one, cls, "start") + t(255, (y1 + y2) / 2 + 14, two, cls, "start")
    body += t(242, 282, "查位址時處理，", "mute", "start") + t(242, 298, "不在式子裡", "mute", "start")
    y, x = 326, 4
    body += t(x, y + 25, "AMAT＝", "b", "start")
    x += 50
    for lines, cls, wide, sign in ((("命中時間", HIT), "shared", 58, "＋"), (("失誤率", f"{MISS_PERCENT}%"), "warn", 50, "×"), (("失誤代價", PENALTY), "own", 58, "")):
        body += box(x, y, wide, 40, lines, cls) + (t(x + wide + 9, y + 25, sign, "b") if sign else "")
        x += wide + 18
    body += t(x - 12, y + 25, f"＝{total:g} 拍", "big", "start")
    return figure("每一層失誤才往下走，AMAT 就是平均走多久", draw_svg("CPU、快取、主記憶體、磁碟四層，以及 AMAT 三個數字落在哪一段", 374, body),
                  f"數字是舉例：查 100 次，每次都花命中時間 {HIT} 拍，其中 {MISS_PERCENT} 次再多花 {PENALTY} 拍，平均 {total:g} 拍。"
                  "失誤代價是額外的時間，命中時間不要再扣掉。缺頁在查位址那一步就先補好，和快取失誤是兩回事。")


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


def ooo_rob():
    run = out_of_order(OOO)
    end, left = run[-1]["commit"], 34
    x = lambda c: left + (c - 1) * (hw.W - left - 4) / end
    body = "".join(t(2, 14 + i * 17, f"{op} {dest}, {', '.join(src)}", "code b", "start") + t(160, 14 + i * 17, f"算 {long} 拍" + ("，要用 div 的 $t0" if "$t0" in src else ""), "", "start")
                   for i, (op, dest, src, long) in enumerate(OOO))
    y = 78
    for i, s in enumerate(run):
        body += t(2, y + 18, s["op"], "code b", "start")
        blocks = [(s["issue"], s["issue"] + 1, "own"), (s["issue"] + 1, s["begin"], "io"), (s["begin"], s["done"] + 1, "run"),
                  (s["done"] + 1, s["commit"], "wait"), (s["commit"], s["commit"] + 1, "run2")]
        for a, b, cls in blocks:
            if b <= a:
                continue
            body += hatch(x(a), y, x(b) - x(a), 26, 2) if cls == "wait" else r(x(a), y, x(b) - x(a), 26, cls, 2)
            text = {"run": f"執行 {b - a} 拍", "wait": "做完了，等前面先提交", "io": "等 div 算出 $t0"}.get(cls)
            if text and x(b) - x(a) > tw(text) + 8:
                body += plate((x(a) + x(b)) / 2, y + 17.5, text) if cls == "wait" else t((x(a) + x(b)) / 2, y + 17.5, text, "on" if cls == "run" else "b")
        y += 31
    for c in [1] + list(range(5, end + 1, 5)):
        body += t((x(c) + x(c + 1)) / 2, y + 10, c, "mute")
    body += t(2, y + 10, "拍", "mute", "start")
    y += 20
    at = 4
    for name, cls in (("發出", "own"), ("執行", "run"), ("等運算元", "io"), ("等提交", "ready"), ("提交", "run2")):
        body += (hatch(at, y, 16, 14, 2) if cls == "ready" else r(at, y, 16, 14, cls, 2)) + t(at + 20, y + 12, name, "", "start")
        at += 29 + tw(name)
    timeline = draw_svg("四道指令發出、執行、提交的時間軸", y + 20, body)

    body, y = "", 2
    first = run[0]["commit"]
    for clock, note in ((6, "add、or 做完也不能插隊"), (first, "div 做完，隊頭先提交")):
        queue = rob_at(run, clock)
        body += t(2, y + 13, f"第 {clock} 拍的 ROB：{note}", "b", "start")
        y += 21
        go = queue[0][1] == "做完"
        body += box(2, y, 52, 40, ("正式", "暫存器"), "shared" if go else "box")
        for i, (op, state) in enumerate(queue):
            body += box(82 + i * 65, y, 60, 40, (op, state), "shared" if state == "做完" else "own" if state == "在算" else "io")
        if go:
            body += ln(((81, y + 20), (56, y + 20)), "g")
        else:
            body += ln(((80, y + 20), (62, y + 20)), "r", arrow=False) + f'<path class="ln r" d="M62 {y + 12}v16"/>'
        body += t(112, y + 55, "隊頭", "blue") + ln(((302, y + 51), (140, y + 51)), "m")
        body += t(306, y + 55, "後到", "mute", "start")
        y += 72
    line = draw_svg("重排序緩衝區在兩個時刻的隊伍", y - 6, body)
    return figure("先做完可以，先生效不行", timeline + line,
                  f"add 第 {run[1]['done']} 拍就算完，卻要等 div 在第 {run[0]['commit']} 拍提交，自己第 {run[1]['commit']} 拍才能提交。"
                  "重排序緩衝區（ROB）只放隊頭出去，所以前面的指令出錯時，後面算好的還能作廢。"
                  "例子假設每拍依序發出一道、提交一道，執行單元夠用。")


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


def rename_deps():
    body, y = "", 2
    word = {"RAW": "寫後讀", "WAR": "讀後寫", "WAW": "寫後寫"}
    for title, program in (("改名前：$t0 被重複用", NAMES), ("改名後：每次寫入換一個新的", rename(NAMES))):
        body += t(2, y + 13, title, "b", "start")
        y += 22
        for i, (op, dest, src) in enumerate(program):
            body += box(2, y + i * 48, 142, 28, f"{op} {dest}, {', '.join(src)}", "box", "code")
        for kind, a, b, reg in dependences(program):
            real, far = kind == "RAW", b - a > 1
            tone, low, up = "n" if real else "r", y + a * 48 + 28, y + b * 48
            if far:
                body += ln(((144, y + a * 48 + 14), (240, y + a * 48 + 14), (240, up + 14), (146, up + 14)), tone, dash=True)
                body += t(247, (low + up) / 2 - 3, kind, "red", "start") + t(247, (low + up) / 2 + 13, word[kind], "", "start")
            else:
                body += ln(((40, low), (40, up - 1)), tone, dash=not real) + t(50, up - 5, f"{kind} {word[kind]}", "blue" if real else "red", "start")
        if program is not NAMES:
            body += t(156, y + 48 + 18, "還是要等 p1 算出來", "blue", "start") + t(156, y + 96 + 18, "不用等，可以先做", "green", "start")
        y += 3 * 48 - 6
    return figure("RAW 是真的要等值，WAR 和 WAW 改名就消失", draw_svg("三道指令改名前後的相依", y, body),
                  "藍色實線是真相依：sub 要用 add 算出的值。紅色虛線是假相依，只是剛好用到同一個名字。"
                  "改名時，後面讀這個值的指令也要跟著換成新名字。")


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


def dma_time():
    runs = {way: io_run(way) for way in ("輪詢", "中斷", "DMA")}
    end = max(cpu[-1][1] for cpu, *_ in runs.values())
    left = 36
    x = lambda v: left + v * (hw.W - left - 4) / end
    says = {"輪詢": "一直問好了沒，再自己搬", "中斷": "好了才叫 CPU，仍由 CPU 搬", "DMA": "綠色由 DMA 搬，最後才通知"}
    look = {"問": "ready", "搬": "run", "中斷": "warn", "設定": "own", "確認": "own", "別的事": "idle", "準備": "io"}
    body, y = "", 2
    for way, (cpu, device, arrows) in runs.items():
        body += t(2, y + 13, f"{way}：{says[way]}", "b", "start") + t(hw.W - 2, y + 13, f"CPU 占 {held_time(cpu)} 格", "red", "end")
        y += 20
        low = y + 26 + 24
        body += t(2, y + 18, "CPU", "b", "start") + t(2, low + 18, "裝置", "b", "start")
        for lane, top in ((cpu, y), (device, low)):
            for a, b, kind in lane:
                cls = "run2" if kind == "搬" and lane is device else look[kind]
                wide = x(b) - x(a)
                body += hatch(x(a), top, wide, 26, 2) if cls == "ready" else r(x(a), top, wide, 26, cls, 2)
                text = "一直問" if kind == "問" else kind
                if wide > tw(text) + 2:
                    body += plate(x(a) + wide / 2, top + 17.5, text) if cls == "ready" else t(x(a) + wide / 2, top + 17.5, text, "on" if cls.startswith("run") else "mute" if cls == "idle" else "")
                elif kind == "搬":
                    body += t(x(a) + wide / 2, top + 17.5, "搬", "on")
        for v, kind in arrows:
            if kind == "上":
                body += ln(((x(v), low), (x(v), y + 27)), "r") + (t(x(v) - 6, low - 7, "好了" if way == "中斷" else "整批好了", "red", "end"))
            elif kind == "下":
                body += ln(((x(v), y + 26), (x(v), low - 1))) + t(x(v) + 6, low - 7, "去搬 3 個", "blue", "start")
            else:
                body += ln(((x(v), y + 26), (x(v), low - 1)), "m")
        y = low + 26 + 14
    at = 4
    for name, cls in (("中斷處理", "warn"), ("設定、確認", "own"), ("空出來做別的事", "idle")):
        body += r(at, y, 16, 14, cls, 2) + t(at + 21, y + 12, name, "", "start")
        at += 34 + tw(name)
    mine, dma = cpu_cost(1000)
    y += 24
    body += t(2, y + 12, "換成 1000 個字組，CPU 花的時間（拍）", "b", "start")
    for i, (name, v) in enumerate((("自己搬", mine), ("用 DMA", dma))):
        top = y + 20 + i * 26
        body += t(2, top + 15, name, "", "start") + r(52, top, v * 210 / mine, 20, ("run", "run2")[i], 2) + t(58 + v * 210 / mine, top + 15, v, "b", "start")
    y += 74
    return figure("CPU 哪些時間被占住？輪詢全占，DMA 只占頭尾", draw_svg("輪詢、中斷、DMA 三種方式下 CPU 與裝置的時間軸", y, body),
                  "上面三張是搬 3 個字組的示意，看 CPU 那一列：虛線框才是空出來的時間。中斷省下的是等待，資料還是 CPU 自己搬，進出中斷也要時間，"
                  "所以不一定比輪詢早做完。DMA 才是換人搬。每個字組準備 4 格、搬 1 格。最下面假設自己搬每個字組 10 拍，DMA 設定和確認各 500 拍。")


# ---- 整科全貌圖 ----
STEPS = ("time", "bits", "isa", "path", "pipe", "branch", "cache", "tlb", "last")
MAP = {  # 名稱, 說明, 步驟, 樣式, 字色
    "code": ("C 程式", "人寫的", "isa", "box", ""), "asm": ("組合語言", "add、lw、beq", "isa", "box", ""), "bits": ("位元", "0 和 1", "bits", "box", ""),
    "IF": ("IF", "取指令", "path", *LOOK["IF"]), "ID": ("ID", "讀暫存器", "path", *LOOK["ID"]), "EX": ("EX", "運算", "path", *LOOK["EX"]),
    "MEM": ("MEM", "讀寫記憶體", "path", *LOOK["MEM"]), "WB": ("WB", "寫暫存器", "path", *LOOK["WB"]),
    "stall": ("停頓", "值還沒好", "pipe", "warn", ""), "wrong": ("猜錯", "分支跳錯邊", "branch", "warn", ""), "miss": ("快取失誤", "往下層拿", "cache", "warn", ""),
    "cut": ("切管線", "一拍變短", "pipe", "shared", ""), "ooo": ("亂序執行", "能做的先做，少等", "last", "shared", ""), "float": ("浮點數", "小數怎麼存", "last", "box", ""),
    "cpu": ("CPU 要資料", "拿著虛擬位址", "tlb", "own", ""), "tlb": ("TLB", "換成實體位址", "tlb", "own", ""), "cache": ("快取", "最近用過的", "cache", "own", ""),
    "ram": ("主記憶體", "快取沒有才來", "cache", "own", ""), "disk": ("磁碟", "缺頁時才用到", "tlb", "own", ""),
}
LEFT, RIGHT = ("code", "asm", "bits", *STAGES), ("cpu", "tlb", "cache", "ram", "disk")
FORMULA = ("指令數", "CPI", "週期時間")


def stop(key, x, y, w, h):
    name, note, step, cls, tone = MAP[key]
    return link(step, f"{name}：{note}", box(x, y, w, h, (name, note), cls, tone))


def link(step, label, body):
    return f'<a href="#step-{step}" aria-label="{label}">{body}</a>'


def formula(x, y, widths, high):
    """回傳圖與三個方塊的中心。"""
    body, centers = t(x, y + high / 2 + 5, "時間＝", "big", "start"), []
    x += 50
    for i, (name, wide) in enumerate(zip(FORMULA, widths)):
        body += r(x, y, wide, high, "frame") + t(x + wide / 2, y + high / 2 + 5, name, "big")
        centers.append(x + wide / 2)
        x += wide
        if i < 2:
            body += t(x + 9, y + high / 2 + 5, "×", "big")
            x += 18
    return link("time", "時間＝指令數 × CPI × 週期時間", body), centers


def map_svg(label, height, body, width):
    """圖裡有連結，所以不用 role="img"。電腦版要撐滿欄寬，不受 .hw 的 36rem 限制。"""
    out = draw_svg(label, height, body, width=width).replace('role="img"', 'role="group"', 1)
    return out.replace("<svg ", '<svg style="width:100%" ', 1) if width > 340 else out


def map_tall():
    top, (_, cpi, clk) = formula(4, 6, (68, 60, 84), 36)
    if abs(clk - 300) > 41:
        raise ValueError("切管線的箭頭沒有指到週期時間")
    body = top
    y, xs = 100, ((4, 70), (80, 80), (166, 78), (264, 72))
    for key, (x, w) in zip(("stall", "wrong", "miss", "cut"), xs):
        body += stop(key, x, y, w, 40)
        c = x + w / 2
        if key != "cut":
            body += ln(((c, y), (c, 78), (cpi, 78)), "r", arrow=False)
    body += ln(((cpi, 78), (cpi, 43)), "r") + ln(((300, y), (300, 43)), "g")
    body += t(cpi - 8, 66, "CPI 變大", "red", "end") + t(292, 66, "變小", "green", "end")
    y0 = 164
    lx, lw, rx, rw = 4, 148, 184, 150
    body += t(lx, y0 + 12, "一道指令怎麼走", "big", "start") + t(rx, y0 + 12, "資料怎麼拿到手", "big", "start")
    ys, y = {}, y0 + 24
    for key in LEFT:
        if key == "IF":
            body += r(lx - 3, y - 4, lw + 6, 5 * 50 + 24, "frame", 8) + link("pipe", "切成五段，重疊著做", t(lx + lw / 2, y + 12, "切成五段，重疊著做", "blue"))
            y += 20
        ys[key] = y
        body += stop(key, lx, y, lw, 38)
        y += 58 if key == "bits" else 50
    chain = [(a, b) for a, b in zip(LEFT, LEFT[1:])]
    for a, b in chain:
        body += ln(((lx + 20 if b == "IF" else lx + lw / 2, ys[a] + 38), (lx + 20 if b == "IF" else lx + lw / 2, ys[b] - 1 - (24 if b == "IF" else 0))))
    end = y
    ry, gap = {}, 84
    y = y0 + 24
    for key in RIGHT:
        ry[key] = y
        body += stop(key, rx, y, rw, 42)
        y += gap
    for (a, b), says in zip(zip(RIGHT, RIGHT[1:]), ("先查位址", "再找資料", "失誤才往下", "缺頁先搬上來")):
        ends = ((rx + 34, ry[a] + 42), (rx + 34, ry[b] - 1)) if b != "disk" else ((rx + 34, ry[b]), (rx + 34, ry[a] + 43))   # 缺頁是磁碟搬上來
        body += ln(ends, "r" if "才" in says else "m" if b == "disk" else "n")
        body += t(rx + 44, (ry[a] + 42 + ry[b]) / 2 + 5, says, "" if "才" not in says else "red", "start")
    gut = 168
    body += ln(((lx + lw, ys["MEM"] + 19), (gut, ys["MEM"] + 19), (gut, ry["cpu"] + 21), (rx - 1, ry["cpu"] + 21)), "m")
    body += t(rx, y - gap + 42 + 20, "越往下越慢，也越大", "b", "start")
    y = end + 14
    body += stop("ooo", 4, y, 170, 40) + stop("float", 184, y, 150, 40)
    return map_svg("計算機組織全貌圖，手機版", y + 48, body, 340)


def map_wide():
    top, (_, cpi, clk) = formula(250, 10, (120, 170, 130), 44)
    body = top
    x0, w, g, y1 = 186, 88, 14, 300        # 五個階段
    sx = {s: x0 + i * (w + g) for i, s in enumerate(STAGES)}
    right = sx["WB"] + w
    # 影響 CPI 與週期時間的四件事，畫在各自來源的上方
    ey, eh = 150, 44
    spots = {"stall": sx["ID"] - 12, "wrong": sx["EX"] - 6, "miss": sx["MEM"], "cut": sx["WB"] + 6}
    source = {"stall": "ID", "wrong": "EX", "miss": "MEM", "cut": "WB"}
    for key, x in spots.items():
        c, good = sx[source[key]] + w / 2, key == "cut"
        body += stop(key, x, ey, w, eh) + ln(((c, y1 - 34), (c, ey + eh + 1)), "g" if good else "r")
        if not good:
            body += ln(((x + w / 2, ey), (x + w / 2, 112), (cpi, 112)), "r", arrow=False)
    body += ln(((cpi, 112), (cpi, 55)), "r") + t(cpi + 10, 90, "CPI 變大", "red", "start")
    c = spots["cut"] + w / 2
    body += ln(((c, ey), (c, 92), (clk + 30, 92), (clk + 30, 55)), "g") + t(c + 10, 126, "週期時間變小", "green", "start")
    # 左線
    body += t(20, 196, "一道指令怎麼走", "big", "start")
    ly = {"code": 212, "asm": 282, "bits": 352}
    for key, y in ly.items():
        body += stop(key, 20, y, 118, 44)
    body += ln(((79, 256), (79, 281))) + ln(((79, 326), (79, 351)))
    body += r(x0 - 12, y1 - 34, right - x0 + 24, 100, "frame", 10) + link("pipe", "切成五段，重疊著做就是管線", t((x0 + right) / 2, y1 - 13, "切成五段，重疊著做就是管線", "blue"))
    for s in STAGES:
        body += stop(s, sx[s], y1, w, 48)
    for a, b in zip(STAGES, STAGES[1:]):
        body += ln(((sx[a] + w, y1 + 24), (sx[b] - 1, y1 + 24)))
    body += ln(((138, 374), (156, 374), (156, y1 + 24), (x0 - 13, y1 + 24)))
    body += stop("ooo", sx["ID"] - 20, 410, 160, 44) + stop("float", 20, 430, 118, 44) + ln(((79, 430), (79, 397)), "m")
    body += ln(((sx["ID"] + 60, 410), (sx["ID"] + 60, y1 + 67)), "g")
    # 右線
    rx, rw, ry, high, step = 800, 150, {}, 44, 74
    body += t(rx, 116, "資料怎麼拿到手", "big", "start")
    for i, key in enumerate(RIGHT):
        ry[key] = 130 + i * step
        body += stop(key, rx, ry[key], rw, high)
    for (a, b), says in zip(zip(RIGHT, RIGHT[1:]), ("先查位址", "再找資料", "失誤才往下", "缺頁先搬上來")):
        bad = "才" in says
        ends = ((rx + 40, ry[a] + high), (rx + 40, ry[b] - 1)) if b != "disk" else ((rx + 40, ry[b]), (rx + 40, ry[a] + high + 1))
        body += ln(ends, "r" if bad else "m" if b == "disk" else "n") + t(rx + 52, (ry[a] + high + ry[b]) / 2 + 5, says, "red" if bad else "", "start")
    m = sx["MEM"] + w / 2
    body += ln(((m, y1 + 48), (m, 432), (750, 432), (750, ry["cpu"] + 22), (rx - 1, ry["cpu"] + 22)), "m") + t(m + 10, 426, "lw、sw 要走右線", "mute", "start")
    body += ln(((985, 140), (985, ry["disk"] + 40)), "m") + t(995, 270, "越往下", "b", "start") + t(995, 288, "越慢越大", "b", "start")
    return map_svg("計算機組織全貌圖，電腦版", 486, body, 1060)


def co_map():
    return figure("計組只有兩條線：指令怎麼走，資料怎麼拿到手", f'<div class="map-wide">{map_wide()}</div><div class="map-tall">{map_tall()}</div>',
                  "先看最上面的式子，每學一種設計都問它動到哪一項。紅箭頭讓 CPI 變大，綠箭頭讓時間變短。點方塊就跳到那一步。")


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
    assert set(STEPS) <= set(codes) and {v[2] for v in MAP.values()} | {"time"} == set(STEPS)
    page = co_map()
    assert page.count("<svg") == 2 and all(page.count(f'href="#step-{s}"') >= 2 for s in STEPS)
    for name, draw in STEP.items():
        assert draw().startswith("<figure"), name


if __name__ == "__main__":
    selftest()
    print("OK")
