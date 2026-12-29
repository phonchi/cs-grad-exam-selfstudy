"""各科的全局圖，以及攻略步驟裡直接看得到的圖。硬體兩科的圖在 hw_*.py，這裡只登記。

MAPS：科目頁最上方的整科地圖。STEP_FIGURES：步驟「圖：」欄位可用的圖名。
手機上的字不能跟著大圖縮小，所以分層圖與工具地圖用 HTML 排版；SVG 一律以 340 寬繪製。
"""
from html import escape
from ipaddress import ip_network

from concept_visuals import FIGURES, figure
import hw_co
import hw_os
import hw_os_more

W = 340


def svg(name, label, height, body, width=W, cls=""):
    heads = "".join(f'<marker id="{name}-{c}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
                    f'<path class="ov-head {c}" d="M0 0 8 4 0 8z"/></marker>' for c in ("n", "r", "g"))
    return (f'<svg class="ov-svg {cls}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            f'<defs>{heads}</defs>{body}</svg>')


def text(x, y, value, cls="", anchor="middle"):
    return f'<text class="ov-t {cls}" x="{x}" y="{y}" text-anchor="{anchor}">{escape(value)}</text>'


def box(x, y, w, h, lines, cls=""):
    """置中的方塊；第二行起用小字。"""
    top = y + h / 2 + 4.5 - (len(lines) - 1) * 7.5
    return (f'<rect class="ov-box {cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'
            + "".join(text(x + w / 2, top + i * 15, line, ("ov-b " if i == 0 else "ov-s ") + cls) for i, line in enumerate(lines)))


def line(name, points, color="n", dashed=False, arrow=True, both=False):
    path = " ".join(f"{x},{y}" for x, y in points)
    return (f'<polyline class="ov-line {color}{" dashed" if dashed else ""}" points="{path}"'
            + (f' marker-end="url(#{name}-{color})"' if arrow else "") + (f' marker-start="url(#{name}-{color})"' if both else "") + '/>')


def key(x, y, owner, solid):
    """鑰匙：實心＝要保密，空心＝公開。owner 決定顏色。"""
    return (f'<g class="ov-key {owner}{" solid" if solid else ""}" transform="translate({x} {y})">'
            '<path d="M13 -3.5H34V8H29V3.5H25V7H20V3.5H13z"/><circle cx="7" cy="0" r="8"/><circle class="hole" cx="5.5" cy="0" r="2.6"/></g>')


# ---- 網路 ----
LAYERS = (
    ("app", "app", ("7 應用 Application", "6 表示 Presentation", "5 會議 Session"), "應用層", "Application", "訊息 message",
     "網域名稱", "HTTP、DNS、SMTP、FTP", "主機"),
    ("trans", "tcp", ("4 傳輸 Transport",), "傳輸層", "Transport", "區段 segment", "連接埠 port", "TCP、UDP", "主機"),
    ("net", "subnet", ("3 網路 Network",), "網路層", "Network", "封包 packet", "IP 位址", "IP、ICMP、路由協定", "路由器 router，處理第 1–3 層"),
    ("link", "ether", ("2 資料鏈結 Data Link",), "鏈結層", "Link", "訊框 frame", "MAC 位址", "乙太網路、Wi-Fi、ARP", "交換器 switch，處理第 1–2 層"),
    ("phys", "extra", ("1 實體 Physical",), "實體層", "Physical", "位元 bit", "沒有位址", "雙絞線、光纖、無線電", "集線器 hub，只有第 1 層"),
)
SEGMENTS = (("link", "訊框標頭"), ("net", "IP"), ("trans", "TCP"), ("app", "資料"), ("link", "檢查碼"))
SHOWN = {"app": {3}, "trans": {2, 3}, "net": {1, 2, 3}, "link": {0, 1, 2, 3, 4}}
DEVICES = ("主機", "路由器", "交換器", "集線器")


def layer_map():
    rows = []
    for depth, (code, step, osi, name, english, unit, address, protocols, device) in enumerate(LAYERS):
        if code == "phys":
            packet = '<span class="lm-bits" aria-hidden="true">01101001 0110…</span>'
        else:
            packet = "".join(f'<i class="lay-{color}">{label}</i>' if i in SHOWN[code] else "<i></i>"
                             for i, (color, label) in enumerate(SEGMENTS))
            packet = f'<span class="lm-packet" aria-hidden="true">{packet}</span>'
        reach = (0, 2, 3, 4)  # 各設備最高做到第幾列
        bars = "".join(f'<i class="{"on" if depth >= first else ""}{" top" if depth == first else ""}"></i>' for first in reach)
        rows.append(
            f'<a class="lm-row lay-{code}" href="#step-{step}"><span class="lm-osi">{"".join(f"<b>{o}</b>" for o in osi)}</span>'
            f'<span class="lm-five"><strong>{name}</strong><small>{english}</small></span>'
            f'<span class="lm-unit"><strong>{unit}</strong>{packet}</span>'
            f'<span class="lm-facts"><span><small>位址</small>{address}</span><span><small>協定、技術</small>{protocols}</span>'
            f'<span class="lm-device"><small>設備</small>{device}</span></span>'
            f'<span class="lm-bars" aria-hidden="true">{bars}</span></a>')
    mini = '<div class="lm-mini" aria-hidden="true">' + "".join(
        f'<p class="lay-{code}"><span>{"<br>".join(o.rsplit(" ", 1)[0] if code != "link" else "2 資料鏈結" for o in osi)}</span><b>{name}</b><span>{unit}</span></p>'
        for code, _, osi, name, _, unit, *_ in LAYERS) + "</div>"
    head = ('<div class="lm-row lm-headrow" aria-hidden="true"><span>OSI 七層</span><span>TCP/IP 五層</span><span>資料長什麼樣子</span>'
            '<span class="lm-facts"><span>位址</span><span>協定、技術</span></span>'
            f'<span class="lm-bars"><b>設備處理到哪一層</b>{"".join(f"<span>{d}</span>" for d in DEVICES)}</span></div>')
    body = ('<p class="lm-flow"><span>↓ 傳送：傳輸、網路、鏈結層各包上自己的標頭（封裝 encapsulation）</span>'
            '<span>↑ 接收：一層一層拆掉</span></p>'
            f'{mini}<div class="layer-map">{head}{"".join(rows)}</div>')
    return figure("圖 1　網路分層總圖：七層、五層和封包", body,
                  "點任何一層，會跳到那一步。OSI 上面三層，在五層模型裡都算應用層；也有教材把鏈結層和實體層合成一層，叫四層。"
                  "ARP 夾在網路層和鏈結層中間，這裡跟著教科書放在鏈結層。TLS 在 TCP 上面，五層模型算應用層這一側。"
                  "UDP 的單位，有的書也叫區段，有的叫 datagram；IP 封包也叫 datagram，看題目講的是哪一層。BGP 管的是網路層的路由，訊息卻走 TCP。")


def journey():
    names, row, base = ("應用", "傳輸", "網路", "鏈結", "實體"), 28, 52
    colors = ("app", "trans", "net", "link", "phys")
    bottom = base + 5 * row
    wire = bottom + 16
    stacks = ((2, 64, 0, "主機 A", "host"), (92, 64, 3, "交換器", "switch"), (184, 64, 2, "路由器", "router"), (274, 64, 0, "伺服器 B", "server"))
    parts = []
    for x, w, top, name, english in stacks:
        y = base + top * row
        parts.append(text(x + w / 2, y - 21, name, "ov-b") + text(x + w / 2, y - 7, english, "ov-s"))
        for i in range(top, 5):
            parts.append(f'<rect class="ov-layer lay-{colors[i]}" x="{x}" y="{base + i * row}" width="{w}" height="{row}"/>'
                         + text(x + w / 2, base + i * row + 21, names[i], "ov-s"))
    parts += [text(124, 68, "只看", "ov-s"), text(124, 83, "MAC 位址", "ov-s"), text(216, 38, "看 IP 位址", "ov-s"), text(216, 53, "TTL 減 1", "ov-s")]
    y0, sw, rt = base + 6, base + 3 * row + 6, base + 2 * row + 6
    parts.append(line("jr", ((58, y0), (58, wire), (100, wire), (100, sw), (148, sw), (148, wire), (192, wire),
                             (192, rt), (240, rt), (240, wire), (282, wire), (282, y0)), "r"))
    picture = svg("jr", "封包從主機 A 的應用層往下，經過只做到鏈結層的交換器、做到網路層的路由器，最後在伺服器 B 往上回到應用層。",
                  wire + 8, "".join(parts))

    def envelope(title, source, target, ttl, changed):
        return (f'<div class="envelope"><p>{title}</p><div class="env-link lay-link"><small>MAC 位址</small><strong>{source} → {target}</strong>'
                f'<div class="env-net lay-net"><small>IP 位址</small><strong>A → B</strong><span>TTL {ttl}</span></div></div><em>{changed}</em></div>')

    envelopes = ('<div class="envelopes">' + envelope("第一段：A 到路由器", "A", "路由器左側", 64, "交換器原樣轉送，不改位址")
                 + envelope("第二段：路由器到 B", "路由器右側", "B", 63, "外層 MAC 換新，裡面的 IP 不變") + "</div>")
    stages = (("link", "ether", "ARP", "問到閘道的 MAC"), ("app", "app", "DNS", "網域名稱換成 IP"), ("trans", "tcp", "TCP", "三向交握，建立連線"),
              ("app", "", "TLS", "驗身分、談好金鑰"), ("app", "app", "HTTP", "要網頁、收網頁"))
    first = '<li class="lay-app"><a href="#step-route"><strong>DHCP</strong><span>拿到自己的 IP、閘道和 DNS 伺服器</span></a></li>'
    chain = first + "".join(f'<li class="lay-{c}"><a href="{"#step-" + s if s else "sec.html#map"}"><strong>{n}</strong><span>{t}</span></a></li>'
                            for c, s, n, t in stages)
    return figure("圖 2　一個封包的旅程：從按下 Enter 到伺服器",
                  picture + envelopes + f'<p class="ov-sub">第一次連上網路、開一個 HTTPS 網頁，常見的順序是？</p><ol class="ov-chain">{chain}</ol>',
                  "紅線是封包走的路：設備只拆到自己看得懂的那一層。沒有 NAT 時，IP 位址從頭到尾不變，MAC 位址每過一台路由器就換。"
                  "下面的順序假設 DNS 伺服器在別的網路、快取都是空的；查過的還留著時，ARP 和 DNS 會省略。")


def subnet():
    block = ip_network("192.168.10.0/24")
    parts = list(block.subnets(prefixlen_diff=2))
    bits = "".join(f'<li class="{"borrow" if i < 2 else ""}"><small>{128 >> i}</small>{"借" if i < 2 else "主機"}</li>' for i in range(8))
    cells = "".join(f'<li><strong>{format(i, "02b")}</strong><span>.{int(n[0]) & 255} – .{int(n[-1]) & 255}</span>'
                    f'<small>主機 .{int(n[1]) & 255} – .{int(n[-2]) & 255}</small></li>' for i, n in enumerate(parts))
    return figure("把一個 /24 切成四段：借 2 個位元", '<p class="ov-sub">192.168.10.___　前 24 位元不動，只看最後 8 個位元</p>'
                  f'<ol class="bit-row">{bits}</ol><p class="ov-sub">借來的 2 個位元有四種寫法，剛好編出四段 /26</p><ol class="subnet-row">{cells}</ol>',
                  f"借 2 個位元，前綴從 /24 變成 /26，每段 {parts[0].num_addresses} 個位址。每段第一個是網路位址，最後一個是廣播位址，"
                  f"所以主機能用 {parts[0].num_addresses - 2} 個。")


# ---- 資安 ----
def tool_map():
    def node(step, name, english, note, cls=""):
        return f'<a class="tool-node {cls}" href="#step-{step}"><strong>{name}</strong><small>{english}</small><span>{note}</span></a>'

    def gap(question, label="難題"):
        return f'<p class="tool-gap"><span><b>{label}</b>{question}</span></p>'

    rows = (
        ("t-secret", "不讓人偷看", "機密性 confidentiality", (
            node("sym", "對稱式加密", "symmetric", "同一把金鑰，很快"), gap("鑰匙怎麼先安全交給對方？"),
            node("pub", "公開金鑰加密", "public-key", "公鑰給大家，私鑰自己留"), gap("太慢，不適合大檔案"),
            node("pub", "混合式加密", "hybrid", "用公鑰保護（或用 Diffie-Hellman 談好）對稱金鑰，再用它加密資料"))),
        ("t-intact", "不讓人偷改、冒充", "完整性 integrity、鑑別性 authenticity；簽章再加不可否認性 non-repudiation", (
            node("cert", "雜湊", "hash", "算出摘要，內容改了幾乎一定不同"), gap("改了內容，再重算一份就騙過去"),
            node("cert", "訊息鑑別碼 MAC", "message authentication code", "加入雙方共用的金鑰"), gap("兩個人都算得出來，無法舉證"),
            node("cert", "數位簽章", "digital signature", "只有本人的私鑰簽得出來，事後不能否認"))),
        ("t-trust", "確認公鑰是誰的", "信任 trust", (
            node("pub", "拿到一把公鑰", "public key", "用來加密，或用來驗簽章"), gap("這把公鑰真的是他的嗎？"),
            node("cert", "憑證與憑證機構 CA", "certificate authority", "CA 用自己的私鑰簽名擔保"), gap("上面的工具搭配使用", "合起來"),
            node("cert", "TLS（HTTPS）", "transport layer security", "交握時確認身分、建立金鑰，之後用對稱式加密傳資料", "goal"))),
    )
    body = "".join(f'<section class="tool-row {cls}"><h6>{name}<small>{english}</small></h6><div class="tool-line">{"".join(items)}</div></section>'
                   for cls, name, english, items in rows)
    mini = ('<div class="tool-mini" aria-hidden="true"><p class="t-secret"><b>偷看</b>對稱 → 公開金鑰 → 混合式</p>'
            '<p class="t-intact"><b>偷改</b>雜湊 → MAC → 數位簽章</p><p class="t-trust"><b>信任</b>公鑰 → 憑證 CA → TLS</p>'
            '<p class="t-out"><b>其他</b>多因子、DDoS 防護、程式檢查</p></div>')
    outside = ('<section class="tool-row t-out"><h6>光靠加密擋不住的<small>要用別的方法</small></h6><div class="tool-line plain">'
               + node("attack", "帳號被盜", "authentication", "多因子驗證、密碼加鹽")
               + node("attack", "服務被塞爆 DDoS", "availability", "限速、流量清洗、備援")
               + node("overflow", "程式有漏洞", "buffer overflow", "檢查長度、canary、ASLR") + "</div></section>")
    return figure("資安工具地圖：每個工具，都在解決前一個留下的難題", f'{mini}<div class="tool-map">{body}{outside}</div>',
                  "照箭頭讀，一個工具解決不了的事，就是下一個工具出現的原因。點任何一格，會跳到那一步。")


def channel(name, label, top, left, right, wire, extra, height):
    """Alice 在左往下做，過線路，Bob 在右往上收。"""
    return svg(name, label, height, text(56, 16, "Alice 傳送者", "ov-b") + text(284, 16, "Bob 接收者", "ov-b")
               + top + left + right + wire + extra)


def symmetric():
    n = "sym"
    body = channel(n, "Alice 用金鑰 K 把 HELLO 加密成 KHOOR，經過線路送給 Bob，Bob 用同一把金鑰 K 解密。竊聽者只看到密文。",
                   box(4, 26, 104, 40, ("HELLO", "明文 plaintext")) + box(232, 26, 104, 40, ("HELLO", "明文 plaintext")),
                   line(n, ((56, 66), (56, 92))) + box(4, 94, 104, 40, ("加密", "encrypt"), "fill"),
                   line(n, ((284, 94), (284, 69))) + box(232, 94, 104, 40, ("解密", "decrypt"), "fill"),
                   line(n, ((108, 114), (119, 114))) + box(121, 94, 98, 40, ("KHOOR", "密文 ciphertext"), "cipher") + line(n, ((219, 114), (230, 114))),
                   line(n, ((170, 134), (170, 158)), "r", True) + text(170, 174, "竊聽者 Eve", "ov-b bad") + text(170, 190, "只看到密文", "ov-s bad")
                   + line(n, ((56, 166), (56, 137)), "n") + line(n, ((284, 166), (284, 137)), "n")
                   + key(38, 178, "both", True) + key(266, 178, "both", True) + text(56, 205, "金鑰 K", "ov-b") + text(284, 205, "同一把 K", "ov-b")
                   + line(n, ((56, 212), (56, 230), (284, 230), (284, 214)), "n", True)
                   + text(170, 249, "難題：K 要怎麼先安全送到對方手上？", "ov-b"), 256)
    return figure("對稱式加密 symmetric：兩個人用同一把金鑰", body,
                  "例子是凱撒密碼：K＝3，每個字母往後移 3 格。現在實際用的是 AES，金鑰有 128、192、256 位元三種。"
                  "演算法可以公開，只有 K 要保密。5 個人兩兩各用一把，就要 10 把。")


def public_key():
    a, b = "pkc", "sig"
    secret = channel(a, "Alice 用 Bob 的公鑰加密，只有 Bob 的私鑰能解密。",
                     box(4, 26, 104, 40, ("明文", "plaintext")) + box(232, 26, 104, 40, ("明文", "plaintext")),
                     line(a, ((56, 66), (56, 92))) + box(4, 94, 104, 40, ("加密", "encrypt"), "fill"),
                     line(a, ((284, 94), (284, 69))) + box(232, 94, 104, 40, ("解密", "decrypt"), "fill"),
                     line(a, ((108, 114), (119, 114))) + box(121, 94, 98, 40, ("密文", "ciphertext"), "cipher") + line(a, ((219, 114), (230, 114))),
                     line(a, ((56, 166), (56, 137))) + line(a, ((284, 166), (284, 137)))
                     + key(38, 178, "bob", False) + key(266, 178, "bob", True)
                     + text(56, 206, "Bob 的公鑰", "ov-b") + text(56, 222, "誰都拿得到", "ov-s")
                     + text(284, 206, "Bob 的私鑰", "ov-b") + text(284, 222, "只有 Bob 有", "ov-s"), 230)
    sign = channel(b, "Alice 把文件雜湊成摘要，用自己的私鑰簽署，送出文件和簽章。Bob 用 Alice 的公鑰驗章。",
                   box(4, 26, 104, 40, ("文件", "雜湊 hash 成摘要")) + box(232, 26, 104, 40, ("✓ 通過", "沒改、本人簽的"), "ok"),
                   line(b, ((56, 66), (56, 92)), "g") + box(4, 94, 104, 40, ("簽署", "sign"), "fill"),
                   line(b, ((284, 94), (284, 69)), "g") + box(232, 94, 104, 40, ("驗章 verify", "重算摘要來比對"), "fill"),
                   line(b, ((108, 114), (119, 114)), "g") + box(121, 94, 98, 40, ("文件＋簽章", "看得到內容")) + line(b, ((219, 114), (230, 114)), "g"),
                   line(b, ((56, 166), (56, 137)), "g") + line(b, ((284, 166), (284, 137)), "g")
                   + key(38, 178, "alice", True) + key(266, 178, "alice", False)
                   + text(56, 206, "Alice 的私鑰", "ov-b") + text(56, 222, "只有 Alice 有", "ov-s")
                   + text(284, 206, "Alice 的公鑰", "ov-b") + text(284, 222, "誰都能驗", "ov-s"), 230)
    return figure("公開金鑰 public-key：每人一對鑰匙，兩種用法",
                  f'<div class="ov-two"><div><p class="ov-title t-bob">① 要保密：用<b>收件人</b>的鑰匙</p>{secret}</div>'
                  f'<div><p class="ov-title t-alice">② 要簽章：用<b>簽署人自己</b>的鑰匙</p>{sign}</div></div>'
                  '<p class="ov-legend"><span>空心鑰匙＝公鑰，公開</span><span>實心鑰匙＝私鑰，要保密</span><span>藍色＝Bob 的，綠色＝Alice 的</span></p>',
                  "①誰都能用 Bob 的公鑰寄信，所以不能證明是誰寄的。②文件本身沒有加密，所以不保密；誰都能驗章。兩樣都要，就兩個一起做。"
                  "驗章要先確定公鑰真的是 Alice 的，下一步的憑證就在管這件事。考題常把簽章寫成「用私鑰加密摘要」，那是 RSA 的簡化說法，要認得。")


def goals():
    def actor(x, y, name, cls=""):
        return f'<circle class="ov-actor {cls}" cx="{x}" cy="{y}" r="15"/>' + text(x, y + 5, name, "ov-b " + cls)

    def panel(name, title, goal, english, drawing, label):
        return (f'<li>{svg(name, label, 92, drawing, 170, "mini")}<strong>{title}</strong><span>破壞{goal}</span><small>{english}</small></li>')

    a, b, e = actor(20, 24, "A"), actor(150, 24, "B"), actor(85, 74, "E", "bad")
    items = (
        panel("g1", "偷看", "機密性", "confidentiality", a + b + e + line("g1", ((37, 24), (132, 24))) + line("g1", ((85, 24), (85, 57)), "r", True),
              "A 傳給 B，E 在中間偷看"),
        panel("g2", "偷改", "完整性", "integrity", a + b + e + line("g2", ((36, 31), (69, 65))) + line("g2", ((101, 65), (135, 32)), "r"),
              "A 的訊息被 E 攔下，改過再送給 B"),
        panel("g3", "癱瘓", "可用性", "availability", a + b + e + line("g3", ((37, 24), (76, 24)), arrow=False) + text(88, 30, "✕", "ov-x bad")
              + line("g3", ((97, 62), (132, 27)), "r") + line("g3", ((103, 74), (145, 42)), "r") , "E 塞爆 B，A 連不上"),
        panel("g4", "冒充", "鑑別性", "authenticity", a + b + e + line("g4", ((101, 65), (135, 32)), "r") + text(36, 80, "「我是A」", "ov-s bad"),
              "E 對 B 說自己是 A"),
        panel("g5", "否認", "不可否認性", "non-repudiation", a + b + line("g5", ((37, 24), (132, 24))) + text(85, 62, "A：「不是我」B 沒證據", "ov-s bad"),
              "A 事後否認自己簽過，B 拿不出證據"),
    )
    return figure("五種壞事，各破壞一個安全目標", f'<ol class="goal-row">{"".join(items)}</ol>',
                  "A、B 是通訊的兩個人，E 是攻擊者。前三個目標合稱 CIA。")


def dns_mail():
    n = "dns"
    servers = ((26, "① 根伺服器", "root"), (84, "② .com", "TLD 伺服器"), (142, "③ 權威伺服器", "authoritative"))
    body = box(2, 66, 62, 56, ("你的", "電腦")) + box(102, 66, 72, 56, ("本地", "DNS", "伺服器"))
    body += line(n, ((64, 86), (100, 86))) + line(n, ((102, 104), (66, 104)), "g") + text(83, 60, "問", "ov-s") + text(83, 138, "④ 回答", "ov-s")
    for y, name, english in servers:
        body += box(236, y - 20, 102, 40, (name, english)) + line(n, ((176, 94), (234, y)), both=True)
    first = figure("DNS：查 www.example.com 的 IP，沒有快取時要問三層", svg(n, "你的電腦問本地 DNS 伺服器，它依序問根伺服器、.com 伺服器和權威伺服器，再把 IP 位址回給你。", 168, body),
                   "本地 DNS 伺服器替你跑腿：先問根，根說 .com 找誰；再問 .com，它說 example.com 找誰；最後問權威伺服器，拿到 IP 位址。查過的會先留在快取。")
    m = "mail"
    mail = (box(2, 30, 62, 44, ("寄件人",)) + box(98, 30, 62, 44, ("寄件", "伺服器")) + box(188, 30, 62, 44, ("收件", "伺服器")) + box(276, 30, 62, 44, ("收件人",))
            + line(m, ((64, 52), (96, 52))) + line(m, ((160, 52), (186, 52))) + line(m, ((274, 52), (252, 52)), "g", both=True)
            + text(80, 22, "SMTP", "ov-b") + text(173, 22, "SMTP", "ov-b") + text(263, 22, "POP3、IMAP", "ov-b")
            + text(126, 94, "送信：推出去", "ov-s") + text(263, 94, "收信：自己去拿", "ov-s"))
    return first + figure("電子郵件：送信和收信用不同協定", svg(m, "寄件人用 SMTP 送到寄件伺服器，再用 SMTP 送到收件伺服器，收件人用 POP3 或 IMAP 取信。", 102, mail),
                          "SMTP 只管往前送。收件人的電腦不會一直開著，所以信先放在伺服器，要看時再用 POP3 或 IMAP 去拿。")


def attack_places():
    places = (
        ("人和帳號", "user", (("釣魚 phishing", "教育訓練、多因子驗證"), ("猜密碼、密碼外洩", "多因子驗證、加鹽雜湊"))),
        ("網路線路", "network", (("竊聽 eavesdropping", "加密"), ("中間人 man-in-the-middle", "驗證憑證"), ("重送 replay", "一次性號碼 nonce、時間戳記"))),
        ("主機和程式", "host", (("DDoS", "限速、流量清洗"), ("蠕蟲 worm、勒索軟體", "修補、離線備份"), ("緩衝區溢位", "檢查長度"))),
    )
    lanes = "".join(f'<li><h6>{name}<small>{english}</small></h6>' + "".join(
        f'<div class="attack-pair"><b>{a}</b><span>{d}</span></div>' for a, d in pairs) + "</li>" for name, english, pairs in places)
    return figure("攻擊打在哪裡，就在哪裡擋", f'<ol class="attack-lanes">{lanes}</ol>',
                  "紅色是攻擊，綠色是對應的防護。一次連線會依序經過這三個地方，先問攻擊打在哪一段。")


MAPS = {"net": lambda: layer_map() + journey(), "sec": tool_map, "os": hw_os.os_map, "co": hw_co.co_map}
STEP_FIGURES = {"subnet": subnet, "symmetric": symmetric, "public_key": public_key, "goals": goals, "dns_mail": dns_mail,
                "attack_places": attack_places, **hw_os.STEP, **hw_os_more.STEP, **hw_co.STEP}
PLACES = {
    "net": (("lay-app", "應用"), ("lay-trans", "傳輸"), ("lay-net", "網路"), ("lay-link", "鏈結"), ("lay-phys", "實體")),
    "sec": (("t-secret", "不讓人偷看"), ("t-intact", "不讓人偷改"), ("t-trust", "確認公鑰"), ("t-out", "加密以外")),
    "os": (("b-user", "你的程式"), ("b-kernel", "核心"), ("b-hw", "硬體")),
    "co": (("c-time", "時間公式"), ("c-path", "指令怎麼走"), ("c-data", "資料怎麼拿")),
}


def subject_map(subject):
    if subject not in MAPS:
        return ""
    return f'<section id="map" class="subject-map"><h2>先看整科的全貌</h2>{MAPS[subject]()}</section>'


CARD_FIGURES = {"sec.crypto.symmetric": (symmetric,), "sec.crypto.publickey": (public_key,), **hw_os.CARD,
                **{topic: (draw,) for topic, draw in {**hw_os_more.CARD, **hw_co.CARD, "co.memory.translation": hw_os_more.translate}.items()}}


def card_figure(topic):
    """概念卡裡再放一次流程圖；換掉箭頭的 id。"""
    if topic not in CARD_FIGURES:
        return ""
    return "".join(draw() for draw in CARD_FIGURES[topic]).replace(' id="', ' id="card-').replace("url(#", "url(#card-")


def step_figure(name):
    """圖名，或考點代號（沿用概念卡的圖；換掉箭頭的 id，避免同頁重複）。"""
    if name in STEP_FIGURES:
        return STEP_FIGURES[name]()
    return FIGURES[name]().replace(' id="', ' id="step-').replace("url(#", "url(#step-")


def place(subject, spec):
    """步驟卡上的「你在這裡」。"""
    here = {p.strip() for p in (spec or "").split("、") if p.strip()}
    if not here:
        return ""
    known = PLACES[subject]
    if not here <= {name for _, name in known} | {"整張圖"}:
        raise ValueError(f"{subject}: 不認得圖上的位置 {spec}")
    chips = "".join(f'<li class="{code}{" here" if name in here or "整張圖" in here else ""}">{name}</li>'
                    for code, name in known)
    return f'<a class="map-place" href="#map" aria-label="在全貌圖上的位置：{escape(spec)}。回全貌圖"><ol>{chips}</ol><span>回全貌圖 ↑</span></a>'
