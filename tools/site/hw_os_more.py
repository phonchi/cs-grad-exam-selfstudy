"""作業系統的機制圖：系統呼叫、死結、位址轉換、缺頁、置換、磁碟、檔案配置。

圖上的數字都由前半段的計算函式算出；selftest() 核對概念卡、步驟與代表題已有的答案。
版面固定 340 寬，不跟 hw.page_width() 變動。
"""
import hw_figures as hw
from concept_visuals import figure, trace
from hw_figures import ln, node, r, t

W = 340
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩"


def svg(label, height, body):
    return hw.svg(label, height, body, W)


def width(text):
    return sum(12.5 if ord(c) > 0x2000 else 7.2 for c in str(text))


def tag(x, y, text, cls="", anchor="middle"):
    """文字加底色，蓋掉後面的直線。"""
    w = width(text) + 6
    left = {"middle": x - w / 2, "start": x - 3, "end": x - w + 3}[anchor]
    return f'<rect x="{left:g}" y="{y - 12:g}" width="{w:g}" height="16" fill="#fffdf7"/>' + t(x, y, text, cls, anchor)


def dot(x, y, radius=4, color="n"):
    return f'<circle class="h{color}" cx="{x:g}" cy="{y:g}" r="{radius:g}"/>'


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


# ---- 1 系統呼叫 ----
def syscall_return():
    body = r(143, 4, 94, 384, "soft")
    body += t(66, 18, "使用者模式", "b") + t(191, 18, "核心模式", "b") + t(311, 18, "硬體", "b")
    for x, w, name, cls in ((4, 58, "程式 A", "own"), (72, 58, "程式 B", "own"), (148, 86, "核心", "shared"), (286, 50, "裝置", "box")):
        body += node(x, 26, w, 24, name, cls)
    # 程式 A 的一生
    body += r(4, 58, 58, 42, "run") + t(33, 83, "執行", "on")
    body += r(4, 104, 58, 142, "io") + t(33, 164, "等待", "b") + t(33, 181, "等磁碟")
    body += r(4, 250, 58, 90, "ready") + t(33, 290, "就緒", "b") + t(33, 307, "等 CPU")
    body += r(4, 344, 58, 42, "run") + t(33, 369, "繼續", "on")
    # 程式 B
    body += r(72, 146, 58, 92, "run") + t(101, 188, "③", "on") + t(101, 205, "執行", "on")
    body += r(72, 280, 58, 48, "run") + t(101, 308, "執行", "on")
    # 核心
    body += node(148, 78, 86, 76, ("② 叫磁碟讀", "A 改成等待", "換 B 執行"))
    body += node(148, 236, 86, 58, ("⑤ A 改就緒", "先回去跑 B"))
    body += node(148, 326, 86, 50, ("⑦ 輪到 A", "換 A 執行"))
    # 裝置
    body += r(286, 98, 50, 154, "io") + t(311, 164, "磁碟", "b") + t(311, 181, "讀取中")
    body += node(286, 324, 50, 28, "計時器", "io")
    body += ln(((62, 90), (147, 90)), "r") + t(104, 82, "① 陷阱", "red") + t(104, 106, "read()", "code")
    body += ln(((234, 110), (285, 110)), "n") + t(260, 103, "去讀")
    body += ln(((148, 150), (131, 150)), "n")
    body += ln(((286, 244), (235, 244)), "r", True) + t(260, 236, "④ 中斷", "red")
    body += ln(((148, 287), (131, 287)), "n")
    body += ln(((286, 338), (235, 338)), "r", True) + t(260, 330, "⑥ 中斷", "red")
    body += ln(((148, 362), (63, 362)), "n") + t(104, 380, "回使用者模式")
    y = 408
    body += ln(((6, y - 4), (36, y - 4)), "r") + t(42, y, "陷阱：A 自己的指令引起", "", "start")
    body += ln(((6, y + 15), (36, y + 15)), "r", True) + t(42, y + 19, "中斷：裝置發出，打斷正在跑的程式", "", "start")
    body += ln(((6, y + 34), (36, y + 34)), "n") + t(42, y + 38, "核心交代工作，或把 CPU 交給程式", "", "start")
    return figure("呼叫 read() 之後，CPU 先去跑別人", svg("程式 A 呼叫 read 後，核心、程式 B 與裝置的時序", y + 48, body),
                  "由上往下是時間，藍色方塊代表 CPU 正在跑那個程式。磁碟讀完，A 只是回到就緒，還要再等一次才輪到它。"
                  "這裡假設核心處理完磁碟中斷，先讓 B 用完時間片。")


# ---- 2 資源配置圖 ----
def _rag(x0, two):
    p1, r2, p2, r1 = (x0 + 32, 62), (x0 + 126, 62), (x0 + 126, 168), (x0 + 32, 168)
    circle = lambda p, name, cls: f'<circle class="{cls}" cx="{p[0]}" cy="{p[1]}" r="18"/>' + t(p[0], p[1] + 4.5, name, "b")
    body = t(x0 + 79, 18, "R1 有兩個實例" if two else "每種資源都只有一個", "b")
    body += circle(p1, "P1", "own") + circle(p2, "P2", "own")
    body += r(r2[0] - 22, r2[1] - 18, 44, 36) + t(r2[0], r2[1] - 3, "R2", "b") + dot(r2[0], r2[1] + 9)
    body += r(r1[0] - 22, r1[1] - 18, 44, 36) + t(r1[0], r1[1] + 4.5, "R1", "b") + dot(r1[0], r1[1] - 11)
    body += ln(((p1[0] + 18, 62), (r2[0] - 23, 62)), "r", True) + t(x0 + 78, 54, "請求", "red")
    body += ln(((r2[0], r2[1] + 9), (p2[0], p2[1] - 19)), "g") + t(r2[0] - 6, 118, "已分配", "green", "end")
    body += ln(((p2[0] - 18, 168), (r1[0] + 23, 168)), "r", True) + t(x0 + 80, 184, "請求", "red")
    body += ln(((r1[0], r1[1] - 11), (p1[0], p1[1] + 19)), "g") + t(r1[0] + 6, 104, "已分配", "green", "start")
    if two:
        body += dot(r1[0], r1[1] + 12) + ln(((r1[0], r1[1] + 12), (r1[0], 213)), "g") + circle((r1[0], 232), "P3", "shared")
        body += t(x0 + 58, 229, "沒在等別人", "", "start") + t(x0 + 58, 245, "會做完歸還", "", "start")
        notes = (("不一定死結", "green"), ("P3 還一份 R1", ""), ("P2 拿到就能做完", ""))
    else:
        body += t(x0 + 79, 229, "P1 等 P2 放 R2") + t(x0 + 79, 245, "P2 等 P1 放 R1")
        notes = (("一定死結", "red"), ("沒有第二份可拿", ""), ("誰都動不了", ""))
    body += r(x0 + 6, 260, 148, 62, "shared" if two else "warn")
    return body + "".join(t(x0 + 80, 279 + 17 * i, s, c) for i, (s, c) in enumerate(notes))


def resource_graph():
    body = _rag(2, False) + '<path class="grid" d="M170 8V322"/>' + _rag(178, True)
    body += ln(((6, 342), (36, 342)), "r", True) + t(42, 346, "行程 → 資源：請求", "", "start")
    body += ln(((180, 342), (210, 342)), "g") + t(216, 346, "資源 → 行程：已分配", "", "start")
    return figure("兩張圖都有環，只有左邊一定死結", svg("單一實例與多實例的資源配置圖", 356, body),
                  "圓圈是行程，方塊是資源，方塊裡一個點就是一個實例。順著箭頭 P1、R2、P2、R1 會繞回 P1，這就是環。"
                  "右邊能解開，是因為環外的 P3 不等人；P3 若也在等 P1 或 P2 手上的東西，照樣死結。")


# ---- 3 銀行家 ----
def bank_rounds():
    need, rounds, stuck = bank()
    unit, base, body, before = 10, 150, "", None
    for i, (work, able) in enumerate(rounds):
        x0 = 6 + i * 85
        body += t(x0 + 34, 16, "一開始" if i == 0 else f"P{rounds[i - 1][1][0]} 歸還後", "b" if i == 0 else "green")
        want = need[able[0]] if able else tuple(max(need[p][k] for p in stuck) for k in range(4))
        for k, level in enumerate(work):
            x = x0 + 17 * k
            old = before[k] if before else level
            body += r(x, base - 12 * unit, 16, 12 * unit, "none", 0)
            if old:
                body += r(x, base - old * unit, 16, old * unit, "run", 0)
            if level > old:
                body += r(x, base - level * unit, 16, (level - old) * unit, "run2", 0)
            short = want[k] > level
            if short:
                body += r(x, base - want[k] * unit, 16, (want[k] - level) * unit, "warn", 0)
            elif want[k]:
                body += f'<path d="M{x} {base - want[k] * unit}h16" stroke="#f6d58a" stroke-width="3"/>'
            body += t(x + 8, base + 15, "ABCD"[k], "b") + t(x + 8, base + 31, level, "red" if short else "")
        if i < len(rounds) - 1:
            body += ln(((x0 + 70, 92), (x0 + 83, 92)), "n")
        if able:
            body += node(x0 - 4, 190, 76, 40, (f"P{able[0]} 過關", "要 " + ",".join(map(str, want))), "shared")
        else:
            k = next(k for k in range(4) if want[k] > work[k])
            body += node(x0 - 6, 190, 81, 40, ("、".join(f"P{p}" for p in stuck) + " 卡住", f"{'ABCD'[k]} 要 {want[k]} 剩 {work[k]}"), "warn")
        before = work
    y = 250
    for x, cls, text in ((6, "run", "原有的"), (76, "run2", "剛還回來的"), (170, "warn", "還差的")):
        body += r(x, y - 11, 14, 13, cls, 2) + t(x + 19, y, text, "", "start")
    body += '<path d="M242 246h16" stroke="#b98a1d" stroke-width="3"/>' + t(263, y, "這輪要的量", "", "start")
    return figure("可用資源一直變多，最後還是卡在 D", svg("銀行家演算法四輪的可用資源水位", y + 12, body),
                  "每根柱子是一種資源的可用量，下方數字就是可用量（Available）。水位四種都蓋過要的量，那個行程才過關，做完把手上的全部還回來（綠色）。"
                  "A、B、C 再多也沒用，P0 和 P4 都要 3 個 D，只剩 2 個，所以不安全。")


def state_sets():
    body = r(4, 6, 332, 150, "box") + t(16, 25, "系統的所有狀態", "b", "start")
    body += r(14, 36, 122, 110, "shared") + t(75, 72, "安全", "green") + t(75, 96, "排得出一個順序") + t(75, 113, "讓大家都做完")
    body += r(144, 36, 182, 110, "ready") + t(235, 55, "不安全", "b")
    body += r(238, 66, 80, 70, "warn") + t(278, 92, "死結", "red") + t(278, 112, "已經互等")
    body += dot(191, 82, 5, "r") + t(191, 104, "銀行家那題", "b") + t(191, 121, "不算死結")
    return figure("不安全的範圍比死結大", svg("死結是不安全狀態的一部分，安全與不安全互不重疊", 162, body),
                  "死結一定不安全，不安全不一定死結。銀行家那題只列出最多還可能要多少，沒說有人正在等，所以不算死結。")


# ---- 4 位址轉換 ----
def translate():
    page, offset, frame, physical = translated()
    top = t(4, 27, "邏輯位址", "b", "start") + t(4, 43, LOGICAL, "", "start")
    top += node(74, 10, 120, 40, (f"頁號 {page}", f"{LOGICAL}÷{PAGE} 的商"), "own") + node(200, 10, 136, 40, (f"偏移 {offset}", "餘數"), "shared")
    top += ln(((134, 50), (134, 89)), "n") + t(142, 74, "查出頁框號", "blue", "start") + ln(((268, 50), (268, 89)), "g") + t(276, 74, "照抄", "green", "start")
    top += t(4, 107, "實體位址", "b", "start") + t(4, 123, physical, "", "start")
    top += node(74, 90, 120, 40, (f"頁框 {frame}", f"{frame}×{PAGE}＝{frame * PAGE}"), "own") + node(200, 90, 136, 40, (f"偏移 {offset}", f"{frame * PAGE}＋{offset}＝{physical}"), "shared")
    body = t(4, 19, "頁框號從哪查到？三條路", "big", "start")
    data = ("讀資料", f"位址 {physical}")
    columns = (
        (4, 98, "TLB 命中", (("查 TLB", f"有：頁框 {frame}", 0), (*data, 1)), "共 1 次"),
        (110, 98, "TLB 失誤", (("查 TLB", "沒有", 0), ("讀分頁表", f"有效：頁框 {frame}", 1), (*data, 1)), "共 2 次"),
        (216, 102, "缺頁", (("查 TLB", "沒有", 0), ("讀分頁表", "無效：不在", 1), ("核心處理", "從磁碟拿來", 2), ("重做指令", "從頭再查", 0)), "重做前 1 次"),
    )
    for x, w, name, steps, total in columns:
        body += t(x + w / 2, 40, name, "red" if name == "缺頁" else "b")
        for i, (first, second, kind) in enumerate(steps):
            y = 50 + i * 56
            body += r(x, y, w, 40, ("box", "run", "warn")[kind]) + t(x + w / 2, y + 17, first, "on" if kind == 1 else "b") + t(x + w / 2, y + 33, second, "on" if kind == 1 else "")
            if i:
                body += ln(((x + w / 2, y - 16), (x + w / 2, y - 1)), "n")
        body += node(x, 272, w, 40, ("讀記憶體", total), "shared")
        end = 50 + (len(steps) - 1) * 56 + 40
        if end < 260:
            body += f'<path class="grid" stroke-dasharray="3 3" d="M{x + w / 2:g} {end + 3}V270"/>'
    body += ln(((318, 238), (332, 238), (332, 70), (319, 70)), "r")
    body += r(4, 322, 14, 13, "run", 2) + t(23, 333, "＝讀一次記憶體。查 TLB 不算。", "", "start")
    body += t(4, 352, "假設：單層分頁、不計快取；重做的次數另外算。", "", "start")
    return figure("同一個位址有三條路，差在讀幾次記憶體", svg("邏輯位址 2500 換成實體位址 7620", 138, top) + svg("TLB 命中、TLB 失誤與缺頁三條路", 360, body),
                  "先切位址：頁號換成頁框號，偏移不變。TLB 失誤後查分頁表，才知道頁在不在記憶體；不在才是缺頁，要請核心處理。")


# ---- 5 缺頁處理 ----
def fault_flow():
    at = {"CPU": 36, "核心": 125, "磁碟": 214, "記憶體": 303}
    body = "".join(node(x - 32, 4, 64, 24, n, "own" if n in ("CPU", "核心") else "box") + f'<path class="grid" d="M{x} 28V470"/>' for n, x in at.items())

    def go(y, a, b, color="n", dash=False):
        gap = 4 if at[b] > at[a] else -4
        return ln(((at[a], y), (at[b] - gap / 4, y)), color, dash) + dot(at[a], y, 3, color)

    def say(y, number, text, cls="b", x=4):
        badge = f'<circle class="hn" cx="{x + 9}" cy="{y - 4.5}" r="9"/>' + t(x + 9, y, number, "on") if number else ""
        return tag(x + (24 if number else 0), y, text, cls, "start") + badge

    body += say(50, None, "起點：分頁表寫「無效」，CPU 發出陷阱", "red", 6) + go(62, "CPU", "核心", "r")
    body += say(90, 1, "核心檢查位址合不合法") + ln(((125, 108), (149, 108)), "r") + dot(125, 108, 3, "r") + r(150, 97, 184, 22, "warn") + t(242, 112.5, "不合法就報錯，到此為止")
    body += say(140, 2, "找一個空頁框") + go(152, "核心", "記憶體")
    body += tag(28, 176, "沒有空的：先挑一頁換出去，改過就寫回", "", "start") + go(188, "記憶體", "磁碟", "n", True)
    body += say(220, 3, "把要的頁讀進頁框") + go(232, "磁碟", "記憶體")
    body += r(4, 242, 170, 40, "ready") + t(89, 259, "這段最久，用毫秒計", "b") + t(89, 275, "CPU 先去跑別人")
    body += say(312, 4, "改分頁表：填頁框號，改成有效") + go(324, "核心", "記憶體")
    body += say(356, 5, "行程回就緒，輪到它就重做那道指令") + go(368, "核心", "CPU")
    body += go(410, "CPU", "記憶體", "g") + tag(170, 400, "這次查得到頁框，讀到資料", "green")
    body = body.replace("V470", "V424")
    return figure("缺頁不是程式錯了，補好頁再重做一次", svg("缺頁處理的五個步驟", 430, body),
                  "由上往下是時間，箭頭是誰叫誰做事、資料往哪搬。虛線那步只有頁框滿了、換出的頁又被改過時才有。"
                  "最後重做的是原來那道指令，不是跳到下一道。")


# ---- 6 頁面置換 ----
def _strip(y, policy, frames, title, note):
    log, left, size = replace(policy, frames), 46, 24.2
    body = t(4, y + 14, title, "big", "start") + t(W - 4, y + 14, f"缺頁 {faults(policy, frames)} 次", "red", "end")
    body += t(4 + 9 * len(title) + 14, y + 14, note, "", "start")
    body += t(4, y + 34, "用到", "", "start") + t(4, y + 50 + 10 * frames, "頁框", "", "start") + t(4, y + 57 + 20 * frames, "結果", "", "start")
    for i, step in enumerate(log):
        x = left + i * size
        body += t(x + size / 2, y + 34, step["page"], "b")
        for k, page in enumerate(step["slots"]):
            here = page == step["page"]
            body += r(x + 1, y + 41 + 20 * k, size - 2, 19, ("shared" if step["hit"] else "warn") if here else "none", 2)
            if page:
                body += t(x + size / 2, y + 55 + 20 * k, page, ("green" if step["hit"] else "red") if here else "")
        body += t(x + size / 2, y + 57 + 20 * frames, "中" if step["hit"] else "缺", "green" if step["hit"] else "red")
    return body


def replacement():
    parts = (("FIFO", "換最早進來的"), ("LRU", "換最久沒用的"), ("OPT", "換最晚才會再用的"))
    body = "".join(_strip(4 + i * 132, p, 3, p, note) for i, (p, note) in enumerate(parts))
    return figure("同一串頁號，三種換法差在哪一次", svg("參考串在 FIFO、LRU、OPT 三個頁框下的逐次內容", 398, body),
                  "一欄是一次存取，由左往右看。紅格是剛載入的頁（缺頁），綠格是本來就在的頁（命中）。"
                  "三種從空的頁框開始，前 4 次都缺頁；OPT 有好幾頁不會再用到時，這裡換先進來的那頁。")


def _queue(y, policy, step):
    x = lambda i: 92 + i * 56
    before, after, page = step["before"], step["after"], step["page"]
    body = t(4, y + 16, policy, "big", "start") + node(270, y, 66, 24, "命中" if step["hit"] else "缺頁", "shared" if step["hit"] else "warn")
    body += t(x(0) + 22, y + 16, "先換", "b") + ln(((x(1) - 8, y + 12), (x(2) - 4, y + 12)), "m") + t(x(2) + 22, y + 16, "後換", "b")
    body += t(4, y + 48, "用之前", "", "start") + t(4, y + 110, "用之後", "", "start")
    for i, p in enumerate(before):
        out = p == step["victim"]
        body += node(x(i), y + 30, 44, 28, p, "warn" if out else "shared" if step["hit"] and p == page else "box")
        if p in after:
            j = after.index(p)
            moved = step["hit"] and p == page and i != j
            body += ln(((x(i) + 22, y + 58), (x(j) + 22, y + 91)), "g" if moved else "m")
    for i, p in enumerate(after):
        body += node(x(i), y + 92, 44, 28, p, ("shared" if step["hit"] else "warn") if p == page else "box")
    if step["victim"]:
        body += t(270, y + 48, f"換掉 {step['victim']}", "red", "start")
        body += t(270, y + 110, f"{page} 排最後", "", "start")
    elif policy == "LRU" and before != after:
        body += t(270, y + 110, f"{page} 移到最後", "green", "start")
    else:
        body += t(270, y + 110, "順序不變", "", "start")
    return body


def replacement_steps():
    fifo, lru, frames = replace("FIFO", 3), replace("LRU", 3), []
    says = {
        7: "第 8 次用到 1，兩邊都命中。FIFO 的 1 留在最前面；LRU 把 1 移到最後。",
        8: "第 9 次用到 2，又都命中。FIFO 還是 1 最先被換；LRU 變成 5 最先被換。",
        9: "第 10 次用到 3，兩邊都缺頁。FIFO 換掉 1，LRU 換掉 5，從這裡開始內容不同。",
        10: "第 11 次用到 4，兩邊都缺頁，各自換掉排在最前面的那頁。",
        11: "第 12 次用到 5。FIFO 還留著 5，命中；LRU 第 10 次就把 5 換掉了，缺頁。",
    }
    for i, text in says.items():
        body = ""
        for j, page in enumerate(REFS):
            x = 5 + j * 27.6
            body += node(x, 4, 25, 24, page, "frame" if j == i else "soft" if j < i else "none")
        body += _queue(42, "FIFO", fifo[i]) + '<path class="grid" d="M4 176H336"/>' + _queue(188, "LRU", lru[i])
        frames.append((text, svg(text, 314, body)))
    return figure("命中時，FIFO 不動，LRU 會重排", trace(frames),
                  "前 7 次兩種做法完全一樣，所以從第 8 次播起。每一排最左邊就是下一個被換掉的頁，灰線連著同一頁的前後位置。")


def belady():
    body, left, size = "", 66, 19
    for row, (policy, frames) in enumerate((("FIFO", 3), ("FIFO", 4), ("LRU", 3), ("LRU", 4))):
        y = 26 + row * 27 + (8 if row > 1 else 0)
        body += t(4, y + 16, f"{policy} {frames} 框", "b", "start") + t(W - 4, y + 16, f"{faults(policy, frames)} 次", "red", "end")
        for i, step in enumerate(replace(policy, frames)):
            body += r(left + i * size, y, size - 1.5, 23, "shared" if step["hit"] else "warn", 2) + t(left + (i + .5) * size - .7, y + 16.5, "中" if step["hit"] else "缺", "green" if step["hit"] else "red")
    body += t(4, 17, "用到", "", "start") + "".join(t(left + (i + .5) * size - .7, 17, p, "b") for i, p in enumerate(REFS))
    x3, x4, y = 110, 226, lambda n: 278 - (n - 8) * 32
    body += t(4, 178, "缺頁次數", "b", "start")
    for n in (8, 9, 10):
        body += f'<path class="grid" d="M66 {y(n)}H{x4}"/>' + t(58, y(n) + 4.5, n, "", "end")
    for policy, color, cls in (("FIFO", "r", "red"), ("LRU", "g", "green")):
        a, b = y(faults(policy, 3)), y(faults(policy, 4))
        body += ln(((x3, a), (x4, b)), color, arrow=False) + dot(x3, a, 5, color) + dot(x4, b, 5, color)
        body += t(x4 + 12, b + 4.5, f"{policy} {'變多' if b < a else '變少'}", cls, "start")
    body += t(x3, 304, "3 個頁框", "b") + t(x4, 304, "4 個頁框", "b")
    return figure("多給一個頁框，FIFO 反而多缺一次", svg("FIFO 三框九次、四框十次；LRU 三框十次、四框八次", 314, body),
                  "上半是每次存取的結果，下半是總次數。紅線往上就是 Belady 異常。LRU 和 OPT 加頁框不會變差，這題 LRU 從 10 次降到 8 次。")


# ---- 7 磁碟排程 ----
def _arm(policy, title, note):
    path, row = arm(policy), 19
    x, y = (lambda c: 24 + c * 1.42), (lambda i: 72 + i * row)
    body = t(4, 16, title, "big", "start") + t(W - 4, 16, f"共走 {travel(path)}", "blue", "end") + t(4, 34, note, "", "start")
    bottom = y(len(path) - 1) + 8
    body += f'<path class="grid" d="M{x(0):g} 43v8M{x(0):g} 47H{x(LAST):g}M{x(LAST):g} 43v8"/>' + t(x(0) - 5, 51.5, 0, "mute", "end") + t(x(LAST) + 5, 51.5, LAST, "mute", "start")
    body += ln([(x(c), y(i)) for i, c in enumerate(path)], "n", arrow=False)
    for i, c in enumerate(path):
        came = 0 if i == 0 else (1 if c > path[i - 1] else -1)
        goes = came if i == len(path) - 1 else (1 if path[i + 1] > c else -1)
        side = came or -goes
        up = 4 if came != goes else -3
        edge = policy.startswith("SCAN") and c == LAST
        body += dot(x(c), y(i), 4, "r" if edge or i == 0 else "n")
        label = f"起點 {c}" if i == 0 else c
        body += t(x(c) + 8 * side, y(i) + up + (0 if i else 4), label, "red" if edge or i == 0 else "", "start" if side > 0 else "end")
    return svg(f"{title}：{'、'.join(map(str, path))}，共走 {travel(path)} 個磁柱", bottom + 4, body)


def disk_arm():
    body = _arm("FCFS", "FCFS", "照排隊順序，不管遠近") + _arm("SSTF", "SSTF", "每次去離磁頭最近的") + _arm("SCAN 往大", "SCAN", "先往大的方向，掃到 199 才回頭")
    return figure("服務順序不同，磁頭走的距離差很多", body,
                  f"左右是磁柱 0 到 199，往下是先後順序，佇列是 {'、'.join(map(str, QUEUE))}。SCAN 的 199 沒有請求，但要走到底，所以也算距離。"
                  f"SCAN 若先往 0 掃，剛好也是 {travel(arm('SCAN 往小'))}，路線卻和 SSTF 不同；題目要先看方向。")


# ---- 8 inode ----
def inode_tree():
    names, body = ("12 個直接", "單層間接", "雙層間接", "三層間接"), ""
    body += t(48, 16, "inode", "b") + t(222, 16, "箭頭每到一塊，就讀一次磁碟", "")
    for (level, first, last), name in zip(inode_ranges(), names):
        y, hot = 26 + level * 56, level == 2
        body += r(4, y, 88, 48, "own" if hot else "soft", 2) + t(48, y + 29, name, "blue" if hot else "b")
        x = 92
        for k in range(level + 1):
            data = k == level
            body += ln(((x, y + 14), (x + 15, y + 14)), "n" if hot else "m")
            body += node(x + 16, y + 2, 42, 24, "資料" if data else "索引", "shared" if data else "run" if hot else "box", "on" if hot and not data else "")
            x += 58
        span = f"編號 {first}–{last}" if level < 3 else f"編號 {first} 起"
        body += t(108, y + 43, f"{span}：讀 {level + 1} 次", "blue" if hot else "", "start")
    level, (outer, inner) = locate(300)
    start = inode_ranges()[2][1]
    zoom = t(4, 16, "讀編號 300 的區塊", "big", "start")
    zoom += t(4, 36, f"300－{DIRECT}－{FANOUT}＝{300 - start}，{300 - start}÷{FANOUT}＝{outer} 餘 {inner}", "", "start")

    def block(y, title, slots, hot):
        out = t(4, y + 20, title, "b", "start")
        for i, s in enumerate(slots):
            out += r(92 + i * 48, y, 47, 30, "run" if s == hot else "box", 0) + t(115.5 + i * 48, y + 19.5, s, "on" if s == hot else "")
        return out

    zoom += node(92, 48, 112, 28, "inode 雙層間接", "own")
    zoom += ln(((115, 76), (115, 105)), "n") + t(126, 95, "讀第 1 次", "blue", "start") + block(106, "外層索引", (outer, 1, 2, "…", 255), outer)
    zoom += ln(((115, 136), (115, 151), (211, 151), (211, 171)), "n") + t(222, 160, "讀第 2 次", "blue", "start") + block(172, "內層索引", (0, "…", inner, "…", 255), inner)
    zoom += ln(((211, 202), (211, 231)), "n") + t(222, 221, "讀第 3 次", "blue", "start") + node(156, 232, 110, 28, "資料區塊 300", "shared")
    zoom += t(4, 251, "格號從 0 起算", "", "start")
    return figure("編號越後面的區塊，要多讀幾張索引", svg("inode 直接、單層、雙層、三層間接指標", 252, body) + svg("讀編號 300 的區塊走雙層間接，共讀三次", 268, zoom),
                  "區塊 1 KiB、指標 4 位元組，一張索引放得下 256 個指標。假設只有 inode 已在記憶體，讀磁碟次數就是索引層數加 1。"
                  "300 要先扣掉直接的 12 塊和單層的 256 塊，才是雙層裡的第幾塊。")


# ---- 9 檔案配置 ----
def _disk(y, blocks, hot, index=None):
    """一列 12 格磁碟。上排是檔案第幾塊，下排是磁碟格號。hot：這次要讀的檔案塊。"""
    body = ""
    for b in range(12):
        x = 8 + b * 27
        k = blocks.index(b) + 1 if b in blocks else None
        cls = "run3" if b == index else "none" if k is None else "run" if k in hot else "own"
        tone = "on" if b == index or k in hot else ""
        body += r(x, y, 26, 38, cls, 2) + t(x + 13, y + 32, b, tone or ("" if k else "mute"))
        if k or b == index:
            body += t(x + 13, y + 16, CIRCLED[k - 1] if k else "索", tone or "b")
    return body


def alloc_ways():
    x = lambda b, shift=0: 21 + b * 27 + shift
    head = lambda name, how, count: t(4, 16, name, "big", "start") + t(42, 16, how, "", "start") + t(W - 4, 16, f"共讀 {count} 次", "blue", "end")
    target = CONTIGUOUS[WANT - 1]
    one = head("連續", "排在一起，只記起點和長度", reads("連續", WANT)) + _disk(58, CONTIGUOUS, (WANT,))
    one += t(4, 38, f"起點 {CONTIGUOUS[0]}，第 {WANT} 塊在 {CONTIGUOUS[0]}＋{WANT - 1}＝{target}", "b", "start") + ln(((x(target), 30), (x(target), 57)), "n")
    one += t(4, 114, f"先讀 {reads('連續', WANT) - 1} 塊，直接跳到第 {WANT} 塊", "", "start")
    y, two = 58, head("鏈結", "每塊寫著下一塊在哪", reads("鏈結", WANT))
    two += _disk(y, LINKED, range(1, WANT + 1))
    two += t(4, 38, f"起點 {LINKED[0]}", "b", "start")
    for i, (a, b) in enumerate(zip(LINKED, LINKED[1:])):
        above, used = i % 2 == 0, i + 1 < WANT
        edge, level = (y, y - (28 if i == 0 else 14)) if above else (y + 38, y + 38 + (26 if i == 1 else 13))
        two += ln(((x(a), edge), (x(a), level), (x(b), level), (x(b), edge + (-1 if above else 1))), "n" if used else "m", not used)
    two += t(4, 140, f"先讀 {reads('鏈結', WANT) - 1} 塊，再讀第 4 塊：{' → '.join(map(str, LINKED[:WANT]))}", "", "start")
    three = head("索引", "一張清單記下所有位置", reads("索引", WANT)) + _disk(28, LINKED, (WANT,), INDEX_BLOCK)
    three += ln(((x(INDEX_BLOCK), 66), (x(INDEX_BLOCK), 112), (75, 112)), "n") + t(28, 130, "打開", "", "start")
    for i, b in enumerate(LINKED):
        here = i + 1 == WANT
        three += r(76 + i * 44, 96, 43, 34, "run" if here else "box", 0) + t(97.5 + i * 44, 110, CIRCLED[i], "on" if here else "b") + t(97.5 + i * 44, 125, f"在 {b}", "on" if here else "")
    slot = 97.5 + (WANT - 1) * 44
    three += ln(((slot, 96), (slot, 82), (x(LINKED[WANT - 1]), 82), (x(LINKED[WANT - 1]), 67)), "n")
    three += t(4, 150, f"先讀 {reads('索引', WANT) - 1} 塊（索引），就知道第 {WANT} 塊在 {LINKED[WANT - 1]}", "", "start")
    return figure("要讀檔案的第 4 塊，得先讀幾塊？", svg("連續配置", 122, one) + svg("鏈結配置", 148, two) + svg("索引配置", 158, three),
                  "一格是一個磁碟區塊：圈號是檔案的第幾塊（從 1 起算），下面是磁碟格號；深藍色是這次讀到的資料塊。"
                  "假設目錄已在記憶體、索引還沒讀進來。讀第 k 塊，連續 1 次、鏈結 k 次、單層索引 2 次。")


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
