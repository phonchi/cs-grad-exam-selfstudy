"""作業系統圖解：排程逐步、等待時間、同步、執行緒、行程。數字由程式算出，圖用 fx 的筆畫依寬度各排一次。

整科全貌、排程四法、有限等待在 fx_hero.py。
"""
import fx
from fig_base import figure, trace
from fx import KEY_DARK, KEY_WAIT, box, by_width, hatch, legend, line, svg, text
from fx_hero import bounded_waiting, os_map, sched_compare
from hw_figures import average, frac, schedule, stats

JOBS = [("P1", 0, 5), ("P2", 1, 3), ("P3", 2, 1)]
ARRIVE = [(n, a) for n, a, _ in JOBS]
SHADE = {"P1": ("p1", "w"), "P2": ("p2", "b"), "P3": ("p3", "b")}   # 和「排程四法」同一組顏色


# ---- 排版小工具 ----
def pane(head, body, note="", big="", tone=""):
    top = f'<div class="head"><p>{head}</p><p class="big {tone}">{big}</p></div>' if big else f"<p>{head}</p>"
    return f'<div class="pane">{top}{body}{note}</div>'


def two(*panes):
    return f'<div class="grid two">{"".join(panes)}</div>'


def verdict(words):
    return f'<p class="verdict">{words}</p>'


def no(n):
    return f'<span class="no">{n}</span>'


def label(x, y, words, cls="m", anchor="middle", fill="#faf9f5"):
    """線旁邊的字：底下墊一塊底色，壓到線也讀得到。"""
    wide = fx.width(words, 13) + 8
    left = x - {"middle": wide / 2, "start": 4, "end": wide - 4}[anchor]
    return f'<rect x="{left:g}" y="{y - 13:g}" width="{wide:g}" height="18" rx="4" fill="{fill}"/>' + text(x, y + 1, words, f"t13 {cls}", anchor)


def waiting(x, y, w, h, words=""):
    """斜線格：在等。字墊白底。"""
    return hatch(x, y, w, h) + (label(x + w / 2, y + h / 2 + 4, words, "b", fill="#fff") if words else "")


def lines(x, y, w, h, words, cls="box", tone=""):
    """方塊加一到兩行置中的字，第一行粗體。"""
    middle = y + h / 2 + 5 - (len(words) - 1) * 9
    out = hatch(x, y, w, h, 7) if cls == "wait" else box(x, y, w, h, cls)
    for i, s in enumerate(words):
        kind = "b" if i == 0 else "m"
        out += label(x + w / 2, middle + i * 18 - 1, s, kind, fill="#fff") if cls == "wait" else text(x + w / 2, middle + i * 18, s, (tone or kind) + (" t13" if i else ""))
    return out


# ---- 排程 ----
def compare_rows():
    rows = []
    for policy in ("FCFS", "SJF", "SRTF", "RR"):
        segs, _ = schedule(JOBS, policy)
        result = stats(JOBS, segs)
        rows.append((policy, segs, (f"等待 {frac(average(result, 'waiting'))}", f"回應 {frac(average(result, 'response'))}")))
    return rows


def queue_steps(policy):
    """每次挑人的那一刻：時刻、選中、在排的人、剩餘時間、做到幾、期間新到的人、做完還剩多少。"""
    segs, events = schedule(JOBS, policy)
    end, out = segs[-1][2], []
    for i, (clock, name, queue, remain) in enumerate(events):
        until = events[i + 1][0] if i + 1 < len(events) else end
        fresh = [(n, a) for n, a in ARRIVE if clock < a <= until]
        out.append((clock, name, queue, remain, until, fresh, remain[name] - (until - clock)))
    return segs, out


def time_bar(w, segs, clock, until):
    """已經排好的 CPU 時間軸；粗框是這一步，右邊空著的還沒決定。"""
    end = segs[-1][2]
    x = lambda v: 6 + v * (w - 12) / end
    need, body = {n: b for n, _, b in JOBS}, box(x(0), 68, x(end) - x(0), 40, "ghost", 5)
    for n, a in ARRIVE:
        here = a <= clock
        body += f'<path class="tick" d="M{x(a) + 1:g} 34V68"/>' + box(x(a), 8, 30, 26, SHADE[n][0] if here else "ghost", 13)
        body += text(x(a) + 15, 26, n, "t13 " + (SHADE[n][1] if here else "s")) + text(x(a) + 5, 54, f"要 {need[n]}", "t13 " + ("m" if here else "s"), "start")
    for n, s, e in segs:
        if s >= until:
            break
        e = min(e, until)
        body += box(x(s) + 1, 68, x(e) - x(s) - 2, 40, SHADE[n][0], 5) + text((x(s) + x(e)) / 2, 93, n, SHADE[n][1])
        if e > clock:
            now = max(s, clock)
            body += f'<rect x="{x(now):g}" y="65" width="{x(e) - x(now):g}" height="46" rx="7" fill="none" stroke="#a8482a" stroke-width="3.6"/>'
    for v in range(end + 1):
        body += text(x(v), 128, v, "t13 " + ("c" if v == clock else "s"), "start" if v == 0 else "end" if v == end else "middle")
    return svg(w, 134, f"時刻 {clock} 到 {until} 的 CPU 時間軸", body)


def compare_bars(w, step):
    """SRTF：三個人的剩餘時間畫成長條，最短的上 CPU。"""
    clock, name, queue, remain, *_ = step
    unit, body = (w - 44 - 58) / max(b for _, _, b in JOBS), ""
    for i, (n, a) in enumerate(ARRIVE):
        y = 4 + i * 44
        body += text(4, y + 23, n, "b t16", "start")
        if a > clock:
            body += text(44, y + 23, f"還沒到（{a} 才來）", "t13 s", "start")
        elif not remain[n]:
            body += text(44, y + 23, "做完了", "t13 o", "start")
        elif n == name:
            body += box(44, y, unit * remain[n], 34, "hot", 5) + text(44 + unit * remain[n] / 2, y + 22, f"剩 {remain[n]}", "c t13") + text(52 + unit * remain[n], y + 22, "← 選它", "c t13", "start")
        else:
            body += waiting(44, y, unit * remain[n], 34, f"剩 {remain[n]}")
    return svg(w, 134, f"時刻 {clock} 比剩餘時間", body)


def queue_loop(w, step):
    """RR：隊頭上 CPU，做滿時間片還沒完就繞回隊尾。"""
    clock, name, queue, remain, until, fresh, left = step
    gap, cpu = 26, 60
    size = (w - cpu - gap - 2) / 3
    body = text(cpu / 2 + 1, 18, "CPU", "b t13") + box(1, 28, cpu, 46, "hot") + text(1 + cpu / 2, 48, name, "b") + text(1 + cpu / 2, 66, f"剩 {remain[name]}", "t13 m")
    slots = [(n, "wait", "在排隊", f"剩 {remain[n]}") for n in queue] + [(n, "new", f"{a} 到", f"剩 {remain[n]}") for n, a in fresh] + ([(name, "back", "換下後", f"剩 {left}")] if left else [])
    for i in range(3):
        x = cpu + gap + i * size
        if i >= len(slots):
            body += box(x + 3, 28, size - 6, 46, "ghost")
            continue
        n, kind, tag, rest = slots[i]
        body += text(x + size / 2, 18, tag, "t13 " + ("c" if kind == "back" else "m"))
        body += lines(x + 3, 28, size - 6, 46, (n, rest), "wait" if kind == "wait" else "box")
        if kind == "back":      # 同一個行程移過來，不是另一個：虛線框
            body = body.replace(moved := box(x + 3, 28, size - 6, 46), moved.replace("/>", ' stroke-dasharray="5 4"/>'))
            body += line([(1 + cpu / 2, 75), (1 + cpu / 2, 100), (x + size / 2, 100), (x + size / 2, 76)], True)
            body += text(cpu + gap, 122, f"同一個 {name} 移到隊尾，剩 {left}", "t13 c", "start")
    if slots:
        body += line([(cpu + gap + 1, 51), (cpu + 4, 51)])
    if not left:
        body += line([(1 + cpu / 2, 75), (1 + cpu / 2, 104)]) + text(4, 124, f"{until} 做完，離開", "t13 o", "start")
    return svg(w, 134, f"時刻 {clock} 的就緒佇列", body)


def queue_frames(policy):
    segs, steps = queue_steps(policy)
    side = compare_bars if policy == "SRTF" else queue_loop
    title = "誰剩最短？" if policy == "SRTF" else "就緒佇列：左邊是隊頭"
    frames = []
    for step in steps:
        clock, name, queue, remain, until, fresh, left = step
        others = "、".join(f"{n} 剩 {remain[n]}" for n in queue)
        if policy == "SRTF":
            why = f"{name} 剩 {remain[name]} 最短（{others}）。" if queue else f"只有 {name} 在。"
        else:
            why = f"{name} 排在最前面。"
        why += f"選 {name} 執行到 {until}，" + (f"還剩 {left}。" if left else "做完了。")
        if policy == "SRTF" and left and fresh:
            why += f"{fresh[0][0]} 在 {fresh[0][1]} 到達，要重新比。"
        if policy == "RR" and left and fresh:
            early, tie = [n for n, a in fresh if a < until], [n for n, a in fresh if a == until]
            why += (f"{'、'.join(early)} 已經先到。" if early else "") + (f"{'、'.join(tie)} 剛好在 {until} 到，依題目條件新到的先排。" if tie else "") + f"{name} 排最後。"
        draw = lambda a, b: pane("CPU 時間軸", time_bar(a, segs, clock, until)) + pane(title, side(b, step))
        frames.append((f"時刻 {clock}：{why}", by_width(f'<div class="grid" style="grid-template-columns:3fr 2fr">{draw(530, 345)}</div>', two(draw(306, 306)), two(draw(306, 306)))))
    return frames


def sched_srtf():
    clock, _, _, remain, *_ = queue_steps("SRTF")[1][1]
    need = JOBS[0][2]
    return figure("SRTF：每次有人到，就<b>重新比誰剩最短</b>",
                  f'<p class="given">題目條件：{given_jobs()}；中途可以換人。粗框是這一步。</p>' + trace(queue_frames("SRTF")),
                  f"比的是<b>剩下</b>多少，不是原本要多少。P1 原本要 {need}，時刻 {clock} 時已經做掉 {need - remain['P1']}，所以拿 {remain['P1']} 去比。",
                  ["os/SRTF", "os/SJF=要用 CPU 的時間最短的先做；原版不可搶占", "os/preemptive", "os/CPU", "os/ready queue", "os/CPU burst=圖上的「要幾」：這個行程總共需要多少 CPU 時間", "!剩|剩餘時間 remaining time=還要多少 CPU 時間才做完"], "作業系統・CPU 排程")


def sched_rr():
    return figure("RR：做滿 2 還沒完，就<b>回到隊尾重排</b>",
                  f'<p class="given">題目條件：{given_jobs()}；時間片 2；同一時刻有人到達、有人被換下，新到的先排。粗框是這一步，虛線框是同一個行程被換下後的位置。</p>' + trace(queue_frames("RR")),
                  "時刻 2 是最容易排錯的地方：P3 剛到、P1 剛被換下，這裡讓 P3 先排。有的題目規定相反，先看清楚再畫。",
                  ["os/RR", "os/time slice", "os/ready queue", "os/preemptive", "os/CPU", "os/CPU burst=圖上的「要幾」：這個行程總共需要多少 CPU 時間", "!剩|剩餘時間 remaining time=還要多少 CPU 時間才做完"], "作業系統・CPU 排程")


def given_jobs(jobs=JOBS):
    return "；".join(f"{n} 在 {a} 到、要 {b}" for n, a, b in jobs)


def wait_lanes(w, jobs, segs, io=()):
    """一個行程一條：斜線是排隊，深色是執行，灰底是等 I/O。右邊把斜線加起來。"""
    result, end = stats(jobs, segs, io), max(e for _, _, e in (*segs, *io))
    x = lambda v: 32 + v * (w - 32 - 78) / end
    body = text(w - 2, 14, "等待時間", "t13 m", "end")
    for i, (name, arrive, _) in enumerate(jobs):
        y = 24 + i * 46
        body += text(2, y + 22, name, "b", "start") + box(x(0), y, x(end) - x(0), 34, "ghost", 5)
        busy = sorted([(s, e, "run") for n, s, e in segs if n == name] + [(s, e, "io") for n, s, e in io if n == name])
        clock, waits = arrive, []
        for s, e, kind in busy:
            if s > clock:
                waits.append(s - clock)
                body += waiting(x(clock) + 1, y, x(s) - x(clock) - 2, 34) + f'<circle cx="{(x(clock) + x(s)) / 2:g}" cy="{y + 17}" r="9.5" fill="#fff"/>' + text((x(clock) + x(s)) / 2, y + 22, s - clock, "b")
            wide = x(e) - x(s) - 2
            body += box(x(s) + 1, y, wide, 34, "dark" if kind == "run" else "p2", 4)
            body += text((x(s) + x(e)) / 2, y + 22, "讀檔" if kind == "io" else "執行" if wide > 32 else "", "t13 " + ("w" if kind == "run" else "b"))
            clock = e
        total = result[name]["waiting"]
        assert sum(waits) == total
        body += text(w - 2, y + 23, ("＋".join(map(str, waits)) + "＝" if len(waits) > 1 else "") + str(total), "c t16", "end")
    y = 24 + len(jobs) * 46
    body += "".join(text(x(v), y + 6, v, "t13 s") for v in range(end + 1))
    return svg(w, y + 12, "每個行程何時在等、何時在執行", body)


MIXED = ([("A", 0, 5), ("B", 0, 4)], [("A", 0, 3), ("B", 3, 7), ("A", 7, 9)], [("A", 3, 5)])


def waiting_time():
    (a_from, a_to), (_, b_to), (a_back, a_end) = ((s, e) for _, s, e in MIXED[1])
    (_, read_from, read_to), = MIXED[2]
    burst = dict((n, b) for n, _, b in MIXED[0])
    wait_a = stats(*MIXED)["A"]["waiting"]
    segs, _ = schedule(JOBS, "RR")
    draw = lambda *a: by_width(*(wait_lanes(w, *a) for w in (440, 306, 306)))
    mean = frac(average(stats(JOBS, segs), "waiting"))
    key = legend(((KEY_WAIT(), "可以跑，在排隊：要算"), (KEY_DARK(), "正在執行：不算"), (svg(34, 18, "", box(1, 1, 32, 16, "p2", 4)), "等 I/O：不算"), (svg(34, 18, "", box(1, 1, 32, 16, "ghost", 4)), "還沒到或已做完：不算")))
    return figure("等待時間＝<b>斜線格子加起來</b>，讀檔那段不算",
                  key + two(pane(f"{no(1)}RR，時間片 2<small>{given_jobs()}；同一刻新到的先排</small>", draw(JOBS, segs), verdict(f"平均等待 {mean}")),
                            pane(f"{no(2)}FCFS，A 中途去讀檔<small>A 做 {a_to - a_from}、讀檔 {read_to - read_from}、再做 {a_end - a_back}；B 要 {burst['B']}，和 A 同在 {MIXED[0][0][1]} 到，A 先</small>", draw(*MIXED), verdict(f"A 在 {read_to} 就讀完了，但 B 做到 {b_to}，所以等 {wait_a}。"))),
                  "用「完成時刻減到達時刻」反推時，除了扣掉執行時間，<b>等 I/O 的時間也要扣掉</b>。",
                  ["os/waiting time=在就緒佇列裡等 CPU 的時間總和", "os/ready queue", "os/RR", "os/FCFS", "os/time slice", "os/CPU", "!I/O|輸入輸出 input/output=讀檔、鍵盤、網路這類動作，做的時候不用 CPU"], "作業系統・CPU 排程")


# ---- 有限等待 ----
BOUNDED = (
    ("tas", "只用 test_and_set 搶鎖", (("P0", "-WWWWWWWWW"), ("P1", "CC-1-2-3-4")), "互斥 ✓　進展 ✓　有限等待 ✗：沒有上限", "red"),
    ("peterson", "Peterson 演算法", (("P0", "-WWCC-----"), ("P1", "-W1WWCC---")), "互斥 ✓　進展 ✓　有限等待 ✓：最多 1 次", "green"),
    ("waiting", "waiting[] 依編號輪流交棒：P1 → P2 → P0", (("P0", "-WWWWCC---"), ("P1", "CCC-WWWCC-"), ("P2", "--W11-----")), "互斥 ✓　進展 ✓　有限等待 ✓：最多 n−1 次", "green"),
    ("strict", "嚴格交替（輪流用 turn）", (("P0", "CC-WWWWWWW"), ("P1", "----------")), "互斥 ✓　進展 ✗：P1 不來，P0 就進不去", "red"),
)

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


def step_log(w, names, steps, shared, shown=None):
    """由上往下的步驟：每人一欄，最右欄是共用變數。steps：[(第幾人, 文字, 共用值, 樣式)]；shown 之後的步驟還沒做。"""
    right, first = 62, 22
    col, body = (w - right - first) / len(names), ""
    for i, name in enumerate(names):
        body += text(first + (i + .5) * col, 15, name, "b") + f'<path class="tick" d="M{first + (i + .5) * col:g} 22V{26 + 34 * len(steps)}"/>'
    body += text(w - right / 2 + 2, 15, shared, "o t13")
    for i, (who, words, value, style) in enumerate(steps):
        y, x, wide = 26 + i * 34, first + who * col + 3, col - 6
        now, later = shown == i + 1, shown is not None and i >= shown
        body += text(8, y + 19, i + 1, "t13 " + ("c" if now else "s"))
        if later:
            body += box(x, y, wide, 28, "ghost", 5)
            continue
        body += {"wait": lambda: waiting(x, y, wide, 28, words), "cs": lambda: box(x, y, wide, 28, "dark", 5) + text(x + wide / 2, y + 19, words, "w t13"),
                 "bad": lambda: box(x, y, wide, 28, "hot", 5) + text(x + wide / 2, y + 19, words, "c t13")}.get(style, lambda: box(x, y, wide, 28, "box", 5) + text(x + wide / 2, y + 19, words, "t13"))()
        if now:
            body += f'<rect x="{x - 1:g}" y="{y - 1}" width="{wide + 2:g}" height="30" rx="6" fill="none" stroke="#a8482a" stroke-width="3"/>'
        body += box(w - right + 8, y, right - 12, 28, "good", 5) + text(w - right / 2 + 2, y + 19, value, "b t13")
    return svg(w, 26 + 34 * len(steps), "步驟由上往下", body)


def peterson_states():
    """每一步做完之後的 (flag, turn, 誰在臨界區, 誰停在等, P0 被插隊幾次, 誰已經寫過 turn)。"""
    flag, turn, inside, stuck, jumps, wrote, out = [False, False], None, None, set(), 0, set(), []
    for who, words, shown, style, _ in PETERSON:
        if "舉手" in words or "true" in words:
            flag[who] = True
        if "false" in words:
            flag[who], inside = False, None
            wrote.discard(who)
        if "turn =" in words:
            wrote.add(who)
        turn = None if shown == "—" else int(shown)
        if style == "cs":
            inside, jumps = who, jumps + (who == 1)
            stuck.discard(who)
        if style == "wait":
            stuck.add(who)
        out.append((tuple(flag), turn, inside, frozenset(stuck), jumps, frozenset(wrote)))
    return out


def peterson_scene(w, state, who):
    """左右各一人，中間是臨界區；上面的箭頭是 turn 指著誰，下面逐項檢查要不要等。"""
    flag, turn, inside, stuck, jumps, wrote = state
    side, mid = 88, w / 2
    body = text(mid, 16, "turn：兩人都舉手時，讓誰進", "t13 m")
    if turn is not None:
        way, end = (-34, side / 2) if turn == 0 else (34, w - side / 2)
        body += line([(mid + way, 40), (end, 40), (end, 66)], True)
    body += box(mid - 32, 26, 64, 28, "ghost" if turn is None else "hot", 6) + text(mid, 45, "還沒寫" if turn is None else f"P{turn}", "t13 s" if turn is None else "c")
    left, wide = side + 26, w - 2 * side - 52
    body += box(left, 78, wide, 64, "ghost" if inside is None else "dark", 9) + text(mid, 104, "臨界區", "m b" if inside is None else "w")
    body += text(mid, 126, "沒有人" if inside is None else f"P{inside} 在裡面", "s t13" if inside is None else "w t13")
    for i in (0, 1):
        x, other = 1 if i == 0 else w - side - 1, 1 - i
        blocked = flag[other] and turn == other
        doing = "在裡面" if inside == i else ("被擋，在等" if blocked else "可以進了") if i in stuck else "動作中" if who == i else ""
        body += box(x, 68, side, 84) + text(x + side / 2, 90, f"P{i}", "b t16") + text(x + side / 2, 142, doing, "t13 " + ("m" if doing == "動作中" else "b"))
        body += box(x + 8, 98, side - 16, 24, "good" if flag[i] else "ghost", 5) + text(x + side / 2, 115, "舉手 ✓" if flag[i] else "沒舉手", "t13 " + ("o" if flag[i] else "s"))
        near, door = (side + 3, left - 3) if i == 0 else (w - side - 3, left + wide + 3)
        if inside == i:
            body += line([(near, 110), (door, 110)])
        elif i in stuck and blocked:
            body += text((near + door) / 2, 116, "✗", "c t20")
        # 要不要等：兩個條件都成立才等
        half = w / 2 - 5
        bx, checks = 0 if i == 0 else w / 2 + 5, ((f"flag[{other}] 是 true", flag[other]), (f"turn 是 {other}", turn == other))
        body += box(bx, 172, half, 114, "band", 9) + text(bx + 10, 194, f"P{i} 要不要等？", "b t13", "start")
        for k, (words, true) in enumerate(checks):
            body += text(bx + 10, 220 + k * 22, words, "t13 " + ("b" if true else "s"), "start") + text(bx + half - 10, 220 + k * 22, "是" if true else "否", "t13 " + ("b" if true else "s"), "end")
        result, tone = (("→ 沒有要進", "m") if not flag[i] else ("→ 還沒寫 turn", "m") if i not in wrote else ("→ 已經進去", "b") if inside == i
                        else ("→ 兩個都是，等", "c") if blocked else ("→ 可以進", "o"))
        body += text(bx + 10, 272, result, "t13 " + tone, "start")
    body += text(mid, 314, f"P0 被插隊 {jumps} 次", "b t16")
    return svg(w, 324, f"turn 是 {turn}，臨界區裡是 {inside}，P0 被插隊 {jumps} 次", body)


def peterson():
    steps = [(who, words, turn, style) for who, words, turn, style, _ in PETERSON]
    frames = []
    for i, ((who, _, _, _, note), state) in enumerate(zip(PETERSON, peterson_states()), 1):
        frames.append((note, two(pane("現在的樣子", by_width(*(peterson_scene(w, state, who) for w in (440, 306, 306)))),
                                 pane("做過的步驟<small>由上往下，空格是還沒做的</small>", by_width(*(step_log(w, ("P0", "P1"), steps, "turn", i) for w in (440, 306, 306)))))))
    return figure("Peterson：想再插隊，就得<b>先把 turn 讓給對方</b>，所以最多插一次", trace(frames),
                  "插隊次數從 P0 寫完 flag 和 turn 開始數。先舉手、再寫 turn，順序不能對調，對調後兩人可能同時進去。",
                  ["os/critical section", "os/bounded waiting", "os/mutual exclusion", "!Peterson|Peterson 演算法=兩個行程用 flag 和 turn 互相禮讓的解法", "!flag[i]|舉手=Pi 想進臨界區時設成 true，出來設成 false", "!turn|輪到誰=兩人都想進時讓誰先；後寫的會蓋掉先寫的"], "作業系統・同步")


# ---- 同步 ----
RACE = ((0, "讀到 5", "5", "", "A 把 count 讀進自己的暫存器。"), (1, "讀到 5", "5", "", "A 還沒寫回就換 B，B 也讀到 5。"),
        (0, "加一變 6", "5", "", "A 在自己的暫存器裡加一，記憶體還是 5。"), (0, "寫回 6", "6", "", "A 寫回，count 變成 6。"),
        (1, "加一變 6", "6", "", "B 拿的是舊的 5，加一也是 6。"), (1, "寫回 6", "6", "bad", "B 寫回 6，蓋掉 A 的結果。加了兩次，只多 1。"))


def run_count(order, start=5):
    """照順序真的做一遍 count++ 的三步。order：[(誰, 讀／加／寫)] → [(誰, 哪一步, 暫存器, 記憶體)]"""
    memory, register, out = start, {}, []
    for who, act in order:
        if act == "讀":
            register[who] = memory
        elif act == "加":
            register[who] += 1
        else:
            memory = register[who]
        out.append((who, act, register[who], memory))
    return out


def count_lanes(w, rows, lock=False):
    """左 A、中間記憶體、右 B：箭頭往外是讀，往內是寫回。"""
    side, core = (110, 60) if w > 400 else (92, 46)
    mid, body = w / 2, ""
    xs = (1, w - side - 1)
    bottom = 40 + 44 * len(rows)
    for x, name in ((xs[0] + side / 2, "執行緒 A"), (mid, "count"), (xs[1] + side / 2, "執行緒 B")):
        body += text(x, 15, name, "b") + f'<path class="tick" d="M{x:g} 36V{bottom - 10}"/>'
    body += text(xs[0] + side / 2, 31, "自己的暫存器", "t13 m") + text(mid, 31, "記憶體", "t13 m") + text(xs[1] + side / 2, 31, "自己的暫存器", "t13 m")
    if lock:
        body = "".join(box(0, 38 + 132 * k, w, 126, "band", 9) for k in (0, 1)) + body
    last = {}
    for i, (who, act, register, memory) in enumerate(rows):
        y, x = 44 + i * 44, xs[who]
        stale = act == "寫" and not lock and i == len(rows) - 1
        body += box(x + 4, y, side - 8, 32, "hot" if stale else "box") + text(x + side / 2, y + 21, {"讀": f"讀到 {register}", "加": f"加一變 {register}", "寫": f"寫回 {register}"}[act], "c" if stale else "b")
        body += box(mid - core / 2, y, core, 32, "hot" if stale else "good" if act == "寫" else "box") + text(mid, y + 21, memory, "c t16" if stale else "b t16")
        edge, near = (x + side - 3, mid - core / 2 - 1) if who == 0 else (x + 3, mid + core / 2 + 1)
        if act == "讀":
            body += line([(near, y + 16), (edge, y + 16)])
        if act == "寫":
            body += line([(edge, y + 16), (near, y + 16)], stale)
        last[who] = register
    return svg(w, bottom, "由上往下是時間", body)


GOOD_ORDER = [(0, "讀"), (0, "加"), (0, "寫"), (1, "讀"), (1, "加"), (1, "寫")]


def race():
    bad, good = run_count([(who, words[0]) for who, words, *_ in RACE]), run_count(GOOD_ORDER)
    draw = lambda rows, lock: by_width(*(count_lanes(w, rows, lock) for w in (440, 306, 306)))
    return figure("B 趕在 A 寫回前就讀，加了兩次卻<b>只多 1</b>",
                  '<p class="given">題目條件：count 一開始是 5，兩條執行緒各做一次 count++。由上往下是時間。</p>'
                  + two(pane(f"{no(1)}兩邊的步驟穿插<small>B 拿到的是舊的 5</small>", draw(bad, False), verdict("✗ B 寫回時蓋掉 A 的結果。"), f"{bad[-1][3]} ✗"),
                        pane(f"{no(2)}三步包成一組，用鎖保護<small>同一塊底色裡只有一個人</small>", draw(good, True), verdict("✓ B 讀的時候，A 已經寫回。"), f"{good[-1][3]} ✓", "ok")),
                  "一顆 CPU 也會出錯：A 做到一半被換下來，就會變成第 1 種那樣。結果有時對有時錯，全看當時怎麼穿插。",
                  ["os/race condition", "os/critical section", "os/mutex", "os/thread", "co/register=CPU 裡放資料的小格子，每條執行緒用自己的一份", "!count++|加一=看起來一行，其實是讀、加、寫回三步"], "作業系統・同步")


def buffer_ring(w):
    """順時針一圈：放完 full 加一、拿之前 full 減一、拿完 empty 加一、放之前 empty 減一。"""
    side, mid = 84, w / 2
    a, b = side / 2 + 1, w - side / 2 - 1
    counter = 140 if w > 400 else 118
    body = lines(1, 96, side, 60, ("生產者", "producer")) + lines(w - side - 1, 96, side, 60, ("消費者", "consumer"))
    body += lines(mid - counter / 2, 2, counter, 46, ("full", "有幾件可拿"), "good") + lines(mid - counter / 2, 204, counter, 46, ("empty", "有幾格空著"), "good")
    left, wide, roomy = side + 22, w - 2 * side - 44, w > 400
    tall = 48 if roomy else 36
    body += box(left, 82, wide, 88, "hot", 9) + (text(mid, 162, "mutex：一次一人", "c t13") if roomy else text(mid, 144, "mutex", "c t13") + text(mid, 162, "一次一人", "c t13"))
    body += text(mid, 189, "進去前 wait，出來後 signal" if roomy else "進 wait，出 signal", "c t13")
    cell = (wide - 12) / 4
    for i in range(4):
        body += box(left + 6 + i * cell + 1.5, 90, cell - 3, tall, "dark" if i < 2 else "ghost", 4) + text(left + 6 + (i + .5) * cell, 95 + tall / 2, "滿" if i < 2 else "空", "w t13" if i < 2 else "m t13")
    body += line([(side + 3, 126), (left - 3, 126)]) + text(side + 12, 115, "放", "t13 m") + line([(left + wide + 2, 126), (w - side - 3, 126)]) + text(w - side - 12, 115, "拿", "t13 m")
    body += line([(a, 95), (a, 25), (mid - counter / 2 - 2, 25)]) + line([(mid + counter / 2 + 1, 25), (b, 25), (b, 94)])
    body += line([(b, 157), (b, 227), (mid + counter / 2 + 2, 227)]) + line([(mid - counter / 2 - 1, 227), (a, 227), (a, 158)])
    for x, y, who, sign in ((a, 62, "放完", "＋1"), (b, 62, "拿之前", "−1"), (a, 188, "放之前", "−1"), (b, 188, "拿完", "＋1")):
        body += label(x, y, f"{who} {sign}", "b")
    return svg(w, 252, "生產者與消費者共用緩衝區，full 與 empty 記數量", body)


def deadlock_ring(w):
    """四格一圈，每一格都在等下一格。"""
    wide, x2 = 118, w - 119
    body = lines(1, 20, wide, 56, ("生產者", "手上拿著 mutex"), "box") + lines(x2, 20, wide, 56, ("空格 empty", "現在是 0"), "wait")
    body += lines(1, 150, wide, 56, ("mutex", "被生產者拿著"), "wait") + lines(x2, 150, wide, 56, ("消費者", "它拿了才有空格"), "box")
    body += line([(wide + 3, 48), (x2 - 3, 48)], True) + label(w / 2, 36, "在等", "c")
    body += line([(x2 + wide / 2, 78), (x2 + wide / 2, 147)], True) + label(x2 + wide / 2, 116, "要靠", "c")
    body += line([(x2 - 3, 178), (wide + 4, 178)], True) + label(w / 2, 166, "在等", "c")
    body += line([(1 + wide / 2, 148), (1 + wide / 2, 79)], True) + label(1 + wide / 2, 116, "要等它還", "c")
    return svg(w, 226, "生產者等空格，空格要靠消費者，消費者等 mutex，mutex 在生產者手上", body)


def bounded_buffer():
    chips = lambda items: '<ul class="cond">' + "".join(f'<li class="{c}">{s}</li>' for s, c in items) + "</ul>"
    right = '<p class="links">進去時的順序</p>' + chips((("✓ 先 wait(empty)，再 wait(mutex)", "y"), ("✗ 先 wait(mutex)，再 wait(empty)", "x")))
    return figure("先等數量、再拿 mutex；<b>順序寫反，緩衝區滿時就死結</b>",
                  '<p class="given">題目條件：緩衝區 N 格。一開始 empty＝N、full＝0、mutex＝1。</p>'
                  + two(pane(f"{no(1)}三個號誌各管一件事<small>−1 是 wait（已經是 0 就先等），＋1 是 signal</small>", by_width(*(buffer_ring(w) for w in (440, 306, 306)))),
                        pane(f"{no(2)}寫反了：緩衝區滿，生產者卻先拿 mutex<small>沿著箭頭走，會繞回原點</small>", by_width(*(deadlock_ring(w) for w in (440, 306, 306))), right)),
                  "消費者那邊也一樣：先 wait(full)，再 wait(mutex)。出來時的兩個 signal 對調不會死結，習慣先還 mutex。",
                  ["os/producer-consumer problem", "os/semaphore", "os/deadlock", "os/critical section", "!mutex|互斥用的號誌=初值 1，確保一次只有一個人動緩衝區", "!empty|空格數=還有幾格可以放，生產者放之前先等它", "!full|件數=有幾件可以拿，消費者拿之前先等它", "!wait|等待=號誌減 1；已經是 0 就停下來等", "!signal|通知=號誌加 1，讓在等的人往下走"], "作業系統・同步")


# ---- 執行緒 ----
SHARED = (("程式碼", "text"), ("全域變數", "例如 count"), ("堆積", "heap"), ("開啟的檔案", "files"))
OWN = (("堆疊", "區域變數、返回位址"), ("PC", "做到哪一行"), ("暫存器", "算到一半的值"))


def thread_wide(w):
    """左右各一條執行緒，中間是共用的部分。"""
    side, mid = (270, 250) if w > 700 else (178, 170)
    left, body = (w - mid) / 2, box(1, 1, w - 2, 284, "ghost", 14) + text(16, 24, "一個行程（同一個位址空間）", "b", "start")
    body += box(left, 40, mid, 232, "good", 10) + text(w / 2, 62, "大家共用一份", "o")
    for i, (name, sub) in enumerate(SHARED):
        y = 74 + i * 48
        body += box(left + 12, y, mid - 24, 40, "hot" if i == 1 else "box") + text(left + 24, y + 25, name, "c" if i == 1 else "b", "start") + text(left + mid - 24, y + 25, sub, "t13 m", "end")
    for k, name in enumerate(("執行緒 A", "執行緒 B")):
        x = 14 if k == 0 else w - side - 14
        body += box(x, 40, side, 232, "band", 10) + text(x + side / 2, 62, f"{name}：自己一份", "b")
        for i, (what, sub) in enumerate(OWN):
            y = 74 + i * 64
            body += box(x + 12, y, side - 24, 54, "box") + text(x + 24, y + 23, what, "b", "start") + text(x + 24, y + 43, sub, "t13 m", "start")
        a, b = (x + side + 1, left + 10) if k == 0 else (x - 1, left + mid - 10)
        body += line([(a, 142), (b, 142)], True)
    return svg(w, 286, "一個行程裡，兩條執行緒各自的部分與共用的部分", body)


def thread_narrow(w):
    body = box(1, 1, w - 2, 398, "ghost", 12) + text(12, 22, "一個行程（同一個位址空間）", "b", "start")
    body += box(8, 34, w - 16, 134, "good", 9) + text(w / 2, 54, "大家共用一份", "o")
    wide = (w - 16 - 24) / 2
    for i, (name, sub) in enumerate(SHARED):
        slot = (0, 2, 1, 3)[i]     # 全域變數放下排，箭頭不穿過別格
        body += lines(16 + slot % 2 * (wide + 8), 62 + slot // 2 * 50, wide, 44, (name, sub), "hot" if i == 1 else "box")
    hot = 16 + wide / 2
    for k, name in enumerate(("執行緒 A", "執行緒 B")):
        x = 8 + k * (w / 2 - 4)
        size = w / 2 - 12
        body += box(x, 208, size, 184, "band", 9) + text(x + size / 2, 228, name, "b")
        for i, (what, sub) in enumerate(OWN):
            body += lines(x + 5, 238 + i * 50, size - 10, 44, (what, sub), "box")
    body += line([(hot - 20, 207), (hot - 20, 159)], True) + line([(w / 2 + 40, 207), (w / 2 + 40, 187), (hot + 30, 187), (hot + 30, 159)], True)
    body += text(w - 14, 194, "各自一份 ↓", "b t13", "end")
    return svg(w, 400, "一個行程裡，兩條執行緒各自的部分與共用的部分", body)


def thread_memory():
    return figure("同一行程的執行緒：<b>全域變數兩邊都改得到</b>，堆疊和 PC 各有一份", by_width(thread_wide(960), thread_wide(620), thread_narrow(340)),
                  "堆疊雖然各有一塊，仍在同一個位址空間裡：把區域變數的位址交給別條執行緒，它照樣改得到。",
                  ["os/process", "os/thread", "os/stack", "os/heap", "os/PC=記著下一道要執行的指令在哪裡", "co/register=CPU 裡放資料的小格子；換人時各存各的", "!位址空間|位址空間 address space=一個行程看得到的整片記憶體", "!text|程式碼區段=放機器指令的那塊記憶體，大家跑同一份"], "作業系統・執行緒")


USERS, CORES = 6, 4


def model_row(name, links, w=306):
    kernel = max(links) + 1
    lit, after = min(kernel, CORES), min(kernel - 1, CORES)
    left = 74
    span = w - left - 4
    ux, kx, cx = (lambda i: left + (i + .5) * span / USERS), (lambda k: left + (k + .5) * span / kernel), (lambda c: left + (c + .5) * span / (kernel if kernel > CORES else CORES))
    size = min(44, cx(1) - cx(0) - 4)
    body = ""
    for y, a, b in ((26, "使用者", "執行緒"), (98, "核心", "執行緒"), (168, "CPU", "核心")):
        body += text(0, y - 3, a, "t13 b", "start") + text(0, y + 14, b, "t13 b", "start")
    body += f'<rect class="band" x="{left}" y="80" width="{span:g}" height="44" rx="8"/>'
    for i, k in enumerate(links):
        body += f'<path class="tick" style="stroke:#8a867b;stroke-width:1.6" d="M{ux(i):g} 39L{kx(k):g} 88"/><circle class="box" cx="{ux(i):g}" cy="28" r="11"/>' + text(ux(i), 33, i + 1, "t13 b")
    for k in range(kernel):
        body += (box if k < lit else lambda *a: hatch(*a[:4], 5))(kx(k) - 14, 88, 28, 28, "good", 5)
        if k >= lit:
            body += text(kx(k), 142, "排隊", "t13 m")
        else:
            body += line([(kx(k), 117), (kx(k), 135), (cx(k), 135), (cx(k), 155)] if abs(kx(k) - cx(k)) > 18 else [(kx(k), 117), (kx(k), 155)])
    for c in range(CORES):
        body += box(cx(c) - size / 2, 157, size, 32, "dark" if c < lit else "ghost", 5) + text(cx(c), 178, "跑" if c < lit else "閒", "w" if c < lit else "s")
    drawn = svg(w, 192, f"{name}：最多 {lit} 條同時執行，一條去等 I/O 後剩 {after} 條", body)
    return drawn, lit, after


MODELS = (("多對一 many-to-one", (0,) * 6), ("多對多 many-to-many（這裡是 2 條核心執行緒）", (0, 0, 0, 1, 1, 1)), ("一對一 one-to-one", tuple(range(6))))


def thread_models():
    def panes(w):
        out = ""
        for i, (name, links) in enumerate(MODELS, 1):
            drawn, lit, after = model_row(name, links, w)
            title, _, sub = name.partition(" ")
            sub = sub.replace("（這裡是 2 條核心執行緒）", f"，這裡用 {max(links) + 1} 條")
            waits = max(links) + 1 - lit
            out += pane(f"{no(i)}{title}<small>{sub}</small>", drawn, verdict(f"一條去等 I/O，排隊的補上，仍有 {after} 條能跑" if waits else f"一條去等 I/O，剩 {after} 條能跑" if after else f"✗ 一條去等 I/O，剩 {after} 條，全部停住"), f"{lit} 條<small>同時跑</small>")
        return out
    return figure("同時能跑幾條，看<b>核心執行緒和 CPU 核心哪個少</b>",
                  f'<p class="given">題目條件：{USERS} 條使用者執行緒、{CORES} 個 CPU 核心。綠框是分到 CPU 的核心執行緒，斜線是還在排隊的。</p>'
                  + by_width(f'<div class="grid three">{panes(306)}</div>', f'<div class="grid">{panes(600)}</div>', f'<div class="grid">{panes(306)}</div>'),
                  "作業系統只看得到中間那一排。多對一時，核心以為只有一條，所以一條卡住就全部停住。",
                  ["os/user-level thread", "os/kernel-level thread", "os/thread", "os/CPU", "!CPU 核心|CPU 核心 core=CPU 裡真正執行指令的單位，一個核心同一刻只跑一條", "!I/O|輸入輸出 input/output=讀檔、網路這類動作，要等裝置做完"], "作業系統・執行緒")


def core_lanes(w, rows, total):
    left = 52
    cell, body = (w - left - 4) / total, ""
    x = lambda v: left + v * cell
    for i, (name, blocks) in enumerate(rows):
        y = 28 + i * 44
        body += text(0, y + 22, name, "b", "start") + box(x(0), y, cell * total, 34, "ghost", 5)
        for k, who in enumerate(blocks):
            body += box(x(k) + 1, y, cell - 2, 34, "dark" if who == "A" else "p2", 4) + text(x(k + .5), y + 22, who, "w" if who == "A" else "b")
    y = 28 + 44 * 2      # 兩張圖的時間刻度對齊
    body += f'<path class="tick hot2" d="M{x(1.5):g} 20V27' + "".join(f"M{x(1.5):g} {62 + i * 44}v{10 if i + 1 < len(rows) else 8}" for i in range(len(rows))) + '"/>'
    running = "、".join(blocks[1] for _, blocks in rows)
    body += text(x(1.5), 14, f"這一刻：{running} 在跑", "c t13", "middle" if x(1.5) > 70 else "start")
    done = max(len(b) for _, b in rows)
    body += "".join(text(x(v), y + 10, v, "t13 " + ("b" if v == done else "s"), "end" if v == total else "middle") for v in range(0, total + 1, 2))
    return svg(w, y + 16, f"{len(rows)} 個核心，{done} 格做完", body)


def concurrency():
    one, both = (("CPU 1", "ABABABAB"),), (("CPU 1", "AAAA"), ("CPU 2", "BBBB"))
    assert sorted("".join(b for _, b in one)) == sorted("".join(b for _, b in both))
    draw = lambda rows: by_width(*(core_lanes(w, rows, 8) for w in (440, 306, 306)))
    return figure("並行：兩件事<b>都有進展</b>，輪流也算；平行：<b>同一刻一起跑</b>",
                  '<p class="given">題目條件：A、B 兩件事各要 4 格時間。由左到右是時間。</p>'
                  + two(pane(f"{no(1)}並行 concurrency<small>一個核心輪流做，兩件事都有進展</small>", draw(one), "", f"{len(one[0][1])} 格<small>做完</small>"),
                        pane(f"{no(2)}平行 parallelism<small>兩個核心，各做各的</small>", draw(both), "", f"{len(both[0][1])} 格<small>做完</small>")),
                  "只有一個核心時，做得到並行，做不到平行。",
                  ["os/concurrency", "os/parallelism", "os/context switch", "!CPU 1、2|CPU 核心 core=CPU 裡真正執行指令的單位，一個核心同一刻只跑一件事"], "作業系統・執行緒")


# ---- 行程 ----
AND_FORK = (("P0", "P1", 0), ("P0", "P2", 1), ("P0", "P3", 2))
OR_FORK = (("P0", "P2", 2), ("P0", "P1", 0), ("P1", "P4", 2), ("P1", "P3", 1))


def fork_rows(w, births, notes, skip=None):
    """一個行程一條線，全部拉到右邊同一條界線並編號。births：[(父, 子, 第幾欄)]，由上到下；skip：(行程, 第幾欄, 說明)。"""
    names, born = ["P0"] + [c for _, c, _ in births], {c: k for _, c, k in births}
    end = w - 24 - max(fx.width(s, 13) for s in notes.values())
    first, last = 44, end - 62
    x = lambda k: first + k * (last - first) / 2
    y = {n: 62 + i * 38 for i, n in enumerate(names)}
    bottom = y[names[-1]]
    body = "".join(text(x(k), 15, s, "b t13") + f'<path class="tick" stroke-dasharray="3 3" d="M{x(k):g} 22V{bottom + 14}"/>' for k, s in enumerate(("第1個", "第2個", "區塊內")))
    for i, n in enumerate(names, 1):
        begin = 1 if n == "P0" else x(born[n]) + 16
        body += line([(begin + 30, y[n]), (end - 3, y[n])]) + box(begin, y[n] - 12, 28, 24, "box" if n == "P0" else "good", 5) + text(begin + 14, y[n] + 5, n, "b t13")
        body += f'<circle class="dark" cx="{end + 9:g}" cy="{y[n]}" r="9"/>' + text(end + 9, y[n] + 5, i, "w t13") + text(end + 22, y[n] + 5, notes[n], "t13 m", "start")
    for parent, child, k in births:
        body += line([(x(k), y[parent]), (x(k), y[child]), (x(k) + 15, y[child])]) + f'<circle class="dark" cx="{x(k):g}" cy="{y[parent]}" r="4.5"/>'
    if skip:
        name, k, words = skip
        body += f'<circle class="box" cx="{x(k):g}" cy="{y[name]}" r="4.5"/>' + text(x(k), y[name] - 13, words, "t13 c")
    return svg(w, bottom + 18, f"最後有 {len(names)} 個行程", body)


FORKS = (("if (fork() &amp;&amp; fork()) { fork(); }", "兩個都不是 0，才進區塊", AND_FORK,
          {"P0": "都不是 0", "P1": "第1個是 0", "P2": "第2個是 0", "P3": "區塊內生的"}, None),
         ("if (fork() || fork()) { fork(); }", "有一個不是 0，就進區塊", OR_FORK,
          {"P0": "第1個就真", "P2": "區塊內生的", "P1": "第2個才真", "P4": "區塊內生的", "P3": "兩個都是 0"}, ("P0", 1, "第1個已真，跳過")))


def fork_tree():
    def panes(w):
        return "".join(pane(f"{no(i)}<code>{code}</code><small>{note}</small>", fork_rows(w, births, notes, skip), "", f"{len(births) + 1} 個<small>行程</small>")
                       for i, (code, note, births, notes, skip) in enumerate(FORKS, 1))
    return figure("碰到 fork 就多一條線：<b>最後有幾條，就是幾個行程</b>",
                  '<p class="given">題目條件：每次 fork 都成功。由左到右是程式往下走，圓點是呼叫 fork，右邊的號碼是第幾條線。</p>'
                  + by_width(two(panes(440)), f'<div class="grid">{panes(600)}</div>', f'<div class="grid">{panes(312)}</div>'),
                  "子行程從 fork 的下一步開始跑，<b>不會從頭來過</b>。它拿到 0，父行程拿到子行程的編號，所以兩邊的判斷結果不同。",
                  ["os/process", "!fork()|複製行程=複製出一個子行程；父子都從這裡繼續往下", "!P0|原行程=一開始執行這段程式的行程", "!0|子行程的回傳值=在條件裡算「假」；父行程拿到的編號不是 0，算「真」", "!短路求值|短路求值 short-circuit=左邊已經決定結果，右邊就不做：&& 左邊假、|| 左邊真"], "作業系統・行程")


STATES = {"new": ("新建", "new"), "ready": ("就緒 ready", "只差 CPU"), "run": ("執行 running", "正在用 CPU"), "exit": ("終止", "exit"), "wait": ("等待 waiting", "在等 I/O 或事件")}


def states_wide(w):
    big, small = (190, 110) if w > 700 else (136, 70)
    gap = (w - 2 * big - 2 * small - 2) / 3 if w > 700 else 0
    if w > 700:
        xs = {"new": 1, "ready": 1 + small + gap * .75, "run": 1 + small + big + gap * 2.25, "exit": w - small - 1}
    else:
        xs = {"new": 1, "ready": 124, "run": 360, "exit": w - small - 1}
    wx = (xs["ready"] + xs["run"] + big) / 2 - big / 2
    y, h, low = 34, 64, 194
    place = {k: (v, y, small if k in ("new", "exit") else big, h) for k, v in xs.items()} | {"wait": (wx, low, big, h)}
    style = {"run": "dark", "ready": "wait"}
    right, left = xs["ready"] + big, xs["run"]
    body = line([(xs["new"] + small + 2, y + 32), (xs["ready"] - 3, y + 32)]) + line([(xs["run"] + big + 2, y + 32), (xs["exit"] - 3, y + 32)])
    mid = lambda a, b: (a + b) / 2
    body += text(mid(xs["new"] + small, xs["ready"]), y + 22, "載入", "t13 m") + text(mid(xs["run"] + big, xs["exit"]), y + 22, "結束", "t13 m")
    body += line([(right + 2, y + 16), (left - 3, y + 16)]) + line([(left - 2, y + 48), (right + 3, y + 48)])
    body += text(mid(right, left), y + 5, "排程器選中", "t13 b") + text(mid(right, left), y + 68, "時間到或被搶占", "t13 b")
    a, b = xs["run"] + big * .6, xs["ready"] + big * .4
    body += line([(a, y + h + 1), (a, low + 32), (wx + big + 3, low + 32)]) + label(a, 150, "要等 I/O 或事件", "b", fill="#fff")
    body += line([(wx - 2, low + 32), (b, low + 32), (b, y + h + 3)], True) + label(b, 150, "等到了，先回去排隊", "c", fill="#fff")
    c = mid(right, left)
    d = xs["run"] + big * .1
    body += line([(c, low - 2), (c, 148), (d, 148), (d, y + h + 2)], False, True) + label(c, 175, "✗ 不能直接執行", "b", fill="#fff")
    for k, (px, py, pw, ph) in place.items():
        body += lines(px, py, pw, ph, STATES[k], style.get(k, "box"), "w" if k == "run" else "")
    return svg(w, low + h + 4, "行程五狀態與合法的轉換", body)


def states_narrow(w):
    body = lines(1, 4, 62, 48, STATES["new"]) + lines(w - 63, 4, 62, 48, STATES["exit"])
    body += lines(1, 112, 112, 60, STATES["ready"], "wait") + lines(w - 113, 112, 112, 60, STATES["run"], "dark", "w") + lines(w / 2 - 62, 276, 124, 60, STATES["wait"])
    body += line([(32, 54), (32, 109)]) + text(40, 86, "載入", "t13 m", "start") + line([(w - 32, 110), (w - 32, 55)]) + text(w - 40, 86, "結束", "t13 m", "end")
    body += line([(116, 128), (w - 116, 128)]) + text(w / 2, 106, "排程器選中", "t13 b") + line([(w - 115, 156), (116, 156)]) + text(w / 2, 186, "時間到或被搶占", "t13 b")
    body += line([(w - 32, 174), (w - 32, 306), (w / 2 + 65, 306)]) + label(w - 5, 226, "要等 I/O", "b", "end", "#fff") + label(w - 5, 244, "或事件", "b", "end", "#fff")
    body += line([(w / 2 - 64, 306), (32, 306), (32, 175)], True) + label(4, 226, "等到了，", "c", "start", "#fff") + label(4, 244, "先回去排隊", "c", "start", "#fff")
    body += line([(w / 2, 274), (w / 2, 206), (w / 2 + 72, 206), (w / 2 + 72, 175)], False, True) + label(w / 2, 232, "✗ 不能", "b", fill="#fff") + label(w / 2, 250, "直接執行", "b", fill="#fff")
    return svg(w, 340, "行程五狀態與合法的轉換", body)


def five_states():
    return figure("等 I/O 的行程做完後，要<b>先回就緒排隊</b>，不能直接執行", by_width(states_wide(960), states_wide(620), states_narrow(340)),
                  "就緒也不會直接變成等待：要正在執行，才可能發出 I/O。",
                  ["os/ready", "os/waiting", "os/process", "os/dispatch=排程器選中之後，把 CPU 交給它的動作", "os/preemptive", "os/CPU", "!I/O|輸入輸出 input/output=讀檔、鍵盤、網路這類動作", "!排程器|排程器 scheduler=從就緒的行程裡挑下一個上 CPU 的程式"], "作業系統・行程")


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
    mixed = stats(*MIXED)
    assert (mixed["A"]["waiting"], mixed["B"]["waiting"]) == (2, 3)
    assert [model_row(n, links)[1:] for n, links in MODELS] == [(1, 0), (2, 1), (4, 4)]
    # 有限等待各列：臨界區不可重疊，插隊只在 P0 等待時計數
    for code, _, lanes, _, _ in BOUNDED:
        for column in zip(*(s for _, s in lanes)):
            assert sum(c == "C" or c.isdigit() for c in column) <= 1, (code, column)
        for _, states in lanes[1:]:
            assert all(lanes[0][1][i] == "W" for i, c in enumerate(states) if c.isdigit()), code
    simulate_peterson()
    # 逐步圖：RR 圖上畫的隊伍，要等於下一步真正的隊伍
    _, steps = queue_steps("RR")
    for (_, name, queue, _, _, fresh, left), after in zip(steps, steps[1:]):
        assert [*queue, *(n for n, _ in fresh), *([name] if left else [])] == [after[1], *after[2]], (name, after)
    _, steps = queue_steps("SRTF")
    assert all(remain[name] <= remain[n] for _, name, queue, remain, *_ in steps for n in queue)
    # count++：照順序真的做一遍，和圖上寫的值一樣
    done = run_count([(who, words[0]) for who, words, *_ in RACE])
    assert [(str(register), str(memory)) for _, _, register, memory in done] == [(words.split()[1], value) if " " in words else (words[-1], value) for _, words, value, *_ in RACE]
    assert (done[-1][3], run_count(GOOD_ORDER)[-1][3]) == (6, 7)
    assert len(MODELS) == 3 and all(len(links) == USERS for _, links in MODELS)
    assert (count_processes("&&"), count_processes("||")) == (len(AND_FORK) + 1, len(OR_FORK) + 1) == (4, 5)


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


def count_processes(expression):
    """真的照 C 的短路規則展開 if (fork() ? fork()) { fork(); }，數最後有幾個行程。"""
    done = 0
    todo = [()]                        # 每個行程已拿到的回傳值；fork 一次就分成 1（父）和 0（子）
    while todo:
        got = todo.pop()
        first = got[0] if got else None
        need_second = first is not None and bool(first) == (expression == "&&")
        asked = 1 + need_second
        if first is None or len(got) < asked:
            todo += [got + (1,), got + (0,)]
            continue
        value = got[1] if need_second else first
        done += 2 if value else 1      # 進區塊再 fork 一次
    return done


if __name__ == "__main__":
    selftest()
    print("OK hw_os", len(STEP), "張")
