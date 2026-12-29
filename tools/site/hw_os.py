"""作業系統圖解：整科全貌圖、排程、等待時間、有限等待、執行緒、同步、行程。數字由程式算出。"""
from html import escape

import hw_figures as hw
from concept_visuals import figure, trace
from hw_figures import average, cells, fork_lanes, frac, gantt, interleave, legend, ln, node, r, schedule, state_lanes, stats, svg, t

JOBS = [("P1", 0, 5), ("P2", 1, 3), ("P3", 2, 1)]
ARRIVE = [(n, a) for n, a, _ in JOBS]

# ---- 整科全貌圖：一支程式活著的一天 ----
# (哪一層, 標題, 小字, 連到的步驟, 進到這一格的箭頭文字, 箭頭顏色)
STORY = (
    ("user", "fork()", "生出子行程", "proc", "", ""),
    ("kernel", "排隊", "進就緒佇列", "proc", "系統呼叫", "r"),
    ("hw", "上 CPU", "排程器選中它", "sched", "分派", "n"),
    ("kernel", "換人", "時間片用完", "sched", "計時中斷", "r"),
    ("user", "搶 count", "執行緒要上鎖", "sync", "又輪到它", "n"),
    ("hw", "查分頁表", "虛擬換成實體", "page", "讀寫變數", "m"),
    ("kernel", "缺頁", "去磁碟拿頁", "fault", "缺頁陷阱", "r"),
    ("user", "read()", "接著要讀檔", "file", "補頁重做", "n"),
    ("kernel", "去等待", "先讓別人跑", "boot", "系統呼叫", "r"),
    ("hw", "磁碟讀檔", "要好幾毫秒", "file", "交代磁碟", "n"),
    ("kernel", "回就緒", "再排一次隊", "boot", "磁碟中斷", "r"),
)
BANDS = (("user", "你的程式", "使用者模式"), ("kernel", "作業系統核心", "核心模式"), ("hw", "硬體", "CPU、記憶體"))
BAND_CLASS = {"user": "shared", "kernel": "warn", "hw": "own"}


def story_wide():
    col, row, left, top = 92, 96, 64, 8
    cx = lambda i: left + col * i + col / 2
    cy = {b: top + row * i for i, (b, _, _) in enumerate(BANDS)}
    body = ""
    for b, name, mode in BANDS:
        body += r(2, cy[b], left + col * 11 + 2, 66, "soft", 8)
        for i, part in enumerate([name[-2:]] if b == "kernel" else [name[-2:]]):
            body += t(33, cy[b] + 38, part, "big")
    for i, (b, title, sub, step, label, color) in enumerate(STORY):
        x, y = left + col * i + 3, cy[b] + 8
        if i:
            before = cy[STORY[i - 1][0]] + 33
            down = cy[b] > before - 33
            body += ln(((x - 6, before), (cx(i), before), (cx(i), y - 1 if down else y + 51)), color)
            side = y - 19 if down else y + 77
            body += r(cx(i) - 6.3 * len(label) - 1, side - 11, 12.6 * len(label) + 2, 15, "soft", 2).replace('class="soft"', 'fill="#fffdf7"') + t(cx(i), side, label, "red" if color == "r" else "blue" if color == "n" else "mute")
        body += f'<a href="#step-{step}">' + r(x, y, col - 6, 50, BAND_CLASS[b]) + t(cx(i), y + 21, f"{i + 1} {title}", "b") + t(cx(i), y + 39, sub, "mute") + "</a>"
    return svg("一支程式活著的一天，橫向時間軸", top * 2 + row * 3 - 24, body, left + col * 11 + 8)


def story_tall():
    col, row = 112, 62
    x0 = {"user": 2, "kernel": 114, "hw": 226}
    body = ""
    for b, name, mode in BANDS:
        body += r(x0[b], 2, col - 2, 44 + row * 11, "soft", 8) + t(x0[b] + 55, 19, name, "b") + t(x0[b] + 55, 35, mode, "mute")
    for i, (b, title, sub, step, label, color) in enumerate(STORY):
        x, y = x0[b] + 2, 46 + row * i
        mid = x + (col - 6) / 2
        if i:
            prev = x0[STORY[i - 1][0]] + 2 + (col - 6) / 2
            right = mid > prev
            end = x - 1 if right else x + col - 5
            body += ln(((prev, y - row + 41), (prev, y + 21), (end, y + 21)), color)
            tone = "red" if color == "r" else "blue" if color == "n" else "mute"
            body += t(prev + (4 if right else -4), y + 36, label, tone, "start" if right else "end") if abs(mid - prev) < 150 else t((prev + end) / 2, y + 36, label, tone)
        body += f'<a href="#step-{step}">' + r(x, y, col - 6, 41, BAND_CLASS[b]) + t(mid, y + 17, f"{i + 1} {title}", "b") + t(mid, y + 33, sub, "mute") + "</a>"
    return svg("一支程式活著的一天，直向時間軸", 50 + row * 11, body)


def os_map():
    return figure("作業系統全貌：跟著一支程式走一遍",
                  f'<div class="map-wide">{story_wide()}</div><div class="map-tall">{story_tall()}</div>',
                  "作業系統替很多程式分配 CPU、記憶體和磁碟，這裡跟著其中一支走。<b class=\"ink-red\">紅箭頭</b>是進核心：程式主動請求（系統呼叫）、指令出狀況（陷阱）、裝置來通知（中斷）。"
                  "<b class=\"ink-blue\">藍箭頭</b>是核心把事情交出去，灰箭頭是程式自己讀寫記憶體。每一格都能點，會跳到那一步。")


# ---- 排程 ----
def compare_rows():
    rows = []
    for policy in ("FCFS", "SJF", "SRTF", "RR"):
        segs, _ = schedule(JOBS, policy)
        result = stats(JOBS, segs)
        rows.append((policy, segs, (f"等待 {frac(average(result, 'waiting'))}", f"回應 {frac(average(result, 'response'))}")))
    return rows


def sched_compare():
    return figure("同樣三個行程，換一種排法，等待就不同", gantt(compare_rows(), ARRIVE, "四種排程法的甘特圖"),
                  "P1、P2、P3 在時刻 0、1、2 到達，需要 5、3、1 個單位的 CPU，右邊是平均等待和平均回應時間。"
                  "FCFS 讓短的 P3 等最久，這叫護航效應。RR 每次最多做 2 單位；它的平均等待沒有比 FCFS 少，但大家很快就輪到第一次。"
                  "")


def queue_frames(policy):
    segs, events = schedule(JOBS, policy)
    palette = hw.colors([("", segs)])
    end, frames, burst = segs[-1][2], [], {n: b for n, _, b in JOBS}
    left, span = 46, 340 - 46 - 10
    x = lambda v: left + v * span / end
    for i, (clock, name, waiting, remain) in enumerate(events):
        until = events[i + 1][0] if i + 1 < len(events) else end
        body = t(2, 24, "CPU", "b", "start") + t(2, 62, "到達", "mute", "start")
        for n, a in ARRIVE:
            if a <= clock:
                body += t(x(a), 62, f"↑{n}", "mute")
        done = []
        for seg, s, e in segs:   # 只畫到這一格為止
            if s < until:
                e = min(e, until)
                live = e > clock
                body += r(x(s), 6, x(e) - x(s), 28, palette[seg], 2) + (t((x(s) + x(e)) / 2, 24.5, seg, "on"))
                body += f'<rect x="{x(max(s, clock)):g}" y="6" width="{x(e) - x(max(s, clock)):g}" height="28" fill="none" stroke="#e0a100" stroke-width="3.5"/>' if live else ""
        body += r(x(until), 6, x(end) - x(until), 28, "none", 2)
        for v in range(end + 1):
            body += t(x(v), 47, v, "mute")
        body += t(2, 94, "佇列", "b", "start")
        if waiting:
            for j, n in enumerate(waiting):
                body += node(left + j * 100, 76, 92, 28, f"{n} 還要 {remain[n]}", "ready")
        else:
            body += t(left, 94, "沒有人在排", "mute", "start")
        left_after = remain[name] - (until - clock)
        why = f"選 {name} 執行到 {until}，" + (f"還剩 {left_after}。" if left_after else "做完了。")
        others = "、".join(f"{n} 剩 {remain[n]}" for n in waiting)
        if policy == "SRTF":
            reason = f"{name} 剩 {remain[name]} 最短（{others}）。" if waiting else f"只有 {name} 在。"
        else:
            reason = f"{name} 排在最前面。"
        frames.append((f"時刻 {clock}：{reason}{why}", svg(f"{policy} 時刻 {clock}", 110, body)))
    return frames


def sched_srtf():
    return figure("SRTF 逐步看：有人到，就重新比誰剩最短", trace(queue_frames("SRTF")),
                  "金框是這一步執行的區段，佇列是金框開始那一刻還在排隊的人。每次有新行程到達，都要拿「剩餘時間」重比。")


def sched_rr():
    return figure("RR 逐步看：做滿 2 單位還沒完，就回隊尾", trace(queue_frames("RR")),
                  "金框是這一步執行的區段，佇列是金框開始那一刻的排隊順序，由左到右。時刻 2 時 P3 剛到、P1 剛被換下，P3 先入列，P1 排後面。")


def waiting_time():
    segs, _ = schedule(JOBS, "RR")
    mixed = [("A", 0, 5), ("B", 0, 4)]
    second = state_lanes(mixed, [("A", 0, 3), ("B", 3, 7), ("A", 7, 9)], [("A", 3, 5)], "含輸入輸出的等待時間")
    return figure("等待時間＝黃色格子的長度",
                  '<p class="ov-sub">上面的 RR 例子，一個行程一條</p>' + state_lanes(JOBS, segs, label="RR 的等待時間")
                  + '<p class="ov-sub">中途去讀檔的例子（FCFS）</p>' + second,
                  "黃色是「可以跑，但在排隊等 CPU」。還沒到達、正在執行、等 I/O 都不算。"
                  "下面的 A 在 3 到 5 讀檔，不算等待；5 到 7 讀完了卻輪不到，才算 2。")


# ---- 有限等待 ----
BOUNDED = (
    ("tas", "只用 test_and_set 搶鎖", (("P0", "-WWWWWWWWW"), ("P1", "CC-1-2-3-4")), "互斥 ✓　進展 ✓　有限等待 ✗：沒有上限", "red"),
    ("peterson", "Peterson 演算法", (("P0", "-WWCC-----"), ("P1", "-W1WWCC---")), "互斥 ✓　進展 ✓　有限等待 ✓：最多 1 次", "green"),
    ("waiting", "waiting[] 依編號輪流交棒：P1 → P2 → P0", (("P0", "-WWWWCC---"), ("P1", "CCC-WWWCC-"), ("P2", "--W11-----")), "互斥 ✓　進展 ✓　有限等待 ✓：最多 n−1 次", "green"),
    ("strict", "嚴格交替（輪流用 turn）", (("P0", "CC-WWWWWWW"), ("P1", "----------")), "互斥 ✓　進展 ✗：P1 不來，P0 就進不去", "red"),
)


def lane_block(title, rows, verdict, tone):
    return f'<p class="ov-sub">{title}</p>' + cells(rows, ((verdict, tone),), f"{title}：{verdict}")


def bounded_waiting():
    body = "".join(lane_block(title, rows, verdict, tone) for _, title, rows, verdict, tone in BOUNDED)
    key = svg("圖例", 20, legend((("想進，在等", "ready"), ("在臨界區", "run"), ("插隊進去", "warn")), 3))
    return figure("有限等待：P0 舉手之後，別人還能插隊幾次？", key + body,
                  "由左到右是時間。從 P0 登記完開始數（變黃色），圈號是別人又進去的次數。有上限，才叫有限等待（bounded waiting）。第一種做法鎖一放開大家就搶，P0 每次都沒搶到。"
                  "它數的是<strong>次數</strong>，不是時間。"
                  "最後一種沒人插隊，壞在另一個條件：進展（progress）。")


PETERSON = (
    (0, "flag[0] = true", "—", "", "P0 舉手：我想進去。"),
    (1, "flag[1] = true", "—", "", "P1 也舉手。"),
    (1, "turn = 0", "0", "", "P1 客氣一下：讓 P0 先。"),
    (0, "turn = 1", "1", "", "P0 也客氣：讓 P1 先。後寫的蓋掉先寫的，turn 變成 1。"),
    (0, "等：輪到 P1", "1", "wait", "P0 檢查：對方舉手，而且 turn 是對方，所以等。"),
    (1, "進臨界區 ①", "1", "cs", "P1 檢查：turn 不是對方，進去。這是第 1 次插隊。"),
    (1, "flag[1] = false", "1", "", "P1 離開，放下手。"),
    (1, "又舉手，turn = 0", "0", "", "P1 馬上又想進：先舉手，再寫 turn = 0。讓對方先，是進去前一定要寫的。"),
    (1, "等：輪到 P0", "0", "wait", "這次換 P1 被自己寫的 turn 擋住。"),
    (0, "進臨界區", "0", "cs", "P0 進去了。前面總共只被插隊 1 次。"),
)


def peterson():
    steps = [(who, text, turn, style) for who, text, turn, style, _ in PETERSON]
    frames = [(f"{note}", interleave(("P0", "P1"), steps, "turn", f"Peterson 第 {i} 步", shown=i)) for i, (*_, note) in enumerate(PETERSON, 1)]
    return figure("Peterson 為什麼最多只會被插隊一次", trace(frames),
                  "兩邊都要先寫「讓對方先」。想插第二次隊的人，會先把 turn 讓出去，於是擋住自己。次數從 P0 寫完 flag 和 turn 開始數。虛線框是還沒做的步驟。")


# ---- 同步 ----
RACE = ((0, "讀到 5", "5", "", "A 把 count 讀進自己的暫存器。"), (1, "讀到 5", "5", "", "A 還沒寫回就換 B，B 也讀到 5。"),
        (0, "加一變 6", "5", "", "A 在自己的暫存器裡加一，記憶體還是 5。"), (0, "寫回 6", "6", "", "A 寫回，count 變成 6。"),
        (1, "加一變 6", "6", "", "B 拿的是舊的 5，加一也是 6。"), (1, "寫回 6", "6", "bad", "B 寫回 6，蓋掉 A 的結果。加了兩次，只多 1。"))


def race():
    steps = [(who, text, value, style) for who, text, value, style, _ in RACE]
    return figure("count++ 兩次，為什麼只多 1？", interleave(("執行緒 A", "執行緒 B"), steps, "count", "count++ 的交錯執行"),
                  "由上往下是時間。<code>count++</code> 其實是讀、加、寫三步，B 在 A 寫回之前就讀了舊值。把三步包進同一把鎖，兩邊就不會交錯。")


def bounded_buffer():
    body = node(2, 62, 72, 46, ("生產者", "producer"), "own") + node(266, 62, 72, 46, ("消費者", "consumer"), "own")
    body += r(108, 58, 124, 54, "soft") + t(170, 50, "緩衝區，共 N 格", "b")
    for i in range(4):
        body += node(114 + i * 29, 66, 26, 38, "滿" if i < 2 else "空", "shared" if i < 2 else "idle")
    body += ln(((76, 85), (106, 85)), "g") + ln(((234, 85), (264, 85)), "g") + t(91, 79, "放") + t(249, 79, "拿")
    body += node(98, 2, 144, 26, "full＝有幾件可拿", "shared") + node(98, 142, 144, 26, "empty＝有幾格空著", "ready")
    body += ln(((38, 60), (38, 15), (96, 15)), "g") + t(4, 40, "放完", "", "start") + t(44, 40, "＋1", "green", "start")
    body += ln(((244, 15), (302, 15), (302, 60)), "n") + t(296, 40, "先等", "", "end") + t(308, 40, "−1", "blue", "start")
    body += ln(((96, 155), (38, 155), (38, 110)), "n") + t(4, 134, "先等", "", "start") + t(44, 134, "−1", "blue", "start")
    body += ln(((302, 110), (302, 155), (244, 155)), "g") + t(296, 134, "拿完", "", "end") + t(308, 134, "＋1", "green", "start")
    body += t(170, 128, "mutex：一次一人動緩衝區", "mute")
    wrong = interleave(("生產者", "消費者"), ((0, "wait(mutex) 拿到", "生產者", ""), (0, "wait(empty) 沒空格", "生產者", "wait"),
                                       (1, "wait(mutex) 被占住", "生產者", "wait")), "誰拿 mutex", "順序寫反造成死結",
                       extra=(("生產者等空格，消費者等 mutex，誰都動不了。", "red"),))
    return figure("生產者與消費者：三個號誌各管一件事",
                  svg("生產者放入、消費者取出，empty 與 full 的流向", 172, body) + '<p class="ov-sub">緩衝區滿的時候，生產者先拿 mutex 就會死結</p>' + wrong,
                  "<code>empty</code> 和 <code>full</code> 管數量，<code>mutex</code> 管一次一人。一開始 <code>empty</code>＝N、<code>full</code>＝0、<code>mutex</code>＝1。進去時一定先等數量，再拿 <code>mutex</code>；出來時兩個 <code>signal</code> 對調不會死結，習慣先還 <code>mutex</code>。")


# ---- 執行緒 ----
def thread_memory():
    body = r(3, 3, 334, 262, "frame", 10) + t(14, 22, "一個行程（同一個位址空間）", "blue", "start")
    for i, (name, sub) in enumerate((("程式碼", "text"), ("全域變數", "count"), ("堆積", "heap"), ("開啟的檔案", "files"))):
        body += node(12 + i * 80, 50, 76, 40, (name, sub), "shared")
    body += t(12, 44, "大家共用", "green", "start")
    body += ln(((90, 138), (118, 92)), "r") + ln(((250, 138), (144, 92)), "r") + t(216, 108, "兩條都能改", "red", "start") + t(238, 124, "所以要同步", "red", "start")
    for x, name in ((12, "執行緒 A"), (174, "執行緒 B")):
        body += r(x, 140, 154, 116, "own", 8) + t(x + 77, 157, name, "b")
        for j, row in enumerate(("堆疊：區域變數、返回位址", "PC：做到哪一行", "暫存器：算到一半的值")):
            body += r(x + 5, 164 + j * 29, 144, 25, "box", 4) + t(x + 77, 181 + j * 29, row).replace("<text", '<text textLength="134" lengthAdjust="spacingAndGlyphs"' if j == 0 else "<text")
    body += t(12, 134, "各自一份", "blue", "start")
    return figure("執行緒：哪些共用，哪些各有一份", svg("行程記憶體裡共用與私有的部分", 268, body),
                  "綠色只有一份，每條執行緒都看得到；藍色每條各有一份。會跑到哪裡、算到一半的值，當然要自己記。"
                  "堆疊雖然各有一塊，仍在同一個位址空間裡。")


def model_row(name, links, blocked):
    users, cores = 6, 4
    kernel = max(links) + 1
    lit = min(kernel, cores)
    after = min(kernel - 1, cores)
    ux = lambda i: 94 + i * 28
    kx = lambda i: 88 + (i + .5) * 150 / kernel
    body = t(2, 18, "使用者執行緒", "", "start") + t(2, 62, "核心執行緒", "", "start") + t(2, 106, "CPU 核心", "", "start")
    for i, k in enumerate(links):
        body += ln(((ux(i), 23), (kx(k), 47)), "m", arrow=False) + f'<circle cx="{ux(i)}" cy="14" r="8" fill="#e6e9f4" stroke="#2c3e7a"/>'
    for k in range(kernel):
        if k < lit:
            body += ln(((kx(k), 68), (103 + k * 40, 91)), "n")
        body += r(kx(k) - 10, 47, 20, 20, "shared", 4)
    for c in range(cores):
        body += r(88 + c * 40, 92, 32, 22, "run" if c < lit else "idle", 4) + t(104 + c * 40, 107, "跑" if c < lit else "閒", "on" if c < lit else "mute")
    body += t(338, 60, f"最多 {lit} 條", "b", "end") + t(338, 76, "同時跑", "", "end") + t(338, 98, "一條去等 I/O", "red", "end") + t(338, 113, f"剩 {after} 條能跑", "red", "end")
    return f'<p class="ov-sub">{name}</p>' + svg(f"{name}：最多 {lit} 條同時執行，阻塞一條後剩 {after} 條", 120, body), lit, after


MODELS = (("多對一 many-to-one", (0,) * 6), ("多對多 many-to-many（這裡是 2 條核心執行緒）", (0, 0, 0, 1, 1, 1)), ("一對一 one-to-one", tuple(range(6))))


def thread_models():
    return figure("三種執行緒模型：核心只看得到中間那一排", "".join(model_row(n, links, 1)[0] for n, links in MODELS),
                  "6 條使用者執行緒、4 顆核心。同時能跑幾條，看「核心執行緒數」和「CPU 核心數」哪個小。"
                  "一條核心執行緒去等 I/O 時，多對一全部停住，一對一照樣有 4 條在跑。")


def concurrency():
    def lanes(rows, label):
        body, y = "", 4
        for name, blocks in rows:
            body += t(2, y + 17, name, "b", "start")
            for i, who in enumerate(blocks):
                body += r(62 + i * 34, y, 34, 25, "run" if who == "A" else "run2", 2) + t(79 + i * 34, y + 17, who, "on")
            y += 30
        return svg(label, y + 2, body)
    return figure("並行和平行差在「同一刻」", '<p class="ov-sub">並行 concurrency：例如一顆核心輪流做，兩件事都有進展</p>' + lanes((("CPU 1", "ABABABAB"),), "單核心輪流執行 A、B")
                  + '<p class="ov-sub">平行 parallelism：兩顆核心，同一刻真的一起跑</p>' + lanes((("CPU 1", "AAAA"), ("CPU 2", "BBBB")), "雙核心同時執行 A、B"),
                  "由左到右是時間。做同樣多的事，上面要 8 格，下面 4 格就做完。")


# ---- 行程 ----
def fork_tree():
    both = fork_lanes(("第1個", "第2個", "區塊內"), (("P0", "P1", 0), ("P0", "P2", 1), ("P0", "P3", 2)), {"P0": "都不是 0", "P1": "0，不再 fork", "P2": "0，不再 fork"}, "&& 版本產生 4 個行程")
    either = fork_lanes(("第1個", "第2個", "區塊內"), (("P0", "P2", 2), ("P0", "P1", 0), ("P1", "P4", 2), ("P1", "P3", 1)), {"P3": "兩個都 0", "P0": "第1個就真", "P1": "第2個才真"}, "|| 版本產生 5 個行程")
    return figure("fork 題：一個行程一條線，碰到 fork 就分岔",
                  '<p class="ov-sub"><code>if (fork() &amp;&amp; fork()) { fork(); }</code>　共 4 個行程</p>' + both
                  + '<p class="ov-sub"><code>if (fork() || fork()) { fork(); }</code>　共 5 個行程</p>' + either,
                  "由左到右是程式往下走，圓點是呼叫 fork 的人，分出去的是子行程，它從那一點開始跑，拿到的回傳值是 0。"
                  "數一數最後有幾條線，就是幾個行程。")


def five_states():
    body = node(2, 14, 56, 40, ("新建", "new")) + node(282, 14, 56, 40, ("終止", "exit"))
    body += node(60, 100, 72, 44, ("就緒", "ready"), "ready") + node(208, 100, 72, 44, ("執行", "running"), "run", "on") + node(134, 208, 72, 44, ("等待", "waiting"), "io")
    body += ln(((30, 56), (30, 122), (58, 122)), "n") + t(36, 78, "載入", "", "start")
    body += ln(((282, 122), (310, 122), (310, 56)), "n") + t(304, 78, "結束", "", "end")
    body += ln(((134, 112), (206, 112)), "n") + t(170, 105, "排程器選中", "blue")
    body += ln(((206, 134), (134, 134)), "n") + t(170, 160, "時間到／被搶占", "blue")
    body += ln(((244, 146), (244, 230), (208, 230)), "n") + t(250, 180, "等 I/O", "blue", "start") + t(250, 196, "或等事件", "blue", "start")
    body += ln(((132, 230), (96, 230), (96, 146)), "n") + t(90, 180, "I/O 完成", "blue", "end") + t(90, 196, "先回去排隊", "blue", "end")
    body += ln(((170, 206), (170, 192)), "r", True, False) + t(170, 186, "✗ 不能直接執行", "red")
    return figure("行程的五種狀態：只有就緒能上 CPU", svg("行程五狀態與合法的轉換", 258, body),
                  "就緒只差 CPU；等待是還有別的事沒完成。I/O 做完不會直接執行，要先回就緒排隊。"
                  "就緒也不會變成等待，因為要正在執行，才可能發出 I/O。")


STEP = {f.__name__: f for f in (sched_compare, sched_srtf, sched_rr, waiting_time, bounded_waiting, peterson, race, bounded_buffer,
                                thread_memory, thread_models, concurrency, fork_tree, five_states)}
CARD = {"os.sched.sched": (sched_compare, waiting_time), "os.sync.cs": (race, bounded_waiting, bounded_buffer),
        "os.process.thread": (thread_memory, thread_models), "os.process.process": (five_states, fork_tree)}


def selftest():
    rows = {name: note for name, _, note in compare_rows()}
    assert rows == {"FCFS": ("等待 10/3", "回應 10/3"), "SJF": ("等待 8/3", "回應 8/3"), "SRTF": ("等待 5/3", "回應 0"), "RR": ("等待 10/3", "回應 1")}, rows
    card = [("A", 0, 5), ("B", 2, 2), ("C", 3, 1)]   # 概念卡完整例題
    result = stats(card, schedule(card, "RR")[0])
    assert [tuple(result[n].values()) for n in "ABC"] == [(8, 3, 0), (2, 0, 0), (4, 3, 3)]
    mixed = stats([("A", 0, 5), ("B", 0, 4)], [("A", 0, 3), ("B", 3, 7), ("A", 7, 9)], [("A", 3, 5)])
    assert (mixed["A"]["waiting"], mixed["B"]["waiting"]) == (2, 3)
    assert [model_row(n, links, 1)[1:] for n, links in MODELS] == [(1, 0), (2, 1), (4, 4)]
    # 有限等待各列：臨界區不可重疊，插隊只在 P0 等待時計數
    for code, _, lanes, _, _ in BOUNDED:
        for column in zip(*(s for _, s in lanes)):
            assert sum(c == "C" or c.isdigit() for c in column) <= 1, (code, column)
        for _, states in lanes[1:]:
            assert all(lanes[0][1][i] == "W" for i, c in enumerate(states) if c.isdigit()), code
    simulate_peterson()


def simulate_peterson():
    """把圖上的每一步真的執行一遍，核對 turn、能不能進去、插隊次數。"""
    flag, turn, inside, jumps = [False, False], None, None, 0
    for who, text, shown, style, _ in PETERSON:
        other = 1 - who
        if "舉手" in text or "true" in text:
            flag[who] = True
        if "false" in text:
            flag[who], inside = False, None
        if "turn =" in text:
            turn = int(text.split("turn =")[1])
        blocked = flag[other] and turn == other
        if style == "wait":
            assert blocked, text
        if style == "cs":
            assert not blocked and inside is None and flag[who], text
            inside, jumps = who, jumps + (who == 1)
        assert shown == ("—" if turn is None else str(turn)), text
    assert jumps == 1 and inside == 0


if __name__ == "__main__":
    selftest()
    print("OK hw_os", len(STEP), "張")
