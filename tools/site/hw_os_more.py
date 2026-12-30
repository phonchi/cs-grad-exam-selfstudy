"""作業系統的機制圖：系統呼叫、死結、位址轉換、缺頁、置換、磁碟、檔案配置。

圖上的數字都由前半段的計算函式算出；selftest() 核對概念卡、步驟與代表題已有的答案。
筆畫用 fx.py；每張圖依寬度各排一次版（寬 960、中 620、手機 338；放進 .pane 的更窄）。
"""
from fig_base import figure, trace
from fx import KEY_DASH, KEY_HOT, KEY_LINE, box, by_width, hatch, legend, line, svg, text, width

CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩"


# ---- 計算 ----
BANK_AVAILABLE = (0, 3, 0, 1)
BANK_ALLOCATION = ((3, 0, 1, 4), (2, 2, 1, 0), (3, 1, 2, 1), (0, 5, 1, 0), (4, 2, 1, 2))
BANK_MAX = ((5, 1, 1, 7), (3, 2, 1, 1), (3, 3, 2, 1), (4, 6, 1, 2), (6, 3, 2, 5))


def bank():
    """回傳 (Need, [(可用資源, 這一輪過得了的行程)], 沒做完的行程)。每輪取編號最小的。"""
    need = [tuple(m - a for m, a in zip(mx, al)) for mx, al in zip(BANK_MAX, BANK_ALLOCATION)]
    work, left, rounds = BANK_AVAILABLE, list(range(5)), []
    while True:
        able = [p for p in left if all(n <= w for n, w in zip(need[p], work))]
        rounds.append((work, able))
        if not able:
            return need, rounds, left
        work = tuple(w + a for w, a in zip(work, BANK_ALLOCATION[able[0]]))
        left.remove(able[0])


REFS = (1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5)


def replace(policy, frames, refs=REFS):
    """每次存取回傳 dict：page、hit、victim、slots（固定格位）、before／after（最左邊最先被換）。

    OPT 同分時換先進來的；before／after 對 OPT 只代表載入順序。
    """
    slots, order, out = [None] * frames, [], []
    for i, page in enumerate(refs):
        before, victim, hit = tuple(order), None, page in order
        if hit:
            if policy == "LRU":
                order.remove(page)
                order.append(page)
        else:
            if len(order) == frames:
                future = refs[i + 1:]
                victim = max(order, key=lambda p: future.index(p) if p in future else len(refs)) if policy == "OPT" else order[0]
                order.remove(victim)
                slots[slots.index(victim)] = page
            else:
                slots[len(order)] = page
            order.append(page)
        out.append({"page": page, "hit": hit, "victim": victim, "slots": tuple(slots), "before": before, "after": tuple(order)})
    return out


def faults(policy, frames):
    return sum(not s["hit"] for s in replace(policy, frames))


HEAD, QUEUE, LAST = 53, (98, 183, 37, 122, 14, 124, 65, 67), 199


def arm(policy):
    """磁頭依序停的磁柱，含起點。SCAN 會走到磁碟邊緣才回頭。"""
    up, down = sorted(c for c in QUEUE if c >= HEAD), sorted((c for c in QUEUE if c < HEAD), reverse=True)
    if policy == "FCFS":
        return [HEAD, *QUEUE]
    if policy == "SCAN 往大":
        return [HEAD, *up, LAST, *down]
    if policy == "SCAN 往小":
        return [HEAD, *down, 0, *up]
    path, left = [HEAD], list(QUEUE)
    while left:
        left.remove(nearest := min(left, key=lambda c: abs(c - path[-1])))
        path.append(nearest)
    return path


def travel(path):
    return sum(abs(b - a) for a, b in zip(path, path[1:]))


DIRECT, FANOUT = 12, 1024 // 4


def inode_ranges():
    """[(間接層數, 第一個區塊編號, 最後一個)]"""
    out, start = [], 0
    for level, size in enumerate((DIRECT, FANOUT, FANOUT ** 2, FANOUT ** 3)):
        out.append((level, start, start + size - 1))
        start += size
    return out


def locate(block):
    """回傳 (間接層數, 每層索引的第幾格)。讀磁碟次數＝層數＋1。"""
    level, start, _ = next(x for x in inode_ranges() if x[1] <= block <= x[2])
    rest, path = block - start, []
    for _ in range(level):
        rest, slot = divmod(rest, FANOUT)
        path.insert(0, slot)
    return level, path


PAGE, LOGICAL, FRAMES = 1024, 2500, {0: 5, 1: 3, 2: 7}


def translated():
    page, offset = divmod(LOGICAL, PAGE)
    return page, offset, FRAMES[page], FRAMES[page] * PAGE + offset


CONTIGUOUS, LINKED, INDEX_BLOCK, WANT = (3, 4, 5, 6, 7), (9, 2, 7, 3, 6), 0, 4


def reads(kind, k):
    """目錄已在記憶體、索引還沒讀進來，讀第 k 塊（從 1 起算）共讀磁碟幾次。"""
    return {"連續": 1, "鏈結": k, "索引": 2}[kind]


# ---- 排版小工具 ----
IVORY = "#faf9f5"


def rows(cx, cy, lines, tones=("b", "m t13"), anchor="middle", gap=18):
    """以 cy 為中心的多行字：第一行用 tones[0]，其餘用 tones[1]。"""
    lines = (lines,) if isinstance(lines, str) else lines
    top = cy + 5 - (len(lines) - 1) * gap / 2
    return "".join(text(cx, top + i * gap, s, tones[min(i, 1)], anchor) for i, s in enumerate(lines))


def tile(x, y, w, h, lines, cls="box", rx=7):
    """方塊加置中文字。cls 是 wait 時畫斜線，字後面墊白底。"""
    lines = (lines,) if isinstance(lines, str) else lines
    if cls == "wait":
        wide = max(width(s) for s in lines) + 10
        tall = 18 * len(lines) + 6
        return hatch(x, y, w, h, rx) + f'<rect x="{x + w / 2 - wide / 2:g}" y="{y + h / 2 - tall / 2:g}" width="{wide:g}" height="{tall:g}" rx="4" fill="#fff"/>' + rows(x + w / 2, y + h / 2, lines)
    return box(x, y, w, h, cls, rx) + rows(x + w / 2, y + h / 2, lines, ("w", "w t13") if cls in ("dark", "p1") else ("c", "c t13") if cls == "hot" else ("b", "m t13"))


def plate(x, y, value, cls="m t13", anchor="start", fill="#fff"):
    """字後面墊一塊底色，蓋掉經過的線。"""
    w = width(value, 13 if "t13" in cls else 14) + 8
    left = {"start": x - 4, "middle": x - w / 2, "end": x - w + 4}[anchor]
    return f'<rect x="{left:g}" y="{y - 13:g}" width="{w:g}" height="18" rx="4" fill="{fill}"/>' + text(x, y + 1, value, cls, anchor)


def pane(title, body, note="", big="", unit="", tone="", verdict="", no=""):
    """一個情境一格。big：右上角的大數字。"""
    badge = f'<span class="no">{no}</span>' if no else ""
    head = f"<p>{badge}{title}" + (f"<small>{note}</small>" if note else "") + "</p>"
    if big != "":
        head = f'<div class="head">{head}<p class="big {tone}">{big}' + (f"<small>{unit}</small>" if unit else "") + "</p></div>"
    return f'<div class="pane">{head}{body}' + (f'<p class="verdict">{verdict}</p>' if verdict else "") + "</div>"


def given(value):
    return f'<p class="given">題目條件：{value}</p>'


def swatch(cls):
    return svg(34, 18, "", hatch(1, 1, 32, 16) if cls == "wait" else box(1, 1, 32, 16, cls, 4))


KEY_HOTDASH = lambda: svg(34, 12, "", line([(0, 6), (33, 6)], True, True))


# ---- 1 系統呼叫 ----
def _syscall_across(w):
    """由左到右是時間；四條跑道。"""
    left, big = (104, True) if w > 700 else (76, False)
    names = ("A 跑", "核心 1", "B 跑", "核心 2", "B 再跑", "核心 3", "A 續跑")
    span = (92, 132, 186, 124, 104, 116, 98) if big else (50, 90, 98, 90, 62, 84, 64)
    at, x = {}, left + 4
    for name, size in zip(names, span):
        at[name] = (x, x + size)
        x += size
    ya, yb, yk, yh = 28, 96, 168, 284
    body = ""
    for y, h, name, mode in ((ya, 56, "程式 A", "使用者"), (yb, 56, "程式 B", "使用者"), (yk, 84, "核心", "核心"), (yh, 56, "硬體", "")):
        body += box(0, y - 4, w, h + 8, "band", 9) + rows(8, y + h / 2, (name, mode + "模式") if mode else (name,), ("b", "m t13"), "start")
    body += text(left + 4, 15, "時間 →", "m t13", "start")

    def bar(name, y, h, lines, cls="dark"):
        a, b = at[name]
        return tile(a + 2, y, b - a - 4, h, lines, cls)

    k1, k2, k3 = at["核心 1"], at["核心 2"], at["核心 3"]
    mid = k2[0] + (k2[1] - k2[0]) * .62
    body += bar("A 跑", ya, 56, "執行") + bar("A 續跑", ya, 56, "執行")
    body += tile(k1[0] + 34, ya, mid - k1[0] - 36, 56, ("等待", "等磁碟讀完"), "p2")
    body += tile(mid + 2, ya, k3[1] - mid - 8, 56, ("就緒", "等 CPU"), "wait")
    body += bar("B 跑", yb, 56, ("執行",)) + bar("B 再跑", yb, 56, ("執行",))
    body += bar("核心 1", yk, 84, ("② 交代磁碟", "A 改成等待", "換 B 執行")) + bar("核心 2", yk, 84, ("④ A 改就緒", "先回去跑 B")) + bar("核心 3", yk, 84, ("⑥ 輪到 A", "換 A 執行"))
    disk = (k1[0] + 40, k2[0] + 24)
    body += tile(disk[0], yh, disk[1] - disk[0], 56, ("磁碟", "自己讀，不佔 CPU"), "p2")
    timer = (k3[0] + 2, k3[1] - 2)
    body += tile(timer[0], yh, timer[1] - timer[0], 56, ("計時器", "B 時間到"), "p2")
    # 進核心的三次
    x = k1[0] + 16
    body += line([(at["A 跑"][1] - 2, ya + 28), (x, ya + 28), (x, yk - 1)], True)
    body += plate(x - 8, yb + 24, "① read()", "c", "end", "#f3f0e8") + plate(x - 8, yb + 43, "系統呼叫", "c t13", "end", "#f3f0e8")
    for number, (a, _), x in (("③ 中斷", k2, k2[0] + 14), ("⑤ 中斷", k3, k3[0] + 24)):
        body += line([(x, yh), (x, yk + 85)], True, True) + plate(x + 9, yh - 13, number, "c t13")
    # 核心把 CPU 交出去
    for (_, b), y in ((k1, yb + 57), (k2, yb + 57), (k3, ya + 57)):
        body += line([(b - 2, yk + 42), (b + 14, yk + 42), (b + 14, y)])
    body += line([(k1[0] + 60, yk + 84), (k1[0] + 60, yh - 1)])
    return svg(w, yh + 62, "程式 A 呼叫 read 後，核心、程式 B 與裝置的時序，由左到右", body)


def _syscall_down():
    """手機：由上到下是時間。"""
    a, b, k, d = (0, 62), (72, 62), (150, 90), (288, 50)
    body = box(145, 0, 100, 424, "band", 9)
    body += text(67, 14, "使用者模式", "m t13") + text(197, 16, "核心模式", "m t13")
    for (x, w), name in ((a, "程式 A"), (b, "程式 B"), (k, "核心"), (d, "硬體")):
        body += text(x + w / 2, 36, name, "b")
    body += tile(a[0], 46, a[1], 48, "執行", "dark") + tile(a[0], 98, a[1], 160, ("等待", "等磁碟"), "p2")
    body += tile(a[0], 262, a[1], 104, ("就緒", "等 CPU"), "wait") + tile(a[0], 370, a[1], 50, "執行", "dark")
    body += tile(b[0], 174, b[1], 66, "執行", "dark") + tile(b[0], 302, b[1], 44, "執行", "dark")
    body += tile(k[0], 82, k[1], 78, ("② 交代磁碟", "A 改等待", "換 B 執行"), "dark") + tile(k[0], 240, k[1], 60, ("④ A 改就緒", "先回去跑 B"), "dark")
    body += tile(k[0], 348, k[1], 60, ("⑥ 輪到 A", "換 A 執行"), "dark")
    body += tile(d[0], 124, d[1], 134, ("磁碟", "在讀"), "p2") + tile(d[0], 350, d[1], 66, ("計時器", "B 的", "時間到"), "p2")
    body += line([(62, 90), (149, 90)], True) + text(104, 80, "① read()", "c t13") + text(106, 112, "系統呼叫", "c t13")
    body += line([(240, 136), (287, 136)])
    body += line([(150, 150), (103, 150), (103, 173)]) + line([(150, 278), (103, 278), (103, 301)])
    body += line([(288, 250), (241, 250)], True, True) + text(264, 238, "③中斷", "c t13", "middle")
    body += line([(288, 368), (241, 368)], True, True) + text(264, 342, "⑤中斷", "c t13", "middle")
    body += line([(150, 396), (63, 396)])
    return svg(338, 426, "程式 A 呼叫 read 後，核心、程式 B 與裝置的時序，由上到下", body)


def syscall_return():
    keys = legend(((swatch("dark"), "CPU 現在在這裡"), (KEY_HOT(), "程式自己進核心：系統呼叫"), (KEY_HOTDASH(), "裝置叫核心：中斷"), (KEY_LINE(), "核心往外交代")), True)
    return figure("呼叫 read() 之後，<b>CPU 先去跑別人</b>",
                  given("要讀的資料不在記憶體。核心處理完磁碟中斷，先讓 B 用完時間片。") + by_width(_syscall_across(960), _syscall_across(620), _syscall_down()) + keys,
                  "進核心不等於換人執行。這裡會換，是因為 A 非等磁碟不可；資料若已經在記憶體，核心可以直接回到 A。",
                  ["os/system call", "os/trap", "os/interrupt", "os/kernel", "os/user mode", "os/kernel mode", "os/waiting", "os/ready", "os/CPU", "os/time slice"],
                  "作業系統・系統呼叫與中斷")


# ---- 2 資源配置圖 ----
def _rag(w, two):
    """P1、R2、P2、R1 順時針；two：R1 有兩個，另一個在 P3 手上。"""
    pad = 34 if w < 400 else 74
    x1, x2, y1, y2 = pad, w - pad, 34, 156
    ring = not two

    def person(x, y, name, cls):
        return f'<circle class="{cls}" cx="{x:g}" cy="{y:g}" r="22"/>' + text(x, y + 5, name, "b t16")

    def spot(x, y):
        return f'<circle class="dark" cx="{x:g}" cy="{y:g}" r="5"/>'

    body = person(x1, y1, "P1", "box") + person(x2, y2, "P2", "box")
    body += box(x2 - 30, y1 - 22, 60, 44) + text(x2 - 12, y1 + 5, "R2", "b t16") + spot(x2 + 15, y1)
    body += box(x1 - 30, y2 - 22, 60, 44) + text(x1 - 12, y2 + 5, "R1", "b t16") + spot(x1 + 15, y2 - (10 if two else 0))
    middle = (x1 + x2) / 2
    body += line([(x1 + 22, y1), (x2 - 31, y1)], ring, True) + plate(middle, y1 - 14, "P1 想要 R2", "m t13", "middle", IVORY)
    body += line([(x2 + 15, y1 + 5), (x2 + 15, y2 - 18)], ring) + plate(x2 + 5, 98, "給了 P2", "m t13", "end", IVORY)
    body += line([(x2 - 22, y2), (x1 + 31, y2)], ring, True) + plate(middle, y2 - 14, "P2 想要 R1", "m t13", "middle", IVORY)
    body += line([(x1 + 15, y2 - (15 if two else 5)), (x1 + 15, y1 + 18)], ring) + plate(x1 + 25, 98, "給了 P1", "m t13", "start", IVORY)
    y = 252
    size = (w - 44) / 3
    if two:
        body += spot(x1 + 15, y2 + 10) + line([(x1 + 15, y2 + 15), (x1 + 15, y - 21)]) + plate(x1 + 25, 200, "另一個給了 P3，P3 沒在等別人", "o t13", "start", IVORY)
        for i, lines in enumerate((("① P3 做完", "還出 R1"), ("② P2 拿到", "還出 R1、R2"), ("③ P1 拿到", "也做完"))):
            x = i * (size + 22)
            body += tile(x + 1, y - 20, size - 2, 50, lines, "good") + (line([(x + size - 1, y + 5), (x + size + 21, y + 5)]) if i < 2 else "")
    else:
        half = (w - 70) / 2
        body += tile(1, y - 20, half, 50, ("P1 等 P2", "先放出 R2"), "box") + tile(w - half - 1, y - 20, half, 50, ("P2 等 P1", "先放出 R1"), "box")
        body += line([(half + 1, y - 4), (w - half - 2, y - 4)], True) + line([(w - half - 1, y + 15), (half + 2, y + 15)], True)
    return svg(w, 284, "單一實例的環" if not two else "R1 有兩個實例的環，P3 可以先做完", body)


def resource_graph():
    draw = lambda two: by_width(_rag(446, two), _rag(300, two), _rag(300, two))
    keys = legend(((KEY_DASH(), "行程指向資源：想要，還沒拿到"), (KEY_LINE(), "資源指向行程：已經給了它"), (svg(34, 18, "", '<circle class="dark" cx="17" cy="9" r="5"/>'), "這種資源的一個實例")))
    return figure("兩張圖都有環，<b>每種資源只有一個時</b>才一定死結",
                  keys + '<div class="grid two">'
                  + pane("R1、R2 都只有一個", draw(False), "箭頭繞一圈回到 P1，就是環", "死結 ✗", no="1", verdict="兩邊都等對方先放手，誰都動不了。")
                  + pane("R1 有兩個", draw(True), "一樣有環，但環外多了 P3", "能解開 ✓", tone="ok", no="2", verdict="P3 做完還出一個 R1，後面就接得下去。") + "</div>",
                  "環外有人不代表一定沒事：P3 若也在等 P1 或 P2 手上的東西，照樣死結。反過來，沒有環就一定沒有死結。",
                  ["os/resource-allocation graph", "os/deadlock", "os/circular wait", "os/hold and wait", "os/process", "!實例|instance=同一種資源的一份；兩台一樣的印表機就是兩個實例"],
                  "作業系統・死結")


# ---- 3 銀行家 ----
def _bank_round(x0, y0, pw, index, peak):
    """一輪：每種資源左邊是手上有的，右邊是要的。peak：這一列最高的量，決定留多高。"""
    need, rounds, stuck = bank()
    work, able = rounds[index]
    before = rounds[index - 1][0] if index else work
    back = rounds[index - 1][1][0] if index else None
    who = able[:1] or stuck
    shown = who[-1]                       # 白框只畫一個行程；最後一輪畫要得比較多的那個
    want = need[shown]
    assert all(need[p][k] <= want[k] for p in who for k in range(4))
    others = "".join(f"（P{p} 的 {'ABCD'[k]} 是 {need[p][k]}）" for p in who[:-1] for k in range(4) if need[p][k] != want[k])
    left, base, unit = 44, y0 + 80 + peak * 9.5, 9.5
    z = (pw - left) / 4
    bar = min(15, z / 2 - 2)
    body = text(x0, y0 + 19, f"第 {index + 1} 輪", "b t16", "start")
    body += text(x0, y0 + 41, "一開始就有的" if back is None else f"P{back} 還來 " + " ".join(map(str, BANK_ALLOCATION[back])), "m t13" if back is None else "o t13", "start")
    body += text(x0, y0 + 60, f"白框：P{shown}{others or ' 要的'}", "m t13", "start")
    body += f'<path class="tick" d="M{x0 + left:g} {base}H{x0 + pw:g}"/>'
    for k, have in enumerate(work):
        x, short = x0 + left + z * (k + .5), want[k] > have
        if before[k]:
            body += box(x - bar - 1, base - before[k] * unit, bar, before[k] * unit, "dark", 2)
        if have > before[k]:
            body += box(x - bar - 1, base - have * unit, bar, (have - before[k]) * unit, "good", 2)
        if want[k]:
            body += box(x + 1, base - want[k] * unit, bar, want[k] * unit, "hot" if short else "box", 2)
        if short:
            body += text(x, base - want[k] * unit - 8, f"缺 {want[k] - have}", "c t13")
        body += text(x, base + 18, "ABCD"[k], "b") + text(x, base + 38, have, "c" if short else "b")
        for i, p in enumerate(who):
            body += text(x, base + 58 + i * 19, need[p][k], "c" if need[p][k] > have else "m")
    body += text(x0, base + 38, "有", "b", "start") + "".join(text(x0, base + 58 + i * 19, f"P{p} 要", "m t13", "start") for i, p in enumerate(who))
    body += tile(x0 + 1, base + 88, pw - 2, 30, f"P{able[0]} 過關 ✓" if able else "、".join(f"P{p}" for p in stuck) + " 都過不了 ✗", "good" if able else "hot")
    return body


def _bank(w):
    need, rounds, stuck = bank()
    if w > 700:
        pw, gap = 200, (w - 800) / 3
        body = "".join(_bank_round(i * (pw + gap), 0, pw, i, 11) for i in range(4))
        body += "".join(line([(i * (pw + gap) + pw, 288), ((i + 1) * (pw + gap) - 1, 288)]) for i in range(3))
        return svg(w, 307, "銀行家演算法四輪的可用資源與需求", body)
    gap = 60 if w > 400 else 22
    pw = (w - gap) / 2
    peaks = [max(max(work) for work, _ in rounds[i:i + 2]) for i in (0, 2)]
    second = 80 + peaks[0] * 9.5 + 148
    body = "".join(_bank_round((i % 2) * (pw + gap), (i // 2) * second, pw, i, peaks[i // 2]) for i in range(4))
    body += "".join(line([(pw, y), (pw + gap - 1, y)]) for y in (second - 45, second + 183 + peaks[1] * 9.5))
    return svg(w, second + 202 + peaks[1] * 9.5, "銀行家演算法四輪的可用資源與需求", body)


def bank_rounds():
    need, rounds, stuck = bank()
    short = next(k for k in range(4) if need[stuck[0]][k] > rounds[-1][0][k])
    join = lambda v: " ".join(map(str, v))
    order = [able[0] for _, able in rounds if able]
    cells = "".join(f'<li style="flex:1 1 7.8rem;margin:0;padding:.35rem .6rem;background:var(--ivory);border:1.5px solid var(--line);border-radius:8px;font-size:.86rem;line-height:1.55">'
                    f'<b>P{p}</b>　{"✓ 第 " + str(order.index(p) + 1) + " 個過關" if p in order else "✗ 卡住"}<br>拿著 {join(BANK_ALLOCATION[p])}<br>最多 {join(BANK_MAX[p])}<br>還要 {join(need[p])}</li>' for p in range(5))
    keys = legend(((swatch("dark"), "原本就有"), (swatch("good"), "剛還回來"), (swatch("box"), "這個行程還要的"), (swatch("hot"), "不夠")))
    return figure(f"可用資源一輪比一輪多，<b>最後還是缺 {need[stuck[0]][short] - rounds[-1][0][short]} 個 {'ABCD'[short]}</b>",
                  given(f"資源依序是 A B C D，一開始可用 {join(BANK_AVAILABLE)}。還要＝最多－拿著。每輪挑編號最小、四種都夠的行程，做完全部歸還。")
                  + f'<ul style="display:flex;flex-wrap:wrap;gap:.45rem;margin:0 0 .9rem;padding:0;list-style:none">{cells}</ul>' + keys + by_width(_bank(960), _bank(600), _bank(338)),
                  "四種資源要同時夠才過關，不能只看總量。過關後還回來的是「拿著」的量，不是「最多」。",
                  ["os/Banker's algorithm", "os/safe state", "os/process", "!Available|可用=現在沒人拿著、可以發出去的量", "!Allocation|拿著=這個行程已經拿到的量", "!Max|最多=這個行程事先說好最多會用到的量", "!Need|還要=最多還可能再要的量，等於 Max 減 Allocation"],
                  "作業系統・死結避免")


def _states(w):
    ring = lambda cx, cy: (tile(cx - 52, cy - 17, 36, 34, "P1") + tile(cx + 16, cy - 17, 36, 34, "P2")
                           + line([(cx - 16, cy - 7), (cx + 15, cy - 7)], True) + line([(cx + 16, cy + 8), (cx - 15, cy + 8)], True))

    def chain(cx, cy):
        return "".join(tile(cx - 76 + i * 58, cy - 17, 36, 34, f"P{i + 1}") + (line([(cx - 40 + i * 58, cy), (cx - 19 + i * 58, cy)]) if i < 2 else "") for i in range(3))

    if w > 400:
        gap = 176 if w > 700 else 116
        safe, rest = (264, w - 264 - gap) if w > 700 else (188, w - 188 - gap)
        u, dead = safe + gap, 200 if w > 700 else 136
        body = box(1, 1, safe - 2, 198, "good", 12) + text(safe / 2, 32, "安全", "o t20") + chain(safe / 2, 82) + rows(safe / 2, 146, ("排得出一個順序", "大家都做得完 ✓"), ("b", "m t13"))
        body += box(u, 1, rest - 1, 198, "band", 12) + box(u, 1, rest - 1, 198, "ghost", 12) + '<rect fill="none" stroke="#8a867b" stroke-width="1.6" ' + f'x="{u:g}" y="1" width="{rest - 1:g}" height="198" rx="12"/>'
        x = w - dead - 14
        body += box(x, 48, dead, 138, "hot", 10) + text(x + dead / 2, 76, "死結", "c t20") + ring(x + dead / 2, 114) + text(x + dead / 2, 164, "已經互相等 ✗", "c t13")
        body += text(u + 16, 32, "不安全", "b t20", "start")
        side = (u + 16, x - 14)
        body += rows(side[0], 78, ("排不出保證", "做得完的順序") if w < 700 else ("排不出保證做得完的順序", "但還沒有人卡死"), ("b", "m t13") if w > 700 else ("b t13", "b t13"), "start")
        body += line([(side[0], 128), (x - 1, 128)]) + rows(side[0], 156, ("再繼續要，", "就可能死結") if w < 700 else ("大家再繼續要，就可能走到這", ), ("m t13", "m t13"), "start")
        middle = safe + gap / 2
        body += line([(safe - 1, 66), (u - 1, 66)], True) + rows(middle, 38, ("再多給一份",), ("c",)) + rows(middle, 90, ("銀行家演算法", "在這裡擋下"), ("c t13", "c t13"))
        body += line([(u, 146), (safe, 146)]) + text(middle, 168, "有人提早歸還", "m t13")
        return svg(w, 200, "狀態分成安全與不安全，死結只是不安全裡的一塊", body)
    body = box(1, 1, w - 2, 122, "good", 12) + text(16, 32, "安全", "o t20", "start") + chain(w / 2, 58) + text(w / 2, 104, "排得出順序，大家都做得完 ✓", "b t13")
    body += line([(62, 122), (62, 189)], True) + rows(72, 156, ("再多給一份", "銀行家在此擋下"), ("c t13", "c t13"), "start")
    body += line([(222, 190), (222, 124)]) + rows(232, 156, ("有人", "提早歸還"), ("m t13", "m t13"), "start")
    body += box(1, 190, w - 2, 262, "band", 12) + f'<rect fill="none" stroke="#8a867b" stroke-width="1.6" x="1" y="190" width="{w - 2}" height="262" rx="12"/>'
    body += text(16, 221, "不安全", "b t20", "start") + text(16, 246, "排不出保證做得完的順序，但還沒人卡死", "m t13", "start")
    body += line([(62, 258), (62, 303)]) + text(72, 286, "大家再繼續要，就可能走到這", "m t13", "start")
    body += box(16, 304, w - 32, 134, "hot", 10) + text(w / 2, 332, "死結", "c t20") + ring(w / 2, 370) + text(w / 2, 420, "已經互相等 ✗", "c t13")
    return svg(w, 454, "狀態分成安全與不安全，死結只是不安全裡的一塊", body)


def state_sets():
    return figure("不安全還不是死結：<b>死結只是不安全裡的一塊</b>", by_width(_states(960), _states(610), _states(338)),
                  "事先登記的是「最多會用多少」，行程不一定真的要滿，所以不安全只代表可能死結。看到不安全就答「已經死結」會錯。",
                  ["os/safe state", "!不安全狀態|unsafe state=找不到順序能保證所有行程都做完", "os/deadlock", "os/Banker's algorithm", "os/deadlock avoidance"], "作業系統・死結避免")


# ---- 4 位址轉換 ----
def _address(w):
    """頁號查表換成頁框號，偏移照抄。"""
    page, offset, frame, physical = translated()
    phone = w < 400
    a, b = (92, 98) if phone else (176, 176) if w < 700 else (270, 230)
    mid = (w - b) / 2
    last = w - a
    body = ""
    for x, name, value in ((0, "邏輯位址", LOGICAL), (last, "實體位址", physical)):
        body += (text(x, 17, name, "m t13", "start") + text(x, 39, value, "b t20", "start")) if phone else text(x, 42, name, "m", "start") + text(x + 64, 43, value, "b t20", "start")
    top, tall = (49, 64) if phone else (58, 46)
    body += tile(1, top, a - 2, tall, (f"頁 {page}", f"{LOGICAL}÷{PAGE}", "的商") if phone else (f"頁 {page}", f"{LOGICAL}÷{PAGE} 的商"), "hot") + tile(1, 122, a - 2, 46, (f"偏移 {offset}", "餘數"))
    body += tile(last + 1, top, a - 2, tall, (f"頁框 {frame}", f"{frame}×{PAGE}" if phone else f"{frame}×{PAGE}＝{frame * PAGE}"), "hot")
    body += tile(last + 1, 122, a - 2, 46, (f"偏移 {offset}", f"＋{offset}" if phone else f"{frame * PAGE}＋{offset}＝{physical}"))
    body += text(mid + b / 2, 15, "分頁表", "b")
    for i, (p, f) in enumerate(FRAMES.items()):
        here = p == page
        body += box(mid, 21 + i * 24, b, 24, "box", 0)
        body += text(mid + b / 2, 38 + i * 24, f"頁 {p} → 頁框 {f}", "c t13" if here else "m t13")
    body += f'<rect fill="none" stroke="#d97757" stroke-width="2.8" x="{mid:g}" y="{21 + page * 24}" width="{b}" height="24"/>'
    body += line([(a - 1, 81), (mid - 2, 81)], True) + line([(mid + b + 1, 81), (last, 81)], True)
    body += line([(a - 1, 145), (last, 145)]) + plate(w / 2, 150, "偏移不變，照抄", "m t13", "middle")
    return svg(w, 172, f"邏輯位址 {LOGICAL} 換成實體位址 {physical}", body)


def _routes():
    _, _, frame, _ = translated()
    tlb, table, data = "查 TLB", "讀分頁表", "讀資料"
    return ((("TLB 命中", "最快"), ((tlb, f"有：頁框 {frame}", "box"), None, None, (data, f"頁框 {frame}", "dark")), 1, ""),
            (("TLB 失誤", "頁在記憶體"), ((tlb, "沒有", "box"), (table, f"有效：頁框 {frame}", "dark"), None, (data, f"頁框 {frame}", "dark")), 2, ""),
            (("缺頁", "頁不在記憶體"), ((tlb, "沒有", "box"), (table, "無效", "dark"), ("核心補頁", "從磁碟搬來", "hot"), ("重做指令", "回到起點", "wait")), 1, "補頁後重做"))


def _roads(w):
    left, right = (108, 116) if w > 700 else (86, 72)
    z = (w - left - right) / 4
    size = z - (38 if w > 700 else 18)
    x = lambda i: left + i * z
    body = ""
    for i, (name, note) in enumerate((("TLB", "小快取"), ("分頁表", "在記憶體"), ("磁碟", "很慢"), ("資料", "在記憶體"))):
        body += box(x(i) - 5, 0, size + 10, 262, "band", 9) + rows(x(i) + size / 2, 21, (name, note))
    body += rows(w, 21, ("讀記憶體",), ("b t13",), "end")
    for row, ((name, note), stops, total, unit) in enumerate(_routes()):
        y = 50 + row * 72
        body += rows(0, y + 26, (name, note), ("b", "m t13"), "start")
        have = [i for i, s in enumerate(stops) if s]
        for a, b in zip(have, have[1:]):
            body += line([(x(a) + size, y + 26), (x(b) - 1, y + 26)], b == 2)
        for i in have:
            first, second, cls = stops[i]
            body += tile(x(i), y, size, 52, (first, second), cls)
        body += text(w, y + 26, f"先 {total} 次" if unit else f"{total} 次", "b t20", "end") + (text(w, y + 46, unit, "m t13", "end") if unit else "")
    return svg(w, 264, "TLB 命中、TLB 失誤與缺頁三條路", body)


def _roads_down(w):
    z, gap = 98, 6
    body = ""
    for col, ((name, _), stops, total, unit) in enumerate(_routes()):
        x = col * (z + gap)
        body += box(x, 0, z, 316, "band", 9) + text(x + z / 2, 22, name, "c" if name == "缺頁" else "b")
        have = [i for i, s in enumerate(stops) if s]
        for i in have:
            first, second, cls = stops[i]
            body += tile(x + 4, 34 + i * 58, z - 8, 42, (first, second), cls)
        for a, b in zip(have, have[1:]):
            body += line([(x + z / 2, 76 + a * 58), (x + z / 2, 33 + b * 58)], b == 2)
        body += text(x + z / 2, 280, f"先 {total} 次" if unit else f"{total} 次", "b t20") + text(x + z / 2, 302, unit or "讀記憶體", "m t13")
    return svg(w, 318, "TLB 命中、TLB 失誤與缺頁三條路", body)


def translate():
    page, _, frame, _ = translated()
    keys = legend(((swatch("dark"), "讀一次記憶體"), (swatch("box"), "查 TLB，不算讀記憶體"), (KEY_HOT(), "缺頁：硬體發出例外，交給核心")), True)
    return figure("同一個位址有三條路，<b>差在讀幾次記憶體</b>",
                  given(f"每頁 {PAGE} 個位元組，要用的邏輯位址（虛擬位址）是 {LOGICAL}。單層分頁，不計資料快取；缺頁重做時的次數另外算。")
                  + '<div class="stack">' + pane("位址怎麼換", by_width(_address(940), _address(596), _address(306)).replace("#fff\"/>", f"{IVORY}\"/>"), "頁號換掉，偏移不變", no="1")
                  + pane("頁框號從哪裡查到", by_width(_roads(940), _roads(596), _roads_down(306)), f"三種情況都要找頁 {page}", no="2") + "</div>" + keys,
                  "TLB 失誤不等於缺頁。TLB 沒有，只代表最近沒查過；要讀了分頁表，才知道頁在不在記憶體。",
                  ["os/logical address=程式用的位址，也叫虛擬位址 virtual address", "co/physical address", "os/page", "os/frame", "!偏移|offset=在這一頁裡的第幾個位元組，轉換時不變", "os/page table", "os/TLB", "os/page fault", "os/exception", "os/kernel"],
                  "作業系統・計算機組織・位址轉換")


# ---- 5 缺頁處理 ----
def _fault_across():
    """電腦版：由左到右是時間。"""
    page, _, frame, _ = translated()
    w, yp, yk, yd, ym = 960, 8, 96, 192, 280
    body = ""
    for y, h, name in ((yp, 56, "程式"), (yk, 64, "核心"), (yd, 56, "磁碟"), (ym, 56, "記憶體")):
        body += box(0, y - 4, w, h + 8, "band", 9) + text(10, y + h / 2 + 5, name, "b", "start")
    body += tile(76, yp, 104, 56, ("做這道指令", f"要用頁 {page}"), "hot")
    body += tile(206, yp, 98, 56, ("終止程式", "✗ 位址不合法"))
    body += tile(330, yp, 516, 56, ("等待", "CPU 先去跑別的程式"), "wait")
    body += tile(866, yp, 94, 56, ("再做一次", "✓ 同一道"), "hot")
    for x, size, lines in ((196, 108, ("① 檢查位址", "合不合法")), (322, 118, ("② 找空頁框", "滿了先換出一頁")), (648, 112, ("④ 改分頁表", "無效改有效")), (774, 92, ("⑤ 回就緒", "等輪到它"))):
        body += tile(x, yk, size, 64, lines)
    body += tile(322, yd, 118, 56, ("寫回舊頁", "被改過才要"))
    body += tile(462, yd, 174, 56, ("③ 讀進要的頁", "最久，以毫秒計"), "dark")
    body += tile(462, ym, 174, 56, (f"頁框 {frame}", f"放進頁 {page}")) + tile(648, ym, 112, 56, ("分頁表", f"頁 {page} → 頁框 {frame}")) + tile(866, ym, 94, 56, ("讀到資料", f"頁框 {frame}"))
    body += line([(110, yp + 56), (110, yk + 32), (195, yk + 32)], True) + plate(120, yk + 20, "缺頁例外", "c t13", "start", "#f3f0e8")
    body += line([(255, yk), (255, yp + 57)], False, True)
    body += line([(304, yk + 32), (321, yk + 32)]) + line([(381, yk + 64), (381, yd - 1)], False, True)
    body += line([(440, yd + 28), (461, yd + 28)], False, True)
    body += line([(440, yk + 32), (549, yk + 32), (549, yd - 1)]) + line([(549, yd + 56), (549, ym - 1)])
    body += line([(612, yd), (612, yk + 32), (647, yk + 32)])
    body += line([(704, yk + 64), (704, ym - 1)]) + line([(760, yk + 32), (773, yk + 32)])
    body += line([(866, yk + 32), (892, yk + 32), (892, yp + 57)]) + line([(932, yp + 56), (932, ym - 1)])
    return svg(w, ym + 60, "缺頁處理的五個步驟，由左到右", body)


def _fault_down(w):
    """手機與中等寬度：由上到下是時間。"""
    page, _, frame, _ = translated()
    phone = w < 400
    size = 72 if phone else 132
    at = {n: size / 2 + i * (w - size) / 3 for i, n in enumerate(("程式", "核心", "磁碟", "記憶體"))}
    body = "".join(box(x - size / 2, 0, size, 534, "band", 9) + text(x, 20, n, "b") for n, x in at.items())

    def put(lane, y, h, lines, cls="box"):
        return tile(at[lane] - size / 2 + 2, y, size - 4, h, lines, cls)

    half = size / 2 - 2
    edge = lambda lane, side: at[lane] + side * half
    body += put("程式", 32, 56, ("做指令", f"要用頁 {page}"), "hot")
    body += put("程式", 142, 50, ("終止程式", "✗ 不合法"))
    body += put("程式", 206, 198, ("等待", "CPU 去", "跑別人") if phone else ("等待", "CPU 先去跑別人"), "wait")
    body += put("程式", 470, 58, ("再做一次", "✓ 同一道"), "hot")
    body += put("核心", 104, 60, ("① 檢查", "位址合法嗎")) + put("核心", 184, 60, ("② 找頁框", "滿了就換出"))
    body += put("核心", 344, 56, ("④ 改表", "無效改有效")) + put("核心", 416, 40, "⑤ 回就緒")
    body += put("磁碟", 184, 60, ("寫回舊頁", "被改過才要")) + put("磁碟", 262, 64, ("③ 讀進來", "以毫秒計"), "dark")
    body += put("記憶體", 262, 64, (f"頁框 {frame}", f"放進頁 {page}")) + put("記憶體", 344, 56, ("分頁表", f"頁{page}→框{frame}" if phone else f"頁 {page} → 頁框 {frame}")) + put("記憶體", 470, 58, ("讀到資料", f"頁框 {frame}"))
    k = at["核心"]
    body += line([(edge("程式", 1), 60), (k, 60), (k, 103)], True) + plate(k + 8, 80, "缺頁例外", "c t13", "start")
    body += line([(edge("核心", -1), 156), (edge("程式", 1) + 1, 156)], False, True)
    body += line([(k, 164), (k, 183)]) + line([(edge("核心", 1), 214), (edge("磁碟", -1) - 1, 214)], False, True)
    body += line([(at["磁碟"], 244), (at["磁碟"], 261)], False, True)
    body += line([(k, 244), (k, 294), (edge("磁碟", -1) - 1, 294)]) + line([(edge("磁碟", 1), 294), (edge("記憶體", -1) - 1, 294)])
    body += line([(at["磁碟"], 326), (at["磁碟"], 358), (edge("核心", 1) + 1, 358)])
    body += line([(edge("核心", 1), 386), (edge("記憶體", -1) - 1, 386)]) + line([(k, 400), (k, 415)])
    body += line([(k, 456), (k, 484), (edge("程式", 1) + 1, 484)]) + line([(edge("程式", 1), 512), (edge("記憶體", -1) - 1, 512)])
    return svg(w, 536, "缺頁處理的五個步驟，由上到下", body)


def fault_flow():
    keys = legend(((KEY_HOT(), "例外：這道指令做不下去，硬體轉進核心"), (KEY_DASH(), "有條件才走"), (swatch("wait"), "程式停在這裡等"), (swatch("dark"), "最花時間的磁碟動作")), True)
    return figure("缺頁不是程式錯了：補好頁，<b>同一道指令再做一次</b>",
                  given("要的頁不在記憶體，分頁表那一筆寫著「無效」；頁的內容在磁碟上。") + by_width(_fault_across(), _fault_down(610), _fault_down(338)) + keys,
                  "「無效」有兩種意思：位址不合法，或頁還沒載入，所以第一步要先檢查。例外 exception，有的課本也叫陷阱 trap。",
                  ["os/page fault", "os/exception", "os/page table", "os/page", "os/frame", "os/dirty bit=這頁載入後有沒有被改過；改過的換出去前要先寫回磁碟", "os/ready", "os/kernel", "os/trap=程式用指令主動進入核心；有的課本把例外也叫 trap"],
                  "作業系統・缺頁處理")


# ---- 6 頁面置換 ----
FIRST = "FIFO", "LRU", "OPT"
REF_GIVEN = f"依序用到 {' '.join(map(str, REFS))}"


def _stays(log, frames):
    """每個頁框裡，哪一頁從第幾次待到第幾次：[(頁框, 頁, 起, 迄)]。"""
    out = []
    for k in range(frames):
        start = None
        for i, step in enumerate(log):
            if step["slots"][k] and (i == 0 or log[i - 1]["slots"][k] != step["slots"][k]):
                start = i
            if step["slots"][k] and (i + 1 == len(log) or log[i + 1]["slots"][k] != step["slots"][k]):
                out.append((k, step["slots"][k], start, i + 1))
    return out


def _residency(w, policy, frames, focus):
    log, left = replace(policy, frames), 0 if w < 400 else 62
    z, h = (w - left) / len(log), 28
    x = lambda i: left + i * z
    body = "" if w < 400 else text(0, 16, "用到", "m t13", "start") + "".join(text(0, 48 + k * 33, f"頁框 {k + 1}", "m t13", "start") for k in range(frames))
    body += "".join(text(x(i) + z / 2, 16, step["page"], "b") for i, step in enumerate(log))
    for k in range(frames):
        body += box(x(0) + 1, 28 + k * 33, w - left - 2, h, "ghost", 5)
    for k, page, start, end in _stays(log, frames):
        y = 28 + k * 33
        body += box(x(start) + 1, y, (end - start) * z - 2, h, "p2", 5)
        hot = policy == "LRU" and start == focus
        body += box(x(start) + 1, y, z - 2, h, "hot" if hot else "dark", 5) + text(x(start) + z / 2, y + 19, page, "c" if hot else "w")
        for i in range(start + 1, end):
            if log[i]["hit"] and log[i]["page"] == page:
                body += box(x(i) + 2, y + 1, z - 4, h - 2, "good", 5) + text(x(i) + z / 2, y + 19, "✓", "o")
    return svg(w, 28 + frames * 33, f"{policy}：每一頁在頁框裡待多久", body)


def replacement():
    fifo, lru = replace("FIFO", 3), replace("LRU", 3)
    focus = next(i for i, (a, b) in enumerate(zip(fifo, lru)) if a["hit"] and not b["hit"])
    page = REFS[focus]
    gone = max(i for i in range(focus) if lru[i]["victim"] == page)
    count = {p: faults(p, 3) for p in FIRST}
    notes = {"FIFO": "換最早進來的", "LRU": "換最久沒用的", "OPT": "換最晚才會再用的"}
    says = {"FIFO": f"第 {focus + 1} 次要用 {page}，它還在 ✓", "LRU": f"第 {gone + 1} 次把 {page} 換掉了，第 {focus + 1} 次又要用，再缺一次 ✗", "OPT": "先看過後面會用到誰，才決定換誰"}
    panes = "".join(pane(p, by_width(*(_residency(w, p, 3, focus) for w in (940, 596, 306))), notes[p], count[p], "次缺頁", "ok" if count[p] == min(count.values()) else "", says[p]) for p in FIRST)
    keys = legend(((swatch("dark"), "缺頁，載入"), (swatch("p2"), "留在頁框裡"), (svg(34, 18, "", box(1, 1, 32, 16, "good", 4) + text(17, 14, "✓", "o t13")), "命中")))
    return figure(f"OPT 只缺 {count['OPT']} 次；<b>LRU 這次反而輸給 FIFO</b>", given(f"{REF_GIVEN}；3 個頁框，一開始是空的。OPT 有好幾頁都不會再用到時，換先進來的那頁。") + keys + f'<div class="stack">{panes}</div>',
                  "LRU 不保證贏 FIFO，要看參考串。OPT 要預知未來，實際做不到，只拿來當比較的標準。",
                  ["os/page replacement", "os/page fault", "os/page", "os/frame", "os/reference string", "!FIFO|先進先出=first-in, first-out；換掉最早載入的那一頁", "os/LRU", "os/OPT"], "作業系統・頁面置換")


def _queue(w, policy, step):
    """上排是用之前、下排是用之後；最左邊下一個被換。"""
    left, right = 50, 26
    size = (w - left - right) / 3
    x = lambda i: left + i * size + 4
    s, ya, yb = size - 8, 48, 152
    before, after, page, hit = step["before"], step["after"], step["page"], step["hit"]
    body = text(x(0), 14, "先換掉", "m t13", "start") + line([(x(0) + 46, 9), (x(2) + s - 46, 9)]) + text(x(2) + s, 14, "後換掉", "m t13", "end")
    body += text(0, ya + 27, "之前", "m t13", "start") + text(0, yb + 27, "之後", "m t13", "start")
    for i, p in enumerate(before):
        out = p == step["victim"]
        body += tile(x(i), ya, s, 44, (str(p), "✗ 換掉") if out else (str(p), "✓ 命中") if hit and p == page else str(p), "hot" if out else "good" if hit and p == page else "box")
        if p not in after:
            continue
        j = after.index(p)
        if j <= i:
            shift = 10 if j < i else 0
            bend = [(x(i) + s / 2 - shift, ya + 44), (x(i) + s / 2 - shift, 122), (x(j) + s / 2 + shift, 122), (x(j) + s / 2 + shift, yb - 1)]
            body += line(bend if j < i else [bend[0], bend[-1]])
        else:
            body += line([(x(i) + s / 2, ya), (x(i) + s / 2, 30), (w - 8, 30), (w - 8, yb + 22), (x(j) + s + 1, yb + 22)], True)
    for i, p in enumerate(after):
        new = p == page
        body += tile(x(i), yb, s, 44, (str(p), "剛載入") if new and not hit else str(p), "box" if not new else "good" if hit else "dark")
    return svg(w, 200, f"{policy}：{before} 變成 {after}", body)


def _refs(w, now):
    z = w / len(REFS)
    return svg(w, 48, f"參考串，現在是第 {now + 1} 次", "".join(
        (box(i * z + 1.5, 2, z - 3, 26, "hot" if i == now else "p2" if i < now else "box", 5) + text(i * z + z / 2, 20, p, "c" if i == now else "m" if i < now else "b")) for i, p in enumerate(REFS))
        + text(min(max(now * z + z / 2, 30), w - 30), 45, f"第 {now + 1} 次", "c t13"))


def replacement_steps():
    fifo, lru, frames = replace("FIFO", 3), replace("LRU", 3), []
    says = {
        7: "第 8 次用到 1，兩邊都命中。FIFO 的 1 留在最前面；LRU 把 1 移到最後。",
        8: "第 9 次用到 2，又都命中。FIFO 還是 1 最先被換；LRU 變成 5 最先被換。",
        9: "第 10 次用到 3，兩邊都缺頁。FIFO 換掉 1，LRU 換掉 5，從這裡開始內容不同。",
        10: "第 11 次用到 4，兩邊都缺頁，各自換掉排在最前面的那頁。",
        11: "第 12 次用到 5。FIFO 還留著 5，命中；LRU 第 10 次就把 5 換掉了，缺頁。",
    }
    for i, say in says.items():
        panes = ""
        for policy, log, note in (("FIFO", fifo, "照載入的先後排"), ("LRU", lru, "照最後一次用到的先後排")):
            panes += pane(policy, by_width(*(_queue(w, policy, log[i]) for w in (446, 300, 306))), note, "命中 ✓" if log[i]["hit"] else "缺頁 ✗", tone="ok" if log[i]["hit"] else "")
        frames.append((say, by_width(*(_refs(w, i) for w in (960, 620, 338))) + f'<div class="grid two" style="margin-top:.5rem">{panes}</div>'))
    return figure("命中的時候，<b>FIFO 不重排，LRU 把它移到最後</b>", given(f"{REF_GIVEN}；3 個頁框，一開始是空的。前 {min(says)} 次兩種完全一樣，從第 {min(says) + 1} 次看起。") + trace(frames),
                  "畫的是「誰先被換掉」的順序，不是頁框的位置；頁載入後不會在頁框之間搬來搬去。",
                  ["!FIFO|先進先出=first-in, first-out；換掉最早載入的那一頁", "os/LRU", "os/page fault", "!命中|hit=要用的頁已經在頁框裡", "os/page", "os/reference string"], "作業系統・頁面置換")


def _belady_turn():
    """FIFO 4 個頁框，填滿後第一次缺頁的前一次是第幾次（從 1 起算）。"""
    log = replace("FIFO", 4)
    return next(i for i in range(4, len(log)) if not log[i]["hit"])


def _more_frames(w, policy):
    left = 44
    z, h = (w - left) / len(REFS), 28
    body = text(0, 16, "用到", "m t13", "start") + "".join(text(left + (i + .5) * z, 16, p, "b") for i, p in enumerate(REFS))
    logs = {n: replace(policy, n) for n in (3, 4)}
    for row, (n, log) in enumerate(logs.items()):
        y = 26 + row * 34
        body += text(0, y + 19, f"{n} 框", "b", "start")
        for i, step in enumerate(log):
            body += box(left + i * z + 1, y, z - 2, h, "good" if step["hit"] else "dark", 4) + text(left + (i + .5) * z, y + 19, "✓" if step["hit"] else "✗", "o" if step["hit"] else "w")
    misses = [not s["hit"] for s in logs[4]]
    tail = misses[::-1].index(False)      # 最後連續缺頁幾次
    if policy == "FIFO":
        a, b = left + (len(REFS) - tail) * z + 2, w - 2
        body += f'<path class="e hotln" d="M{a:g} 92v7H{b:g}v-7"/>' + text((a + b) / 2, 118, f"4 個頁框反而連缺 {tail} 次", "c t13")
    # 出事那次前後，頁框裡有誰；最左邊下一個被換
    turn = _belady_turn()
    body += text(0, 146, f"第 {turn}～{turn + 2} 次做完，頁框裡有誰（最左邊先換掉）", "m t13", "start")
    third = (w - left) / 3
    cell = min(30, (third - 8) / 4)
    for c, i in enumerate(range(turn - 1, turn + 2)):
        x = left + c * third
        body += text(x + 1, 168, f"第 {i + 1} 次用 {REFS[i]}", "b t13", "start")
        for row, log in enumerate(logs.values()):
            for k, page in enumerate(log[i]["after"]):
                new, gone = page == log[i]["page"], policy == "FIFO" and row == 1 and c == 0 and page == log[i + 1]["victim"]
                cls = "hot" if gone else "box" if not new else "good" if log[i]["hit"] else "dark"
                body += box(x + k * cell + 1, 177 + row * 30, cell - 2, 24, cls, 4) + text(x + (k + .5) * cell, 194 + row * 30, page, "c" if gone else "w" if cls == "dark" else "b")
    body += "".join(text(0, 194 + row * 30, f"{n} 框", "b", "start") for row, n in enumerate(logs))
    few, many = faults(policy, 3), faults(policy, 4)
    body += text(0, 262, "把 ✗ 收在一起比長短", "m t13", "start")
    for row, count in enumerate((few, many)):
        y = 272 + row * 32
        body += text(0, y + 18, f"{3 + row} 框", "b", "start")
        for i in range(max(few, many)):
            extra = row == 1 and i >= few
            if i < count:
                body += box(left + i * z + 1, y, z - 2, 26, "hot" if extra else "dark", 4)
            elif i < (few if row else 0):
                body += f'<rect fill="none" stroke="#8a867b" stroke-width="1.4" stroke-dasharray="4 3" x="{left + i * z + 1:g}" y="{y}" width="{z - 2:g}" height="26" rx="4"/>'
        body += text(left + max(count, few if row else 0) * z + 8, y + 19, f"{count}" if w < 400 else f"{count} 次", "b t16", "start")
    return svg(w, 334, f"{policy}：3 個頁框缺 {few} 次，4 個頁框缺 {many} 次", body)


def belady():
    few, many = faults("FIFO", 3), faults("FIFO", 4)
    diff = lambda p: faults(p, 4) - faults(p, 3)
    panes = "".join(pane(p, by_width(*(_more_frames(w, p) for w in (446, 300, 306))), note, f"{faults(p, 3)} → {faults(p, 4)}", f"{'多' if diff(p) > 0 else '少'}缺 {abs(diff(p))} 次", "" if diff(p) > 0 else "ok") for p, note in (("FIFO", "換最早進來的"), ("LRU", "換最久沒用的")))
    log = replace("FIFO", 4)
    trouble = _belady_turn()
    return figure(f"多給一個頁框，<b>FIFO 反而多缺 {many - few} 次</b>", given(f"{REF_GIVEN}；頁框從空的開始。✓ 命中、✗ 缺頁。") + f'<div class="grid two">{panes}</div>',
                  f"4 個頁框時，第 {trouble + 1} 次載入 {log[trouble]['page']}，趕走的正好是下一個要用的 {log[trouble]['victim']}，後面每次都慢一步。LRU 和 OPT 加頁框，缺頁不會變多。",
                  ["os/Belady's anomaly", "!FIFO|先進先出=first-in, first-out；換掉最早載入的那一頁", "os/LRU", "os/OPT", "os/page fault", "os/frame", "os/reference string"], "作業系統・頁面置換")


# ---- 7 磁碟排程 ----
def _arm(w, policy):
    path, pad, row = arm(policy), 24, 21
    x, y = (lambda c: pad + c * (w - 2 * pad) / LAST), (lambda i: 62 + i * row)
    worst = max(travel(arm(p)) for p in ("FCFS", "SSTF", "SCAN 往大", "SCAN 往小"))
    full = w - 2
    height = 62 + 9 * row + 54
    body = f'<path class="tick" d="M{x(0):g} 24H{x(LAST):g}"/>' + "".join(f'<path class="tick" d="M{x(c):g} 19v10"/>' for c in (0, LAST, *QUEUE))
    body += text(x(0), 14, 0, "m t13") + text(x(LAST), 14, LAST, "m t13") + text(w / 2, 14, "磁柱編號", "m t13")
    turn = path.index(LAST) if policy == "SCAN 往大" else path.index(0) if policy == "SCAN 往小" else None
    points = [(x(c), y(i)) for i, c in enumerate(path)]
    body += '<path class="e" d="M' + "L".join(f"{a:g} {b:g}" for a, b in points) + '"/>'
    if turn:
        body += f'<path class="e hotln" d="M{points[turn - 1][0]:g} {points[turn - 1][1]:g}L{points[turn][0]:g} {points[turn][1]:g}"/>'
    for i, c in enumerate(path):
        came = 0 if i == 0 else (1 if c > path[i - 1] else -1)
        goes = came if i == len(path) - 1 else (1 if path[i + 1] > c else -1)
        side = came or -goes
        up = 5 if came != goes else -4
        edge = i == turn
        body += f'<circle class="{"p3" if edge else "dark"}" cx="{points[i][0]:g}" cy="{points[i][1]:g}" r="{6 if i == 0 else 4.5}"/>'
        if edge:
            inward = -1 if c == LAST else 1
            body += text(points[i][0] - 10 * inward, points[i][1] + (28 if inward < 0 else 36), f"{c}：走到底", "c t13", "end" if inward < 0 else "start")
        else:
            body += text(points[i][0] + 9 * side, points[i][1] + (5 if i == 0 else up), f"起點 {c}" if i == 0 else c, "b t13" if i == 0 else "m t13", "start" if side > 0 else "end")
    foot = height - 18
    body += text(1, foot - 7, "總路程", "m t13", "start") + box(1, foot, full, 14, "band", 4) + box(1, foot, full * travel(path) / worst, 14, "dark", 4)
    return svg(w, height, f"{policy}：{'、'.join(map(str, path))}，共走 {travel(path)} 個磁柱", body)


def disk_arm():
    info = (("FCFS", "FCFS", "照排隊順序，不管遠近"), ("SSTF", "SSTF", "每次去離磁頭最近的"), ("SCAN 往大", "SCAN，先往大", f"掃到 {LAST} 才回頭"), ("SCAN 往小", "SCAN，先往小", "掃到 0 才回頭"))
    total = {p: travel(arm(p)) for p, _, _ in info}
    panes = "".join(pane(name, by_width(*(_arm(w, p) for w in (446, 300, 306))), note, total[p], "個磁柱", "ok" if total[p] == min(total.values()) else "") for p, name, note in info)
    return figure(f"同樣 {len(QUEUE)} 個請求，磁頭<b>最少走 {min(total.values())}，最多走 {max(total.values())}</b>",
                  given(f"磁柱 0 到 {LAST}，磁頭從 {HEAD} 出發，請求依序是 {'、'.join(map(str, QUEUE))}。由上往下是先後，最下面那條比總路程。") + f'<div class="grid two">{panes}</div>',
                  f"SCAN 走到盡頭那段沒有請求，也要算進去；只走到最後一個請求就折返的是 LOOK。SSTF 和往小的 SCAN 這題剛好都是 {total['SSTF']}，路線並不同。",
                  ["os/disk scheduling", "os/cylinder", "os/FCFS=照請求進來的順序做", "os/SSTF", "os/SCAN", "os/LOOK", "os/seek time", "!磁頭|head=讀寫磁碟的零件，要先移到對的磁柱"], "作業系統・磁碟排程")


# ---- 8 inode ----
def _sheet(x, y, w, h, name, cls="box"):
    """一張索引：左邊有格線。"""
    ink = "#fff" if cls == "dark" else "#8a867b"
    return box(x, y, w, h, cls, 4) + f'<path fill="none" stroke="{ink}" stroke-width="1" opacity=".6" d="M{x + 5:g} {y + 7:g}h5M{x + 5:g} {y + 13:g}h5M{x + 5:g} {y + 19:g}h5M{x + 5:g} {y + 25:g}h5"/>' + text(x + w / 2 + 5, y + h / 2 + 5, name, "w t13" if cls == "dark" else "b t13")


def _pointers(w):
    names = ("直接 12 個", "單層間接", "雙層間接", "三層間接")
    left = 84 if w < 400 else 112
    z = (w - left) / 4
    size = z - (12 if w < 400 else 22)
    body = text(left / 2, 15, "inode", "b")
    body += box(1, 22, left - 2, 4 * 62, "band", 8)
    for (level, first, last), name in zip(inode_ranges(), names):
        y, hot = 26 + level * 62, level == 2
        body += tile(5, y, left - 10, 34, (name.replace(" 12 個", ""),) if w < 400 else (name,), "hot" if hot else "box", 5)
        x = left - 5
        for k in range(level + 1):
            start = left + k * z + (z - size)
            body += line([(x, y + 17), (start - 1, y + 17)], hot)
            body += _sheet(start, y, size, 34, "索引") if k < level else tile(start, y, size, 34, "資料", "good", 5)
            x = start + size
        body += text(left + 8, y + 51, (f"第 {first}–{last} 塊" if level < 3 else f"第 {first} 塊起") + f"：讀 {level + 1} 次", "c t13" if hot else "m t13", "start")
    return svg(w, 274, "inode 直接、單層、雙層、三層間接指標", body)


def _walk(w):
    level, (outer, inner) = locate(300)
    start = inode_ranges()[level][1]
    z = w / 5
    body = tile(1, 1, w - 2, 40, "inode 的雙層間接指標", "hot")

    def sheet(y, slots, pick):
        return "".join(box(i * z + 1, y, z - 1, 34, "dark" if s == pick else "box", 0) + text((i + .5) * z, y + 22, s, "w" if s == pick else "m") for i, s in enumerate(slots))

    a, b = z * .5, z * 2.5
    body += line([(a, 41), (a, 77)], True) + text(a + 14, 65, "第 1 次讀：外層索引", "b t13", "start") + sheet(78, (outer, 1, 2, "…", FANOUT - 1), outer)
    body += line([(a, 112), (a, 132), (b, 132), (b, 171)], True) + text(b + 14, 158, "第 2 次讀：內層", "b t13", "start") + sheet(172, (0, "…", inner, "…", FANOUT - 1), inner)
    body += line([(b, 206), (b, 237)], True) + text(b + 14, 227, "第 3 次讀", "b t13", "start") + tile(b - 62, 238, 124, 34, "第 300 塊的資料", "good")
    return svg(w, 274, f"讀第 300 塊：外層第 {outer} 格、內層第 {inner} 格，共讀 {level + 1} 次", body)


def inode_tree():
    level, (outer, inner) = locate(300)
    rest = 300 - inode_ranges()[level][1]
    return figure("檔案越後面的區塊，<b>要先多讀幾張索引</b>",
                  given(f"區塊 1 KiB、指標 4 個位元組，所以一張索引放 1024÷4＝{FANOUT} 個指標。inode 裡有直接指標 {DIRECT} 個，三種間接指標各 1 個。編號從 0 起算，只有 inode 已在記憶體。")
                  + '<div class="grid two">' + pane("四種指標各管哪些塊", by_width(_pointers(446), _pointers(300), _pointers(306)), "每走一個箭頭，讀一次磁碟", no="1")
                  + pane("例：讀第 300 塊", by_width(_walk(446), _walk(300), _walk(306)), f"300－{DIRECT}－{FANOUT}＝{rest}；{rest}÷{FANOUT}＝{outer} 餘 {inner}", no="2",
                         verdict=f"商 {outer} 是外層第幾格，餘數 {inner} 是內層第幾格。") + "</div>",
                  "要先扣掉前面幾層管的塊數，剩下的才拿去除。直接拿 300 去除會找錯格。",
                  ["os/inode", "os/block", "os/indirect pointer", "!直接指標|direct pointer=直接寫著資料區塊在哪", "!索引|index block=整塊都放指標的區塊，像一張位置清單", "!KiB|二進位千位元組=固定是 1024 個位元組"], "作業系統・檔案系統")


# ---- 9 檔案配置 ----
def _blocks(w, y, blocks, hot, index=None):
    """一列 12 格磁碟。上排是檔案第幾塊，下排是磁碟格號。hot：這次要讀的檔案塊。"""
    z, body = w / 12, ""
    for b in range(12):
        k = blocks.index(b) + 1 if b in blocks else None
        dark = b == index or k in hot
        body += box(b * z + 1, y, z - 2, 44, "dark" if dark else "p2" if k else "ghost", 4)
        body += text((b + .5) * z, y + 38, b, "w t13" if dark else "m t13")
        if k or b == index:
            body += text((b + .5) * z, y + 19, CIRCLED[k - 1] if k else "索", "w" if dark else "b")
    return body


def _way(w, kind):
    z, y = w / 12, 62
    at = lambda b, shift=0: (b + .5) * z + shift
    if kind == "連續":
        target = CONTIGUOUS[WANT - 1]
        body = _blocks(w, y, CONTIGUOUS, (WANT,)) + text(at(CONTIGUOUS[0]), 18, f"起點 {CONTIGUOUS[0]}", "m t13")
        body += line([(at(CONTIGUOUS[0]), 26), (at(CONTIGUOUS[0]), 42), (at(target), 42), (at(target), y - 1)]) + text(at(target, 12), 36, f"{CONTIGUOUS[0]}＋({WANT}−1)＝{target}，直接跳", "b t13", "start")
        return svg(w, 176, f"連續配置：第 {WANT} 塊在 {target}", body)
    if kind == "鏈結":
        body = _blocks(w, y, LINKED, range(1, WANT + 1)) + text(at(LINKED[0], -2), 18, "從這裡開始", "m t13", "end") + line([(at(LINKED[0], 5), 6), (at(LINKED[0], 5), y - 1)])
        for i, (a, b) in enumerate(zip(LINKED, LINKED[1:])):
            above, used = i % 2 == 0, i + 1 < WANT
            edge, level = (y, y - (34 if i == 0 else 16)) if above else (y + 44, y + 44 + (44 if i == 1 else 22))
            body += line([(at(a, -5 if above else 5 if i == 1 else 0), edge), (at(a, -5 if above else 5 if i == 1 else 0), level), (at(b, 5 if i == 1 else 0), level), (at(b, 5 if i == 1 else 0), edge + (-1 if above else 1))], used, not used)
        body += text((at(LINKED[WANT - 1]) + at(LINKED[WANT])) / 2, y + 81, "這次不用讀", "m t13")
        return svg(w, 176, f"鏈結配置：{' → '.join(map(str, LINKED[:WANT]))}", body)
    body = _blocks(w, 2, LINKED, (WANT,), INDEX_BLOCK)
    size, left, top = (w - z * 1.6) / 5, z * 1.6, 112
    body += line([(at(INDEX_BLOCK), 46), (at(INDEX_BLOCK), top + 20), (left, top + 20)])
    for i, b in enumerate(LINKED):
        here = i + 1 == WANT
        body += box(left + i * size, top, size, 42, "hot" if here else "box", 0) + rows(left + (i + .5) * size, top + 21, (CIRCLED[i], f"在 {b}"), ("c", "c t13") if here else ("b", "m t13"))
    slot = left + (WANT - .5) * size
    body += line([(slot, top), (slot, 78), (at(LINKED[WANT - 1]), 78), (at(LINKED[WANT - 1]), 47)])
    body += text(left, 172, f"這就是第 {INDEX_BLOCK} 格的內容", "m t13", "start")
    return svg(w, 176, f"索引配置：先讀第 {INDEX_BLOCK} 格，再讀第 {LINKED[WANT - 1]} 格", body)


def alloc_ways():
    info = (("連續", "排在一起，只記起點和長度", "算一下就知道在哪"), ("鏈結", "每塊寫著下一塊在哪", f"前 {WANT - 1} 塊都得讀，才知道第 {WANT} 塊在哪"), ("索引", "一張清單記下所有位置", "先讀清單，再讀那一塊"))
    make = lambda w: "".join(pane(name + "配置", _way(w, name), note, f"{reads(name, WANT)} 次", tone="ok" if reads(name, WANT) == 1 else "", verdict=say) for name, note, say in info)
    keys = legend(((swatch("dark"), "這次真的讀的格子"), (swatch("p2"), "檔案的其他塊"), (swatch("ghost"), "別人的或空的")))
    return figure(f"要讀檔案的第 {WANT} 塊：<b>鏈結得讀 {reads('鏈結', WANT)} 次</b>，連續 {reads('連續', WANT)} 次就到",
                  given(f"目錄已在記憶體，索引還沒讀進來。圈號是檔案的第幾塊（從 1 起算），下面是磁碟格號。") + keys
                  + by_width(f'<div class="grid three">{make(310)}</div>', f'<div class="stack">{make(596)}</div>', f'<div class="stack">{make(306)}</div>'),
                  "這是隨機讀某一塊的次數；從頭讀到尾時，鏈結不必多繞。連續配置讀得快，但檔案要變長，後面不一定有空位。",
                  ["!連續配置|contiguous allocation=檔案的塊在磁碟上緊緊相鄰", "!鏈結配置|linked allocation=每一塊裡記著下一塊的位置", "os/indexed allocation=用一個索引區塊列出檔案所有區塊的位置", "os/block", "!目錄|directory=記著檔名，以及檔案從哪裡找起"], "作業系統・檔案系統")


STEP = {
    "syscall_return": syscall_return, "resource_graph": resource_graph, "bank_rounds": bank_rounds, "state_sets": state_sets,
    "translate": translate, "fault_flow": fault_flow, "replacement": replacement, "replacement_steps": replacement_steps, "belady": belady,
    "disk_arm": disk_arm, "inode_tree": inode_tree, "alloc_ways": alloc_ways,
}
CARD = {
    "os.intro.structure": syscall_return,
    "os.deadlock.deadlock": lambda: resource_graph() + state_sets(),
    "os.memory.alloc": translate,
    "os.memory.demand_paging": fault_flow,
    "os.memory.replacement": lambda: replacement() + replacement_steps(),
    "os.storage.disk": disk_arm,
    "os.storage.fs": lambda: alloc_ways() + inode_tree(),
}


def selftest():
    need, rounds, stuck = bank()
    assert need == [(2, 1, 0, 3), (1, 0, 0, 1), (0, 2, 0, 0), (4, 1, 0, 2), (2, 1, 1, 3)]
    assert rounds == [((0, 3, 0, 1), [2]), ((3, 4, 2, 2), [1]), ((5, 6, 3, 2), [3]), ((5, 11, 4, 2), [])] and stuck == [0, 4]
    assert [[k for k in range(4) if need[p][k] > rounds[-1][0][k]] for p in stuck] == [[3], [3]]
    assert translated() == (2, 452, 7, 7620)
    assert {(p, n): faults(p, n) for p in ("FIFO", "LRU") for n in (3, 4)} == {("FIFO", 3): 9, ("FIFO", 4): 10, ("LRU", 3): 10, ("LRU", 4): 8}
    assert faults("OPT", 3) == 7
    fifo, lru = replace("FIFO", 3), replace("LRU", 3)
    assert fifo[:7] == lru[:7] and fifo[7]["after"] == (1, 2, 5) and lru[7]["after"] == (2, 5, 1)
    assert [(a["hit"], a["victim"], b["hit"], b["victim"]) for a, b in zip(fifo[7:], lru[7:])] == [
        (True, None, True, None), (True, None, True, None), (False, 1, False, 5), (False, 2, False, 1), (True, None, False, 2)]
    assert [travel(arm(p)) for p in ("FCFS", "SSTF", "SCAN 往小", "SCAN 往大")] == [640, 236, 236, 331]
    assert arm("SSTF") == [53, 65, 67, 37, 14, 98, 122, 124, 183] and arm("SCAN 往小")[1] == 37
    assert all(set(QUEUE) <= set(arm(p)) for p in ("FCFS", "SSTF", "SCAN 往小", "SCAN 往大"))
    assert FANOUT == 256 and [(a, b) for _, a, b in inode_ranges()][:3] == [(0, 11), (12, 267), (268, 65803)]
    assert locate(300) == (2, [0, 32]) and locate(11) == (0, []) and locate(12) == (1, [0]) and locate(267) == (1, [255])
    assert len(set(LINKED)) == len(CONTIGUOUS) == 5 and INDEX_BLOCK not in LINKED and [reads(k, 4) for k in ("連續", "鏈結", "索引")] == [1, 4, 2]
    for name, draw in STEP.items():
        page = draw()
        assert page.startswith("<figure") and "{m}" not in page and "None" not in page, name
    assert all(draw() for draw in CARD.values())


if __name__ == "__main__":
    selftest()
    print("OK")
