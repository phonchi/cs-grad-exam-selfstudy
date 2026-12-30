"""離散、線代、機率、程式的概念圖。"""
from fractions import Fraction
from math import sqrt

from fig_base import figure, trace
from fx import box, by_width, line, svg, text, width


def _versions(draw):
    return by_width(*(draw(w) for w in (920, 600, 320)))


def _label(x, y, w, h, value, style="box", font="b t16"):
    size = 20 if "t20" in font else 16 if "t16" in font else 14
    assert width(str(value), size) + 10 <= w, value
    return box(x, y, w, h, style) + text(x + w/2, y + h/2 + size*.35, value, font)


def hasse():
    values = (1, 2, 3, 6)
    relation = {(a, b) for a in values for b in values if b % a == 0}
    strict = {(a, b) for a, b in relation if a != b}
    indirect = {(a, b) for a, b in strict
                if any((a, c) in strict and (c, b) in strict for c in values)}
    covers = strict - indirect
    low, left, right, high = values
    paths = "、".join(f"{low} → {c} → {high}" for c in values
                     if (low, c) in covers and (c, high) in covers)

    def draw(w, edges, arrows, caption):
        phone = w == 320
        table_w = w if phone else w*.45
        cell = (table_w-20)/5
        row = 30 if phone else 40
        body = text(table_w/2, 21, "關係表｜✓ 表示列的 a 整除欄的 b", "b")
        for i, a in enumerate(("a/b", *values)):
            for j, b in enumerate(("a/b", *values)):
                x, y = 10 + j*cell, 34 + i*row
                if not i or not j:
                    val, style, font = (a if not j else b), "dark", "w"
                elif (a, b) in relation:
                    val, style, font = "✓", "good" if (a, b) in edges else "band", "b"
                else:
                    val, style, font = "−", "ghost", "m"
                body += _label(x+2, y+2, cell-4, row-4, val, style, font)

        start = 0 if phone else table_w
        cx = (start+w)/2
        dx = min((w-start)/2 - 62, 130)
        cy = 330 if phone else 136
        pos = {low: (cx, cy+86), left: (cx-dx, cy),
               right: (cx+dx, cy), high: (cx, cy-86)}
        for a, b in sorted(edges):
            x, y = pos[a]
            u, v = pos[b]
            if a == b:
                side = -1 if a == left else 1
                pts = [(x+22*side, y+9), (x+51*side, y+9),
                       (x+51*side, y-9), (x+23*side, y-9)]
            elif (a, b) in indirect:
                pts = [(x, y-17), (u, v+17)]
            else:
                side = 1 if u > x else -1
                pts = [(x + 13*side, y-17), (u - 13*side, v+17)]
            body += line(pts, hot=(a, b) in indirect, dash=(a, b) not in covers, arrow=arrows)
        for n, (x, y) in pos.items():
            body += _label(x-22, y-16, 44, 32, n)
        body += text(cx, cy+133, caption, "b t16")
        return svg(w, cy+148, f"{caption}。由下往上讀，{paths}。", body)

    steps = [
        (f"先畫出全部 {len(relation)} 對關係。灰虛線是自環，紅虛線是 {low}→{high}。表中有框的勾對應目前畫出的線。",
         relation, True, f"完整關係共 {len(relation)} 條箭頭"),
        (f"每個數都整除自己。刪掉 {len(relation-strict)} 條繞回自己的線，還剩一條跨層的虛線。",
         strict, True, f"去掉自環，剩 {len(strict)} 條箭頭"),
        (f"{paths} 都走得通。依遞移性，可省略 {low} 直達 {high} 的線。",
         covers, True, f"只留 {len(covers)} 條覆蓋關係"),
        ("把方向約定為由下往上，就能省略箭頭。表裡的勾仍全部成立。",
         covers, False, "Hasse 圖｜沿線往上讀"),
    ]
    frames = [(desc, _versions(lambda w: draw(w, edges, arrows, caption)))
              for desc, edges, arrows, caption in steps]
    given = f'<p class="given">題目條件：在集合 {{{", ".join(map(str, values))}}} 上，以整除定義偏序。</p>'
    return figure("Hasse 圖只留<b>覆蓋關係</b>，沿線往上仍能讀出整除關係",
                  given + trace(frames),
                  f"{left} 和 {right} 之間沒有一路向上的路徑，兩者互不整除。",
                  ["dm/relation", "dm/divides=a 整除 b 表示 b 除以 a 沒有餘數", "dm/partial order",
                   "dm/reflexive=每個元素都和自己有關係", "dm/antisymmetric=若 a 整除 b 且 b 整除 a，則 a 和 b 相等",
                   "dm/transitive", "dm/Hasse diagram",
                   "!自環=從自己出發又回到自己的一條邊",
                   "!覆蓋關係=兩個不同元素有先後關係，且集合中沒有元素嚴格介於兩者之間"],
                  "離散數學・偏序")


def projection():
    a, b = (1, 1), (3, 1)

    def dot(u, v):
        return sum(x*y for x, y in zip(u, v))

    ab, aa = dot(a, b), dot(a, a)
    k = Fraction(ab, aa)
    p = tuple(k*x for x in a)
    e = tuple(x-y for x, y in zip(b, p))
    q = a
    difference = tuple(x-y for x, y in zip(b, q))
    short, other = dot(e, e), dot(difference, difference)

    def pair(v):
        return f"({v[0]}, {v[1]})".replace("-", "−")

    def draw(w):
        phone = w == 320
        plot = w if phone else w*.52
        unit = (plot-66)/4
        x0, y0 = 30, round(3*unit)+34

        def point(x, y):
            return x0 + x*unit, y0 - y*unit

        px, py = point(*p)
        bx, by = point(*b)
        qx, qy = point(*q)
        body = line([(10, y0), (plot-26, y0)]) + line([(x0, y0+14), (x0, 11)])
        body += text(plot-12, y0+5, "x") + text(14, 20, "y") + text(x0+14, y0+19, 0)
        body += line([point(-.2, -.2), point(3, 3)], arrow=False)
        body += text(bx, 22, "y = x", "b t16")
        body += line([point(0, 0), (px, py)]) + line([point(0, 0), (bx, by)])
        body += line([(qx, qy), (bx, by)], dash=True, arrow=False)
        body += line([(px, py), (bx, by)], hot=True)
        # 兩邊各沿著直線與殘差方向，直角記號不修圓。
        for end in [(px-10, py+10), (px+10, py+10)]:
            body += line([end, (px, py+20)], arrow=False)
        body += box(qx-4, qy-4, 8, 8, "dark", 4)
        body += text(qx-12, qy-9, "q", "b t16") + text(px-13, py-8, "p", "b t16")
        body += text(bx+14, by+5, "B", "b t16")
        body += text((px+bx)/2+13, (py+by)/2-5, "e", "c t20")
        body += text(qx+.85*unit, qy-10, f"長 {sqrt(other):g}", "m")
        x, y = (6, y0+36) if phone else (plot+8, (y0-204)/2)
        bw = w-x-6
        body += box(x, y, bw, 146, "band")
        for i, s in enumerate((f"係數＝AᵀB／AᵀA = {ab}/{aa} = {k}",
                               f"投影  p＝係數×A＝{k}A＝ {pair(p)}",
                               f"殘差  e = B − p = {pair(e)}",
                               f"內積  Aᵀe = {dot(a, e)}，所以 e 垂直於 A")):
            body += text(x+16, y+29+32*i, s, "b t16" if i == 1 else "", "start")
        body += text(x+bw/2, y+173, f"比較線上的另一點 q = {pair(q)}", "m")
        body += _label(x, y+186, bw, 42, f"距離  pB = √{short} < qB = {sqrt(other):g}", "hot", "c t16")
        return svg(w, max(y0+30, y+236), f"從 B 向直線作垂線，垂足 p 在 {pair(p)}，殘差長 √{short}。", body)

    given = f'<p class="given">題目條件：A 在這裡是一個向量。A = {pair(a)}ᵀ 是直線 y = x 的方向向量，B = {pair(b)}ᵀ。</p>'
    return figure("正交投影落在垂足，這時<b>殘差最短</b>", given + _versions(draw),
                  "把 q 換成直線上任一個異於 p 的點，依畢氏定理都有 qB² = pB² + pq²，所以 qB 一定更長。",
                  ["la/orthogonal projection=在指定直線或子空間上，找出離原向量最近的點",
                   "la/orthogonal", "la/inner product=這裡把對應座標相乘再加總", "la/transpose=把列和行對調，這裡用上標 ᵀ 表示",
                   "!A|方向向量=沿著直線的非零向量，這裡用 A 的倍數表示直線上的點",
                   "!p|垂足=從 B 向直線作垂線，兩線相交的點",
                   "!e|殘差=從投影點指向原向量終點的向量"],
                  "線性代數・正交投影")


def pointers():
    initial, new = 7, 9
    addr_p, addr_x = "0x1000", "0x2000"
    memory = {addr_p: addr_x, addr_x: initial}

    def snapshot(w, changed):
        value = memory[addr_x]
        cell = (w-68)/2
        target = w-cell-4
        body = ""
        for x, name, address, stored in ((4, "指標 p", addr_p, memory[addr_p]),
                                         (target, "x（別名 r）", addr_x, value)):
            hot = changed and x == target
            body += text(x+cell/2, 22, name, "b t16")
            body += _label(x, 35, cell, 54, stored, "hot" if hot else "box",
                           "c t20 mono" if hot else "b t20 mono")
            body += text(x+cell/2, 113, f"位址 {address}", "m")
        body += line([(4+cell, 62), (target-1, 62)])
        body += text(w/2, 51, "指向", "m")
        body += _label(4, 133, w-8, 40, f"讀取結果   *p、x、r 都是 {value}", "band", "b t16")
        return svg(w, 178, f"p 存著 {addr_x}，指向 x。x 和 r 都讀到 {value}。", body)

    given = (f'<p class="given">題目條件：C++ 宣告 <code>int x = {initial};</code> '
             '<code>int* p = &amp;x;</code> <code>int&amp; r = x;</code>。記憶體位址為示意，每格畫一個物件。</p>')
    panes = ""
    for i, title in enumerate(("寫入前", f"執行 *p = {new} 後"), 1):
        if i == 2:
            memory[memory[addr_p]] = new
        views = by_width(*(snapshot(w, i == 2) for w in (416, 272, 288)))
        panes += f'<div class="pane"><p><span class="no">{i}</span>{title}</p>{views}</div>'
    return figure(f"透過 *p 寫入後，<b>x 和 r 都讀到 {memory[addr_x]}</b>，p 存的位址不變",
                  given + f'<div class="grid two">{panes}</div>',
                  "宣告中的 <code>int&amp; r</code> 把 r 綁到 x。之後對 r 賦值也會改到 x，不能藉此改綁另一個物件。",
                  ["prog/pointer", "prog/address-of operator", "prog/dereference", "prog/reference",
                   "prog/object=這裡的 x 和 p 各自有儲存空間，r 是 x 的別名",
                   "!int|整數型別=這裡用來存放 x 的整數值", "!&x|記憶體位址=x 所在的位置，圖中用十六進位表示"],
                  "程式設計・指標與參考")


def bayes():
    prior, hit, false_hit = Fraction(1, 5), Fraction(4, 5), Fraction(1, 10)
    branches = (("A", prior, hit), ("Aᶜ", 1-prior, false_hit))
    first, second = (p*r for _, p, r in branches)
    total = first + second
    posterior = first/total

    def dec(p):
        return f"{float(p):.2f}"

    def draw(w):
        phone = w == 320
        left, middle, end = (62, 84, 116) if phone else (w*.21, w*.21, w*.34)
        gap = (w-8-left-middle-end)/2
        x1, x2, x3 = 4, 4+left+gap, w-end-4
        body = ""
        for x, span, name in ((x1, left, "先分組"), (x2, middle, "組內機率"), (x3, end, "沿路相乘")):
            body += text(x+span/2, 21, name, "b")
        step = 68 if phone else 54
        for i, (name, p, r) in enumerate(branches):
            cy = 37 + step*(2*i+1)
            body += box(x1, cy-30, left, 60, "dark")
            body += text(x1+left/2, cy-5, f"P({name})", "w") + text(x1+left/2, cy+19, f"＝{dec(p)}", "w t16")
            for j, (event, rate) in enumerate((("B", r), ("Bᶜ", 1-r))):
                y = cy + (j-.5)*step
                fork = x1+left+gap/2
                body += line([(x1+left, cy), (fork, cy), (fork, y), (x2-1, y)], dash=bool(j))
                body += line([(x2+middle, y), (x3-1, y)], dash=bool(j))
                style, font = ("box", "m") if j else ("good", "b")
                product = f"{dec(p)} × {dec(rate)}"
                h = step - 6
                body += box(x2, y-h/2, middle, h, style)
                body += text(x2+middle/2, y-3, f"P({event}|{name})", font)
                body += text(x2+middle/2, y+17, f"＝{dec(rate)}", font+" t16")
                body += box(x3, y-h/2, end, h, style)
                body += text(x3+end/2, y-13 if phone else y-3, f"P({name}∩{event})", font)
                if phone:
                    body += text(x3+end/2, y+5, product, font)
                    product = ""
                body += text(x3+end/2, y+24 if phone else y+17,
                             f"{product} = {dec(p*rate)}".strip(), font+" t16")

        y = 37 + 4*step
        body += text(w/2, y+26, f"實線相加：P(B) = {dec(first)} + {dec(second)} = {dec(total)}", "b")
        span = w-12
        split = span*float(posterior)
        body += _label(4, y+44, split, 44, f"A且B {dec(first)}", "hot", "c t16")
        body += _label(8+split, y+44, span-split, 44, f"Aᶜ且B {dec(second)}", "band", "b" if phone else "b t16")
        body += text(w/2, y+122, f"P(A|B) = {dec(first)}/{dec(total)} = {posterior}", "c t20")
        return svg(w, y+138, f"B 的兩條路分別佔 {dec(first)} 和 {dec(second)}，已知 B 時 A 的機率是 {posterior}。", body)

    given = (f'<p class="given">題目條件：P(A) = {dec(prior)}，P(B | A) = {dec(hit)}，'
             f'P(B | Aᶜ) = {dec(false_hit)}。上標 ᶜ 表示補事件。</p>')
    return figure(f"已知 B 發生，<b>A 發生的機率是 {posterior}</b>",
                  given + _versions(draw),
                  "P(B | A) 的分母只算 A，P(A | B) 的分母只算 B。看清楚直線右邊給的是哪個條件。",
                  ["prob/event", "prob/probability=事情發生的可能大小，介於 0 和 1", "prob/complement=某件事沒有發生，圖上用上標 ᶜ 表示", "prob/conditional probability=已經知道一件事發生後，另一件事的機率",
                   "prob/joint probability", "prob/law of total probability", "prob/Bayes' theorem"],
                  "機率・貝氏定理")


FIGURES = {"dm.set.relation": hasse, "la.ortho.ls": projection, "prog.memory.pointers": pointers, "prob.event.conditional": bayes}
