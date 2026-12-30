"""暖色卡片：全站圖解與詳解 PDF 共用的外框、名詞列與筆畫。樣式在 fx.css。

一張圖由上到下：小標（可省）→ 一句話結論當標題 → 圖 → 提醒 → 這張圖的名詞。
名詞只寫「科目/縮寫」，內容由 content/glossary/<科目>.md 帶出，同一個定義只存一份。
同一張圖要配合寬度：wide（≥58rem）、mid（40–58rem，也是 PDF 用的版面）、narrow（手機），各自排版，不把大圖縮小。
"""
from functools import lru_cache
from html import escape
from itertools import count
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[2]
FX_CSS = (Path(__file__).parent / "fx.css").read_text(encoding="utf-8")
_ids = count(1)


# ---- 名詞 ----
@lru_cache(None)
def book(subject):
    from glossary import read_rows
    rows = read_rows(ROOT, subject)
    if not rows:
        raise ValueError(f"沒有 {subject} 的對照表")
    out = {}
    for row in rows:
        for word in (row["en"], *row["alts"], row["zh"]):
            out.setdefault(word, row)
    return out


def lookup(spec):
    """「os/PCB」→ (顯示的詞, 中文, 英文, 說明)。要換說法時寫「os/PCB=這張圖用的說法」。
    只有這張圖用的名字（變數、範例名）不進對照表，寫「!turn=說明」或「!turn|中文=說明」。"""
    spec, _, say = spec.strip().partition("=")
    if spec.startswith("!"):
        head, _, zh = spec[1:].partition("|")
        if not say.strip():
            raise ValueError(f"名詞「{head}」沒有說明")
        return head.strip(), zh.strip() or head.strip(), head.strip(), say.strip()
    subject, _, word = spec.partition("/")
    row = book(subject).get(word)
    if not row:
        raise ValueError(f"名詞不在 {subject} 對照表：{word}")
    note = say.strip() or re.split(r"[；。]", row["note"])[0]
    if not note or "$" in note:
        raise ValueError(f"{spec}：說明是空的或含數學式，請寫「{spec}=白話說明」")
    head = word if re.search(r"[A-Z]{2}|[_()\[\]]|[A-Z]/[A-Z]|[KMGT]iB", word) else row["zh"]   # 縮寫照寫，一般英文改顯示中文
    return head, row["zh"], row["en"], note


def terms(items):
    """items：["os/PCB", …] 或用逗號隔開的字串。"""
    items = [s for s in (items.split(",") if isinstance(items, str) else items) if s.strip()]
    if not items:
        return ""
    lines = ""
    for head, zh, en, note in map(lookup, items):
        names = (f"<b>{escape(zh)}</b>" if head != zh else "") + (f'<i lang="en">{escape(en)}</i>' if head != en else "")
        note = re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(note, quote=False))
        lines += f"<div><dt>{escape(head)}</dt><dd>{names}<span>{note}</span></dd></div>"
    return f'<div class="terms"><p>這張圖的名詞</p><dl>{lines}</dl></div>'


def card(title, body, tip="", names=(), eyebrow="", tips=None, cls="concept-figure"):
    """參數順序：標題（一句話結論）、圖、提醒、名詞、小標。title、tip、body 是 HTML。tips：{代號: 點了那一格要顯示的話}，"_" 是預設文字；看懂圖不能靠點擊。"""
    detail = ""
    if tips:
        tips = dict(tips)
        detail = (f'<p class="detail" role="status" hidden>{tips.pop("_", "")}</p>'
                  f'<script type="application/json" class="tips">{json.dumps(tips, ensure_ascii=False)}</script>')
    return (f'<figure class="{cls} fx">' + (f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else "") + f"<h5>{title}</h5>{body}{detail}"
            + (f'<figcaption class="tip">{tip}</figcaption>' if tip else "") + terms(names) + "</figure>")


def by_width(wide, mid, narrow):
    return f'<div class="wide">{wide}</div><div class="mid">{mid}</div><div class="narrow">{narrow}</div>'


# ---- 筆畫：座標自己算，字級 13 以上 ----
def text(x, y, value, cls="", anchor="middle"):
    return f'<text class="{cls}" x="{x:g}" y="{y:g}" text-anchor="{anchor}">{escape(str(value))}</text>'


def box(x, y, w, h, cls="box", rx=7):
    """cls：box 白底、dark 深色、hot 重點、band 底帶、ghost 空格、p1 p2 p3 三種行程色。"""
    return f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"/>'


def hatch(x, y, w, h, rx=4):
    """斜線格：在等、停住。"""
    return f'<rect fill="url(#§w)" stroke="#8a867b" stroke-width="1.2" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"/>'


def width(value, size=14):
    return size * sum(1 if ord(c) > 255 else .58 for c in value)


def path(points, radius=9):
    """直角折線，轉彎處修圓。"""
    d = f"M{points[0][0]:g} {points[0][1]:g}"
    sign = lambda a, b: (b > a) - (b < a)
    for (a, b), (c, e), (f, g) in zip(points, points[1:], points[2:]):
        d += f"L{c - sign(a, c) * radius:g} {e - sign(b, e) * radius:g}Q{c:g} {e:g} {c + sign(c, f) * radius:g} {e + sign(e, g) * radius:g}"
    return d + f"L{points[-1][0]:g} {points[-1][1]:g}"


def line(points, hot=False, dash=False, arrow=True):
    """hot：這張圖要看的重點，一張圖只給一種關係。"""
    return (f'<path class="e{" hotln" if hot else ""}{" dash" if dash else ""}" d="{path(points)}"'
            + (f' marker-end="url(#§{"h" if hot else "n"})"' if arrow else "") + "/>")


def svg(w, h, label, body, role="img"):
    uid = f"fx{next(_ids)}"
    heads = "".join(f'<marker id="{uid}-{k}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="{z}" markerHeight="{z}" orient="auto">'
                    f'<path class="ah {c}" d="M0 0 8 4 0 8z"/></marker>' for k, c, z in (("n", "", 5.5), ("h", "hot2", 3.6)) if f"§{k}" in body)
    if "§w" in body:
        heads += (f'<pattern id="{uid}-w" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                  '<rect width="7" height="7" fill="#fff"/><path d="M0 0V7" stroke="#a9a498" stroke-width="2"/></pattern>')
    name = f'role="{role}" aria-label="{escape(label)}"' if label else 'aria-hidden="true"'
    return (f'<svg class="fxs" viewBox="0 0 {w:g} {h:g}" {name}>' + (f"<defs>{heads}</defs>" if heads else "") + body.replace("§", uid + "-") + "</svg>")


def group(keys, body, pick="", label=""):
    """keys：這格屬於哪些代號（空白隔開）。pick：點它時聚焦哪個代號。"""
    focus = f' data-pick="{pick}" tabindex="0" role="button" aria-label="{escape(label or pick)}"' if pick else ""
    return f'<g data-k="{keys}"{focus}>{body}</g>'


def legend(items, after=False):
    """items：[(小圖 SVG, 文字)]"""
    return f'<ul class="key{" after" if after else ""}">' + "".join(f"<li>{a}<span>{b}</span></li>" for a, b in items) + "</ul>"


KEY_HOT = lambda: svg(34, 12, "", line([(0, 6), (33, 6)], True))
KEY_LINE = lambda: svg(34, 12, "", line([(0, 6), (33, 6)]))
KEY_DASH = lambda: svg(34, 12, "", line([(0, 6), (33, 6)], False, True))
KEY_WAIT = lambda: svg(34, 18, "", hatch(1, 1, 32, 16))
KEY_DARK = lambda: svg(34, 18, "", box(1, 1, 32, 16, "dark", 4))
