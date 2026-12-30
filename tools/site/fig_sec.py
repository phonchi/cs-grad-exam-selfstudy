"""資訊安全的整科地圖、步驟圖與概念圖。"""

from math import comb
from string import ascii_uppercase

from fig_base import figure
from fx import box, by_width, line, svg, text


def _card(topic, title, given, body, tip, terms):
    return figure(title, f'<p class="given">題目條件：{given}</p>' + body, tip,
                  terms, "資訊安全・" + topic)


def _pane(i, title, body, note=""):
    tail = f'<p class="verdict">{note}</p>' if note else ""
    return (f'<div class="pane"><p><span class="no">{i}</span>{title}</p>'
            f'{body}{tail}</div>')


def _pair(*panes):
    return '<div class="grid two">' + "".join(panes) + '</div>'


def _three(panes):
    # 讓 40rem 的卡片也能並排兩欄，58rem 可放下三欄。
    columns = "repeat(auto-fit,minmax(min(100%,18rem),1fr))"
    return f'<div class="grid three" style="grid-template-columns:{columns}">{panes}</div>'


def _responsive(draw, pair=False):
    widths = (420, 276, 268) if pair else (920, 600, 310)
    return by_width(*(draw(w) for w in widths))


def _label(x, y, s, room, cls="b", size=16):
    # 中心對齊，左右保留內距。英文大寫再多留一點空間。
    units = sum(1 if not c.isascii() else .75 if c.isupper() else .62 for c in s)
    if units * size > room:
        size = 14
    if units * size > room:
        raise ValueError(f"{s} 需要 {units * size:g}，只有 {room:g}")
    return text(x, y + 5, s, cls + (" t16" if size == 16 else ""))


def _node(x, y, w, title, sub="", kind="box", h=54, size=16):
    cx, cy = x + w / 2, y + h / 2
    ink = {"dark": "w", "hot": "c", "good": "o"}.get(kind, "b")
    return (box(x, y, w, h, kind, 8)
            + _label(cx, cy - (11 if sub else 0), title, w - 8, ink, size)
            + (_label(cx, cy + 11, sub, w - 10, "w" if kind == "dark" else "m", 14)
               if sub else ""))


def _arrow(*points, dash=False, hot=False):
    # fx 的箭頭尖端超過終點約 1.3 單位。
    (a, b), (x, y) = points[-2:]
    end = (x - 1.3 * ((x > a) - (x < a)), y - 1.3 * ((y > b) - (y < b)))
    return line([*points[:-1], end], hot, dash)


def _flow(w, label, nodes):
    vertical = w < 400
    gap = 24 if vertical else 32
    bw = w - 8 if vertical else (w - 8 - gap * (len(nodes) - 1)) / len(nodes)
    body = ""
    for i, node in enumerate(nodes):
        x = 4 if vertical else 4 + i * (bw + gap)
        y = 4 + i * (54 + gap) if vertical else 4
        if i:
            body += (_arrow((w/2, y-gap), (w/2, y)) if vertical
                     else _arrow((x-gap, 31), (x, 31)))
        body += _node(x, y, bw, *node)
    return svg(w, y + 58, label, body)


_SIGN = "sec/digital signature=用私鑰簽署，別人能用對應的公鑰驗證"
_HASH = "sec/cryptographic hash=把任意長度的訊息算成固定長度的摘要"
_SYM = "sec/symmetric encryption=雙方共用一把保密的金鑰"
_GOALS = ["sec/confidentiality=只有獲准的人能讀到內容", "sec/integrity=能察覺資料遭到更改",
          "sec/availability", "sec/authenticity=能確認對方或訊息來源的身分",
          "sec/non-repudiation=留下可供第三方查驗的證據，防止事後抵賴"]
_MITM = "sec/MitM=有人介入通訊，向兩端冒充對方"
_REPLAY = "sec/replay=把舊訊息再送一次，讓對方當成新的"


def tool_map():
    routes = (
        ("防偷看", (
            ("sym", "對稱式加密", "共用一把金鑰，適合大量資料", "怎麼把金鑰交給對方？"),
            ("pub", "公開金鑰加密", "用對方的公鑰保護金鑰", "大檔案怎麼加密才快？"),
            ("pub", "混合式加密", "先建立共享金鑰，再用對稱式加密傳資料", ""))),
        ("防偷改與冒充", (
            ("cert", "雜湊", "改動內容，摘要通常也會變", "別人也能重算摘要"),
            ("cert", "訊息鑑別碼 MAC", "只有共用金鑰的雙方能算", "怎麼證明是哪一方送的？"),
            ("cert", "數位簽章", "簽署人用私鑰簽，其他人用公鑰驗", ""))),
        ("確認網站身分", (
            ("pub", "取得網站公鑰", "準備驗證網站的簽章", "公鑰真的是這個網站的嗎？"),
            ("cert", "憑證機構 CA", "簽發憑證，把網域名稱和公鑰連在一起", "瀏覽器驗證憑證"),
            ("cert", "TLS（HTTPS）", "交握時確認身分、建立金鑰，接著加密傳輸", ""))),
        ("加密以外的防護", (
            ("attack", "帳號被盜", "多因子驗證、密碼加鹽", ""),
            ("attack", "服務被塞爆 DDoS", "限速、流量清洗、備援", ""),
            ("overflow", "緩衝區溢位", "檢查長度，搭配 canary、ASLR", ""))),
    )
    panes = []
    for i, (title, items) in enumerate(routes, 1):
        nodes = ""
        for step, name, note, gap in items:
            nodes += (f'<a href="#step-{step}" style="text-decoration:none;display:block;text-align:center;padding:.4rem;'
                      f'background:var(--card);border:1px solid var(--line);border-radius:8px">'
                      f'<strong>{name}</strong><span style="display:block;color:var(--mid);'
                      f'font-size:.9rem">{note}</span></a>')
            if gap:
                nodes += ('<div style="display:flex;align-items:center;gap:.5rem;padding:.2rem 0;'
                          'font-size:.9rem;color:var(--mid)"><span style="width:1.5rem;flex:none">'
                          + svg(24, 32, "", _arrow((12, 2), (12, 30))) + f'</span>{gap}</div>')
            elif i == len(routes):
                nodes += '<div style="height:.65rem"></div>'
        panes.append(_pane(i, title, nodes))
    return _card("整科全貌", "<b>保密、查證來源、維持服務</b>各有適合的工具",
                 "以連上網站傳資料為例，點方塊可跳到對應步驟。", _pair(*panes),
                 "即使連線有加密，使用者仍可能把密碼交給假網站。",
                 [_SYM, "sec/public-key encryption", "sec/hybrid encryption=用公鑰保護對稱金鑰，或用 Diffie-Hellman 協商金鑰",
                  _HASH, "sec/MAC", _SIGN, "sec/CA=用私鑰簽發憑證，把公鑰和身分連在一起", "sec/TLS=交握時驗證身分並協商金鑰，HTTPS 用它保護連線", "net/HTTPS", "sec/DDoS",
                  "sec/canary", "sec/ASLR", "sec/MFA", "!加鹽=每筆密碼先加入隨機鹽值再做雜湊"])


def channel(w, plain, cipher, key):
    # 兩端各持有一份 K，竊聽者只從線路分支讀取。
    bw = (w - 56) / 3
    right = w - 4 - bw
    mid = (w - bw) / 2
    body = _node(mid, 84, bw, cipher, "線上密文", "dark")
    for x, who, action in ((4, "Alice", "加密"), (right, "Bob", "解密")):
        cx = x + bw/2
        body += _node(x, 4, bw, who, plain)
        body += _node(x, 84, bw, action)
        body += _node(x, 170, bw, f"K = {key}", "共享金鑰", "hot")
        body += _arrow((cx, 170), (cx, 138))
        body += (_arrow((cx, 58), (cx, 84)) if x == 4 else _arrow((cx, 84), (cx, 58)))
    body += _arrow((4+bw, 111), (mid, 111)) + _arrow((mid+bw, 111), (right, 111))
    body += _arrow((w/2, 138), (w/2, 170), dash=True)
    body += _node(mid, 170, bw, "Eve", "看到密文", "band")
    return svg(w, 228, f"Alice 加密送出 {cipher}，Bob 用同一把金鑰解密，Eve 竊聽線路", body)


def symmetric():
    k, people, plain = 3, 5, "HELLO"
    cipher = "".join(ascii_uppercase[(ascii_uppercase.index(c) + k) % len(ascii_uppercase)] for c in plain)
    bits = "、".join(str(words * 32) for words in (4, 6, 8))
    return _card("對稱式加密", "加密和解密都要用<b>同一把金鑰</b>",
                 f"雙方已安全取得金鑰，明文為 {plain}。凱撒密碼 K＝{k}，加密時每個字母往後移 {k} 格，解密時往前移。",
                 _responsive(lambda w: channel(w, plain, cipher, k)),
                 f"凱撒密碼只供示範，實務常用 AES（金鑰長度為 {bits} 位元）。"
                 f"若 {people} 人兩兩各共用一把金鑰，就要安全分配 {comb(people, 2)} 把。",
                 [_SYM, "sec/Caesar cipher=把每個字母移動固定格數", "sec/plaintext", "sec/ciphertext",
                  "sec/encryption", "sec/decryption", "sec/shared key", "sec/AES=目前最常用的對稱式加密演算法", "!K|金鑰=這裡代表移動格數"])


def public_key():
    cases = (
        ("保密", (("Alice 加密", "用 Bob 的公鑰"), ("傳密文", "旁人看不到原文", "dark"),
                 ("Bob 解密", "用自己的私鑰", "good")), "收件人讀得到，寄件人身分仍待確認。"),
        ("簽章", (("Alice 簽署", "用私鑰簽摘要"), ("傳文件和簽章", "旁人看得到原文", "hot"),
                 ("Bob 驗章", "用 Alice 的公鑰", "good")), "重算摘要並驗章，通過才能確認來源與內容。"))
    panes = [_pane(i, title, _responsive(lambda w: _flow(w, title, nodes)), note)
             for i, (title, nodes, note) in enumerate(cases, 1)]
    return _card("公開金鑰", "加密隱藏<b>內容</b>，簽章讓人核對<b>來源</b>",
                 "Alice 寄文件給 Bob，雙方都已確認公鑰的主人，每次只做一種保護。",
                 '<div class="stack">' + "".join(panes) + "</div>", "要同時保密和確認來源，可以先簽署文件，再把文件和簽章一起加密。「私鑰加密摘要」是部分 RSA 教材的簡化說法。",
                 ["sec/public-key encryption", "sec/public key", "sec/private key", "sec/encryption",
                  "sec/decryption", "sec/ciphertext", "sec/digest", _SIGN, "sec/RSA=可用來加密或簽章的公開金鑰演算法"])


def public_keys():
    def draw(w, signing):
        bw = (w - 56) / 2
        right = w - 4 - bw
        owner, peer = (4, right) if signing else (right, 4)
        who = "Alice" if signing else "Bob"
        body = ""
        for x, name in ((4, "Alice"), (right, "Bob")):
            body += _label(x + bw/2, 15, name, bw)
        body += _node(owner, 36, bw, who + " 的公鑰")
        body += _node(peer, 36, bw, "公鑰副本", "驗章用" if signing else "加密用", "good")
        body += _node(owner, 114, bw, who + " 的私鑰", "簽署用" if signing else "解密用", "dark")
        body += _arrow((4+bw, 63), (right, 63)) if signing else _arrow((right, 63), (4+bw, 63))
        body += _label(peer+bw/2, 141, "不拿對方私鑰", bw, "m", 14)
        return svg(w, 174, who + " 保留私鑰，只給對方公鑰副本", body)

    return _card("金鑰分配", "保密用<b>收件人</b>的金鑰對，簽章用<b>簽署人</b>的金鑰對",
                 "Alice 寄給 Bob。箭頭只表示公鑰副本交給誰。",
                 _pair(_pane(1, "保密用 Bob 的金鑰對", _responsive(lambda w: draw(w, False), True)),
                       _pane(2, "簽章用 Alice 的金鑰對", _responsive(lambda w: draw(w, True), True))),
                 "拿到公鑰還要核對憑證，確認公鑰確實屬於對方。",
                 ["sec/public key", "sec/private key", "sec/public-key encryption", "sec/decryption",
                  _SIGN, "sec/certificate", "sec/CA"])


def _scene(w, kind):
    """線路上方是原訊息，下面是攻擊者或事後的動作。"""
    right = w - 60
    cx = w / 2
    body = _node(4, 6, 56, "A", kind="dark", h=40) + _node(right, 6, 56, "B", h=40)
    if kind in ("竄改", "中間人"):
        if kind == "中間人":
            body += _node(cx-28, 6, 56, "E", kind="band", h=40)
            for a, b in ((60, cx-28), (cx+28, right)):
                for end in (a, b):
                    body += _arrow(((a+b)/2, 26), (end, 26))
            msg = "E 向兩端冒充對方"
        else:
            body += _node(cx-43, 6, 86, "E 攔截", kind="band", h=40)
            body += _arrow((60, 26), (cx-43, 26)) + _arrow((cx+43, 26), (right, 26), dash=True)
            msg = "原文被改，B 收到另一份內容"
    elif kind in ("癱瘓", "冒充"):
        if kind == "癱瘓":
            body += line([(60, 26), (cx-15, 26)], arrow=False)
            body += _label(cx, 26, "✗", 30)
        else:
            body += _label(cx, 26, "A 沒寄訊息", right-68, "m", 14)
        body += _node(cx-58, 68, 116, "E 大量請求" if kind == "癱瘓" else "E 自稱是 A", kind="band", h=38)
        body += _arrow((cx+58, 87), (right+28, 87), (right+28, 46), dash=True)
        return svg(w, 112, "A 未能連上 B" if kind == "癱瘓" else "E 冒充 A 聯絡 B", body)
    elif kind == "勒索":
        body += _arrow((60, 26), (right, 26))
        body += _node(cx-65, 68, 130, "E 鎖住 B 的檔案", kind="band", h=38)
        body += _arrow((cx+65, 87), (right+28, 87), (right+28, 46), dash=True)
        return svg(w, 112, "B 的檔案遭勒索軟體鎖住", body)
    elif kind == "否認":
        body += _arrow((60, 26), (right, 26))
        msg = "A 否認寄過，B 拿不出證據"
    else:
        body += _arrow((60, 26), (right, 26))
        body += _arrow((cx, 26), (cx, 68), dash=True)
        replay = kind == "重送"
        body += _node(cx-54, 68, 108, "E 再送原件" if replay else "E 偷看副本",
                      kind="hot" if replay else "band", h=38)
        if replay:
            body += _arrow((cx+54, 87), (right+28, 87), (right+28, 46), dash=True, hot=True)
        return svg(w, 112, "A 傳給 B，E " + kind, body)
    return svg(w, 112, msg, body + _node(4, 68, w-8, msg, kind="band", h=38))


def goals():
    cases = (("竊聽", "機密性"), ("竄改", "完整性"), ("癱瘓", "可用性"),
             ("冒充", "鑑別性"), ("否認", "不可否認性"))
    panes = [_pane(i, f"{action}破壞{goal}{'' if action == '否認' else '（被動）' if action == '竊聽' else '（主動）'}", _responsive(lambda w: _scene(w, action), True))
             for i, (action, goal) in enumerate(cases, 1)]
    return _card("安全目標", "訊息就算<b>沒被改過</b>，仍可能被偷看或冒用",
                 "A 是預定寄件人，B 是收件人，E 是攻擊者。各情境分開看。", _pair(*panes),
                 "CIA 的 A 指可用性，鑑別性另算。", [*_GOALS, "sec/CIA", "sec/passive attack", "sec/active attack"])


def attacks():
    cases = (("竊聽", "機密性", "加密，讓旁人讀不到內容。"),
             ("竄改", "完整性", "檢查 MAC 或數位簽章。"),
             ("中間人", "鑑別性", "驗證憑證，雙方互相驗明身分。"),
             ("重送", "鑑別性", "核對時間戳記，拒絕重複的一次性號碼。"),
             ("癱瘓", "可用性", "遇到 DDoS，限速、清洗流量並啟用備援。"),
             ("勒索", "可用性", "修補漏洞、採最小權限，保留離線備份。資料外洩也損及機密性。"))
    panes = [_pane(i, f"{action}危及{goal}", _responsive(lambda w: _scene(w, action), True), defense)
             for i, (action, goal, defense) in enumerate(cases, 1)]
    return _card("攻擊與防護", "六種攻擊危及不同安全目標，<b>只靠加密防不住全部</b>",
                 "A 連到服務 B，E 是攻擊者。虛線表示 E 的動作。", _pair(*panes),
                 "驗章通過也可能是舊訊息，時間戳記或一次性號碼也要納入驗證。",
                 [*_GOALS[:4], "sec/MAC", _SIGN, _MITM, _REPLAY, "sec/nonce", "sec/DDoS",
                  "sec/ransomware", "sec/least privilege=只授予完成工作所需的權限", "sec/certificate",
                  "!時間戳記=記錄訊息產生的時間，用來判斷是否過期"])


def attack_places():
    places = (
        ("使用者與帳號", (("釣魚", "教育訓練、多因子驗證"), ("猜密碼", "多因子驗證"), ("密碼庫外洩", "事先加鹽雜湊"))),
        ("網路線路", (("竊聽", "加密"), ("中間人", "驗證憑證"), ("重送", "一次性號碼、時間戳記"))),
        ("主機與程式", (("DDoS", "限速、流量清洗"), ("蠕蟲與勒索軟體", "修補、離線備份"), ("緩衝區溢位", "檢查長度"))))
    route = (("1 使用者", "登入帳號"), ("2 網路", "傳輸請求", "dark"), ("3 主機", "執行程式"))
    body = _responsive(lambda w: _flow(w, "從登入到執行程式", route))
    panes = ""
    for i, (name, pairs) in enumerate(places, 1):
        rows = ""
        for j, (action, defense) in enumerate(pairs):
            y = j * 98 + 4
            rows += box(4, y, 288, 86)
            rows += _label(148, y+17, action, 272)
            rows += _arrow((148, y+30), (148, y+46))
            rows += _node(12, y+46, 272, defense, kind="good", h=32)
        panes += _pane(i, name, svg(296, y+90, name + "的風險與防護", rows))
    return _card("防護位置", "從<b>登入到執行程式</b>，每一段都要設防",
                 "使用者透過網路登入遠端服務。", body + _three(panes),
                 "加鹽能降低密碼庫外洩後的風險，無法阻止使用者把密碼交給假網站。",
                 ["sec/phishing", "sec/MFA", "sec/salt=每筆密碼另配的隨機值", _HASH,
                  _MITM, "sec/certificate", "sec/CA", _REPLAY, "sec/nonce", "sec/DDoS", "sec/worm",
                  "sec/ransomware", "sec/buffer overflow"])


def integrity():
    cases = (
        ("雜湊", "算摘要", "沒有金鑰", "重算摘要", "比對內容", "E 也能重算", "✗ 外人能改寫內容、冒充寄件人，無法舉證。"),
        ("MAC", "算 MAC", "共享金鑰", "重算 MAC", "同一把金鑰", "E 沒有金鑰", "✓ 能擋外人，但收件人也能產生 MAC，無法向第三方舉證。"),
        ("數位簽章", "簽署", "自己的私鑰", "驗章", "寄件人公鑰", "E 沒有私鑰", "✓ 能擋外人，第三方也能驗證簽章。"))
    panes = ""
    for i, (name, send, left, receive, right, attacker, note) in enumerate(cases, 1):
        body = _node(4, 4, 112, send, left) + _node(180, 4, 112, receive, right)
        body += _arrow((116, 31), (180, 31))
        body += _arrow((148, 86), (148, 31), dash=True)
        body += _node(68, 86, 160, attacker, "想替換內容和附加值", "hot" if i == 1 else "band")
        panes += _pane(i, name, svg(296, 144, f"由左寄到右，{attacker}", body), note)
    return _card("完整性", "要判斷能不能舉證（不可否認性），先看<b>誰能產生附加值</b>",
                 "左邊寄出明文和附加值，右邊驗證。外人 E 沒有共享金鑰或寄件人的私鑰，三種方法都能察覺一般傳輸錯誤。",
                 _three(panes),
                 "三種方法都不隱藏內容。要防止偷看，還得加密。",
                 [_GOALS[1], _GOALS[4], "sec/plaintext", _HASH, "sec/digest", "sec/MAC", "sec/shared key",
                  _SIGN, "sec/private key", "sec/public key", "!附加值=跟訊息一起寄的檢查碼"])


def trust():
    def exchange(w):
        xs = (44, w/2, w-44)
        body = ""
        for x, name in zip(xs, ("Alice", "Mallory", "Bob")):
            body += _node(x-40, 4, 80, name, kind="dark", h=36)
            body += line([(x, 40), (x, 288)], dash=True, arrow=False)
        messages = ((0, 1, "gᵃ"), (1, 2, "換成 gᵐ"), (2, 1, "gᵇ"), (1, 0, "換成 gᵐ"),
                    (0, 1, "密文"), (1, 2, "重加密"))
        for i, (a, b, msg) in enumerate(messages):
            y = 74 + 40*i
            hot = i in (1, 3)
            body += _label((xs[a]+xs[b])/2, y-15, msg, abs(xs[a]-xs[b])-6, "c" if hot else "b", 14)
            body += _arrow((xs[a], y), (xs[b], y), hot=hot)
        return svg(w, 294, "未驗證身分，兩端各自與 Mallory 建立共享秘密", body)

    def certs(w):
        body = ""
        for i, (name, sub) in enumerate((("根 CA", "瀏覽器預先信任"), ("中繼 CA", "由根 CA 簽發憑證"),
                                          ("伺服器憑證", "網域名稱和伺服器公鑰"))):
            y = 4 + 115*i
            body += _node(4, y, w-8, name, sub, "good" if not i else "box")
            if i:
                body += _arrow((w/4, y-61), (w/4, y))
                body += _arrow((3*w/4, y), (3*w/4, y-61), dash=True)
                body += _label(w/4+24, y-31, "簽發", 36)
                body += _label(3*w/4-24, y-31, "驗章", 36)
        return svg(w, 294, "由根往下簽發，從伺服器憑證往上核對簽章", body)

    return _card("金鑰交換與憑證", "金鑰交換還要<b>驗明身分</b>，才知道另一端是誰",
                 "情境一的 DH 沒有身分驗證。g 是公開底數，a、m、b 依序是 Alice、Mallory、Bob 的祕密指數，省略 mod p。",
                 _pair(_pane(1, "中間人讓連線分成兩段", _responsive(exchange, True),
                             "Alice 算 (gᵐ)ᵃ＝gᵃᵐ，左段從 gᵃᵐ 衍生金鑰，右段從 gᵇᵐ 衍生。Mallory 兩把都有，能解密後再加密。"),
                       _pane(2, "憑證鏈往下簽發、往上驗證",
                             "<p>伺服器用私鑰簽署含 gᵇ 的交握內容。Alice 用已驗證的伺服器憑證內的公鑰驗章，Mallory 若換掉 gᵇ 就無法通過驗證。</p>"
                             + _responsive(certs, True),
                             "瀏覽器還要核對網域、有效期限，並驗證對方對交握內容的簽章。")),
                 "只收到一張有效憑證，還不能證明對方持有對應的私鑰。",
                 ["sec/DH", "sec/key exchange", _MITM, "sec/shared key", "sec/CA", "sec/certificate",
                  "sec/public key", "sec/private key", _SIGN, "!交握=雙方在連線開始時交換訊息、協商安全參數的過程"])


def overflow():
    capacity = 8

    def draw(w, after):
        bw = w - 92
        body = _node(4, 4, bw, "返回位址", "被覆寫" if after else "函式結束後跳回這裡",
                     "hot" if after else "box")
        body += _node(4, 66, bw, "canary", "檢查失敗，停止執行" if after else "返回前核對保護值",
                      "hot" if after else "good")
        for i in range(capacity):
            y = 128 + (capacity-1-i)*30
            body += _node(4, y, bw, f"buf[{i}]" + ("　已寫入" if after else ""), kind="band", h=27)
        bottom = 128 + capacity*30
        x = w-70
        body += _arrow((x, bottom-5), (x, 130))
        if after:
            body += _arrow((x, 126), (x, 10), dash=True, hot=True)
        for y, label in ((18, "高位址"), (bottom-16, "低位址")):
            body += _label(w-30, y, label, 52)
        return svg(w, bottom+2, "由低位址往高位址寫入" + ("，超出陣列" if after else ""), body)

    return _card("緩衝區溢位", "在這個堆疊裡，越界寫到返回位址前會先碰到 <b>canary</b>",
                 f"C 程式的 buf 有 {capacity} 格，從低位址連續往高位址寫，假設各區緊鄰，沒有空隙。",
                 _pair(_pane(1, "寫入前", _responsive(lambda w: draw(w, False), True)),
                       _pane(2, "字串長到覆寫返回位址", _responsive(lambda w: draw(w, True), True))),
                 "實際排列取決於編譯器和平台。canary 只能幫忙發現覆寫，寫入前仍要做邊界檢查。",
                 ["os/stack", "ds/array", "sec/buffer overflow", "sec/return address=函式結束後繼續執行的位置",
                  "sec/canary", "sec/bounds checking", "!buf|緩衝區=這裡用來放字串的陣列"])


def salt():
    password = "sunny88"
    accounts = {"amy": "7f3a", "ben": "c20e"}
    # 原稿只給示意前綴，沒有指定雜湊演算法。
    examples = {("7f3a", "sunny88"): "91c4…", ("c20e", "sunny88"): "5da0…"}

    def record(w, user, value):
        bw = (w-36)/2
        result = examples[value, password]
        body = _node(4, 4, bw, "密碼", password) + _node(w-4-bw, 4, bw, "隨機鹽值", value)
        for x in (4+bw/2, w-4-bw/2):
            body += _arrow((x, 58), (x, 86))
        body += _node(4, 86, w-8, f"H({value} ‖ {password})", kind="dark", h=40)
        body += _arrow((w/2, 126), (w/2, 152))
        body += _node(4, 152, w-8, f"{user} 存入的資料", f"鹽值 {value}　雜湊值 {result}", "hot")
        return svg(w, 212, f"{user} 的鹽值 {value}，雜湊前綴 {result}", body)

    panes = [_pane(i, user, _responsive(lambda w: record(w, user, value), True))
             for i, (user, value) in enumerate(accounts.items(), 1)]
    user = next(iter(accounts))
    value = accounts[user]
    login = ((f"{user} 登入", "輸入密碼"), ("取出鹽值", value), ("用原鹽值重算", examples[value, password]),
             ("比對雜湊值", "✓ 相同才通過", "good"))
    return _card("密碼儲存", "相同密碼加上<b>不同鹽值</b>，存下的雜湊值通常不同",
                 f"兩人都用 {password}，鹽值可公開。雜湊值是示意，只寫前幾碼。",
                 _pair(*panes) + '<div style="margin-top:1rem">'
                 + _pane(3, "登入時怎麼驗證", _responsive(lambda w: _flow(w, "amy 輸入正確密碼登入", login)))
                 + '</div>',
                 "每筆另取隨機鹽值，讓彩虹表難以重用。為了提高逐筆猜測的成本，還要用刻意算得慢的密碼雜湊。",
                 ["sec/salt=每筆密碼各自產生的隨機值", "!雜湊值=雜湊運算得到的固定長度結果", "!彩虹表=預先算好的對照表",
                  "!H|雜湊運算=這裡代表用鹽值和密碼計算儲存值", "!‖|串接=把左右兩段依序接起來"])


def ecb():
    plain = ("HELP", "WAIT") * 2
    independent = {"HELP": "9C41", "WAIT": "03EB"}
    # 保留教材的示意碼，以前一塊輸出和本塊明文選取下一個標籤。
    chained = {("IV", "HELP"): "5F20", ("5F20", "WAIT"): "B7D8",
               ("B7D8", "HELP"): "E16A", ("E16A", "WAIT"): "482C"}

    def blocks(w, cbc):
        gap = 24 if cbc else 8
        left = 34 if cbc else 4
        bw = (w-left-4-gap*(len(plain)-1))/len(plain)
        body = ""
        prev = "IV"
        for i, message in enumerate(plain):
            x = left+i*(bw+gap)
            cx = x+bw/2
            result = chained[prev, message] if cbc else independent[message]
            body += _label(cx, 14, f"第{i+1}塊", bw, "m", 14)
            body += _node(x, 32, bw, message, kind="box", h=36)
            if cbc:
                body += _arrow((cx, 68), (cx, 92))
                body += _node(x, 92, bw, "XOR", kind="band", h=34)
                if i == 0:
                    body += _label(12, 109, prev, 24, "b", 14) + _arrow((23, 109), (x, 109))
                else:
                    body += _arrow((x-gap, 224), (x-gap/2, 224), (x-gap/2, 109), (x, 109))
                body += _arrow((cx, 126), (cx, 150))
            else:
                body += _arrow((cx, 68), (cx, 92))
            y = 150 if cbc else 92
            body += _node(x, y, bw, "加密", kind="dark", h=32)
            body += _arrow((cx, y+32), (cx, y+56))
            kind = "hot" if not cbc and message == plain[0] else "box"
            body += _node(x, y+56, bw, result, kind=kind, h=36, size=14)
            prev = result
        return svg(w, y+98, "CBC 把前一塊密文送到下一次 XOR" if cbc else "ECB 每塊獨立加密", body)

    positions = "、".join(str(i) for i, block in enumerate(plain, 1) if block == plain[0])
    panes = _pane(1, "ECB 各塊獨立", _responsive(lambda w: blocks(w, False)),
                  f"第 {positions} 塊都是 {plain[0]}，密文也都是 {independent[plain[0]]}。")
    panes += _pane(2, "CBC 先做 XOR 再加密", _responsive(lambda w: blocks(w, True)),
                   "第一塊接隨機 IV，以後每一塊都接前一塊密文。")
    return _card("區塊加密", "明文區塊重複時，<b>ECB 的密文也會重複</b>",
                 f"同一把金鑰、{len(plain)} 塊等長明文。密文是示意代號，請由上往下讀。",
                 '<div class="stack">' + panes + '</div>',
                 "CBC 讓重複明文通常得到不同密文，但仍須另外驗證完整性。",
                 ["sec/block cipher", "sec/plaintext", "sec/ciphertext", "sec/key=加解密用的秘密值", "sec/ECB",
                  "sec/CBC", "co/XOR", "sec/IV", _GOALS[1]])


STEP = {"symmetric": symmetric, "public_key": public_key, "goals": goals, "attack_places": attack_places}
FIGURES = {
    "sec.crypto.publickey": public_keys, "sec.crypto.integrity": integrity, "sec.crypto.trust": trust,
    "sec.threat.implementation": overflow, "sec.basic.identity": salt, "sec.crypto.symmetric": ecb, "sec.threat.attacks": attacks,
}
CARD = {"sec.crypto.symmetric": (symmetric,), "sec.crypto.publickey": (public_key,)}
