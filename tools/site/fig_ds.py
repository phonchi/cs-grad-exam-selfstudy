"""資料結構、演算法的概念圖。"""
from collections import deque
from math import hypot

from fig_base import figure, trace
from fx import box, by_width, line, svg, text


def responsive(draw):
    return by_width(*(draw(w) for w in (900, 600, 320)))


def given(condition):
    return f'<p class="given">題目條件：{condition}</p>'


def node(x, y, value, style="box", radius=24):
    color = {"hot": "c", "dark": "w", "good": "o"}.get(style, "b")
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{radius}" class="{style}"/>'
            + text(x, y + 6, value, color + " t16"))


def connect(start, end, radius=24, directed=False):
    """圓與圓之間的直線，兩端停在圓周上。"""
    (x, y), (u, v) = start, end
    k = radius / hypot(u - x, v - y)
    near = k + (.04 if directed else 0)
    return line([(x + (u - x) * k, y + (v - y) * k), (u - (u - x) * near, v - (v - y) * near)], arrow=directed)


def sorting():
    def comparison(insertion, selection, left=(), right=()):
        def draw(w):
            panels = []
            size = w if w == 320 else (w - 48) / 2
            for i, (name, values, active) in enumerate((
                    ("插入排序", insertion, left), ("選擇排序", selection, right)), 1):
                centers = [(j + .5) * size / len(values) for j in range(len(values))]
                body = ""
                for j, (x, value) in enumerate(zip(centers, values)):
                    span = size / len(values) - 18
                    style = "dark" if j in active else "box"
                    body += box(x - span / 2, 35, span, 44, style)
                    body += text(x, 64, value, "t20 " + ("w" if j in active else "b"))
                a, b = (centers[values.index(key)] for key in ("2a", "2b"))
                same = a < b
                body += line([(a, 79), (a, 100), (b, 100), (b, 79)], not same, arrow=False)
                body += text(size / 2, 128, "起始：2a 在 2b 前" if not active else
                             "✓ 2a 仍在 2b 前" if same else "✗ 2a 跑到 2b 後",
                             "t16 " + ("o" if same else "c"))
                if len(active) == 2:
                    body += line([(centers[0], 35), (centers[0], 12),
                                  (centers[-1], 12), (centers[-1], 35)], arrow=False)
                    body += text(size / 2, 29, "交換", "t16 b")
                panels.append(f'<div class="pane"><p>{i}．{name}</p>{svg(size, 140, name, body)}</div>')
            return '<div class="grid two">' + "".join(panels) + '</div>'
        return responsive(draw)

    initial = ("2a", "2b", "1")
    frames = [
        ("起始：2a 在 2b 前", comparison(initial, initial)),
        ("插入 2b 時保留相等鍵的順序。選擇排序將最小的 1 與首項 2a 交換。",
         comparison(initial, ("1", "2b", "2a"), (1,), (0, 2))),
        ("插入 1 時把兩個 2 向右移。選擇排序在剩餘區間取第一個最小值 2b。",
         comparison(("1", "2a", "2b"), ("1", "2b", "2a"), (0,), (1,))),
    ]
    return figure("插入排序保留同鍵順序，選擇排序的交換可能<b>顛倒順序</b>",
                  given(f"由小到大排 {'、'.join(initial)}，同鍵時選第一個最小值。深色＝這一步動到的那筆。") + trace(frames),
                  "插入排序若連相等的鍵也往右移，就可能失去穩定性。",
                  ["ds/insertion sort", "ds/selection sort", "ds/stable=相同鍵值的資料排序後仍維持原順序",
                   "!2a、2b|同鍵資料=數字是排序用的鍵值，字母用來辨認兩筆資料"],
                  "資料結構・排序穩定性")


def avl():
    frames = []
    order = (30, 10, 20)
    stages = (
        ("插入 20 後，30 的左子樹較高 2 層，左子節點 10 又向右偏。",
         [(30, 10), (10, 20)], 30),
        ("先對左子節點 10 左旋，20 接替 10，10 成為 20 的左子節點。",
         [(30, 20), (20, 10)], 20),
        ("再對 30 右旋，20 成為根，左右子節點分別是 10 與 30。",
         [(20, 10), (20, 30)], 20),
    )
    for description, edges, active in stages:
        def draw(w):
            center = w * (.5 if w == 320 else .32)
            step = min(w / 5, center * .4)
            positions = {edges[0][0]: (center, 30)}
            depth = {edges[0][0]: 0}
            for parent, child in edges:
                depth[child] = depth[parent] + 1
                x, y = positions[parent]
                positions[child] = (x + (step if child > parent else -step), y + 92)
            body = "".join(connect(positions[a], positions[b]) for a, b in edges)
            for value, (x, y) in positions.items():
                body += node(x, y, value, "hot" if value == active else "box")
            if active == order[0]:
                left = max(d for v, d in depth.items() if v <= active)
                right = max(d for v, d in depth.items() if v >= active)
                body += text(center + 32, 36, f"左高 {left}、右高 {right}", "b", "start")
            bottom = max(y for _, y in positions.values())
            y = bottom + 66 if w == 320 else (30 + bottom) / 2 - 10
            x = center if w == 320 else w * .78
            body += text(x, y, "中序走訪", "t16 b")
            for j, value in enumerate(sorted(order)):
                cx = x + (j - 1) * 78
                body += box(cx - 23, y + 14, 46, 38)
                body += text(cx, y + 39, value, "t16 b")
                if j:
                    body += line([(cx - 55, y + 33), (cx - 23, y + 33)])
            return svg(w, max(bottom + 36, y + 60), description, body)
        frames.append((description, responsive(draw)))
    return figure("AVL 樹遇到左重右偏（LR 型）時，先左旋再右旋，<b>中序順序不變</b>",
                  given("依序插入 " + "、".join(map(str, order)) + "。") + trace(frames),
                  "先找離新節點最近的失衡節點，再沿著插入路徑判斷旋轉方向。",
                  ["ds/AVL=每個節點的左右子樹高度最多差一層", "ds/rotation=重接父子關係來調整樹高",
                   "ds/inorder=先讀左子樹，再讀節點，最後讀右子樹", "ds/root", "ds/subtree=從某個節點往下的整棵樹",
                   "ds/node=樹上存放資料的位置", "ds/height=這裡按層數計算，空樹高度為 0",
                   "!失衡=左右高度差超過 1", "!LR 型=插入路徑從失衡節點先往左再往右"],
                  "資料結構・平衡搜尋樹")


def bfs():
    adjacent = {"A": ("B", "C"), "B": ("D",), "C": ("D",), "D": ()}
    edges = [(vertex, neighbor) for vertex, neighbors in adjacent.items() for neighbor in neighbors]
    distance = {"A": 0}
    parent = {}
    queue = deque(["A"])
    visited = set()
    frames = []

    def snapshot(description):
        states = {vertex: "active" if vertex == queue[0] else "queued" for vertex in queue}
        states.update((vertex, "visited") for vertex in visited)
        def draw(w):
            mobile = w == 320
            x = w * (.5 if mobile else .25)
            gap = w * (.28 if mobile else .16)
            positions = {"A": (x, 30), "B": (x - gap, 122), "C": (x + gap, 122), "D": (x, 214)}
            body = ""
            for a, b in edges:
                body += connect(positions[a], positions[b], directed=True)
            for v, (cx, cy) in positions.items():
                state = states.get(v)
                style = {"active": "dark", "queued": "p2", "visited": "good"}.get(state, "box")
                body += node(cx, cy, v, style)
                if state == "visited":
                    body += text(cx + 36, cy + 6, "✓", "o t16")
            cx = x if mobile else w * .75
            top = 270 if mobile else 12
            body += text(cx, top + 16, "佇列（深色為下一個）", "t16 b")
            for i, v in enumerate(queue or ["空"]):
                px = cx + (i - (len(queue) - 1) / 2) * 50 if queue else cx
                first = i == 0 and bool(queue)
                body += box(px - 22, top + 28, 44, 38, "dark" if first else "p2" if queue else "box")
                body += text(px, top + 53, v, "t16 " + ("w" if first else "b"))
            body += text(cx, top + 95, "✓ 已展開　" + ("、".join(sorted(visited)) or "無"), "t16 o")
            body += text(cx, top + 137, "頂點的距離／前驅", "t16 b")
            for i, v in enumerate(positions):
                px = cx + (i - 1.5) * (w * .23 if mobile else w * .112)
                body += text(px, top + 164, v, "t16 b")
                value = f'{distance.get(v, "—")}／{parent.get(v, "—")}'
                body += text(px, top + 193, value, "t16")
            if queue:
                offset = 32 + (len(queue) - 1) * 25
                body += text(cx - offset, top + 52, "前端", "m", "end")
                body += text(cx + offset, top + 52, "尾端", "m", "start")
            return svg(w, top + 210 if mobile else 250, description, body)
        frames.append((description, responsive(draw)))

    snapshot("將起點 A 入列，距離設為 0。")
    while queue:
        vertex = queue.popleft()
        discovered = []
        for neighbor in adjacent[vertex]:
            if neighbor in distance:
                continue
            distance[neighbor] = distance[vertex] + 1
            parent[neighbor] = vertex
            queue.append(neighbor)
            discovered.append(neighbor)
        visited.add(vertex)
        outcome = "依序加入 " + "、".join(discovered) if discovered else "沒有發現新頂點"
        snapshot(f"取出並展開 {vertex}，{outcome}。")

    return figure("BFS 按入列順序展開頂點，<b>第一次入列就記下前驅</b>",
                  given("從 A 出發，按字母順序查看鄰點，距離按邊數計算。")
                  + '<ul class="key"><li>綠 ✓＝已展開</li><li>深色＝下一個取出</li><li>米色＝在佇列等</li></ul>'
                  + trace(frames),
                  "從 C 再看到 D 時，D 已經入列，所以不會改寫它的前驅。",
                  ["ds/BFS=先走訪離起點近的頂點", "ds/queue=從尾端加入，從前端取出", "ds/FIFO",
                   "ds/vertex", "ds/directed graph=只能沿箭頭方向走", "ds/dequeue",
                   "ds/traversal=依規則逐一查看頂點", "!距離／前驅|走訪紀錄=左邊是從起點走過的邊數，右邊是首次發現此點的頂點"],
                  "資料結構與演算法・圖的走訪")


def growth():
    factor = 4
    samples = (factor // 2, factor, factor * 2)
    limit = samples[-1]
    values = [(factor * n, n * n) for n in range(limit + 1)]

    def draw(w):
        mobile = w == 320
        right = w - 28 if mobile else w * .61
        bottom = 250
        x = lambda n: 36 + n * (right - 36) / limit
        y = lambda count: bottom - count * 200 / max(values[-1])
        body = text(4, 20, "操作次數", "t16 b", "start")
        body += line([(36, bottom), (36, 32)]) + line([(36, bottom), (right + 15, bottom)])
        body += text(right + 15, bottom + 23, "n", "t16 b")
        for n in (0, *samples):
            body += text(x(n), bottom + 23, n, "t16")
            if n:
                count = n * n
                body += text(25, y(count) + 5, count, "t16", "end")
        count = values[-1][0]
        body += text(25, y(count) + 5, count, "t16", "end")
        for i in range(2):
            curve = [(x(k / 4), y((factor * k / 4, (k / 4) ** 2)[i])) for k in range(limit * 4 + 1)]
            dash = ' stroke-dasharray="6 4"' if i else ""
            body += (f'<path d="M{" L".join(f"{u:.1f} {v:.1f}" for u, v in curve)}" fill="none" stroke="#3d3d3a" stroke-width="2.4"{dash}/>')
            body += text(x(limit) - (0 if i else 4), y(values[limit][i]) - 10, (f"{factor}n", "n²")[i], "t16 b", "end" if i else "middle")
        for n, pair in enumerate(values[1:], 1):
            for count in pair:
                body += f'<circle cx="{x(n):g}" cy="{y(count):g}" r="3" class="dark"/>'
        cx, cy = x(factor), y(factor**2)
        body += f'<circle cx="{cx:g}" cy="{cy:g}" r="6" class="hot"/>'
        body += text(cx - 40, cy - 15, f"({factor}, {factor**2})", "c t16")
        panel = w / 2 if mobile else min(w * .84, w - 110)
        top = 320 if mobile else 80
        columns = (panel - 72, panel - 6, panel + 62)
        for cx, title in zip(columns, ("n", f"{factor}n", "n²")):
            body += text(cx, top - 12, title, "t16 b")
        for i, n in enumerate(samples):
            yy = top + i * 48
            a, b = values[n]
            relation = "=" if a == b else "<" if a < b else ">"
            body += box(panel - 104, yy, 208, 36, "hot" if a == b else "band")
            for cx, value in zip(columns, (n, a, b)):
                body += text(cx, yy + 24, value, "t16 b")
            body += text(panel + 28, yy + 24, relation, "t16")
        return svg(w, max(286, top + 150), "兩種操作次數在正整數輸入下的比較", body)
    return figure(f"n 超過 {factor} 時，<b>n² 的操作次數多於 {factor}n</b>",
                  given(f"輸入規模 n 為正整數，比較 {factor}n 與 n²。") + responsive(draw),
                  f"{factor}n 和 n² 都除以 n，就是比 {factor} 和 n。",
                  ["!n|輸入規模=這次要處理的資料筆數", f"!{factor}n、n²|操作次數=兩種做法各自執行的次數"],
                  "演算法・成長率")


def recurrence():
    n = 8
    levels = n.bit_length()

    def draw(w):
        mobile = w == 320
        span = w if mobile else w * .66
        gap = 74
        cx = w / 2 if mobile else (span + w) / 2 + 6
        body, previous = "", []
        body += text(cx, 302 if mobile else 20, "節點數 × 每個成本", "t16 b")
        base = 30 if mobile else 54
        for i in range(levels):
            count = 2**i
            cost = n // count
            radius = 17 if mobile else 22
            row = [((j + .5) * span / count, base + gap * i) for j in range(count)]
            for j, point in enumerate(row):
                if previous:
                    body = connect(previous[j // 2], point, radius) + body
                body += node(*point, cost, radius=radius)
            previous = row
            y = 316 + i * 40 if mobile else base + gap * i - 17
            if not mobile:
                body = line([(row[-1][0] + radius + 4, base + gap * i), (cx - 100, base + gap * i)], dash=True, arrow=False) + body
            body += box(cx - 96, y, 192, 34, "band")
            body += text(cx, y + 23, (f"第 {i} 層　" if mobile else "") + f"{count} × {cost} = {count * cost}", "t16 b")
        bottom = 316 + levels * 40 + 24 if mobile else base + gap * (levels - 1) + 52
        body += text(cx, bottom, f"{levels} 層 × {n} = {levels * n}", "t20 c")
        return svg(w, bottom + 14, "遞迴樹各層的節點與成本", body)
    return figure("遞迴樹每層合計 n，<b>總成本是 n × (log₂ n + 1)</b>",
                  given(f"T(n) = 2T(n/2) + n，n 是 2 的次方，T(1) = 1。以 n = {n} 計算各層成本。")
                  + responsive(draw),
                  "圓內是那個子問題自己花的工。層數是 log₂ n 再加 1，因為最上面那層也要算；最常漏掉的就是這個 1。",
                  ["algo/recurrence=用較小的問題成本來表示目前的成本", "algo/recursion tree=把每次拆分畫成分支",
                   "ds/leaf=最下面一層，n 已經切到 1", "ds/node=這裡代表一個子問題", "!n|問題規模=最初的資料筆數",
                   "!T(n)|總成本=連同所有子問題一起算的操作次數"],
                  "演算法・遞迴式")


FIGURES = {"ds.sort.compare": sorting, "ds.tree.avl": avl, "ds.graph.traversal": bfs, "algo.graph.traversal": bfs,
           "algo.analysis.asymp": growth, "algo.analysis.recurrence": recurrence}
