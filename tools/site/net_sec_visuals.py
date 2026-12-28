"""網路與資安概念卡的圖解。圖中的數值由程式算出，不手填。"""
from html import escape
from ipaddress import ip_address, ip_network


def svg(label, width, height, body):
    return (f'<svg class="concept-svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            f'<defs><marker id="{{marker}}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0 0 8 4 0 8z" fill="context-stroke"/></marker></defs>{body}</svg>')


def sequence(name, label, actors, messages, height_step=34, notes=()):
    """時序圖：actors 由左到右；messages 為 (從, 到, 文字, 樣式)。樣式可為 ''、'bad'、'good'。"""
    width, top = 380, 44
    xs = [55 + i * (width - 110) / (len(actors) - 1) for i in range(len(actors))]
    height = top + height_step * sum(not m[3].startswith("same") for m in messages) + 22
    body = []
    for x, actor in zip(xs, actors):
        body.append(f'<line class="seq-life" x1="{x}" y1="28" x2="{x}" y2="{height - 6}"/>'
                    f'<rect class="seq-actor" x="{x - 48}" y="4" width="96" height="24" rx="5"/>'
                    f'<text class="seq-name" x="{x}" y="20" text-anchor="middle">{escape(actor)}</text>')
    for i, (start, end, text, style) in enumerate(messages):
        y = top + 18 + (i - sum(m[3].startswith("same") for m in messages[:i + 1])) * height_step  # same＝和上一則同時
        a, b = xs[start], xs[end]
        shift = 4 if b > a else -4
        body.append(f'<line class="seq-line {style}" x1="{a + shift}" y1="{y}" x2="{b - shift}" y2="{y}" marker-end="url(#{name})"/>'
                    f'<text class="seq-text" x="{(a + b) / 2}" y="{y - 6}" text-anchor="middle">{escape(text)}</text>')
    return svg(label, width, height, "".join(body) + "".join(notes)).replace("{marker}", name)


def build(figure, grid, trace):
    """回傳 {考點: 產圖函式}；figure、grid、trace 由 concept_visuals 傳入，避免互相匯入。"""

    def stack(rows):
        return '<ol class="concept-stack">' + "".join(
            f'<li class="{style}"><strong>{escape(title)}</strong><span>{escape(text)}</span></li>' for title, text, style in rows) + "</ol>"

    def chain(items):
        return '<ol class="concept-chain">' + "".join(
            f'<li><strong>{escape(title)}</strong><span>{escape(text)}</span></li>' for title, text in items) + "</ol>"

    def integrity():
        table = grid(("攻擊者想做的事", "只附雜湊值", "附 MAC", "附數位簽章"), (
            ("傳輸中不小心壞掉", "看得出來", "看得出來", "看得出來"),
            ("改內容，也重算附加的值", '<b class="mark-bad">擋不住</b>', "擋得住", "擋得住"),
            ("冒充傳送者", '<b class="mark-bad">擋不住</b>', "擋得住", "擋得住"),
            ("傳送者事後否認", '<b class="mark-bad">擋不住</b>', '<b class="mark-bad">擋不住</b>', "有證據可查"),
            ("偷看內容", '<b class="mark-bad">擋不住</b>', '<b class="mark-bad">擋不住</b>', '<b class="mark-bad">擋不住</b>'),
        ))
        return figure("三種附加值各擋得住什麼？", table,
                      "雜湊沒有金鑰，誰都能重算。MAC 用雙方共享的金鑰，所以外人造不出來，但兩個人都造得出來，"
                      "沒辦法向第三者證明是誰做的。簽章只有持有私鑰的人造得出來。三者都不加密內容。")

    def trust():
        picture = sequence("arr-mitm", "Alice 與 Bob 做金鑰交換，中間的 Mallory 攔下雙方的公開值並換成自己的，結果兩邊各和 Mallory 共享一把金鑰。",
                           ("Alice", "Mallory", "Bob"), (
                               (0, 1, "gᵃ", ""), (1, 2, "換成 gᵐ", "bad"), (2, 1, "gᵇ", ""), (1, 0, "換成 gᵐ", "bad"),
                               (0, 1, "用 gᵃᵐ 加密", ""), (1, 2, "用 gᵇᵐ 重加密", "bad")))
        links = chain((("根 CA", "瀏覽器或系統事先信任它"), ("中繼 CA", "憑證由根 CA 簽發"),
                       ("伺服器憑證", "寫著網域名稱和伺服器公鑰，由中繼 CA 簽發")))
        return (figure("沒有驗證身分的金鑰交換，會被中間人拆成兩段", picture,
                       "g 是公開的底數，a、b、m 是三人各自的祕密指數，圖上省略 mod p。Alice 算出的金鑰是 gᵃᵐ，Bob 算出的是 gᵇᵐ，兩把 Mallory 都有（實際加密用的金鑰由它們再推導出來）。"
                       "所以交換的公開值要附上能驗證身分的簽章。")
                + figure("憑證鏈：由上往下簽發，由下往上驗證", links.replace("concept-chain", "concept-chain two-way"),
                         "瀏覽器用上一張憑證裡的公鑰驗下一張的簽章，一路驗到事先信任的根 CA。"
                         "還要核對網域名稱和有效期限。只要有一項不合，就不該相信這把公鑰。"))

    def overflow():
        before = stack((("返回位址", "函式結束後要跳回哪裡", ""), ("canary", "編譯器放的檢查值", "guard"),
                        ("buf[7] … buf[0]", "8 格的陣列，由下往上填", "fill")))
        after = stack((("返回位址", "被蓋掉", "bad"), ("canary", "也被蓋掉，返回前檢查就會發現", "bad"),
                       ("buf[7] … buf[0]", "填滿之後繼續往上寫", "fill")))
        return figure("把 8 格的陣列寫超過，會先碰到什麼？",
                      f'<div class="concept-pair"><div><p><b>寫入前</b></p>{before}</div><div><p><b>寫入太長的字串後</b></p>{after}</div></div>',
                      "常見的堆疊示意，上面是高位址，陣列由低位址往高位址填。實際排列由編譯器和平台決定。"
                      "C 不會自動檢查長度，所以超出的部分會蓋到旁邊的資料。canary 夾在中間，要蓋到返回位址通常得先破壞它。")

    def salt():
        table = grid(("帳號", "鹽值（明文存）", "存的雜湊值"), (
            ("amy", "7f3a", "H(7f3a ‖ sunny88) → 91c4…"), ("ben", "c20e", "H(c20e ‖ sunny88) → 5da0…")))
        steps = chain((("登入", "使用者輸入密碼"), ("取鹽", "依帳號讀出這個人的鹽值"),
                       ("重算", "把鹽值和輸入的密碼一起算雜湊"), ("比對", "和存的雜湊值相同才通過")))
        return figure("兩個人密碼相同，存的值為什麼不一樣？", table + steps,
                      "‖ 表示接在一起，雜湊值是示意。鹽值不是祕密，和雜湊值存在同一筆即可。"
                      "它讓事先算好的對照表失效，也讓人看不出誰和誰用同一個密碼。擋不住的是針對單一帳號慢慢猜，所以還要用刻意算得慢的雜湊。")

    def routing():
        table = (("192.168.0.0/16", "A"), ("192.168.32.0/19", "B"), ("192.168.40.0/21", "C"), ("192.168.48.0/20", "D"), ("0.0.0.0/0", "E"))
        target = ip_address("192.168.45.7")
        matched = [(ip_network(p), hop) for p, hop in table if target in ip_network(p)]
        best = max(matched, key=lambda item: item[0].prefixlen)
        rows = [(prefix, hop, "符合" if target in ip_network(prefix) else "不符",
                 '<strong class="trace-hold">選這列</strong>' if ip_network(prefix) == best[0] else "") for prefix, hop in table]
        lpm = figure(f"封包要去 {target}，走哪一個出口？", grid(("前綴", "出口", "符合嗎", "結果"), rows),
                     f"符合的有 {len(matched)} 列，選前綴最長的 /{best[0].prefixlen}，從 {best[1]} 送出。"
                     "/21 的第三個位元組以 8 為一段，40 到 47 都在裡面，45 也是。0.0.0.0/0 是預設路由，其他都不符合時才會用到。")
        costs = {("A", "B"): 1, ("B", "C"): 2, ("C", "D"): 1, ("A", "C"): 5}
        nodes, inf = "ABCD", float("inf")
        cost = {(x, y): 0 if x == y else costs.get((x, y), costs.get((y, x), inf)) for x in nodes for y in nodes}
        near = {x: [y for y in nodes if y != x and cost[x, y] < inf] for x in nodes}
        table_now, frames = dict(cost), []

        spots = {"A": (30, 60), "B": (140, 20), "C": (250, 60), "D": (350, 60)}
        drawn = "".join(f'<line class="seq-line" x1="{spots[a][0]}" y1="{spots[a][1]}" x2="{spots[b][0]}" y2="{spots[b][1]}"/>'
                        f'<text class="seq-text" x="{(spots[a][0] + spots[b][0]) / 2 + dx}" y="{(spots[a][1] + spots[b][1]) / 2 + dy}" text-anchor="middle">{cost}</text>'
                        for a, b, cost, dx, dy in (("A", "B", 1, -6, -7), ("B", "C", 2, 6, -7), ("A", "C", 5, 0, 15), ("C", "D", 1, 0, -7)))
        drawn += "".join(f'<circle class="ov-actor" cx="{x}" cy="{y}" r="14"/><text class="seq-name" x="{x}" y="{y + 4}" text-anchor="middle">{n}</text>'
                         for n, (x, y) in spots.items())
        topology = svg("四台路由器：A–B 成本 1、B–C 成本 2、A–C 成本 5、C–D 成本 1。", 380, 82, drawn).replace("{marker}", "arr-topo")

        def show(current, previous):
            def cell(x, y):
                value = "∞" if current[x, y] == inf else str(current[x, y])
                return f'<strong class="trace-hold">{value}</strong>' if previous and previous[x, y] != current[x, y] else value
            return grid(("從＼到", *nodes), [(x, *(cell(x, y) for y in nodes)) for x in nodes])

        frames.append(("起點：每台路由器只知道直接相連的成本。A–B 是 1、B–C 是 2、C–D 是 1、A–C 是 5。", show(table_now, None)))
        for number in range(1, 9):
            updated = {(x, y): 0 if x == y else min([cost[x, y]] + [cost[x, v] + table_now[v, y] for v in near[x]])
                       for x in nodes for y in nodes}
            if updated == table_now:
                frames.append((f"第 {number} 輪：沒有任何數字改變，更新停止。", show(updated, None)))
                break
            changed = "、".join(f"{x} 到 {y} 變成 {updated[x, y]}" for x in nodes for y in nodes if x < y and updated[x, y] != table_now[x, y])
            frames.append((f"第 {number} 輪：拿到鄰居上一輪的表後重算，{changed}（反方向相同）。", show(updated, table_now)))
            table_now = updated
        return lpm + figure("距離向量：每輪只和鄰居交換一次", topology + trace(frames),
                            "每台路由器算「到鄰居的成本＋鄰居說它到目的地的成本」，取最小值。這裡假設大家同時交換、同時更新。")

    def layers():
        nested = ('<div class="encap encap-link"><span>訊框標頭<small>MAC 位址</small></span><div class="encap encap-net">'
                  '<span>IP 標頭<small>IP 位址</small></span><div class="encap encap-trans"><span>TCP 標頭<small>連接埠</small></span>'
                  '<div class="encap encap-app"><span>訊息<small>應用層資料</small></span></div></div></div><span>檢查碼</span></div>')
        table = grid(("層", "資料單位", "用什麼位址"), (
            ("應用層", "訊息 message", "網域名稱等"), ("傳輸層", "區段 segment", "連接埠 port"),
            ("網路層", "封包 datagram", "IP 位址"), ("鏈結層", "訊框 frame", "MAC 位址"), ("實體層", "位元 bit", "—")))
        return figure("往下一層，就多包一層標頭", nested + table,
                      "傳送端由裡往外包，接收端由外往裡拆。路由器只拆到 IP 標頭這一層就決定下一站，再包上新的訊框標頭。")

    def access():
        picture = sequence("arr-rts", "A 先送 RTS 給基地台，基地台回 CTS，附近的 B 也聽到 CTS 而保持安靜，接著 A 送資料，基地台回 ACK。",
                           ("A", "基地台", "B（聽不到 A）"), (
                               (0, 1, "RTS：我要送", ""), (1, 0, "CTS：可以送", "good"), (1, 2, "B 也聽到", "same good dashed"),
                               (0, 1, "資料", ""), (1, 0, "ACK", "good")))
        table = grid(("時間順序", 1, 2, 3, 4, 5, 6, 7, 8), (
            ("A", "DIFS", "RTS", "—", "—", "SIFS", "資料", "—", "—"),
            ("基地台", "—", "—", "SIFS", "CTS", "—", "—", "SIFS", "ACK"),
            ("B", "—", "—", "—", "聽到", *['<strong class="trace-hold">NAV</strong>'] * 4)))
        return figure("RTS/CTS：讓聽不到彼此的人也知道要讓路", picture + table,
                      "B 聽不到 A，但聽得到基地台的 CTS。CTS 裡寫著還要占用多久，B 就把 NAV 這個倒數計時器設成那麼長，數完之前不送。"
                      "這裡假設頻道一直空閒，不必隨機退避。表格只表示先後，格子寬度不代表時間長短。")

    def switching():
        size, rate, hops = 1000, 1_000_000, 3
        step = size / rate * 1000
        rows = []
        for packet in range(1, 3):
            row = ["—"] * (hops + 1)
            for hop in range(hops):
                row[packet - 1 + hop] = f"第 {hop + 1} 段"
            rows.append((f"封包 {packet}", *row))
        return figure("封包交換：收完整包，才往下一段送", grid(("毫秒", *(f"{i}–{i + 1}" for i in range(hops + 1))), rows),
                      f"每個封包 {size} 位元，三段線路都是 1 Mbps，每段要 {step:g} 毫秒，忽略傳播和處理。"
                      f"第 1 個封包 {hops * step:g} 毫秒到，第 2 個緊跟在後，{(hops + 1) * step:g} 毫秒到。"
                      "電路交換則先建立連線、保留整條路的頻寬，之後不必在節點排隊，但沒資料時保留的頻寬也閒著。")

    def config():
        picture = sequence("arr-dhcp", "用戶端廣播 Discover，伺服器回 Offer，用戶端廣播 Request，伺服器回 ACK。",
                           ("新來的主機", "DHCP 伺服器"), (
                               (0, 1, "Discover（廣播）：有人能給我位址嗎？", ""), (1, 0, "Offer：這個位址給你用", "good"),
                               (0, 1, "Request（廣播）：我要用這一個", ""), (1, 0, "ACK：確認位址和租期", "good")))
        nat = grid(("內部位址:埠", "換成對外的位址:埠"), (
            ("192.168.1.10:5000", "203.0.113.5:40001"), ("192.168.1.11:5000", "203.0.113.5:40002")))
        return (figure("DHCP 四步：D、O、R、A", picture, "主機一開始沒有 IP 位址，也不知道伺服器在哪，所以先用廣播問。"
                       "除了 IP 位址，通常還會拿到子網路遮罩、預設閘道和 DNS 伺服器。")
                + figure("NAT：兩台電腦共用一個公有 IP", nat, "兩台電腦剛好用同一個來源埠，路由器就換成不同的對外埠，回來的封包才分得清要給誰。"))

    def crc():
        data, generator = "110101", "1011"
        width = len(generator) - 1
        bits = [int(b) for b in data + "0" * width]
        lines = [f"被除數  {data} {'0' * width}", f"除數    {generator}", ""]
        for i in range(len(data)):
            if bits[i]:
                before = "".join(map(str, bits[i:i + width + 1]))
                for j, g in enumerate(generator):
                    bits[i + j] ^= int(g)
                after = "".join(map(str, bits[i:i + width + 1]))
                lines.append(f"第 {i + 1} 位是 1：{before} XOR {generator} = {after}")
            else:
                lines.append(f"第 {i + 1} 位是 0：不用除，往右一位")
        remainder = "".join(map(str, bits[-width:]))
        lines += ["", f"餘數    {remainder}", f"送出    {data}{remainder}"]
        return figure("CRC：補 0、一路 XOR、把餘數接在後面", f'<pre class="concept-work">{escape(chr(10).join(lines))}</pre>',
                      f"生成多項式 x³ + x + 1 寫成 {generator}，最高次是 {width}，所以先補 {width} 個 0。"
                      "接收端拿收到的整串再除一次，餘數是 0 就當作沒錯。")

    def reliability():
        table = grid(("封包", 0, 1, 2, 3, 4), (
            ("第一次送", "到", '<strong class="trace-hold">掉</strong>', "到", "到", "到"),
            ("GBN 接收端", "收", "—", "丟掉", "丟掉", "丟掉"),
            ("GBN 逾時重送", "—", "重送", "重送", "重送", "重送"),
            ("SR 接收端", "收", "—", "先存著", "先存著", "先存著"),
            ("SR 逾時重送", "—", "重送", "—", "—", "—")))
        return figure("封包 1 掉了，兩種做法差在哪？", table,
                      "視窗大小至少 5。Go-Back-N（GBN）的接收端只收下一個該來的封包，後面的都丟掉，所以要從掉的那個開始全部重送。"
                      "Selective Repeat（SR）先存著，只補掉的那一個。")

    def signal():
        bits, unit, left = "10110", 58, 74
        rows = []

        def wave(y, points, label):
            path = " ".join(f"{left + x * unit:.0f},{y - v * 13:.0f}" for x, v in points)
            rows.append(f'<line class="wave-zero" x1="{left}" y1="{y}" x2="{left + unit * len(bits)}" y2="{y}"/>'
                        f'<polyline class="wave" points="{path}"/><text class="seq-text" x="4" y="{y + 4}">{label}</text>')

        level = [1 if b == "1" else -1 for b in bits]
        wave(62, [p for i, v in enumerate(level) for p in ((i, v), (i + 1, v))], "NRZ-L")
        wave(112, [p for i, v in enumerate(level) for p in ((i, 0), (i, v), (i + .5, v), (i + .5, 0), (i + 1, 0))], "極性 RZ")
        wave(162, [p for i, v in enumerate(level) for p in ((i, -v), (i + .5, -v), (i + .5, v), (i + 1, v))], "曼徹斯特")
        ticks = "".join(f'<line class="seq-life" x1="{left + i * unit}" y1="28" x2="{left + i * unit}" y2="184"/>' for i in range(len(bits) + 1))
        names = "".join(f'<text class="seq-name" x="{left + (i + .5) * unit}" y="20" text-anchor="middle">{b}</text>' for i, b in enumerate(bits))
        return figure("同一串 10110，三種畫法", svg(f"位元 {bits} 的 NRZ-L、RZ 與曼徹斯特編碼波形", 374, 192, ticks + names + "".join(rows)).replace("{marker}", "arr-wave"),
                      "這裡約定 1 是高電位、0 是低電位。RZ 在每一位的後半都回到零電位；這是有正有負的極性（polar）畫法，另有 0 全程為零的單極性（unipolar）RZ。"
                      "曼徹斯特在每一位中間都會跳：依 IEEE 802.3，低到高是 1，高到低是 0，有的教材相反。題目有給約定就照題目。")

    def handshake():
        x, y = 100, 300
        picture = sequence("arr-tcp", "用戶端送 SYN，伺服器回 SYN 加 ACK，用戶端再回 ACK。", ("用戶端", "伺服器"), (
            (0, 1, f"SYN，seq={x}", ""), (1, 0, f"SYN＋ACK，seq={y}，ack={x + 1}", "good"),
            (0, 1, f"ACK，seq={x + 1}，ack={y + 1}", "")))
        return figure("三向交握的號碼怎麼填？", picture,
                      f"用戶端起始序號 {x}、伺服器起始序號 {y}。SYN 會用掉一個序號，所以確認號是對方序號加 1，"
                      "意思是「下一個我想收這一號」。")

    def forwarding():
        table = grid(("這一段", "來源 IP", "目的 IP", "來源 MAC", "目的 MAC"), (
            ("主機 → 路由器", "主機", "伺服器", "主機", "路由器左邊"),
            ("路由器 → 伺服器", "主機", "伺服器", '<strong class="trace-hold">路由器右邊</strong>', '<strong class="trace-hold">伺服器</strong>')))
        return figure("經過一台路由器，哪些位址會換？", table,
                      "沒有 NAT 時，IP 位址從頭到尾不變；MAC 位址每過一段就換成這一段的兩端。"
                      "主機要先用 ARP 問的是預設閘道的 MAC 位址，不是遠方伺服器的。")

    def ecb():
        plain = ("HELP", "WAIT", "HELP", "WAIT")
        table = grid(("第幾塊", 1, 2, 3, 4), (
            ("明文", *plain), ("ECB 密文", "9C41", "03EB", '<strong class="trace-hold">9C41</strong>', '<strong class="trace-hold">03EB</strong>'),
            ("CBC 密文", "5F20", "B7D8", "E16A", "482C")))
        return figure("相同的明文塊，密文看得出來嗎？", table,
                      "密文是示意，不是實際計算。ECB 每塊各自加密，第 1、3 塊相同就露出規律。"
                      "CBC 先把明文塊和前一塊密文做 XOR 再加密，第一塊用隨機的初始向量，所以相同的明文塊通常得到不同的密文。")

    def attacks():
        table = grid(("攻擊", "主要破壞", "對應的防護"), (
            ("竊聽", "機密性", "加密"), ("竄改", "完整性", "MAC、數位簽章"), ("冒充、中間人", "鑑別性", "憑證、相互驗證"),
            ("重送", "鑑別性（舊訊息被當成新的）", "時間戳記、一次性隨機數 nonce"), ("DDoS", "可用性", "流量清洗、限速、備援"),
            ("勒索軟體", "可用性；若外洩資料也破壞機密性", "離線備份、修補、最小權限")))
        return figure("攻擊、目標、防護寫在同一列", table,
                      "先問「破壞了什麼」，再選防護。加密擋得住竊聽，但擋不住重送：原封不動再送一次，對方仍然解得開。")

    return {
        "sec.crypto.integrity": integrity, "sec.crypto.trust": trust, "sec.threat.implementation": overflow,
        "sec.basic.identity": salt, "sec.crypto.symmetric": ecb, "sec.threat.attacks": attacks,
        "net.internet.routing": routing, "net.basic.layers": layers, "net.link.access": access,
        "net.basic.switching": switching, "net.internet.config": config, "net.link.error_detection": crc,
        "net.transport.reliability": reliability, "net.physical.signal": signal,
        "net.transport.tcp_udp": handshake, "net.link.ethernet": forwarding,
    }
