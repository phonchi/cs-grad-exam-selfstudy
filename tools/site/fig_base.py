"""各科圖共用的外框、逐步播放、排版小工具。樣式在 concept_visuals.css 與 fx.css。"""
from html import escape
from math import atan2, degrees, hypot

from fx import card

WIDTH, HEIGHT = 360, 180


def figure(title, body, caption="", names=(), eyebrow=""):
    """title 寫這張圖的結論；names 是圖下的名詞列，見 fx.lookup。"""
    return card(title, body, caption, names, eyebrow)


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
                '<button type="button" class="btn" data-trace-reset>重設</button>'
                f'<ol class="trace-dots" aria-hidden="true">{"<li></li>" * len(frames)}</ol></div>'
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


def grid(headers, rows):
    heading = "".join(f'<th scope="col">{label}</th>' for label in headers)
    body = "".join(f'<tr><th scope="row">{key}</th>' + "".join(f'<td>{value}</td>' for value in values) + "</tr>"
                   for key, *values in rows)
    return f'<table class="concept-grid"><thead><tr>{heading}</tr></thead><tbody>{body}</tbody></table>'


# ---- 時序與清單 ----
def plain_svg(label, width, height, body):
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
    return plain_svg(label, width, height, "".join(body) + "".join(notes)).replace("{marker}", name)


def stack(rows):
    return '<ol class="concept-stack">' + "".join(
        f'<li class="{style}"><strong>{escape(title)}</strong><span>{escape(text)}</span></li>' for title, text, style in rows) + "</ol>"


def chain(items):
    return '<ol class="concept-chain">' + "".join(
        f'<li><strong>{escape(title)}</strong><span>{escape(text)}</span></li>' for title, text in items) + "</ol>"


# ---- 流程圖筆畫（類別 ov-*）----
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
