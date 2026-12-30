"""計算機網路的圖：整科全貌、步驟圖、概念圖。

前半的模型只算不畫（子網路、延遲、最長前綴、距離向量、CRC、重送），數字都由它們算出，selftest() 核對。
後半畫圖；每張圖依卡片寬度各排一次版。
"""
import re
from fractions import Fraction
from ipaddress import ip_address, ip_network

import fx
from fig_base import figure, trace
from fx import by_width, legend, svg
from hw_co import pane

B, T, L, H = fx.box, fx.text, fx.line, fx.hatch


# ---- 模型 ----
def split_block(block="192.168.10.0/24", borrow=2):
    return list(ip_network(block).subnets(prefixlen_diff=borrow))


BITS, RATE, SPREAD = 12_000, 6, 8      # 封包位元數、原速率 Mbit/s、傳播延遲 ms


def push_ms(mbps):
    """傳輸延遲，毫秒。"""
    return Fraction(BITS, mbps * 1000)


ROUTES = (("192.168.0.0/16", "A"), ("192.168.32.0/19", "B"), ("192.168.40.0/21", "C"), ("192.168.48.0/20", "D"), ("0.0.0.0/0", "E"))
TARGET = ip_address("192.168.45.7")


def best_route():
    matched = [(ip_network(p), hop) for p, hop in ROUTES if TARGET in ip_network(p)]
    return matched, max(matched, key=lambda item: item[0].prefixlen)


COSTS = {("A", "B"): 1, ("B", "C"): 2, ("C", "D"): 1, ("A", "C"): 5}
NODES, INF = "ABCD", float("inf")


def distance_rounds():
    """每輪 (距離表, 目前的走法)；最後一輪和前一輪相同，表示停止。"""
    cost = {(x, y): 0 if x == y else COSTS.get((x, y), COSTS.get((y, x), INF)) for x in NODES for y in NODES}
    near = {x: [y for y in NODES if y != x and cost[x, y] < INF] for x in NODES}
    now, ways = dict(cost), {(x, y): (x + y if x != y else x) if cost[x, y] < INF else "" for x in NODES for y in NODES}
    rounds = [(now, ways)]
    for _ in range(8):
        updated, routes = {}, {}
        for x in NODES:
            for y in NODES:
                options = [(0, x)] if x == y else [(cost[x, y], x + y if cost[x, y] < INF else "")] + [
                    (cost[x, v] + now[v, y], x + ways[v, y]) for v in near[x]]
                updated[x, y], routes[x, y] = min(options, key=lambda o: o[0])
        rounds.append((updated, routes))
        if updated == now:
            return rounds
        now, ways = updated, routes
    raise AssertionError("距離表沒有收斂")


DATA, GENERATOR = "110101", "1011"


def crc_divide(bits, generator=GENERATOR):
    """模 2 除法：回傳每一步 (第幾位, 是不是 1, 做完後的位元) 與餘數。"""
    width, bits, steps = len(generator) - 1, [int(b) for b in bits], []
    for i in range(len(bits) - width):
        one = bool(bits[i])
        if one:
            for j, g in enumerate(generator):
                bits[i + j] ^= int(g)
        steps.append((i, one, "".join(map(str, bits))))
    return steps, "".join(map(str, bits[-width:]))


LOST, SENT = 1, 5


def resend(kind):
    """封包 LOST 第一次掉了。回傳第一輪、重送的 [(封包, 接收端怎麼處理)]。"""
    expect, kept, first, again = 0, set(), [], []

    def arrive(n):
        nonlocal expect
        if n == expect:
            expect += 1
            while expect in kept:
                expect += 1
            return "收"
        if kind == "SR":
            kept.add(n)
            return "存"
        return "丟"
    for n in range(SENT):
        first.append((n, "掉" if n == LOST else arrive(n)))
    for n in range(LOST, SENT) if kind == "GBN" else (LOST,):
        again.append((n, arrive(n)))
    assert expect == SENT
    return first, again


# ---- 筆畫小工具：文字放不下就中止，不縮字 ----
def tw(value, size=14):
    return size * sum(1 if ord(c) > 255 and c != "–" else .62 for c in str(value))


def node(x, y, w, h, lines, cls="box", mono=(), rx=7, small=False):
    """方塊和置中的字：第一行粗體，其餘小字。cls 同 fx.box，另有 hatch。mono：第幾行用等寬字。small：第一行也用小字。"""
    lines = [lines] if isinstance(lines, str) else list(lines)
    first, rest = {"dark": ("w", "t13 w"), "p1": ("w", "t13 w"), "hot": ("c", "t13 c"), "good": ("o", "t13 b")}.get(cls, ("b", "t13 m"))
    out = H(x, y, w, h, rx) if cls == "hatch" else B(x, y, w, h, cls, rx)
    top = y + h / 2 + 5 - (len(lines) - 1) * 9
    for i, s in enumerate(lines):
        if tw(s, 13 if i or small else 14) > w - 2:
            raise ValueError(f"方塊寬 {w:g} 放不下「{s}」")
        if cls == "hatch":
            wide = min(w - 2, tw(s, 13) + 8)
            out += f'<rect x="{x + (w - wide) / 2:g}" y="{top + i * 18 - 14:g}" width="{wide:g}" height="19" rx="4" fill="#fff"/>'
        out += T(x + w / 2, top + i * 18, s, ("mono " if i in mono else "") + ("t13 b" if cls == "hatch" else rest if i else first + " t13" * small))
    return f"<g>{out}</g>"


def outline(x, y, w, h, rx=4, color="#8a867b"):
    """虛線框：不在範圍內，或省下來的部分。"""
    return f'<rect fill="none" stroke="{color}" stroke-width="1.4" stroke-dasharray="4 3" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"/>'


def tag(x, y, value, cls="t13 m", anchor="middle", back="#fff"):
    """壓在線上的字，墊一塊底色。"""
    wide = tw(value, 13) + 8
    left = {"middle": x - wide / 2, "start": x - 4, "end": x - wide + 4}[anchor]
    return f'<g><rect x="{left:g}" y="{y - 14:g}" width="{wide:g}" height="19" rx="4" fill="{back}"/>' + T(x, y, value, cls, anchor) + "</g>"


def both_ways(x1, x2, y, hot=False):
    mid = (x1 + x2) / 2
    return L([(mid, y), (x1, y)], hot) + L([(mid, y), (x2, y)], hot)


def dot(x, y, value):
    return f'<g><circle cx="{x:g}" cy="{y:g}" r="10" class="dark"/>' + T(x, y + 5, value, "w t13") + "</g>"


def life(x, y1, y2):
    return f'<path class="tick" d="M{x:g} {y1:g}V{y2:g}"/>'


def three(draw, sizes=(960, 620, 334)):
    return by_width(*map(draw, sizes))


def duo(items, mid=590):
    """兩個情境：電腦並排，中、窄版上下疊。items：[(標題, 小字, 畫法, 其他 pane 參數)]。"""
    def make(w, cls):
        return f'<div class="{cls}">' + "".join(pane(t, n, d(w), **more) for t, n, d, more in items) + "</div>"
    return by_width(make(440, "grid two"), make(mid, "stack" if mid > 306 else "grid two"), make(306, "stack"))


def no(value, title):
    return f'<span class="no">{value}</span>{title}'


def given(value):
    return f'<p class="given">題目條件：{value}</p>'


def key_box(cls, value=""):
    inner = H(1, 1, 32, 16) if cls == "hatch" else B(1, 1, 32, 16, cls, 4)
    return svg(34, 18, "", inner)


MACS = "!MAC 位址|MAC address=網路卡的 48 位元編號，只在同一段網路裡認得"
GATE = "!閘道|預設閘道 default gateway=要送到別的網路時，先交給這台路由器"
PACKET = "net/packet=網路層的資料單位，外面標著來源和目的 IP 位址"


# ---- 整科全貌：分層 ----
LAYERS = (
    ("app", "app", ("7 應用", "6 表示", "5 會議"), "應用層", "訊息 message", "網域名稱", "HTTP、DNS、SMTP、FTP"),
    ("trans", "tcp", ("4 傳輸",), "傳輸層", "區段 segment", "連接埠 port", "TCP、UDP"),
    ("net", "subnet", ("3 網路",), "網路層", "封包 packet", "IP 位址", "IP、ICMP、路由協定"),
    ("link", "ether", ("2 資料鏈結",), "鏈結層", "訊框 frame", "MAC 位址", "乙太網路、Wi-Fi、ARP"),
    ("phys", "extra", ("1 實體",), "實體層", "位元 bit", "沒有位址", "雙絞線、光纖、無線電"),
)
SEGMENTS = (("link", "MAC"), ("net", "IP"), ("trans", "TCP"), ("app", "資料"), ("link", "檢查碼"))
SHOWN = {"app": {3}, "trans": {2, 3}, "net": {1, 2, 3}, "link": {0, 1, 2, 3, 4}}
DEVICES = (("主機", 0), ("路由器", 2), ("交換器", 3), ("集線器", 4))      # 各設備最高做到第幾列


def packet(x, y, sizes, code, new=None, h=30, gone=None):
    """一包資料。code：現在在哪一層；new：橘框標出這一層剛加上的部分；gone：斜線標出要拆掉的部分。"""
    out = ""
    for i, ((owner, label), size) in enumerate(zip(SEGMENTS, sizes)):
        if i in SHOWN[code]:
            out += node(x + sum(sizes[:i]) + 1, y, size - 2, h, label, "hot" if owner == new else "hatch" if owner == gone else "box", rx=4, small=True)
    return out


def layer_link(code, x, y, w, h, lines):
    body = node(x, y, w, h, lines).replace('class="b"', 'class="b" text-decoration="underline"', 1)
    return f'<a href="#step-{code}" aria-label="{lines[0]}，跳到那一步">{body}</a>'


def device_bars(x, w, tops, bottom):
    size, out = w / 4, ""
    for i, (name, first) in enumerate(DEVICES):
        y, left = tops[first], x + i * size + 3
        bar = B(left, y, size - 6, bottom - y, "dark", 6)
        out += f"<g>{bar}" + "".join(T(left + (size - 6) / 2, y + 20 + k * 17, c, "w") for k, c in enumerate(name)) + "</g>"
    return out


def layers_drawing(w):
    wide = w > 700
    osi, five, pack, bars = ((64, 100), (180, 108), 306, 768) if wide else ((0, 82), (90, 88), 190, 432)
    sizes = (44, 32, 42, 60, 52) if wide else (40, 28, 38, 60, 52)
    step, top = (80, 30) if wide else (98, 30)
    h = step - 8
    heads = [(osi, "OSI 七層"), (five, "五層模型")]
    body = "".join(T(x + s / 2, 16, name, "m t13") for (x, s), name in heads) + T(pack, 16, "資料長什麼樣子", "m t13", "start")
    body += T(bars + (w - bars) / 2, 16, "設備處理到哪一層", "m t13") + (T(568, 16, "用什麼位址、有哪些協定", "m t13", "start") if wide else "")
    tops = [top + i * step for i in range(5)]
    for y, (code, link, names, name, unit, address, protocols) in zip(tops, LAYERS):
        body += f'<g>{B(osi[0] - 4 if wide else 0, y, w - (osi[0] - 4 if wide else 0), h, "band", 8)}</g>'
        if len(names) == 3:
            each = (h - 8) / 3
            body += "".join(node(osi[0] + 2, y + 4 + k * each, osi[1] - 4, each - 2, s, rx=4) for k, s in enumerate(names))
        else:
            body += node(osi[0] + 2, y + h / 2 - 15, osi[1] - 4, 30, names[0], rx=4)
        body += layer_link(link, five[0], y + h / 2 - 20, five[1], 40, (name,))
        body += T(pack, y + 20, unit, "b", "start")
        if code == "phys":
            body += T(pack, y + 47, "0 1 1 0 1 0 0 1 …", "mono", "start")
        else:
            body += packet(pack, y + 28, sizes, code, code)
        if wide:
            body += T(568, y + 30, address, "b", "start") + T(568, y + 51, protocols, "t13 m", "start")
        else:
            body += T(pack, y + 78, f"{address}｜{protocols}", "t13 m", "start")
    bottom = tops[-1] + h
    body += device_bars(bars, w - bars, tops, bottom)
    if wide:
        body += L([(14, 74), (14, bottom)]) + L([(42, bottom), (42, 74)])
        body += "".join(T(x, 32 + k * 17, c, "b t13") for x, word in ((14, "傳送"), (42, "接收")) for k, c in enumerate(word))
    return svg(w, bottom + 2, "OSI 七層對五層：每層的資料單位、位址、協定，以及主機、路由器、交換器、集線器各處理到哪一層", body, "group")


def layers_phone(w=334):
    step, body = 86, ""
    for i, (code, link, names, name, unit, address, protocols) in enumerate(LAYERS):
        y = i * step
        body += f'<g>{B(0, y, w, step - 8, "band", 8)}</g>' + layer_link(link, 4, y + 14, 84, 50, (name, "OSI " + ("5–7" if len(names) == 3 else names[0][0])))
        body += T(98, y + 18, unit, "b", "start") + T(98, y + 70, f"{address}｜{protocols}", "t13 m", "start")
        body += T(98, y + 45, "0 1 1 0 1 0 0 1 …", "mono", "start") if code == "phys" else packet(98, y + 25, (42, 30, 40, 66, 54), code, code, 28)
    first = svg(w, 5 * step + 8, "五層各自的資料單位、位址和協定", body, "group")
    tops = [30 + i * 40 for i in range(5)]
    rows = "".join(f'<g>{B(0, y, w, 66 if y == tops[-1] else 34, "band", 6)}</g>' + T(8, y + 22, layer[3], "b", "start") for y, layer in zip(tops, LAYERS))
    return first + svg(w, 258, "主機處理五層，路由器到網路層，交換器到鏈結層，集線器只有實體層",
                       T(0, 16, "設備處理到哪一層", "b", "start") + rows + device_bars(88, w - 88, tops, 252))


def layer_map():
    keys = legend(((key_box("hot"), "這一層新加的部分；最前面的 MAC 是訊框標頭"), (key_box("dark"), "這台設備會處理的層")), True)
    return figure("每一層有自己的<b>單位和位址</b>；設備只處理到自己那一層",
                  '<p class="given">圖 1。傳送時由上往下，一層一層包（封裝）；接收時由下往上拆。五層的應用層包含 OSI 第 5–7 層。點層名可以跳到那一步。</p>'
                  + by_width(layers_drawing(960), layers_drawing(620), layers_phone()) + keys,
                  "有的教材把鏈結層和實體層合成一層，叫四層。ARP 夾在網路層和鏈結層中間，這裡放鏈結層；BGP 管路由，訊息卻走 TCP。",
                  ["net/OSI", "net/encapsulation", "net/header", "net/segment=傳輸層的資料單位；UDP 的常叫 datagram", PACKET, "net/frame", "net/port", "net/IP", MACS,
                   "net/router", "net/switch", "!集線器|hub=把收到的訊號放大，送往其他所有插孔，不看位址", "!檢查碼|訊框檢查序列 FCS=接在訊框尾端，用 CRC 算；和 TCP、IP 標頭的 checksum 不同", "net/CRC", "net/TCP", "net/UDP", "net/HTTP", "net/DNS", "net/SMTP", "net/FTP",
                   "net/ICMP", "net/ARP", "net/BGP=自治系統之間用的路由協定；一個自治系統通常是一家業者管的網路", "net/Ethernet", "!Wi-Fi|無線區域網路=用無線電連線的區域網路"],
                  "計算機網路・整科全貌（圖 1）")


# ---- 整科全貌：一個封包的旅程 ----
TTL = 64
VISITS = (("DHCP", "route", 1, "拿到自己的 IP、閘道"), ("ARP", "ether", 1, "問到閘道的 MAC"), ("DNS", "app", 2, "網域名稱換成 IP"),
          ("TCP", "tcp", 3, "三向交握，建立連線"), ("TLS", "", 3, "驗身分、談好金鑰"), ("HTTP", "app", 3, "要網頁、收網頁"))


def journey_path(w):
    size = {440: 84, 590: 110, 306: 62}[w]
    x = lambda i: i * (w - size) / 3
    row, top = 36, 42
    bottom = top + 5 * row
    wire, inset = bottom + 18, 11
    stacks = (("主機 A", "", 0), ("交換器", "看 MAC", 3), ("路由器", "看 IP", 2), ("伺服器 B", "", 0))
    names = ("應用", "傳輸", "網路", "鏈結", "實體")
    body = ""
    for i, (name, note, first) in enumerate(stacks):
        y = top + first * row
        cx = x(i) + size / 2
        body += T(cx, y - (26 if note else 8), name, "b") + (T(cx, y - 8, note, "t13 m") if note else "")
        body += "".join(node(x(i), top + k * row, size, row, names[k], rx=3) for k in range(first, 5))
    points, turn = [(x(0) + size - inset, top + 5)], lambda k: top + stacks[k][2] * row + 5
    for i in (1, 2):
        points += [(points[-1][0], wire), (x(i) + inset, wire), (x(i) + inset, turn(i)), (x(i) + size - inset, turn(i))]
    points += [(points[-1][0], wire), (x(3) + inset, wire), (x(3) + inset, top + 5)]
    path = fx.path(points, 6)
    body += f'<path class="e" style="stroke:#1f1e1b;stroke-width:2.4" d="{path}" marker-end="url(#§n)"/>'
    for i, name in enumerate("①①②"):
        body += tag((x(i) + size + x(i + 1)) / 2, wire + 5, name, "c t13" if i == 2 else "b t13", back="#faf9f5")
    y, half = wire + 24, w / 2 - 6
    for left, title, source, target, ttl, cls in ((0, "① A 到路由器", "A", "路由器 R1", TTL, "box"), (w - half, "② 路由器到 B", "路由器 R2", "B", TTL - 1, "hot")):
        tone = "c" if cls == "hot" else "b"
        cx = left + half / 2
        body += T(cx, y + 12, title, "b") + f"<g>{B(left + 1.5, y + 20, half - 3, 112, cls, 8)}{T(cx, y + 40, 'MAC 位址', 't13 ' + tone)}{T(cx, y + 59, f'{source} → {target}', 't13 ' + tone)}</g>"
        body += node(left + 12, y + 68, half - 24, 32, "IP：A → B", "good") + T(cx, y + 121, f"TTL {ttl}" + ("（減 1）" if cls == "hot" else ""), "t13 " + tone)
    return svg(w, y + 134, "封包從主機 A 往下，經過只做到鏈結層的交換器、做到網路層的路由器，在伺服器 B 往上。過路由器後外層 MAC 位址換新，裡面的 IP 位址不變，TTL 減 1。", body)


def journey_order(w):
    lanes = (30, w * .36, w * .63, w - 36)
    body, step = "", 58
    bottom = 40 + step * len(VISITS) + 6
    for x, name in zip(lanes, ("你的電腦", "區域網路", "DNS 伺服器", "網站伺服器")):
        body += T(x, 16, name, "b t13") + life(x, 26, bottom)
    for i, (name, link, lane, note) in enumerate(VISITS):
        y = 40 + i * step + 34
        href = f"#step-{link}" if link else "sec.html#map"
        body += both_ways(lanes[0] + 12, lanes[lane] - 1, y) + dot(lanes[0], y, i + 1)
        words = tw(name, 14) + 8
        body += (f'<g><rect x="{lanes[0] + 14:g}" y="{y - 27:g}" width="{words + tw(note, 13) + 8:g}" height="21" rx="4" fill="#faf9f5"/>'
                 f'<a href="{href}">{T(lanes[0] + 18, y - 11, name, "b", "start").replace("<text ", "<text text-decoration=\"underline\" ")}</a>{T(lanes[0] + 18 + words, y - 11, note, "t13 m", "start")}</g>')
    return svg(w, bottom, "第一次開網頁：先和區域網路做 DHCP、ARP，再問 DNS 伺服器，最後和網站伺服器做 TCP、TLS、HTTP", body, "group")


def journey():
    body = duo(((no("A", "封包怎麼走"), "每台設備只拆到自己看得懂的那一層", journey_path, {}),
                (no("B", "第一次開 HTTPS 網頁，先後做什麼"), "箭頭指到誰，就是在和誰說話；點名稱可以跳過去", journey_order, {}))) + legend(((key_box("hot"), "過了路由器會變：MAC 位址換新，TTL 減 1"), (key_box("good"), "從頭到尾不變的 IP 位址")), True)
    return figure("封包每過一台路由器，<b>MAC 位址就換新</b>，IP 位址不變",
                  '<p class="given">圖 2。路由器靠 A 的介面叫 R1，靠 B 的叫 R2。假設沒有 NAT；DNS 伺服器在別的網路；快取都是空的。</p>' + body,
                  "交換器原樣轉送，不改位址，所以兩段 ① 是同一個訊框。查過的還在快取裡時，ARP 和 DNS 會省略。",
                  [MACS, "net/IP", "net/TTL", "net/switch", "net/router", GATE, "net/DHCP", "net/ARP", "net/DNS", "net/TCP", "net/three-way handshake", "net/TLS", "net/HTTP", "net/HTTPS", "net/NAT", "!快取|cache=先留著查過的答案，下次直接用"],
                  "計算機網路・整科全貌（圖 2）")


def subject_map():
    return layer_map() + journey()


# ---- 子網路 ----
def segment_sum(code):
    """「11」→「11＝128＋64＝192」：借來的位元換成最後一個數字。"""
    ones = [128 >> i for i, b in enumerate(code) if b == "1"]
    return f"{code}＝" + ("＋".join(map(str, ones)) + "＝" if len(ones) > 1 else "") + str(sum(ones))


def subnet_drawing(w):
    parts = split_block()
    borrow = parts[0].prefixlen - 24
    last = lambda n, i: int(n[i]) & 255
    phone = w < 400
    left = 0 if phone else 150 if w < 700 else 220
    size, y = (w - left) / 8, 26 if phone else 4
    body = T(0, 16, "192.168.10.｜最後 8 個位元：", "b", "start") if phone else node(0, y, left - 10, 50, ("192.168.10.", "前 24 位元不動"), "band")
    for i in range(8):
        hot = i < borrow
        body += node(left + i * size + 2, y, size - 4, 50, (str(128 >> i), "借" if hot else "主機"), "hot" if hot else "box", rx=5)
    y += 50
    lead, host = left + borrow * size / 2, left + (8 + borrow) * size / 2
    top = y + (84 if phone else 64)
    body += L([(lead, y + 1), (lead, y + 26), (w / 8 if not phone else 17, y + 26), (w / 8 if not phone else 17, top - 1)] if abs(lead - (w / 8 if not phone else 17)) > 20 else [(lead, y + 1), (lead, top - 1)], True)
    body += f'<path class="e" d="M{left + borrow * size + 4:g} {y + 5}v7H{w - 3:g}v-7"/>'
    if phone:
        body += T(host, y + 30, f"{8 - borrow} 個位元編出 {parts[0].num_addresses} 個位址", "t13 m") + T(lead + 12, y + 56, f"{borrow} 個位元有 {len(parts)} 種寫法", "t13 c", "start")
    else:
        body += T(host, y + 32, f"剩 {8 - borrow} 個位元，每段 {parts[0].num_addresses} 個位址", "t13 m")
        body += T(w / 8 + 12, y + 46, f"{borrow} 個位元有 {len(parts)} 種寫法，切成 {len(parts)} 段", "t13 c", "start")
    y, end = top, 35 if 400 < w < 700 else 42
    for i, n in enumerate(parts):
        code, ends = format(i, f"0{borrow}b"), (last(n, 0), last(n, 1), last(n, -2), last(n, -1))
        if phone:
            row = y + i * 48
            body += node(0, row, 34, 40, code, "hot", mono=(0,)) + T(42, row + 25, f"/{n.prefixlen}", "b", "start")
            x, wide, h = 76, w - 76, 40
        else:
            seg = w / len(parts)
            x, row, wide, h = i * seg + 3, y + 40, seg - 6, 44
            body += node(x, y, wide, 32, f"{segment_sum(code)}" + (f"　/{n.prefixlen}" if w > 700 else ""), "hot", mono=(0,))
        body += node(x, row, end, h, f".{ends[0]}", "p2", rx=4, small=True) + node(x + wide - end, row, end, h, f".{ends[3]}", "p2", rx=4, small=True)
        body += node(x + end + 2, row, wide - 2 * end - 4, h, f".{ends[1]}–.{ends[2]}", rx=4, small=not phone and w < 700)
    return svg(w, y + (48 * len(parts) - 8 if phone else 86), "最後 8 個位元借走前 2 個當子網路編號，切成 00、01、10、11 四段 /26，每段頭尾兩個位址保留", body)


def subnet():
    parts = split_block()
    count = parts[0].num_addresses
    return figure(f"<b>借 {parts[0].prefixlen - 24} 個位元</b>，/24 切成 {len(parts)} 段 /{parts[0].prefixlen}，每段給主機的是 {count - 2} 個",
                  given("把 192.168.10.0/24 平均切成 4 段。IP 共 32 位元，/24 剩最後 8 位元；借 2 位變 /26。") + three(subnet_drawing)
                  + legend(((key_box("hot"), "借來的位元編出段號：" + "、".join(segment_sum(format(i, "02b")) for i in range(len(parts)))), (key_box("p2"), "每段第一個是網路位址、最後一個是廣播位址，不給主機"), (key_box("box"), f"能給主機：{count} − 2＝{count - 2} 個")), True),
                  "段的編號看的是<b>借來的位元</b>，不是從 1 數起：01 開頭是 64，不是 1。寬度只是示意，頭尾兩格畫大了。",
                  ["net/subnet", "net/IP", "!/26|前綴長度 prefix length=前 26 個位元代表網路，剩下的分給主機", "!網路位址|network address=主機位元全是 0，代表這一整段", "!廣播位址|broadcast address=主機位元全是 1，送給這一段的所有主機", "!主機位元|host bits=位址裡用來分辨這一段中各台主機的位元"],
                  "計算機網路・子網路")


# ---- DNS 與郵件 ----
def dns_drawing(w):
    phone = w < 400
    a, b, gap = (84, 92, 158) if phone else (96, 122, 0) if w < 700 else (150, 190, 0)
    x1 = 0 if phone else w * (.3 if w > 700 else .29)
    top = 122 if phone else 0
    x2, step, h = w - b, 92, 66
    body = node(0, 0, a, 46, ("你的電腦",))
    asks = (("根伺服器", "root", "② 它的 IP？", "③ 去問 .com"), (".com 伺服器" if not phone else ".com", "TLD 伺服器", "④ 它的 IP？", "⑤ 去問 example.com"),
            ("權威伺服器", "管這個網域", "⑥ 它的 IP？", "⑦ 是這個 IP"))
    tall = step * 2 + h
    if not phone:
        body = node(0, tall / 2 - 34, a, 68, ("你的電腦",))
        y = tall / 2
        body += L([(a, y - 16), (x1 - 1, y - 16)]) + L([(x1, y + 18), (a + 1, y + 18)], True)
        mid = (a + x1) / 2
        body += T(mid, y - 24, "① 查網址", "t13 m") + T(mid, y + 38, "⑧ 拿到 IP", "t13 c")
    else:
        body += L([(16, 46), (16, top - 1)]) + L([(70, top), (70, 47)], True) + T(43, 88, "① 查", "t13 m") + T(80, 88, "⑧ 拿到 IP 位址", "t13 c", "start")
    body += node(x1, top, a, tall, ("本地 DNS", "伺服器", "替你跑腿"), "dark")
    for i, (name, note, ask, reply) in enumerate(asks):
        y, hot = top + i * step, i == 2
        body += node(x2, y, b, h, (name, note))
        body += L([(x1 + a, y + 20), (x2 - 1, y + 20)]) + L([(x2, y + 54), (x1 + a + 1, y + 54)], hot)
        mid = (x1 + a + x2) / 2
        body += T(mid, y + 14, ask, "t13 m") + T(mid, y + 47, reply, "t13 " + ("c" if hot else "m"))
    return svg(w, top + tall + 3, "你的電腦只問本地 DNS 伺服器；它依序問根、.com、權威伺服器，前兩台只告訴它下一台找誰，最後一台給出 IP 位址", body)


def mail_drawing(w):
    names = (("寄件人", "你的電腦"), ("寄件伺服器", "幫你轉"), ("收件伺服器", "信先放這裡"), ("收件人", "有空才來看"))
    body = ""
    if w < 400:
        for i, lines in enumerate(names):
            body += node(0, i * 106, w, 50, lines, "dark" if i == 2 else "box")
        for i in (0, 1):
            y = i * 106 + 50
            body += L([(120, y), (120, y + 55)]) + T(136, y + 24, "SMTP", "b", "start") + T(136, y + 42, "往前推", "t13 m", "start")
        y = 262
        body += L([(90, y + 56), (90, y + 1)]) + L([(150, y), (150, y + 55)], True) + T(120, y + 33, "來拿", "t13 m") + T(166, y + 24, "POP3 或 IMAP", "c", "start") + T(166, y + 42, "收件人自己去拿", "t13 m", "start")
        return svg(w, 370, "寄件人用 SMTP 推到寄件伺服器，再推到收件伺服器；收件人用 POP3 或 IMAP 去拿", body)
    size = 86 if w < 700 else 170
    x = lambda i: i * (w - size) / 3
    for i, lines in enumerate(names):
        body += node(x(i), 30, size, 72, lines, "dark" if i == 2 else "box")
    for i in (0, 1):
        body += L([(x(i) + size, 66), (x(i + 1) - 1, 66)]) + T((x(i) + size + x(i + 1)) / 2, 58, "SMTP", "b")
    mid = (x(2) + size + x(3)) / 2
    body += L([(x(3), 50), (x(2) + size + 1, 50)]) + L([(x(2) + size, 84), (x(3) - 1, 84)], True) + T(mid, 43, "來拿", "t13 m") + T(mid, 74, "POP3、IMAP", "c t13")
    for a, b, words, tone in ((x(0), x(2) + size / 2 - 8, "寄信：一路往前推", "b"), (x(2) + size / 2 + 8, w, "收信：自己去拿", "c")):
        body += f'<path class="e{" hotln" if tone == "c" else ""}" d="M{a + 2:g} 112v8H{b - 2:g}v-8"/>' + T((a + b) / 2, 141, words, tone)
    return svg(w, 148, "寄件人用 SMTP 推到寄件伺服器，再推到收件伺服器；收件人用 POP3 或 IMAP 去拿", body)


def dns_mail():
    first = figure("你只問一次，<b>本地 DNS 伺服器替你問三層</b>，再把 IP 位址帶回來", given("要查 www.example.com 的 IP 位址，完全沒有快取。") + three(dns_drawing) + legend(((key_box("dark"), "替你跑腿的那一台"), (fx.KEY_HOT(), "真正的答案：IP 位址")), True),
                   "前兩層不會直接給答案，只說<b>下一台該問誰</b>。查過的會先留在快取，下次就不必從根問起。",
                   ["net/DNS", "net/IP", "!本地 DNS 伺服器|local DNS server=你的電腦固定去問的那一台，通常由網路業者或學校提供", "!根伺服器|root server=記得每個頂級網域該問誰", "net/TLD",
                    "!權威伺服器|authoritative server=保管這個網域正式資料的伺服器", "!快取|cache=先留著查過的答案，下次直接用"], "計算機網路・應用層")
    return first + figure("寄信用 SMTP 往前推，<b>收信用 POP3 或 IMAP 自己去拿</b>", given("寄件人和收件人用不同的郵件伺服器，用郵件軟體收發。") + three(mail_drawing) + legend(((key_box("dark"), "信在這裡等人來拿"), (fx.KEY_HOT(), "收信")), True),
                          "收件人的電腦不會一直開著，所以信先放在伺服器。用瀏覽器看信時，那一段走的是 HTTP，不是 POP3 或 IMAP。",
                          ["net/SMTP", "net/POP3", "net/IMAP", "net/HTTP"], "計算機網路・電子郵件")


# ---- 延遲 ----
def delay_drawing(w):
    phone = w < 400
    left, right = (0, 0) if phone else (110, 100)
    slow = push_ms(RATE)
    total = slow + SPREAD
    x = lambda v: left + 4 + float(v) * (w - left - right - 16) / float(total)
    head, h, gap = (33 if phone else 0), 36, 22
    step = head + 2 * h + gap + 30
    body = ""
    for i, rate in enumerate((RATE, RATE * 2)):
        t = push_ms(rate)
        y = i * step + head + 2
        end = t + SPREAD
        if phone:
            body += T(0, y - 12, f"{rate} Mbit/s", "b t16", "start") + T(w, y - 12, f"共 {end} ms", "t20 " + ("c" if i else "b"), "end")
        else:
            body += T(0, y + 23, f"{rate} Mbit/s", "b t16", "start") + T(0, y + h + gap + 23, "最後一個位元", "t13 m", "start") + T(w, y + h + gap + 26, f"{end} ms", "t20 " + ("c" if i else "b"), "end")
        body += node(x(0), y, x(t) - x(0), h, f"{t} ms" if x(t) - x(0) > 40 else str(t), "hot", rx=4)
        body += T(x(t) + 10, y + 23, "傳輸：把整包推上線路", "t13 m", "start")
        body += L([(x(t), y + h), (x(t), y + h + gap - 1)])
        body += node(x(t), y + h + gap, x(end) - x(t), h, f"傳播：跑到對面 {SPREAD} ms", "p2", rx=4)
        if end < total:
            body += outline(x(end) + 2, y + h + gap, x(total) - x(end) - 4, h, color="#a8482a") + T(x(total), y + h + gap - 8, f"少 {total - end}", "c t13", "end")
    axis = 2 * step - 14
    body += f'<path class="tick" d="M{x(0):g} {axis}H{x(total):g}"/>' + "".join(f'<path class="tick" d="M{x(v):g} {axis}v5"/>' + T(x(v), axis + 19, v, "t13 s") for v in range(0, int(total) + 1, 2))
    if not phone:
        body += T(0, axis + 19, "時間（ms）", "t13 s", "start")
    return svg(w, axis + 24, "兩種速率的時間條：傳輸 2 或 1 毫秒，接著傳播 8 毫秒", body)


def delays():
    slow, fast = push_ms(RATE), push_ms(RATE * 2)
    return figure(f"速率加倍，<b>只有傳輸延遲減半</b>：總共從 {slow + SPREAD} 降到 {fast + SPREAD} ms",
                  given(f"封包 {BITS:,} bit，只有一段線路，傳播 {SPREAD} ms，忽略排隊與處理。") + three(delay_drawing),
                  f"傳輸＝封包大小 ÷ 速率：{BITS:,} bit ÷ {RATE} Mbit/s＝{slow} ms。傳播只看距離和訊號速度，和封包大小、速率都無關。",
                  ["net/transmission delay=把整個封包推上線路要多久；封包越大越久，速率越高越快", "net/propagation delay=訊號跑到對面要多久；只看距離和訊號速度",
                   "net/end-to-end delay", "!Mbit/s|每秒百萬位元=每秒能推出幾百萬個位元，也寫成 Mbps", "!ms|毫秒=千分之一秒"], "計算機網路・延遲")


# ---- 路由 ----
def prefix_drawing(w):
    phone = w < 400
    left, right = (0, 0) if phone else (136, 116) if w < 700 else (180, 170)
    low, high = (30, 66) if w < 700 else (28, 68)
    x = lambda v: left + (min(max(v, low), high) - low) * (w - left - right) / (high - low)
    byte = TARGET.packed[2]
    rows = sorted(ROUTES, key=lambda r: ip_network(r[0]).prefixlen)
    _, best = best_route()
    step, top, h = (62, 66, 30) if phone else (46, 48, 34)
    line = x(byte + .5)
    body = T(line, 15, f"目的地 {TARGET}", "b") + T(line, 32, f"第三個數字是 {byte}", "c t13")
    marks = ""
    for i, (prefix, hop) in enumerate(rows):
        n = ip_network(prefix)
        y = top + i * step
        first, final = (n[0].packed[2], n[-1].packed[2])
        hit, win = TARGET in n, n == best[0]
        a, b = x(first), x(final + 1)
        body += "<g>" + (B(a + 1, y, b - a - 2, h, "hot" if win else "box", 4) if hit else outline(a + 1, y, b - a - 2, h)) + "</g>"
        whole = final - first == 255
        note = ("全部都符合" if n.prefixlen == 0 else "0–255") if whole else f"{first}–{final}"
        body += T(a + 7, y + h / 2 + 5, ("← " if whole else "") + note, "t13 " + ("c" if win else "b" if hit else "m"), "start")
        if whole:
            body += T(b - 7, y + h / 2 + 5, "→", "t13 b", "end")
        verdict = "✓ 最長，選它" if win else "✓ 符合" if hit else "✗ 不符"
        tone = "c" if win else "m"
        if phone:
            body += T(0, y - 8, prefix, "mono t13 b", "start") + T(w, y - 8, f"出口 {hop}　{verdict}", "t13 " + tone, "end")
        else:
            body += T(0, y + h / 2 + 5, prefix, "mono b", "start") + T(w, y + h / 2 + 5, f"出口 {hop}　{verdict}", ("t13 " if w < 700 else "") + tone, "end")
        if hit:
            marks += f'<path class="tick hot2" d="M{line:g} {y - (4 if i or phone else 9)}v{h + 8}"/><circle cx="{line:g}" cy="{y + h / 2}" r="{4 if w < 700 else 5}" fill="#a8482a"/>'
    end = top + len(rows) * step - (step - h)
    axis = "".join(T(x(v), end + 20, v, "t13 s") for v in (32, 40, 48, 56, 64))
    axis += "".join(f'<path class="tick" d="M{x(v):g} {end + 3}v5"/>' for v in (32, 40, 48, 56, 64))
    return svg(w, end + 26, "五個前綴在第三個數字上各蓋住一段；45 落在 0–255、32–63、40–47，40–47 最窄", body + marks + axis)


SPOTS = {"A": (.08, 96), "B": (.36, 26), "C": (.64, 96), "D": (.92, 96)}


def graph_drawing(way):
    def draw(w):
        at = {n: (x * w, y) for n, (x, y) in SPOTS.items()}
        body, used = "", {frozenset(p) for p in zip(way, way[1:])}
        for (a, b), cost in COSTS.items():
            (x1, y1), (x2, y2) = at[a], at[b]
            on = frozenset((a, b)) in used
            body += f'<path class="e{" hotln" if on else ""}" d="M{x1:g} {y1}L{x2:g} {y2}"/>'
            body += tag((x1 + x2) / 2, (y1 + y2) / 2 + 5, cost, "c t13" if on else "b t13", back="#faf9f5")
        for n, (x, y) in at.items():
            on = n in way
            body += f'<g><circle class="{"hot" if on else "box"}" cx="{x:g}" cy="{y}" r="17"/>' + T(x, y + 5, n, "c" if on else "b") + "</g>"
        return svg(w, 118, "四台路由器：A–B 成本 1、B–C 成本 2、A–C 成本 5、C–D 成本 1；粗線是 A 到 D 目前最好的路", body)
    return by_width(draw(440), draw(306), draw(306))


def table_drawing(now, before):
    show = lambda v: "∞" if v == INF else str(v)

    def draw(w):
        left, h = 58, 34
        size = (w - left) / 4
        body = T(0, 18, "從＼到", "t13 m", "start") + "".join(T(left + (i + .5) * size, 18, n, "b") for i, n in enumerate(NODES))
        for r, a in enumerate(NODES):
            y = 28 + r * (h + 4)
            body += T(20, y + 22, a, "b")
            for c, b in enumerate(NODES):
                changed = before and before[a, b] != now[a, b]
                value = f"{show(before[a, b])}→{show(now[a, b])}" if changed else show(now[a, b])
                body += node(left + c * size + 2, y, size - 4, h, value, "hot" if changed else "band" if a == b else "box", rx=5)
        return svg(w, 28 + 4 * (h + 4), "每台路由器目前知道的距離", body)
    return by_width(draw(440), draw(306), draw(306))


def routing():
    _, best = best_route()
    free, low = 24 - best[0].prefixlen, best[0][0].packed[2]
    lpm = figure(f"好幾列都符合時，<b>選前綴最長的 /{best[0].prefixlen}</b>，從 {best[1]} 送出",
                 given(f"封包要去 {TARGET}，路由表有五列。橫條是每一列蓋住的範圍（看第三個數字）：前綴越長，範圍越窄，條越短。") + three(prefix_drawing)
                 + f'<p class="verdict">/{best[0].prefixlen} 怎麼換成 {low}–{low + 2 ** free - 1}：第三個數字有 8 位元，/{best[0].prefixlen} 固定前 {8 - free} 位，剩 {free} 位元，寬 {2 ** free}。</p>',
                 "0.0.0.0/0 是預設路由，什麼都符合，但前綴最短，所以其他都不符合時才輪到它。",
                 ["net/longest prefix match", "net/IP", "net/routing table", "net/CIDR", "!前綴|prefix=位址最前面代表網路的那幾個位元；/21 是前 21 個", "!預設路由|default route=寫成 0.0.0.0/0，別列都不符合時走這裡"], "計算機網路・查路由表")
    rounds = distance_rounds()
    frames = []
    for i, (now, ways) in enumerate(rounds):
        before = rounds[i - 1][0] if i else None
        way = ways["A", "D"]
        if not i:
            note, why = "起點：每台路由器只知道直接相連的成本。A 沒有直接連到 D，所以是 ∞（還不知道怎麼走）。", "A 到 D：還沒有路"
        else:
            options = "；".join(f"經 {v}：{COSTS.get(('A', v), COSTS.get((v, 'A')))}（A–{v} 這條線）＋{'∞' if before[v, 'D'] == INF else before[v, 'D']}（{v} 到 D 的舊值）" for v in "BC")
            why = f"A 到 D＝直接連線的成本＋鄰居上一輪的舊值。{options} → 取最小的 {now['A', 'D']}"
            changed = "、".join(f"{x} 到 {y} 變成 {now[x, y]}" for x in NODES for y in NODES if x < y and now[x, y] != before[x, y])
            note = (f"第 {i} 輪：拿到鄰居上一輪的表後重算，{changed}（反方向相同）。" if changed else f"第 {i} 輪：沒有任何數字改變，更新停止。")
        path = f"粗線：{' → '.join(way)}" if way else "粗線：還沒有"
        frames.append((note, '<div class="grid two">' + pane("A 到 D 目前最好的路", path, graph_drawing(way)) + pane("大家手上的距離", "橘框是這一輪改的：舊→新", table_drawing(now, before)) + f'</div><p class="verdict">{why}</p>'))
    seen = [r[0]["A", "D"] for r in rounds]
    return lpm + figure(f"每輪只問鄰居，A 到 D 從不知道變成 {seen[1]}，<b>再降到 {seen[2]}</b>",
                        given("四台路由器同時交換、同時更新；線上的數字是成本。") + trace(frames),
                        "加的是<b>線上的成本</b>，不是表裡的距離：A 到 C 的距離已經降到 3，A–C 這條線還是 5。遠處的消息要多等幾輪才會到。",
                        ["net/distance vector", "!成本|cost=走這條線的代價，越小越好", "!∞|無限大=目前還不知道怎麼走到", "net/router=把封包送往下一站的設備，彼此交換距離表"], "計算機網路・距離向量")


# ---- 分層：封裝 ----
def layers_wide(w):
    big = w > 700
    left, gap = (106, 14) if big else (72, 10)
    lane = (w - left - 2 * gap) / 3
    sizes = [lane * s for s in ((.17, .13, .16, .34, .2) if big else (.19, .13, .19, .24, .25))]
    x = [left + i * (lane + gap) for i in range(3)]
    top, step, h = 48, 68, 34
    y = lambda r: top + r * step
    rows = (("應用層", "訊息", ""), ("傳輸層", "區段", "連接埠"), ("網路層", "封包", "IP 位址"), ("鏈結層", "訊框", "MAC 位址"))
    codes = ("app", "trans", "net", "link")
    body = ""
    for r, (name, unit, address) in enumerate(rows):
        body += f'<g>{B(0, y(r) - 10, w, step - 6, "band", 8)}</g>' + T(8, y(r) + (12 if not address else 6), name, "b", "start") + T(8, y(r) + (30 if not address else 23), unit, "t13 m", "start")
        body += T(8, y(r) + 40, address, "t13 m", "start") if address else ""
    for i, (name, note) in enumerate((("主機 A", "往下包"), ("路由器", "拆到 IP 就好"), ("主機 B", "一層層拆開"))):
        body += T(x[i] + lane / 2, 15, name, "b") + T(x[i] + lane / 2, 31, note, "t13 m")
    data = sum(sizes[:3]) + sizes[3] / 2
    for r, code in enumerate(codes):
        body += packet(x[0], y(r), sizes, code, code, h) + packet(x[2], y(r), sizes, code, None, h)
        if r < 3:
            body += L([(x[0] + data, y(r) + h), (x[0] + data, y(r + 1) - 1)]) + L([(x[2] + data, y(r + 1)), (x[2] + data, y(r) + h + 1)])
    half = lane / 2
    body += packet(x[1], y(2), sizes, "net", None, h)
    body += node(x[1] + 1, y(3), half - 5, h, "拆掉舊訊框" if big else "拆舊訊框", "hatch").replace(' b"', ' m"') + node(x[1] + half + 4, y(3), half - 5, h, "包上新訊框" if big else "包新訊框", "hot")
    for a, up in ((x[1] + half * .62, True), (x[1] + half * 1.38, False)):
        body += L([(a, y(3)), (a, y(2) + h + 1)] if up else [(a, y(2) + h), (a, y(3) - 1)])
    wire = y(3) + h + 34
    body += L([(x[0] + data, y(3) + h), (x[0] + data, wire), (x[1] + half * .5, wire), (x[1] + half * .5, y(3) + h + 1)])
    body += L([(x[1] + half * 1.5, y(3) + h), (x[1] + half * 1.5, wire), (x[2] + data, wire), (x[2] + data, y(3) + h + 1)])
    body += T(8, wire - 1, "實體層", "b", "start") + T(8, wire + 16, "位元", "t13 m", "start")
    for a, b in ((x[0] + data, x[1] + half * .5), (x[1] + half * 1.5, x[2] + data)):
        body += tag((a + b) / 2, wire + 5, "0110…" if not big else "0 1 1 0 …", "mono t13 b")
    return svg(w, wire + 22, "主機 A 由上往下每層加標頭；路由器拆掉舊訊框、看 IP 標頭、包上新訊框；主機 B 由下往上拆", body)


def layers_tall(w=334):
    sizes, left, step, h = (44, 30, 40, 64, 54), 100, 54, 32
    plan = (("主機 A：往下包", (("app", "應用層", "訊息", "app"), ("trans", "傳輸層", "區段", "trans"), ("net", "網路層", "封包", "net"), ("link", "鏈結層", "訊框", "link"))),
            ("路由器：拆到 IP 就好", (("link", "鏈結層", "拆掉舊訊框", "gone"), ("net", "網路層", "看目的 IP", None), ("link", "鏈結層", "換新訊框", "link"))),
            ("主機 B：一層層拆開", (("link", "鏈結層", "收到訊框", None), ("net", "網路層", "拆掉訊框", None), ("trans", "傳輸層", "拆掉 IP", None), ("app", "應用層", "拆掉 TCP", None))))
    y, body, bands, data = 0, "", "", left + sum(sizes[:3]) + sizes[3] / 2
    for k, (title, rows) in enumerate(plan):
        high = 30 + step * len(rows) - 6
        bands += f'<g>{B(0, y, w, high, "band", 8)}</g>'
        body += T(8, y + 20, title, "b", "start")
        for i, (code, name, note, new) in enumerate(rows):
            top = y + 30 + i * step
            body += T(8, top + 13, name, "b t13", "start") + T(8, top + 31, note, "t13 m", "start") + packet(left, top, sizes, code, new, h, "link" if new == "gone" else None)
            if i < len(rows) - 1:
                body += L([(data, top + h), (data, top + step - 1)])
        y += high
        if k < 2:
            start = y - (step - 6 - h)
            body += L([(data, start), (data, y + 59)]) + tag(data - 12, y + 16, "線路上：0 1 1 0 …", "t13 m", "end")
            y += 30
    return svg(w, y, "主機 A 每層加標頭，路由器換上新訊框，主機 B 一層一層拆掉", bands + body)


def layers():
    return figure("<b>每往下一層，多包一層標頭</b>；路由器只拆到 IP，再換上新訊框",
                  given("應用層的訊息用 TCP 送出，中間隔一台路由器。")
                  + by_width(layers_wide(960), layers_wide(620), '<p class="given">位址：傳輸層用連接埠，網路層用 IP 位址，鏈結層用 MAC 位址。</p>' + layers_tall())
                  + legend(((key_box("hot"), "這一步剛加上的部分"), (key_box("hatch"), "拆掉的部分"), (key_box("box"), "原本就有的部分")), True),
                  "鏈結層頭尾都加：前面的 MAC 是訊框標頭，後面是檢查碼，合起來才叫訊框。路由器不看 TCP 和資料，那是兩端主機的事。",
                  ["net/encapsulation", "net/header", "net/segment", PACKET, "net/frame", "net/port", "net/IP", MACS, "net/TCP", "net/router", "!檢查碼|訊框檢查序列 FCS=接在訊框尾端，用 CRC 算；和 TCP、IP 標頭的 checksum 不同", "net/CRC"], "計算機網路・分層與封裝")


# ---- 轉送：兩段 MAC ----
HOPS = ((("主機", "路由器 R1"), ("主機", "伺服器")), (("路由器 R2", "伺服器"), ("主機", "伺服器")))      # 每一段的 (MAC 來源, 目的), (IP 來源, 目的)


def envelope(x, y, w, hop, hot):
    (ms, md), (s, d) = HOPS[hop]
    tone = "c" if hot else "b"
    out = B(x, y, w, 124, "hot" if hot else "box", 9) + T(x + 14, y + 22, "外層：MAC" + ("（換新）" if hot else ""), "t13 " + tone, "start")
    out += T(x + 14, y + 43, f"{ms} → {md}", tone, "start")
    return f"<g>{out}</g>" + f'<g>{B(x + 12, y + 56, w - 24, 56, "good", 7)}{T(x + 24, y + 78, "裡面：IP（不變）" if hot else "裡面：IP", "t13 o", "start")}{T(x + 24, y + 99, f"{s} → {d}", "b", "start")}</g>'


def forwarding_drawing(w):
    if w < 400:
        body = node(0, 0, w, 42, "主機", "dark")
        body += L([(20, 42), (20, 97)], dash=True) + L([(204, 98), (204, 43)]) + T(30, 66, "① 廣播 ARP", "t13 b", "start") + T(30, 84, "「閘道的 MAC 是？」", "t13 m", "start")
        body += T(214, 66, "② 只回給主機", "t13 b", "start") + T(214, 84, "「R1 這個」", "t13 m", "start")
        body += node(0, 98, w, 34, "路由器（介面 R1）", "dark") + T(0, 158, "③ 第一段：主機 → 路由器", "b", "start") + envelope(20, 168, w - 40, 0, False)
        body += L([(w / 2, 292), (w / 2, 317)]) + node(0, 318, w, 44, ("同一台路由器：換外層，從 R2 送出",), "dark")
        body += T(0, 388, "④ 第二段：路由器 → 伺服器", "b", "start") + envelope(20, 398, w - 40, 1, True)
        body += L([(w / 2, 522), (w / 2, 547)]) + node(0, 548, w, 42, "伺服器", "dark")
        return svg(w, 592, "主機先用 ARP 問閘道的 MAC；第一段和第二段的 MAC 位址不同，IP 位址相同", body)
    big = w > 700
    a, r = (120, 160) if big else (76, 96)
    mid = w / 2
    lanes = (a / 2, mid, w - a / 2)
    bottom = 330
    body = "".join(life(x, 50, bottom - 6) for x in lanes)
    body += node(0, 0, a, 50, "主機", "dark") + node(mid - r / 2, 0, r, 50, ("路由器", "主機的閘道"), "dark") + node(w - a, 0, a, 50, "伺服器", "dark")
    x1, x2 = lanes[0], lanes[1]
    center = (x1 + x2) / 2
    body += T(center, 76, "① 廣播 ARP：「閘道的 MAC 是？」", "t13 m") + L([(x1, 84), (x2 - 1, 84)], dash=True)
    body += T(center, 112, "② 只回給主機：「R1 這個」", "t13 m") + L([(x2, 120), (x1 + 1, 120)])
    span = x2 - x1
    wide = min(span - 36, 250)
    for hop, (start, end) in enumerate(((x1, x2), (x2, lanes[2]))):
        y = (178, 178)[hop]
        c = (start + end) / 2
        body += T(c, y - 14, ("③ 第一段的訊框", "④ 第二段的訊框")[hop], "c" if hop else "b")
        body += L([(start, y + 62), (c - wide / 2 - 2, y + 62)], hop == 1, arrow=False) + L([(c + wide / 2 + 2, y + 62), (end - 1, y + 62)], hop == 1)
        body += envelope(c - wide / 2, y, wide, hop, hop == 1)
    return svg(w, bottom, "主機先用 ARP 問閘道的 MAC；第一段和第二段的 MAC 位址不同，IP 位址相同", body)


def forwarding():
    return figure("過了路由器，<b>兩個 MAC 都換掉</b>，兩個 IP 都不變", given("主機和伺服器在不同網路，中間的路由器有兩個介面：靠主機的 R1、靠伺服器的 R2。沒有 NAT，ARP 表是空的。") + three(forwarding_drawing) + legend(((key_box("box"), "第一段的外層 MAC"), (key_box("hot"), "第二段的外層 MAC：換過了"), (key_box("good"), "裡面 IP：從頭到尾不變"), (fx.KEY_DASH(), "廣播，同一段網路都聽得到")), True),
                  "ARP 要問的是<b>預設閘道</b>的 MAC，不是遠方伺服器的：廣播過不了路由器，問不到那麼遠。第二段開始前，路由器也要用同樣方法問伺服器的 MAC。",
                  [MACS, "net/IP", "net/ARP", GATE, "net/frame", "net/broadcast", "net/router", "net/NAT"], "計算機網路・乙太網路與 ARP")


# ---- 無線：RTS/CTS ----
WAVE = {"A": ("DIFS", "RTS", "", "收到", "SIFS", "資料", "", "收到"), "基地台": ("", "收到", "SIFS", "CTS", "", "收到", "SIFS", "ACK"), "B": ("", "✗ 沒聽到", "", "聽到", "NAV", "NAV", "NAV", "NAV")}
FRAMES = (("RTS", 1, 0, (1,)), ("CTS", 3, 1, (0, 2)), ("資料", 5, 0, (1,)), ("ACK", 7, 1, (0,)))      # 訊框、第幾格、誰送、誰收


def hearing(w):
    size = 84
    mid = (w - size) / 2
    body = node(0, 4, size, 44, "A", "box") + node(mid, 4, size, 44, "基地台", "dark") + node(w - size, 4, size, 44, "B", "box")
    for a, b in ((size, mid), (mid + size, w - size)):
        body += both_ways(a + 1, b - 1, 26)
    body += L([(size / 2, 48), (size / 2, 74), (w - size / 2, 74), (w - size / 2, 49)], dash=True) + tag(w / 2, 79, "✗ 離太遠，B 聽不到 A", "t13 b", back="#faf9f5")
    return svg(w, 86, "A 和基地台互相聽得到，B 和基地台互相聽得到，A 和 B 彼此聽不到", body)


def wave_cell(x, y, w, h, name, value):
    if value in ("DIFS", "SIFS"):
        return node(x, y, w, h, value, "hatch", rx=4)
    if value in ("收到", "聽到", "✗ 沒聽到"):
        return T(x + w / 2, y + h / 2 + 5, value, "t13 " + ("c" if value == "聽到" else "m"))
    return node(x, y, w, h, value, "dark" if name == "基地台" else "p2", rx=4) if value else ""


def wave_time(w):
    names = list(WAVE)
    body = ""
    if w < 400:      # 手機：時間往下
        size, gap, top, h = 84, 27, 28, 42
        x = [i * (size + gap) for i in range(3)]
        for i, name in enumerate(names):
            body += f'<g>{B(x[i], 0, size, top + 8 * h + 4, "band", 8)}</g>' + T(x[i] + size / 2, 19, name, "b")
            for k, value in enumerate(WAVE[name]):
                if value != "NAV":
                    body += wave_cell(x[i] + 4, top + k * h + 2, size - 8, h - 4, name, value)
        body += node(x[2] + 4, top + 4 * h + 2, size - 8, 4 * h - 4, ("NAV", "倒數中", "先不送"), "hot")
        for _, k, sender, receivers in FRAMES:
            y = top + k * h + h / 2
            for r in receivers:
                body += L([(x[sender] + size - 4, y), (x[r] + 4, y)] if r > sender else [(x[sender] + 4, y), (x[r] + size - 4, y)], r == 2)
        return svg(w, top + 8 * h + 6, "由上往下：A 送 RTS，基地台回 CTS，B 聽到 CTS 後設 NAV，A 送資料，基地台回 ACK", body)
    left, h, step = 58, 38, 72
    size = (w - left) / 8
    for i, name in enumerate(names):
        y = i * step + 2
        body += f'<g>{B(left, y, w - left, h, "band", 6)}</g>' + T(0, y + 24, name, "b", "start")
        for k, value in enumerate(WAVE[name]):
            if value != "NAV":
                body += wave_cell(left + k * size + 2, y + 2, size - 4, h - 4, name, value)
    y = 2 * step + 2
    body += node(left + 4 * size + 2, y + 1, 4 * size - 4, h - 2, "NAV 倒數中，先不送", "hot")
    for _, k, sender, receivers in FRAMES:
        for r in receivers:
            x = left + (k + .5) * size
            down = r > sender
            body += L([(x, sender * step + 2 + (h - 2 if down else 2)), (x, r * step + 2 + (1 if down else h - 1))], r == 2)
    body += T(w, 3 * step - 14, "時間往右 →", "t13 s", "end")
    return svg(w, 3 * step - 8, "由左往右：A 送 RTS，基地台回 CTS，B 聽到 CTS 後設 NAV，A 送資料，基地台回 ACK", body)


def access():
    both = lambda w: '<div class="stack">' + pane(no(1, "誰聽得到誰"), "三台共用同一個頻道", hearing(w)) + pane(no(2, "一次完整的傳送"), "B 讓路，一直到 ACK 送完", wave_time(w)) + "</div>"
    return figure("B 聽不到 A，但<b>聽到基地台的 CTS 就讓路</b>", given("頻道一直空閒，不必隨機退避。格子只表示先後，長短不代表時間。") + by_width(both(930), both(590), both(306))
                  + legend(((key_box("hatch"), "送之前先等一小段（DIFS 比 SIFS 長）"), (key_box("p2"), "A 送的"), (key_box("dark"), "基地台送的"), (fx.KEY_HOT(), "B 靠這個知道有人要用")), True),
                  "CTS 裡寫著還要占用多久，B 就把 NAV 設成那麼長，數完才能搶頻道。",
                  ["net/RTS/CTS", "net/NAV=倒數計時器；還沒數到 0，就當作頻道有人在用", "!DIFS|分散式訊框間隔=開始一次新的傳送前要等的時間，比 SIFS 長", "!SIFS|短訊框間隔=同一次對話中，下一個訊框前只等這麼短", "net/ACK=回報「收到了」；無線網路送給單一對象的資料訊框都要回，廣播不用",
                   "!隱藏節點|hidden terminal=彼此聽不到、卻會在同一個接收端撞在一起的機器，例如 A 和 B", "!基地台|access point=無線網路的中心，大家都透過它收送"], "計算機網路・無線網路")


# ---- 交換方式 ----
PACKET_BITS, LINK_BPS, SEGS, PACKETS = 1000, 1_000_000, 3, 2


def switching_plan():
    """[(封包, 段, 開始 ms, 結束 ms)]：收完整包才往下一段送。"""
    step = Fraction(PACKET_BITS * 1000, LINK_BPS)
    free, plan = [Fraction(0)] * SEGS, []
    for p in range(1, PACKETS + 1):
        ready = Fraction(0)
        for s in range(SEGS):
            start = max(ready, free[s])
            ready = free[s] = start + step
            plan.append((p, s + 1, start, ready))
    return plan


def packet_time(w):
    plan = switching_plan()
    total = max(p[3] for p in plan)
    left, h, step = 54, 34, 62
    x = lambda v: left + float(v) * (w - left - 4) / float(total)
    y = lambda s: 6 + (s - 1) * step
    body = ""
    for s in range(1, SEGS + 1):
        body += f'<g>{B(left, y(s), w - left, h, "band", 5)}</g>' + T(0, y(s) + 22, f"第 {s} 段", "b t13", "start")
    for p, s, a, b in plan:
        body += node(x(a) + 1, y(s), x(b) - x(a) - 2, h, f"封包 {p}", "dark" if p == 1 else "p2", rx=4)
        if s < SEGS:
            body += L([(x(b), y(s) + h), (x(b), y(s + 1) - 1)], p == 1)
    body += T(x(1) - 8, y(1) + h + 19, "收完整包才送" if w > 400 else "收完才送", "t13 c", "end")
    axis = y(SEGS) + h + 6
    body += "".join(f'<path class="tick" d="M{x(v):g} {axis}v5"/>' + T(min(x(v), w - 5), axis + 19, v, "t13 s") for v in range(int(total) + 1)) + T(0, axis + 19, "ms", "t13 s", "start")
    return svg(w, axis + 24, "封包 1 依序走三段，封包 2 緊跟在後，4 毫秒全部到", body)


def circuit_time(w):
    left, h, step = 54, 34, 62
    size = (w - left - 4) / 4
    body = ""
    for s in range(1, SEGS + 1):
        y = 6 + (s - 1) * step
        body += T(0, y + 22, f"第 {s} 段", "b t13", "start")
        body += f'<g>{B(left + size + 1, y, 3 * size, h, "good", 5)}</g>'
        for k in (0, 1):
            body += node(left + size * (1.1 + k * 1.75), y + 4, size * .8, h - 8, f"資料 {k + 1}", "dark" if k == 0 else "p2", rx=4)
        body += T(left + size * 2.37, y + 22, "空著", "t13 m")
    body += node(left, 6, size - 3, 2 * step + h, ("先建立", "連線"), "hatch", rx=5)
    axis = 6 + 2 * step + h + 25
    body += T(w, axis, "時間往右 →（示意，不照比例）", "t13 s", "end")
    return svg(w, axis + 5, "先建立連線，三段一起保留；資料同時通過三段，中間空著也不讓給別人", body)


def switching():
    plan = switching_plan()
    done = [max(b for p, _, _, b in plan if p == k) for k in range(1, PACKETS + 1)]
    return figure(f"封包交換<b>收完整包才往下一段送</b>：兩包走三段共 {done[-1]} ms",
                  given(f"每包 {PACKET_BITS} 位元，三段線路都是 {LINK_BPS // 1_000_000} Mbps，每段推 {plan[0][3]} ms；忽略傳播和處理。")
                  + duo(((no(1, "封包交換"), f"封包 1 在 {done[0]} ms 到，封包 2 在 {done[1]} ms 到", packet_time, {"big": f"{done[-1]} ms", "small": "兩包都到"}),
                         (no(2, "電路交換"), "整條路先保留給你；不用等整包，一路直通", circuit_time, {}))) + legend(((key_box("dark"), "封包 1、資料 1"), (key_box("p2"), "封包 2、資料 2"), (key_box("good"), "保留的頻寬：沒資料時也不讓給別人"),), True),
                  "封包 2 只多花一段的時間，因為三段可以同時各送一包。電路交換途中不必排隊，代價是要先花時間建立連線。",
                  ["net/packet switching", "net/circuit switching", "net/store-and-forward", "net/bandwidth", "!Mbps|每秒百萬位元=每秒能推出幾百萬個位元", "!ms|毫秒=千分之一秒"], "計算機網路・交換方式")


# ---- DHCP 與 NAT ----
DORA = (("Discover", 0, "誰能給我位址？"), ("Offer", 1, "這個給你用"), ("Request", 0, "我要用這一個"), ("ACK", 1, "確認，附上租期"))


def dhcp_drawing(w):
    phone = w < 400
    host, server, other = (30, 212, 304) if phone else (60, w * .62, w - 60)
    top, step = 62, 66
    done = top + 3 * step + 22
    names = ((host, "新主機"), (server, "DHCP 伺服器"), (other, "別的電腦"))
    body = "".join(T(x, 16, n, "b" if not phone else "b t13") for x, n in names) + life(server, 26, done + 12) + life(other, 26, done + 12)
    body += H(host - 13, 26, 26, done - 26, 5) + B(host - 13, done, 26, 26, "good", 5)
    center = (host + 14 + server) / 2
    for i, (name, back, say) in enumerate(DORA):
        y = top + i * step + 14
        a, b = host + 14, server
        broad = "　廣播" if not back else ""
        body += L([(b, y), (a, y)], i == 3) if back else L([(a, y), (other - 1, y)], dash=True) + f'<circle cx="{b:g}" cy="{y}" r="5" fill="#8a867b"/>'
        total = 24 + tw(name + broad, 14)
        start = center - total / 2
        body += dot(start + 10, y - 15, name[0]) + T(start + 26, y - 10, name + broad, "c" if i == 3 else "b", "start") + T(center, y + 19, say, "t13 m")
    y = done + 36
    body += T(0, y + 14, "收到 ACK 之後，主機就有了：", "b", "start")
    size = w / 4
    for i, name in enumerate(("IP 位址", "子網路遮罩", "預設閘道", "DNS 伺服器")):
        body += node(i * size + 2, y + 24, size - 4, 34, name, "good", small=True)
    return svg(w, y + 60, "新主機廣播 Discover，伺服器回 Offer，主機廣播 Request，伺服器回 ACK；之後主機才有 IP 位址", body)


NAT_ROWS = (("電腦 1", "192.168.1.10", 5000, 40001), ("電腦 2", "192.168.1.11", 5000, 40002))
PUBLIC = "203.0.113.5"


def nat_drawing(w):
    body = ""
    if w < 400:
        size = 160
        body += f'<g>{B(0, 88, w, 90, "band", 8)}</g>'
        for i, (name, inside, port, outside) in enumerate(NAT_ROWS):
            x = i * (w - size)
            body += node(x, 0, size, 58, (name, f"{inside}:{port}"), mono=(1,))
            body += node(x + 6, 124, size - 12, 44, ("換成埠", str(outside)), "hot", mono=(1,))
            body += L([(x + 26, 58), (x + 26, 123)]) + L([(x + size - 26, 124), (x + size - 26, 59)], dash=True)
            body += L([(x + 26, 168), (x + 26, 245)]) + L([(x + size - 26, 246), (x + size - 26, 169)], dash=True)
            body += T(x + size / 2, 204, PUBLIC, "mono t13 b") + T(x + size / 2, 223, f":{outside}", "mono t13 c")
        body += tag(w / 2, 106, "路由器的 NAT 表", "b t13", back="#f3f0e8")
        body += node(0, 246, w, 50, ("網站伺服器", "看到同一個 IP，兩個不同的埠"), "dark")
        return svg(w, 298, "兩台電腦的封包經過路由器，來源都換成同一個公有 IP，但對外埠不同", body)
    big = w > 700
    pc, router, server = (190, 210, 170) if big else (164, 116, 98)
    x1 = pc + (120 if big else 46)
    x2, step, h = w - server, 96, 66
    body += f'<g>{B(x1 - 8, 0, router + 16, 2 * step + 32, "band", 8)}</g>' + T(x1 + router / 2, 22, "路由器：NAT 表", "b")
    body += node(x2, 34, server, step + h, ("網站伺服器", "同一個 IP", "兩個埠"), "dark")
    for i, (name, inside, port, outside) in enumerate(NAT_ROWS):
        y = 34 + i * step
        body += node(0, y, pc, h, (name, f"{inside}:{port}"), mono=(1,)) + node(x1, y, router, h, (f"埠 {port}", f"→ {outside}"), "hot")
        for a, b in ((pc, x1), (x1 + router, x2)):
            body += L([(a, y + 22), (b - 1, y + 22)]) + L([(b, y + 50), (a + 1, y + 50)], dash=True)
        body += T((x1 + router + x2) / 2 + 3, y + 15, f"{PUBLIC}:{outside}", "mono t13 b") + T((x1 + router + x2) / 2 + 3, y + 43, f"回給 :{outside}", "t13 m")
    return svg(w, 2 * step + 34, "兩台電腦的封包經過路由器，來源都換成同一個公有 IP，但對外埠不同", body)


def config():
    return (figure("新主機喊兩次、伺服器回兩次，<b>收到 ACK 才有 IP 位址</b>", given("主機剛連上網路，沒有 IP 位址，也不知道 DHCP 伺服器在哪。") + three(dhcp_drawing)
                   + legend(((key_box("hatch"), "還沒有 IP 位址"), (key_box("good"), "可以開始用"), (fx.KEY_DASH(), "主機廣播：一次送給所有人，伺服器和別的電腦都收到")), True),
                   "Request 也用廣播：伺服器可能不只一台，要讓其他台知道沒選它。四步的字首是 D、O、R、A。",
                   ["net/DHCP", "net/IP", "!Discover|探索=主機廣播，找 DHCP 伺服器", "!Offer|提供=伺服器提議一個位址", "!Request|要求=主機說要用哪一個", "!ACK|確認=伺服器確認位址和租期；和傳輸層回報收到的 ACK 不是同一件事", "!租期|lease time=這個位址可以用多久，到期前要續借", "net/broadcast", "net/subnet mask", "net/default gateway", "net/DNS"], "計算機網路・DHCP")
            + figure("兩台電腦共用一個公有 IP，<b>靠不同的對外埠分清楚</b>", given("兩台電腦剛好都用來源埠 5000，連同一個網站。冒號後面的數字是埠號。") + three(nat_drawing) + legend(((key_box("hot"), "路由器換上的對外埠"), (fx.KEY_LINE(), "出去：來源換成公有 IP 和對外埠"), (fx.KEY_DASH(), "回來：查 NAT 表，換回原本的電腦")), True),
                     "192.168 開頭是私有位址，網際網路上送不到，所以出門前一定要換。這種連埠一起換的做法，也叫 NAPT 或 PAT。",
                     ["net/NAT", "net/NAPT", "!埠|連接埠 port=分辨同一台主機上的程式；對外埠是路由器另外配的號碼", "!PAT|連接埠位址轉換 port address translation=NAPT 的另一個名字", "net/IP", "!公有 IP|public IP=網際網路上認得的位址", "!私有位址|private address=只能在自己的網路裡用，例如 192.168 開頭"], "計算機網路・NAT"))


# ---- CRC ----
def division(w):
    size = 27 if w > 400 else 24
    width = len(GENERATOR) - 1
    whole = DATA + "0" * width
    steps, remainder = crc_divide(whole)
    note = len(whole) * size + 12
    h, y, body = 25, 0, ""

    def cells(bits, start, cls, tone="b", tail=""):
        out = ""
        for j, b in enumerate(bits):
            here = tail if tail and start + j >= len(DATA) else cls
            word = T((start + j) * size + size / 2, y + 17, b, "mono " + ("c" if here == "hot" else tone))
            out += f"<g>{B((start + j) * size + 1, y, size - 2, h - 2, here, 3) if here else ''}{word}</g>"
        return out
    body += cells(whole, 0, "box", tail="p2") + T(note, y + 17, "後面補 " + "0" * width, "t13 m", "start")
    y += h + 5
    for k, (i, one, after) in enumerate(steps):
        if not one:
            body += T(note, y - 13, "最左邊是 0，跳過" if w > 400 else "是 0，跳過", "t13 m", "start")
            continue
        body += cells(GENERATOR, i, "", "m") + T(note, y + 17, "最左邊是 1，XOR" if w > 400 else "是 1，XOR", "t13 b", "start")
        y += h - 2
        body += f'<path class="e" d="M{i * size} {y}h{len(GENERATOR) * size}"/>'
        y += 4
        last = k == len(steps) - 1
        body += cells(after[len(DATA) if last else i + 1:], len(DATA) if last else i + 1, "box", tail="hot" if last else "")
        if last:
            body += T(note, y + 17, "← 餘數", "c", "start")
        y += h + 5
    return svg(w, y, f"{whole} 除以 {GENERATOR}，每逢最高位是 1 就 XOR 一次，餘數 {remainder}", body)


def crc_check(w):
    _, remainder = crc_divide(DATA + "0" * (len(GENERATOR) - 1))
    sent = DATA + remainder
    bad = sent[:2] + str(1 - int(sent[2])) + sent[3:]
    size, left = (30, 100) if w > 400 else (22, 100)
    body = ""

    def strip(y, bits, mark=()):
        return "".join(node(left + j * size + 1, y, size - 2, 32, b, "hot" if j in mark else "box", mono=(0,), rx=3) for j, b in enumerate(bits))
    tail = range(len(DATA), len(sent))
    body += T(0, 22, "傳送端送出", "b", "start") + strip(0, sent, tail) + T(left + 3 * size, 52, "資料", "t13 m") + T(left + 7.5 * size, 52, "餘數", "t13 c")
    cx = left + 4.5 * size
    body += L([(cx, 58), (cx, 74)], arrow=False) + L([(cx, 74), (w / 4, 74), (w / 4, 99)]) + L([(cx, 74), (w * 3 / 4, 74), (w * 3 / 4, 99)]) + tag(left - 4, 66, "經過線路", "t13 m", "start", "#faf9f5")
    half = (w - 10) / 2
    for x, bits, title, ok in ((0, sent, "沒有出錯", True), (half + 10, bad, "第 3 位變了", False)):
        rest = crc_divide(bits)[1]
        body += node(x, 100, half, 40, title) + L([(x + half / 2, 140), (x + half / 2, 177)]) + tag(x + half / 2 + 10, 164, f"再除以 {GENERATOR}" if w > 400 else "再除", "t13 m", "start", "#faf9f5")
        body += node(x, 178, half, 66, (f"餘 {rest}", "✓ 當作沒錯，收下") if ok else (f"餘 {rest}", "✗ 不是 0，有錯"), "good" if ok else "box")
    if tw("第 3 位變了") < half:
        body += T(w / 2, 268, bad[:6] + " " + bad[6:] + "：只差第 3 位", "t13 m")
    return svg(w, 274, "接收端用同一個除數再除一次：餘數是 0 就當作沒錯，不是 0 就是有錯", body)


def crc():
    width = len(GENERATOR) - 1
    _, remainder = crc_divide(DATA + "0" * width)
    return figure(f"補 {width} 個 0，一路 XOR，<b>餘數 {remainder} 接在資料後面</b>送出",
                  given(f"資料 {DATA}，生成多項式 x³ + x + 1；x² 沒有，所以寫 0：{"·".join(GENERATOR)}，拿它當除數。最高次是 {width}，所以補 {width} 個 0。")
                  + duo(((no(1, "傳送端：算餘數"), "每步只看剩下的最左邊那一位：是 1 就 XOR，是 0 就跳過", division, {}), (no(2, "接收端：再除一次"), "用同一個除數，看餘數是不是 0", crc_check, {}))) + legend(((key_box("hot"), "餘數，接在資料後面"), (key_box("p2"), "先補的 0")), True),
                  "餘數不是 0 就一定有錯；<b>餘數是 0 只能當作沒錯</b>，有些錯剛好也會除盡。",
                  ["net/CRC=不進位的除法，每步做 XOR；把餘數接在資料後面", "net/generator polynomial", "net/XOR", "!餘數|remainder=除到最後剩下的位元，位數比除數少 1"], "計算機網路・錯誤偵測")


# ---- 可靠傳輸 ----
def resend_drawing(kind):
    first, again = resend(kind)
    says = {"收": "✓ 收下", "存": "先存著", "丟": "✗ 丟掉"}

    def draw(w):
        a, b, step = 62, w - 92, 32
        body = T(28, 15, "傳送端", "b") + T(b + 46, 15, "接收端", "b")
        y = 26

        def row(n, result, hot):
            mid = y + 13
            out = T(0, mid + 5, f"封包 {n}", "b t13" if not hot else "c t13", "start")
            if result == "掉":
                x = (a + b) / 2
                return out + L([(a, mid), (x - 10, mid)], arrow=False) + T(x, mid + 7, "✗", "c t20") + T(x + 16, mid + 5, "掉了", "c t13", "start")
            out += L([(a, mid), (b - 1, mid)], hot)
            if result == "丟":
                return out + node(b + 4, y + 1, 86, 25, says[result], "hatch", rx=4)
            word = says[result]
            if kind == "SR" and hot:
                word = f"✓ 補齊 {LOST}"
            return out + node(b + 4, y + 1, 86, 25, word, "good" if result == "收" else "box", rx=4, small=True)
        for n, result in first:
            body += row(n, result, False)
            y += step
        body += f'<g>{B(0, y + 3, w, 26, "band", 6)}</g>' + T(8, y + 21, f"等不到封包 {LOST} 的確認：逾時，重送", "t13 b", "start")
        y += step + 6
        for n, result in again:
            body += row(n, result, True)
            y += step
        if kind == "SR":
            body += T(0, y + 18, f"封包 {LOST + 1}–{SENT - 1} 已經存著，補齊後一起交出，不用再送", "t13 m", "start")
            y += step * (SENT - LOST - 1) if w > 400 else step
        return svg(w, y, f"{kind}：封包 1 掉了，逾時後重送 {len(again)} 個", body)
    return draw


def reliability():
    counts = {k: len(resend(k)[1]) for k in ("GBN", "SR")}
    return figure(f"封包 1 掉了：<b>GBN 從它開始全部重送</b>，SR 只補那 1 個",
                  given("封包 0 到 4 連續送出，只有封包 1 掉了；視窗大小至少 5。確認訊息沒畫。")
                  + duo(((no(1, "GBN"), "接收端只收「下一個該來的」", resend_drawing("GBN"), {"big": f"重送 {counts['GBN']} 個"}),
                         (no(2, "SR"), "接收端先存著，等缺的補齊", resend_drawing("SR"), {"big": f"重送 {counts['SR']} 個", "tone": "ok"})), 306) + legend(((fx.KEY_HOT(), "重送"), (key_box("good"), "收下，可以交出去"), (key_box("hatch"), "丟掉")), True),
                  "GBN 丟掉的 2、3、4 都是<b>好的封包</b>，只是來得太早。SR 省下重送，代價是接收端要有地方暫存，每個封包也要各自確認。",
                  ["net/GBN", "net/SR", "net/timeout", "net/retransmission", "!視窗|滑動視窗 sliding window=還沒收到確認前，最多可以先送出幾個", "!確認訊息|acknowledgment=接收端回報收到了哪個封包"], "計算機網路・可靠傳輸")


# ---- 訊號 ----
SIGNAL = "10110"


def waves():
    """[(名稱, [(第幾位, 高低)])]，1 是高、0 是低；曼徹斯特照 IEEE 802.3，低到高是 1。"""
    level = [1 if b == "1" else -1 for b in SIGNAL]
    return (("NRZ-L", [p for i, v in enumerate(level) for p in ((i, v), (i + 1, v))]),
            ("極性 RZ", [p for i, v in enumerate(level) for p in ((i, 0), (i, v), (i + .5, v), (i + .5, 0), (i + 1, 0))]),
            ("曼徹斯特", [p for i, v in enumerate(level) for p in ((i, -v), (i + .5, -v), (i + .5, v), (i + 1, v))]))


def signal_drawing(w):
    phone = w < 400
    left = 22 if phone else 196 if w > 700 else 150
    size, amp = (w - left - 4) / len(SIGNAL), 22
    notes = ("整段不變", "後半回到 0", "中間一定跳")
    x = lambda v: left + v * size
    step, top = (92, 66) if phone else (76, 62)
    bottom = top + 2 * step + amp + (32 if phone else 24)
    body = "".join(f'<path class="tick" d="M{x(i):g} 30V{bottom}"/>' for i in range(len(SIGNAL) + 1))
    body += "".join(T(x(i + .5), 20, b, "b t20 mono") for i, b in enumerate(SIGNAL)) + ("" if phone else T(0, 20, "要送的位元", "m", "start"))
    for r, ((name, points), note) in enumerate(zip(waves(), notes)):
        y = top + r * step + (14 if phone else 0)
        if phone:
            body += tag(0 + 4, y - amp - 12, f"{name}：{note}", "t13 " + ("c" if r == 2 else "b"), "start")
        else:
            body += T(0, y - 3, name, "b t16", "start") + T(0, y + 17, note, "t13 " + ("c" if r == 2 else "m"), "start")
        body += "".join(T(left - 8, y - v * amp + 5, s, "t13 s", "end") for v, s in ((1, "高"), (0, "0"), (-1, "低")))
        body += f'<path d="M{x(0):g} {y}H{x(len(SIGNAL)):g}" fill="none" stroke="#cfcabd" stroke-width="1.2" stroke-dasharray="3 4"/>'
        body += '<path fill="none" stroke="#1f1e1b" stroke-width="2.6" stroke-linejoin="round" d="M' + "L".join(f"{x(p):g} {y - v * amp:g}" for p, v in points) + '"/>'
        if r == 2:
            body += "".join(L([(x(i + .5), y + (amp if b == "1" else -amp)), (x(i + .5), y - (amp if b == "1" else -amp))], True) for i, b in enumerate(SIGNAL))
            body += "".join(tag(x(i), y + amp + 18, "交界不算", "t13 b") for i in range(1, len(SIGNAL)) if SIGNAL[i] == SIGNAL[i - 1])
    return svg(w, bottom + (4 if phone else 2), f"位元 {SIGNAL} 的 NRZ-L、極性 RZ 與曼徹斯特編碼波形", body)


def signal():
    return figure(f"同一串 {SIGNAL}，差在每一位<b>中間有沒有跳</b>", given("1 是高電位、0 是低電位；曼徹斯特照 IEEE 802.3：往上跳是 1，往下跳是 0（有的教材相反，照題目）。") + three(signal_drawing),
                  "曼徹斯特只看<b>每一位正中間</b>那一跳；兩位的交界有時要先跳回來做準備，不算。RZ 這裡是有正有負的畫法；另一種單極性 RZ，0 全程都在零電位。",
                  ["!NRZ-L|不歸零編碼 non-return-to-zero level=整個位元期間都停在同一個高低，中間不變", "net/RZ", "!曼徹斯特|Manchester encoding=每一位中間一定跳一次，用跳的方向表示 0 或 1", "!極性|polar=用正、負兩種電壓；只用零和一種電壓的叫單極性 unipolar", "net/IEEE=制定標準的學會；802.3 是它的乙太網路標準"], "計算機網路・線路編碼")


# ---- 三向交握 ----
CLIENT, SERVER = 100, 300


def handshake_drawing(w):
    a, b = (68, w - 68) if w < 700 else (150, w - 150)
    size = 134 if w < 700 else 190
    mid = (a + b) / 2
    body = life(a, 40, 392) + life(b, 40, 392) + node(a - size / 2, 0, size, 40, "用戶端", "dark") + node(b - size / 2, 0, size, 40, "伺服器", "dark")
    messages = ((88, False, "SYN", f"seq={CLIENT}", ""), (206, True, "SYN＋ACK", f"seq={SERVER}", f"ack={CLIENT + 1}"), (328, False, "ACK", f"seq={CLIENT + 1}", f"ack={SERVER + 1}"))
    for i, (y, back, name, seq, ack) in enumerate(messages, 1):
        body += L([(b, y), (a + 1, y)] if back else [(a, y), (b - 1, y)])
        start = mid - (28 + tw(name)) / 2
        body += dot(start + 10, y - 15, i) + T(start + 27, y - 10, name, "b", "start")
        if ack:
            body += T(mid - 6, y + 19, seq, "mono t13 m", "end") + T(mid + 6, y + 19, ack, "mono t13 c", "start")
        else:
            body += T(mid, y + 19, seq, "mono t13 b")
    body += node(b - size / 2, 118, size, 46, (f"收到 {CLIENT}", f"下一個要 {CLIENT + 1}"))
    body += node(a - size / 2, 236, size, 62, (f"收到 {SERVER}", f"下一個要 {SERVER + 1}", "✓ 連線建立"))
    body += node(b - size / 2, 358, size, 34, "✓ 連線建立", "good")
    return svg(w, 394, "用戶端送 SYN，伺服器回 SYN 加 ACK，用戶端再回 ACK；確認號都是對方的序號加 1", body)


def handshake():
    return figure("三向交握：<b>確認號＝對方的序號＋1</b>，意思是「下一個要這一號」", given(f"用戶端起始序號 {CLIENT}，伺服器起始序號 {SERVER}。") + three(handshake_drawing) + legend(((key_box("good"), "兩邊都準備好了"),), True),
                  "SYN 沒帶資料，也會用掉一個序號，所以要加 1。單純的 ACK 不會：接著送資料時，序號還是 101。",
                  ["net/three-way handshake", "net/SYN", "net/ACK=標頭裡的記號，表示確認號有效", "!seq|序號 sequence number=這段資料第一個位元組的編號；SYN 的 seq 是起始序號", "!ack|確認號 acknowledgment number=告訴對方「我下一個想收幾號」", "net/TCP"], "計算機網路・TCP")


STEP = {"subnet": subnet, "dns_mail": dns_mail}
FIGURES = {
    "net.basic.performance": delays, "net.internet.routing": routing, "net.basic.layers": layers, "net.link.access": access,
    "net.basic.switching": switching, "net.internet.config": config, "net.link.error_detection": crc,
    "net.transport.reliability": reliability, "net.physical.signal": signal,
    "net.transport.tcp_udp": handshake, "net.link.ethernet": forwarding,
}


def selftest():
    parts = split_block()
    assert [str(n) for n in parts] == [f"192.168.10.{i}/26" for i in (0, 64, 128, 192)]
    assert [(int(n[0]) & 255, int(n[-1]) & 255) for n in parts] == [(0, 63), (64, 127), (128, 191), (192, 255)] and parts[0].num_addresses == 64
    assert (push_ms(6), push_ms(12), push_ms(6) + SPREAD, push_ms(12) + SPREAD) == (2, 1, 10, 9)
    matched, best = best_route()
    assert sorted(hop for _, hop in matched) == list("ABCE") and (best[0].prefixlen, best[1]) == (21, "C")
    rounds = distance_rounds()
    assert [r[0]["A", "D"] for r in rounds] == [INF, 6, 4, 4] and [r[0]["A", "C"] for r in rounds] == [5, 3, 3, 3]
    assert [r[1]["A", "D"] for r in rounds] == ["", "ACD", "ABCD", "ABCD"] and all(now[x, y] == now[y, x] for now, _ in rounds for x in NODES for y in NODES)
    steps, remainder = crc_divide(DATA + "000")
    assert remainder == "111" and [one for _, one, _ in steps] == [True, True, True, True, False, True]
    assert crc_divide(DATA + remainder)[1] == "000" and crc_divide("1101000")[1] == "001"      # 後者是步驟頁的過關題
    assert resend("GBN") == ([(0, "收"), (1, "掉"), (2, "丟"), (3, "丟"), (4, "丟")], [(n, "收") for n in (1, 2, 3, 4)])
    assert resend("SR") == ([(0, "收"), (1, "掉"), (2, "存"), (3, "存"), (4, "存")], [(1, "收")])
    assert [(p, s, int(a), int(b)) for p, s, a, b in switching_plan()] == [(1, 1, 0, 1), (1, 2, 1, 2), (1, 3, 2, 3), (2, 1, 1, 2), (2, 2, 2, 3), (2, 3, 3, 4)]
    assert [segment_sum(c) for c in ("00", "01", "10", "11")] == ["00＝0", "01＝64", "10＝128", "11＝128＋64＝192"]
    page = subject_map()
    for part in re.split(r'<div class="(?:wide|mid|narrow)">', layer_map())[1:]:      # 三種寬度各自都要連得到
        assert {f'href="#step-{s}"' for s in ("app", "tcp", "subnet", "ether", "extra")} <= set(re.findall(r'href="[^"]+"', part))
    for part in re.split(r'<div class="(?:wide|mid|narrow)">', journey())[1:]:
        assert {f'href="{s}"' for s in ("#step-route", "#step-ether", "#step-app", "#step-tcp", "sec.html#map")} <= set(re.findall(r'href="[^"]+"', part))
    lack = set()      # 圖上的縮寫都要在名詞列
    for name, html in [("map", page), *((n, d()) for n, d in {**STEP, **FIGURES}.items())]:
        for one in re.findall(r"<figure.*?</figure>", html, re.S):
            shown, listed = one.split('<div class="terms">')
            shown = re.sub(r'aria-label="[^"]*"|<script.*?</script>', "", shown, flags=re.S)
            shown += "".join(re.findall(r"<span>(.*?)</span>", listed))      # 名詞說明裡的縮寫也算
            heads = " ".join(re.findall(r"<dt>(.*?)</dt>", listed))
            words = set(re.findall(r"[A-Z][A-Za-z]*[A-Z]+[0-9]*", re.sub(r"<[^>]+>", " ", shown)))
            missing = {w for w in words if w not in heads}
            lack.update({f"{name}：{w}" for w in missing})
    assert not lack, sorted(lack)


if __name__ == "__main__":
    selftest()
    print("OK")
