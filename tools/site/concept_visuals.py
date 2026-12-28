"""Small, standalone figures and worked traces for the concept tabs."""

from collections import deque
from html import escape
from math import atan2, degrees, hypot

from net_sec_visuals import build as net_sec_figures


WIDTH, HEIGHT = 360, 180


def figure(title, body, caption):
    return (f'<figure class="concept-figure"><h5>{title}</h5>{body}'
            f'<figcaption>{caption}</figcaption></figure>')


def diagram(label, nodes, lines):
    """Position a labelled HTML drawing in a fixed-ratio, responsive box."""
    drawing = []
    for (x, y), (end_x, end_y), style in lines:
        dx, dy = end_x - x, end_y - y
        angle = degrees(atan2(dy, dx))
        drawing.append(f'<span class="drawing-line {style}" style="left:{x / WIDTH:.2%};'
                       f'top:{y / HEIGHT:.2%};width:{hypot(dx, dy) / WIDTH:.2%};'
                       f'transform:rotate({angle:.2f}deg)"></span>')
    for (x, y), text, style in nodes:
        drawing.append(f'<span class="drawing-label {style}" style="left:{x / WIDTH:.2%};'
                       f'top:{y / HEIGHT:.2%}">{text}</span>')
    return f'<div class="concept-drawing" role="img" aria-label="{escape(label)}">{"".join(drawing)}</div>'


def network(label, positions, edges, states=None, directed=False):
    states = states or {}
    nodes = [(point, name, "node " + states.get(name, "")) for name, point in positions.items()]
    lines = []
    for source, target in edges:
        x, y = positions[source]
        end_x, end_y = positions[target]
        length = hypot(end_x - x, end_y - y)
        trim = min(17 if directed else 13, length / 3)
        dx, dy = (end_x - x) * trim / length, (end_y - y) * trim / length
        lines.append(((x + dx, y + dy), (end_x - dx, end_y - dy), "arrow" if directed else ""))
    return diagram(label, nodes, lines)


def trace(frames):
    controls = ('<div class="controls-bar trace-controls" hidden>'
                '<button type="button" class="btn" data-trace-previous>上一步</button>'
                '<button type="button" class="btn btn-step" data-trace-next>下一步</button>'
                '<button type="button" class="btn" data-trace-reset>重設</button></div>'
                '<p class="trace-status" role="status" hidden></p>')
    steps = []
    for index, (description, body) in enumerate(frames, 1):
        steps.append(f'<div class="trace-step" data-trace-step="{index}">'
                     f'<p class="trace-description">{escape(description)}</p>{body}</div>')
    return '<div class="concept-trace">' + controls + "".join(steps) + '</div>'


def tiles(values, active=()):
    highlight = ' class="active"'
    items = [f'<li{highlight if i in active else ""}>{escape(value)}</li>' for i, value in enumerate(values)]
    return f'<ol class="concept-tiles">{"".join(items)}</ol>'


def sorting():
    def comparison(insertion, selection, left=(), right=()):
        return ('<div class="concept-pair">'
                f'<div><strong>插入排序</strong>{tiles(insertion, left)}</div>'
                f'<div><strong>選擇排序</strong>{tiles(selection, right)}</div></div>')

    initial = ("2a", "2b", "1")
    frames = [
        ("鍵值 2 出現兩次，原本 2a 排在 2b 前。", comparison(initial, initial)),
        ("插入 2b 時保留相等鍵的順序。選擇排序將最小的 1 與首項 2a 交換。",
         comparison(initial, ("1", "2b", "2a"), (1,), (0, 2))),
        ("插入 1 時把兩個 2 向右移。選擇排序在剩餘區間取第一個最小值 2b。",
         comparison(("1", "2a", "2b"), ("1", "2b", "2a"), (0,), (1,))),
    ]
    return figure("同鍵資料的排序順序", trace(frames),
                  "a、b 標出原資料的身分。這裡的插入排序只移動嚴格大於待插入鍵的資料；"
                  "選擇排序把找到的最小值與區間首項交換。檢查排序後兩個 2 的相對順序。")


def avl():
    frames = []
    stages = (
        ("插入 20 後，30 的左子樹較高 2 層，左子節點 10 又向右偏。",
         {"30": (210, 26), "10": (116, 82), "20": (160, 147)}, [("30", "10"), ("10", "20")], "30"),
        ("先對左子節點 10 左旋，20 接替 10，10 成為 20 的左子節點。",
         {"30": (226, 26), "20": (156, 82), "10": (84, 147)}, [("30", "20"), ("20", "10")], "20"),
        ("再對 30 右旋，20 成為根，左右子節點分別是 10 與 30。",
         {"20": (180, 55), "10": (100, 128), "30": (260, 128)}, [("20", "10"), ("20", "30")], "20"),
    )
    for description, positions, edges, active in stages:
        graph = network(description, positions, edges, {active: "active"})
        frames.append((description, graph + '<p class="trace-readout">中序順序 <strong>10 → 20 → 30</strong></p>'))
    return figure("AVL 左右雙旋轉", trace(frames),
                  "依序插入 30、10、20。每一步都可沿左子樹、根、右子樹讀出圖下的中序順序。")


def bfs():
    positions = {"A": (180, 28), "B": (103, 90), "C": (257, 90), "D": (180, 151)}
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
        graph = network("有向邊 A 到 B、A 到 C、B 到 D、C 到 D。下方列出目前的搜尋狀態。",
                        positions, edges, states, directed=True)
        columns = [f'<div><dt>{vertex}</dt><dd>{distance.get(vertex, "—")}／{parent.get(vertex, "—")}</dd></div>'
                   for vertex in positions]
        pending = " → ".join(queue) or "空"
        finished = "、".join(sorted(visited)) or "無"
        readout = (f'<p class="trace-readout"><strong>佇列</strong> {pending}　'
                   f'<strong>已展開</strong> {finished}</p>'
                   '<p class="trace-readout">各頂點的距離／前驅</p>'
                   f'<dl class="concept-values">{"".join(columns)}</dl>')
        frames.append((description, graph + readout))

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

    return figure("廣度優先搜尋的佇列", trace(frames),
                  "以 A 為起點，鄰點依字母排序。藍色是佇列首端，淺底是其餘已排隊頂點；外框標出已展開頂點。"
                  "第一次入列時就記下距離與前驅，所以從 C 再看到 D 時會跳過。圖中的距離以邊數計算。")


def growth():
    def point(n, operations):
        return 42 + n * 34, 146 - operations * 1.7

    points = [((42, 146), "0", "axis-label origin"), ((330, 151), "n", "axis-label"),
              ((53, 22), "操作次數", "axis-label"),
              (point(4, 16), "", "plot-point"), ((198, 134), "(4, 16)", "axis-label")]
    lines = [((42, 146), (325, 146), "arrow"), ((42, 146), (42, 36), "arrow")]
    for formula, style in ((lambda n: 4 * n, "series-linear"), (lambda n: n * n, "series-square")):
        lines.extend((point(n, formula(n)), point(n + 1, formula(n + 1)), style) for n in range(8))
    plot = diagram("橫軸是輸入規模 n，縱軸是操作次數。兩條線在 n 等於 4 時同為 16。", points, lines)
    legend = ('<div class="concept-legend"><span class="series-linear">4n</span>'
              '<span class="series-square">n²</span></div>')
    return figure("操作次數的交叉點", plot + legend,
                  "n 是輸入規模，兩條線畫的是實際次數。n = 2 時，4n = 8、n² = 4；n = 4 時兩者相等；"
                  "n = 8 時，4n = 32、n² = 64。對正整數 n，將 n² 與 4n 同除以 n 就能找出交叉點。")


def recurrence():
    positions = {"n": (180, 27), "n/2₁": (92, 89), "n/2₂": (268, 89),
                 "n/4₁": (46, 151), "n/4₂": (138, 151), "n/4₃": (222, 151), "n/4₄": (314, 151)}
    nodes = [(point, name[:-1] if name != "n" else name, "node") for name, point in positions.items()]
    links = [("n", "n/2₁"), ("n", "n/2₂"), ("n/2₁", "n/4₁"), ("n/2₁", "n/4₂"),
             ("n/2₂", "n/4₃"), ("n/2₂", "n/4₄")]
    tree = diagram("根節點成本 n，第二層兩個 n/2，第三層四個 n/4。每層成本皆為 n。", nodes,
                   [(positions[a], positions[b], "") for a, b in links])
    return figure("每一層花多少成本？", tree,
                  "對 T(n) = 2T(n/2) + n，假設 n 是 2 的次方、T(1) = 1，圖上標出每個子問題當下的成本。"
                  "第 i 層有 2ⁱ 個節點，每個節點花 n/2ⁱ，合計 n。連同葉層共有 log₂ n + 1 層。"
                  "例如 n = 8 時，4 層共花 32。")


def grid(headers, rows):
    heading = "".join(f'<th scope="col">{label}</th>' for label in headers)
    body = "".join(f'<tr><th scope="row">{key}</th>' + "".join(f'<td>{value}</td>' for value in values) + "</tr>"
                   for key, *values in rows)
    return f'<table class="concept-grid"><thead><tr>{heading}</tr></thead><tbody>{body}</tbody></table>'


def pipeline():
    schedule = grid(("指令／時脈", 1, 2, 3, 4, 5, 6, 7), (
        ("載入 lw", "IF", "ID", "EX", "MEM", "WB", "—", "—"),
        ("加法 add", "—", "IF", "ID", '<strong class="trace-hold">等</strong>', "EX", "MEM", "WB"),
    ))
    return figure("緊接載入的加法何時能執行？", schedule,
                  "在具前遞（forwarding）的典型五級管線中，IF 取指、ID 解碼、EX 執行、MEM 存取記憶體、WB 寫回。"
                  "add 需要 lw 載入的值。值到第 4 拍 MEM 結束才可用，第 4 拍的 EX 留一拍空泡，"
                  "第 5 拍再把資料前遞給 add 的 EX。")


def cache():
    layout = grid(("位址欄位", "標籤", "索引", "區塊內位移"), (
        ("0x2D", "0010", "11", "01"), ("0x2C", "0010", "11", "00"),
    ))
    return figure("兩個位址是否在同一區塊？", layout,
                  "位元組定址，位址 8 位元，4 條快取列採直接對映，每個區塊 4 B。"
                  "因此索引和位移各 2 位元，標籤占剩餘 4 位元。若快取初始為空，先讀 0x2D 會未命中，"
                  "緊接著讀 0x2C 會命中同一區塊的另一個位元組。")


def process():
    flow = diagram("分派 CPU 時由就緒進入執行，時間片用完則返回就緒。執行中若因 I/O 阻塞，"
                   "則進入等待，等 I/O 完成再回就緒。",
                   [((74, 58), "就緒", "node"), ((278, 58), "執行", "node"), ((278, 146), "等待", "node"),
                    ((178, 30), "分派 CPU", "axis-label"), ((178, 83), "時間片用完", "axis-label"),
                    ((305, 102), "阻塞", "axis-label"), ((148, 124), "I/O 完成", "axis-label")],
                   [((100, 51), (250, 51), "arrow"), ((252, 65), (102, 65), "arrow"),
                    ((278, 76), (278, 124), "arrow"), ((252, 142), (97, 77), "arrow")])
    return figure("就緒、執行與等待之間的轉移", flow,
                  "在單核心範例中，就緒行程可執行但正在等 CPU；等待行程須等事件完成，才能回就緒佇列等候分派。"
                  "I/O 是輸入／輸出。")


def hasse():
    graph = network("1 連到 2 和 3；2 和 3 分別連到 6。由下往上讀取整除關係。",
                    {"1": (180, 150), "2": (105, 90), "3": (255, 90), "6": (180, 30)},
                    [("1", "2"), ("1", "3"), ("2", "6"), ("3", "6")])
    relation = grid(("a \\ b", "1", "2", "3", "6"), (
        ("1", "✓", "✓", "✓", "✓"), ("2", "—", "✓", "—", "✓"),
        ("3", "—", "—", "✓", "✓"), ("6", "—", "—", "—", "✓"),
    ))
    return figure("從整除關係表畫出 Hasse 圖", '<div class="concept-pair">' + relation + graph + '</div>',
                  "表格的 ✓ 表示列的 a 整除欄的 b。Hasse 圖只畫覆蓋關係，沿線向上仍可從 1 到 6，"
                  "所以能讀出 1 整除 6。自己整除自己由偏序的反身性得知。")


def projection():
    origin, projected, vector = (60, 147), (148, 59), (192, 103)
    chart = diagram("向量 b 等於 (3,1)，在直線 y 等於 x 上的投影 p 是 (2,2)。"
                    "從 p 指到 b 的殘差 e 是 (1,−1)，和直線垂直。",
                    [((283, 147), "x", "axis-label"), ((60, 20), "y", "axis-label"),
                     ((205, 22), "y = x", "axis-label"), ((128, 45), "p", "axis-label"),
                     ((210, 109), "b", "axis-label"), ((188, 69), "e", "axis-label"),
                     ((48, 172), "0", "axis-label")],
                    [((42, 147), (270, 147), "arrow"), ((60, 159), (60, 31), "arrow"),
                     ((42, 165), (184, 23), "guide"), (origin, vector, "series-linear arrow"),
                     (origin, projected, "series-square arrow"), (projected, vector, "residual arrow")])
    return figure("投影與殘差形成直角", chart,
                  "令 A = (1, 1)ᵀ 為直線方向，b = (3, 1)ᵀ。係數是 (Aᵀb)/(AᵀA) = 4/2 = 2，"
                  "所以投影 p = 2A = (2, 2)ᵀ，殘差 e = b − p = (1, −1)ᵀ，且 Aᵀe = 0。")


def pointers():
    return figure("指標值指向物件，參考是物件的別名", (
        '<div class="concept-flow"><div><code>p</code><br><code>&amp;x</code></div>'
        '<strong aria-hidden="true">→</strong><div><code>x</code>（別名 <code>r</code>）<br><code>7 → 9</code></div></div>'
    ), "先宣告 int x = 7、int* p = &amp;x、int&amp; r = x，再執行 *p = 9。箭頭表示 p 持有 x 的位址。"
       "透過 *p 改寫的是同一個 int 物件，讀 x 或 r 都得到 9。")


def delays():
    bars = []
    for label, transmission in (("6 Mbit/s", 2), ("12 Mbit/s", 1)):
        bars.append(f'<div class="concept-timeline"><strong>{label}</strong>'
                    f'<div class="concept-time-track"><span style="--duration:{transmission}">{transmission}</span>'
                    f'<span style="--duration:8">8</span></div><b>{transmission + 8} ms</b></div>')
    bars.append('<div class="concept-legend"><span class="series-linear">傳輸延遲</span>'
                '<span class="series-square">傳播延遲</span></div>')
    return figure("把 10 ms 拆成兩種延遲", "".join(bars),
                  "封包有 12,000 bit，鏈路傳播需 8 ms，忽略排隊與處理。原速率送完所有位元需 2 ms，"
                  "加倍後需 1 ms。末位元仍要走完同一段鏈路，因此總延遲由 10 ms 降到 9 ms。")


def public_keys():
    body = grid(("目的", "送出端使用的金鑰", "收到端使用的金鑰"), (
        ("加密保密", "收件者的公鑰 → 加密", "收件者的私鑰 → 解密"),
        ("數位簽章", "簽署者的私鑰 → 簽署", "簽署者的公鑰 → 驗章"),
    ))
    return figure("加密與簽章各用誰的金鑰？", body,
                  "例如 Alice 傳資料給 Bob。要讓 Bob 解密，用 Bob 的加密公鑰；"
                  "要讓 Bob 驗證 Alice 的簽章，用 Alice 的簽章私鑰簽署，並由 Bob 用 Alice 的簽章公鑰驗證。")


def bayes():
    start, a, not_a = (30, 90), (132, 49), (132, 131)
    leaves = [(23, "B 0.80"), (69, "Bᶜ 0.20"), (112, "B 0.10"), (157, "Bᶜ 0.90")]
    labels = [(start, "起點", "node"), (a, "A 0.20", "node"), (not_a, "Aᶜ 0.80", "node")]
    labels.extend(((307, y), label, "node") for y, label in leaves)
    lines = [((57, 88), (91, 55), "arrow"), ((57, 92), (91, 125), "arrow")]
    lines.extend(((177, 49 if i < 2 else 131), (257, y), "arrow") for i, (y, _) in enumerate(leaves))
    graph = diagram("起點分成 A，機率 0.20，以及 A 的補事件，機率 0.80。"
                    "由 A 走到 B 的條件機率是 0.80，由 A 的補事件走到 B 的條件機率是 0.10。"
                    "對應的 B 補事件條件機率分別是 0.20 和 0.90。", labels, lines)
    return figure("先沿分支相乘，再加總 B 的兩條路", graph,
                  "A、B 是事件，上標 c 表補事件。第一層是 P(A) 或 P(Aᶜ)，第二層是在該列第一層事件已發生時的條件機率。"
                  "B 的總機率為 0.16 + 0.08 = 0.24；已知 B 時，屬於 A 的比例是 0.16/0.24 = 2/3。")


FIGURES = {
    "ds.sort.compare": sorting, "ds.tree.avl": avl, "ds.graph.traversal": bfs, "algo.graph.traversal": bfs,
    "algo.analysis.asymp": growth, "algo.analysis.recurrence": recurrence,
    "co.datapath.pipeline": pipeline, "co.memory.cache": cache, "os.process.process": process,
    "dm.set.relation": hasse, "la.ortho.ls": projection, "prog.memory.pointers": pointers,
    "net.basic.performance": delays, "sec.crypto.publickey": public_keys, "prob.event.conditional": bayes,
}
FIGURES.update(net_sec_figures(figure, grid, trace))

SIMULATOR_LINKS = {
    "algo.graph.sssp": ("dijkstra", "在 Dijkstra 模擬器逐步追蹤距離"),
    "co.datapath.pipeline": ("pipeline", "在管線模擬器比較前遞開關"),
    "co.memory.cache": ("cache", "在快取模擬器切分位址並檢查命中"),
    "os.memory.alloc": ("paging", "在分頁模擬器練習轉換位址"),
    "os.sched.sched": ("scheduler", "在排程模擬器比較甘特圖與等待時間"),
    "os.memory.replacement": ("replacement", "在頁面置換模擬器比較缺頁次數"),
    "net.internet.addressing": ("subnet", "在子網模擬器練習等長切割"),
}


FLOW_LINKS = {
    "net.basic.layers": ("map", "看分層總圖與封包旅程"), "net.link.ethernet": ("map", "看封包旅程：哪些位址會換"),
    "net.internet.addressing": ("step-subnet", "看借位元切子網的圖"), "sec.basic.goals": ("step-goal", "看五種壞事的圖"),
    "sec.crypto.symmetric": ("map", "看這些工具怎麼接起來"), "sec.crypto.publickey": ("map", "看這些工具怎麼接起來"),
    "sec.crypto.integrity": ("map", "看這些工具怎麼接起來"), "sec.crypto.trust": ("map", "看這些工具怎麼接起來"),
}


def render_visual(topic_id):
    render = FIGURES.get(topic_id)
    from overview_figures import card_figure  # 延後匯入：overview_figures 也用到本檔
    visual = card_figure(topic_id) + (render() if render else "")
    for link, name in ((FLOW_LINKS.get(topic_id), "concept-flow-link"), (SIMULATOR_LINKS.get(topic_id), "concept-simulator")):
        if not link:
            continue
        anchor, label = link
        visual += f'<p class="{name}"><a class="btn" href="#{anchor}">{label}</a></p>'
    return visual
