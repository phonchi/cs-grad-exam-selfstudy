"""Render a school page as a study guide ("攻略"): hero card, metro route, moves, boss, mines, exam flow.

Content format: reviews/schools/GUIDE_BRIEF.md. Statistics and evidence go to the collapsed appendix.
"""
from html import escape
import hashlib
import json
import re

from pacing import change_notice, pace_section
from school_claims import REFERENCE

TIERS = (("must", "必考"), ("often", "常考"), ("sometimes", "偶爾"))
TIER_NAME = dict(TIERS)
TIER_RANK = {key: i for i, (key, _) in enumerate(TIERS)}
LEGEND = "依收錄卷的出現多寡排練習順序，不是對未來出題的預測。"
SIMULATORS = {"pipeline": "管線模擬器", "cache": "快取模擬器", "paging": "分頁模擬器",
              "replacement": "頁面置換模擬器", "scheduler": "排程模擬器", "dijkstra": "最短路徑模擬器",
              "subnet": "子網路模擬器"}
ORDINALS = "一二三四五六七八九十"
FIELD = re.compile(r"^([^\s：:|｜]{1,4})[：:]\s*(.*)$")


BOSS_COLORS = (("#c0392b", "#7d1f15"), ("#4a7be0", "#22468f"), ("#1a6b4a", "#0d3d2a"), ("#8e44ad", "#512763"),
               ("#d35400", "#7f3200"), ("#16808a", "#0b4a50"), ("#b7950b", "#6e5906"), ("#a93263", "#621b39"))


def pixel_boss(seed):
    """依學校代號產生一隻左右對稱的像素 Boss（11×11），同一校每次都一樣。"""
    digest = hashlib.sha256(seed.encode()).digest()
    bits = iter(b >> k & 1 for b in digest * 2 for k in range(8))
    body, dark = BOSS_COLORS[digest[0] % len(BOSS_COLORS)]
    width, height, half = 11, 11, 6
    grid = [[None] * width for _ in range(height)]
    for y in range(height):
        for x in range(half):
            if 3 <= y <= 7 and x >= 2:          # 身體核心一定實心
                on = True
            elif y <= 1:                         # 角、耳朵：稀疏
                on = x in (1, 2, 3) and next(bits) and next(bits)
            elif y >= 9:                         # 腳
                on = x in (1, 2, 4) and next(bits)
            else:
                on = x >= 1 and (next(bits) or next(bits))
            if on:
                grid[y][x] = grid[y][width - 1 - x] = body
    for y in range(height):                      # 外框：與空格相鄰的格子加深
        for x in range(width):
            if grid[y][x] == body and any(
                    not (0 <= y + dy < height and 0 <= x + dx < width) or grid[y + dy][x + dx] is None
                    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                grid[y][x] = dark
    for x, color in ((3, "#ffffff"), (4, "#1a1a2e")):   # 眼睛
        grid[4][x] = grid[4][width - 1 - x] = color
    for x in range(4, 7):                                # 嘴巴
        grid[6][x] = "#1a1a2e"
    if digest[1] & 1:                                    # 一半的 Boss 有牙
        grid[7][4] = grid[7][6] = "#ffffff"
    rects = "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{c}"/>'
                    for y, row in enumerate(grid) for x, c in enumerate(row) if c)
    return (f'<svg class="pixel-boss" viewBox="-1 -1 13 13" role="img" aria-hidden="true" '
            f'shape-rendering="crispEdges">{rects}</svg>')


def radar_svg(items):
    """items: [(label, value 0~1)]，畫成雷達圖；只畫形狀，不標數字。"""
    import math
    n = len(items)
    cx, cy, r = 160, 150, 96
    def pt(i, k):
        a = -math.pi / 2 + 2 * math.pi * i / n
        return cx + r * k * math.cos(a), cy + r * k * math.sin(a)
    rings = "".join('<polygon class="radar-ring" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, k) for i in range(n))) + '"/>'
                    for k in (1 / 3, 2 / 3, 1))
    spokes = "".join(f'<line class="radar-spoke" x1="{cx}" y1="{cy}" x2="{pt(i, 1)[0]:.1f}" y2="{pt(i, 1)[1]:.1f}"/>' for i in range(n))
    shape = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, max(v, .06)) for i, (_, v) in enumerate(items)))
    dots = "".join(f'<circle class="radar-dot" cx="{pt(i, max(v, .06))[0]:.1f}" cy="{pt(i, max(v, .06))[1]:.1f}" r="4"/>'
                   for i, (_, v) in enumerate(items))
    labels = []
    for i, (label, _) in enumerate(items):
        x, y = pt(i, 1.2)
        anchor = "middle" if abs(x - cx) < 8 else ("start" if x > cx else "end")
        labels.append(f'<text class="radar-label" x="{x:.1f}" y="{y + 5:.1f}" text-anchor="{anchor}">{escape(label)}</text>')
    title = "、".join(label for label, _ in items)
    return (f'<svg class="radar" viewBox="0 0 320 300" role="img" aria-label="各科份量雷達圖：{escape(title)}">'
            f'{rings}{spokes}<polygon class="radar-shape" points="{shape}"/>{dots}{"".join(labels)}</svg>')


def tier(profile, topic, cfg):
    """三級標籤：只看考點的 hits/slots（GUIDE_BRIEF「三級標籤」）。"""
    data = profile["topics"].get(topic)
    if not data or not data["slots"]:
        return None
    rate, slots = data["hits"] / data["slots"], data["slots"]
    if rate >= 0.8 and slots >= cfg["sample_full"]:
        return "must"
    if rate >= 0.5 and slots >= cfg["sample_partial"]:
        return "often"
    if rate >= 0.3 and slots >= cfg["sample_partial"]:
        return "sometimes"
    return None


def chip(key):
    return f'<span class="tier-chip tier-{key}">{TIER_NAME[key]}</span>' if key else ""


class Guide:
    def __init__(self, root, school, profile, cfg, claims, topics, schools, public_text, markdown):
        self.school, self.profile, self.cfg, self.claims = school, profile, cfg, claims
        self.topics, self.schools, self.public_text, self.md = topics, schools, public_text, markdown
        self.used = []          # claim ids in page order, for the appendix
        selection = json.loads((root / "data/solutions/selection.json").read_text(encoding="utf-8"))
        self.reps = {item["id"]: item for item in selection}

    # ---- text helpers -------------------------------------------------
    def claims_in(self, text):
        found = REFERENCE.findall(text)
        for cid in found:
            if cid not in self.claims:
                raise ValueError(f"{self.school}: 找不到 claim {cid}")
            if cid not in self.used:
                self.used.append(cid)
        return found

    def inline(self, text):
        self.claims_in(text)
        html = self.md(self.public_text(REFERENCE.sub("", text).strip()))
        html = html.strip()
        if html.startswith("<p>") and html.endswith("</p>") and html.count("<p>") == 1:
            html = html[3:-4]
        return html

    def basis(self, text):
        found = list(dict.fromkeys(REFERENCE.findall(text)))
        if not found:
            return ""
        links = "".join(f'<a href="#ev-{cid}">{"查依據" if i == 0 else i + 1}</a>' for i, cid in enumerate(found))
        return f'<span class="basis-link">{links}</span>'

    def topic_name(self, topic):
        """短名：去掉括號裡的細目，攻略頁不需要分類全名。"""
        if topic not in self.topics:
            raise ValueError(f"{self.school}: 找不到考點 {topic}")
        name = self.topics[topic]["name"]
        short = re.split(r"[（(]", name, 1)[0].strip() or name
        return escape(short)

    def tier_of(self, topic):
        return tier(self.profile, topic, self.cfg)

    def practice(self, spec):
        links = []
        for item in filter(None, (s.strip() for s in re.split(r"[|｜]", spec or ""))):
            kind, _, target = item.partition(":")
            if kind == "q":
                rep = self.reps.get(target)
                if not rep:
                    raise ValueError(f"{self.school}: 找不到代表題 {target}")
                where = "本校" if rep["school"] == self.school else rep["school_name"]
                links.append(f'<a class="practice-link is-q" href="{rep["subject"]}.html#q-{target}">'
                             f'練這題 · {escape(where)} {rep["year"]}</a>')
            elif kind == "concept":
                links.append(f'<a class="practice-link" href="{self.topics[target]["subject"]}.html#{target}-concept">'
                             f'概念卡 · {self.topic_name(target)}</a>')
            elif kind == "topic":
                links.append(f'<a class="practice-link" href="{self.topics[target]["subject"]}.html#{target}">'
                             f'考點 · {self.topic_name(target)}</a>')
            elif kind == "sim":
                subject, _, anchor = target.partition("#")
                if anchor not in SIMULATORS:
                    raise ValueError(f"{self.school}: 未知的模擬器 {target}")
                links.append(f'<a class="practice-link" href="{subject}.html#{anchor}">{SIMULATORS[anchor]}</a>')
            else:
                raise ValueError(f"{self.school}: 無法辨識的練習連結 {item}")
        return f'<div class="practice-links">{"".join(links)}</div>' if links else ""

    @staticmethod
    def fields(block):
        """Parse `鍵：值` lines; a key with an empty value collects the following list items."""
        result, key, collecting = {}, None, False
        for line in block.splitlines():
            match = FIELD.match(line.strip())
            if match and not line.startswith((" ", "\t")):
                key, value = match[1], match[2].strip()
                result[key], collecting = value, not value
            elif key and collecting and line.strip():
                result[key] = (result[key] + "\n" + line).strip()
        return result

    @staticmethod
    def blocks(text):
        parts = re.split(r"^### ([^\n]+)\n", text, flags=re.M)
        return list(zip(parts[1::2], parts[2::2]))

    # ---- sections -----------------------------------------------------
    def overview(self, text, name, subjects, formats_profile):
        """認識學校：個性、各張卷、各科份量與題型手感（圖示不寫數字）。"""
        f = self.fields(text)
        tags = [t.strip() for t in re.split(r"[,，、]", f.get("標籤", "")) if t.strip()]
        latest = max((p["year"] for p in self.profile["papers"]), default=None)
        papers = [p for p in self.profile["papers"] if p["year"] == latest]
        cards = []
        for match in re.finditer(r"^- 卷[：:]\s*([^|｜\n]+?)\s*[|｜]\s*(.+)$", text, re.M):
            key = match[1].strip()
            paper = next((p for p in papers if key in p["name"]), None)
            if paper is None:
                raise ValueError(f"{self.school}: 最新學年找不到卷「{key}」")
            names = "、".join(escape(subjects[s]) for s in paper["subjects"])
            cards.append(f'<li class="paper-card"><strong>{escape(key)}</strong><span class="paper-subjects">{names}</span>'
                         f'<span>{self.inline(match[2])}</span></li>')
        lost = [m for m in self.profile.get("missing_papers", []) if m["year"] == latest]
        missing = "".join(f'<p class="paper-missing">{m["year"]} 的{"與".join(escape(subjects[s]) for s in m["subjects"])}卷，收錄卷未見。</p>'
                          for m in lost)
        share = {k: v for k, v in self.profile["subject_points_share"].items() if v >= 0.01}
        top = max(share.values(), default=1)
        ordered = sorted(share.items(), key=lambda kv: -kv[1])
        if len(ordered) >= 3:
            weight = radar_svg([(subjects[k], v / top) for k, v in ordered])
        else:
            weight = '<ul class="weight-bars">' + "".join(
                f'<li><span class="weight-name">{escape(subjects[k])}</span><span class="weight-track">'
                f'<span class="weight-fill" style="width:{v / top * 100:.1f}%"></span></span></li>' for k, v in ordered) + "</ul>"
        groups = (("選擇判斷", ("mc_single", "mc_multi", "tf")), ("填答簡答", ("fill", "short")),
                  ("手寫推導", ("calc", "proof", "code", "design")))
        feel = [(label, sum(formats_profile.get(k, {}).get("share", 0) for k in keys)) for label, keys in groups]
        segments = "".join(f'<span class="feel-seg feel-{i}" style="flex-grow:{v:.4f}">{label}</span>'
                           for i, (label, v) in enumerate(feel) if v >= 0.05)
        boss_name, _, boss_line = f.get("Boss", "").partition("｜")
        panel = (f'<div class="boss-panel"><div class="boss-sprite">{pixel_boss(self.school)}</div>'
                 f'<p class="boss-name"><span>BOSS</span>{escape(boss_name.strip() or name + "魔王")}</p>'
                 f'<div class="boss-hp" aria-hidden="true"><span>HP</span><i></i></div>'
                 + (f'<p class="boss-line">{self.inline(boss_line)}</p>' if boss_line.strip() else "")
                 + '</div>')
        return (f'<div class="guide-hero info-card" id="guide-hero"><div class="hero-top"><div class="hero-intro">'
                f'<p class="guide-kicker">{escape(name)}攻略 · 先認識對手</p>'
                f'<p class="guide-persona">{self.inline(f.get("個性", ""))}</p>'
                f'<div class="guide-tags">{"".join(f"<span>{escape(t)}</span>" for t in tags)}</div>'
                f'<figure class="guide-figure feel-figure"><figcaption>題型手感</figcaption><div class="feel-bar">{segments}</div></figure>'
                f'</div>{panel}</div>'
                + '<div class="hero-body">'
                + (f'<div><h2 class="guide-h">{latest} 學年的卷長這樣</h2><ul class="paper-cards">{"".join(cards)}</ul>{missing}</div>' if cards else "")
                + f'<div class="guide-visuals"><figure class="guide-figure radar-figure"><figcaption>各科份量</figcaption>{weight}'
                f'<p class="small muted">形狀越往外，這科在收錄卷裡的配分越重；細節在附錄。</p></figure></div></div>'
                f'{self.basis(text)}</div>')

    def analysis(self, text):
        """風格分析：出題風格條列、本校比別校更愛考的考點、近年變化。"""
        f = self.fields(text)
        bullets = []
        for m in re.finditer(r"^- (.+)$", text, re.M):
            head, sep, rest = m[1].partition("｜")
            body = (f'<strong class="style-head">{self.inline(head)}</strong>{self.inline(rest)}' if sep
                    else self.inline(m[1]))
            bullets.append(body + self.basis(m[0]))
        loves = []
        for item in self.profile["preferences"]["high"][:5]:
            topic = item["id"]
            loves.append(f'<a class="love-chip" href="{self.topics[topic]["subject"]}.html#{topic}">{self.topic_name(topic)}</a>')
        recent = f.get("近年")
        html = ""
        if bullets:
            html += '<ul class="style-points">' + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>"
        if loves:
            html += ('<div class="love-box"><p class="guide-h">跟別校比，這間特別愛考</p>'
                     f'<div class="love-chips">{"".join(loves)}</div></div>')
        if recent:
            html += f'<p class="recent-note"><span>近年變化</span>{self.inline(recent)}{self.basis(recent)}</p>'
        return html

    def plan(self, text):
        """攻略重點：先打三關、進考場、出發按鈕。"""
        f = self.fields(text)
        quests = []
        for match in re.finditer(r"^- (第.關)[：:]\s*([^|｜\n]+?)\s*[|｜]\s*(.+)$", text, re.M):
            topic = match[2].strip()
            quests.append(f'<li><span class="quest-no">{escape(match[1])}</span>'
                          f'<span class="quest-body"><strong>{self.topic_name(topic)}</strong>{chip(self.tier_of(topic))}'
                          f'<span class="quest-move">{self.inline(match[3])}</span></span></li>')
        if not quests:
            raise ValueError(f"{self.school}: 攻略卡缺少關卡")
        return (f'<div class="guide-plan info-card">'
                f'<p class="guide-h">先打這三關</p><ol class="guide-quests">{"".join(quests)}</ol>'
                f'<p class="guide-exam"><span>進考場</span>{self.inline(f.get("考場", ""))}</p>'
                f'<div class="guide-cta"><a class="btn btn-go" href="#route" data-guide-cta>出發，開始主線 ↓</a>'
                f'<span class="guide-progress-mini" data-guide-mini hidden></span></div>'
                f'<p class="guide-legend">{chip("must")}{chip("often")}{chip("sometimes")} {LEGEND}</p>'
                f'{self.basis(text)}</div>')

    def route(self, text):
        stops, cards = [], []
        for i, (title, block) in enumerate(self.blocks(text), 1):
            f = self.fields(block)
            topics = [t.strip() for t in re.split(r"[,，、]", f.get("考點", "")) if t.strip()]
            tiers = [self.tier_of(t) for t in topics]
            best = min((t for t in tiers if t), key=lambda k: TIER_RANK[k], default=None)
            short = escape(f.get("站名") or title)
            stops.append(f'<li class="metro-stop stop-{best or "none"}" data-stop="{i}">'
                         f'<a href="#stop-{i}"><span class="metro-dot" aria-hidden="true"></span>'
                         f'<span class="metro-name">{short}</span></a></li>')
            topic_line = "".join(f'<li>{self.topic_name(t)}{chip(k)}</li>' for t, k in zip(topics, tiers))
            key = f"{self.school}:{i}"
            cards.append(
                f'<article class="info-card stop-card" id="stop-{i}" data-stop="{i}">'
                f'<header><span class="stop-no">第 {i} 步</span><h3>{escape(title.strip())}</h3>'
                f'<span class="stop-stamp" aria-hidden="true">通關</span></header>'
                f'<ul class="stop-topics">{topic_line}</ul>'
                f'<p>{self.inline(f.get("說明", ""))}</p>'
                f'{self.practice(f.get("練習"))}'
                f'<label class="stop-check"><input type="checkbox" data-guide-key="{escape(key)}">'
                f'<span><strong>過關條件</strong>{self.inline(f.get("過關", ""))}</span></label>'
                f'{self.basis(block)}</article>')
        if not cards:
            raise ValueError(f"{self.school}: 捷運圖沒有站")
        self.claims_in(text)
        head = (f'<p class="metro-progress" aria-live="polite">已完成 <strong data-guide-count>0</strong>／{len(cards)} 步'
                '<span class="metro-tip">遮住解答、自己重寫一遍，符合過關條件才勾，點過連結不算喔。</span></p>')
        line = f'<div class="metro-scroll"><ol class="metro-line">{"".join(stops)}</ol></div>'
        return head + line + f'<div class="stop-cards">{"".join(cards)}</div>', len(cards)

    def moves(self, text):
        cards = []
        for title, block in self.blocks(text):
            f = self.fields(block)
            rows = "".join(f'<dt>{label}</dt><dd>{self.inline(f[label])}</dd>'
                           for label in ("看到", "出手", "交卷", "小心") if f.get(label))
            cards.append(f'<details class="move-card info-card"><summary><span class="move-badge">技能</span>'
                         f'{self.inline(title)}</summary><dl class="move-steps">{rows}</dl>'
                         f'{self.practice(f.get("練習"))}{self.basis(title + block)}</details>')
        return ('<p class="section-lead">看到這種題，照這幾步出手。點開技能看細節。</p>'
                f'<div class="move-grid">{"".join(cards)}</div>') if cards else ""

    def boss(self, text):
        cards = []
        for title, block in self.blocks(text):
            f = self.fields(block)
            steps = re.findall(r"^\s*\d+\.\s*(.+)$", f.get("拆法", ""), re.M)
            hint = (f'<details class="boss-hint"><summary>卡關了？翻開提示</summary><p>{self.inline(f["提示"])}</p></details>'
                    if f.get("提示") else "")
            challenge = self.practice(f.get("挑戰"))
            if not challenge:
                raise ValueError(f"{self.school}: Boss「{title}」沒有挑戰題")
            cards.append(f'<article class="boss-card"><p class="boss-label">BOSS</p><h3>{self.inline(title)}</h3>'
                         f'<p>{self.inline(f.get("外觀", ""))}</p>'
                         f'<ol class="boss-steps">{"".join(f"<li>{self.inline(s)}</li>" for s in steps)}</ol>'
                         f'{hint}{challenge}{self.basis(title + block)}</article>')
        return f'<div class="boss-grid">{"".join(cards)}</div>' if cards else ""

    def mines(self, text):
        cards = []
        for match in re.finditer(r"^- (.+?)\s*[|｜]\s*(.+)$", text, re.M):
            cards.append(f'<details class="mine-card"><summary><span class="mine-badge">機制</span>'
                         f'{self.inline(match[1])}</summary><p><strong>怎麼破</strong>{self.inline(match[2])}</p>'
                         f'{self.basis(match[0])}</details>')
        return ('<p class="section-lead">先看機制猜猜怎麼破，再點開看解法。</p>'
                f'<div class="mine-grid">{"".join(cards)}</div>') if cards else ""

    def flow(self, text):
        steps = []
        for match in re.finditer(r"^\d+\.\s*(.+?)\s*[|｜]\s*(.+)$", text, re.M):
            steps.append(f'<li><span class="flow-name">{self.inline(match[1])}</span>'
                         f'<p>{self.inline(match[2])}</p>{self.basis(match[0])}</li>')
        return f'<ol class="exam-flow">{"".join(steps)}</ol>' if steps else ""

    def together(self, text):
        if not text:
            return ""
        html = self.md(self.public_text(REFERENCE.sub("", text)))
        self.claims_in(text)
        return f'<div class="markdown together">{html}</div>{self.basis(text)}'

    def evidence_list(self, evidence):
        rows = []
        for cid in self.used:
            claim = self.claims[cid]
            summary, details = evidence(claim)
            rows.append(f'<li id="ev-{cid}"><p>{escape(self.public_text(claim["claim"]))}</p>'
                        f'<p class="small muted">{summary}</p>{details}</li>')
        return f'<ol class="evidence-list">{"".join(rows)}</ol>' if rows else ""


def guide_page(root, school, all_profile, content, claims, topics, schools, public_text, markdown,
               evidence, appendix_parts, subjects):
    """Return (body_html, toc, stop_count). appendix_parts: list of (title, html) statistics blocks."""
    profile = all_profile["schools"][school]
    g = Guide(root, school, profile, all_profile["params"], claims, topics, schools, public_text, markdown)
    hero = g.overview(content.get("認識學校", ""), schools[school], subjects, profile["formats"])
    analysis = g.analysis(content.get("風格分析", ""))
    plan = g.plan(content.get("攻略卡", ""))
    route, count = g.route(content.get("捷運圖", ""))
    entry = json.loads((root / "data/exam_schedule.json").read_text(encoding="utf-8"))["schools"][school]
    pace = pace_section(g, root, content.get("作答節奏", ""), profile, entry)
    blocks = [
        ("analysis", "出題風格分析", analysis),
        ("flow", "考場流程", g.flow(content.get("考場流程", ""))),
        ("pace", "作答節奏", pace),
        ("plan", "攻略重點", plan),
        ("route", "建議攻略順序", route),
        ("moves", "推薦技能", g.moves(content.get("招式", ""))),
        ("mines", "Boss 機制講解", g.mines(content.get("地雷", ""))),
        ("boss", "Boss 戰", g.boss(content.get("Boss", ""))),
        ("together", "一起練", g.together(content.get("一起練", ""))),
    ]
    stats = "".join(f'<h3>{title}</h3>{html}' for title, html in appendix_parts if html)
    appendix = (f'<section id="appendix"><details class="appendix"><summary>附錄：資料與佐證（給想查證的人）</summary>'
                f'<div class="appendix-body"><p class="small muted">{LEGEND}</p>'
                f'<h3>攻略依據</h3>{g.evidence_list(evidence)}{stats}</div></details></section>')
    body = change_notice(g, content.get("考科異動", "")) + hero + "".join(f'<section id="{key}"><h2>{title}</h2>{html}</section>' for key, title, html in blocks if html)
    toc = [(key, title) for key, title, html in blocks if html] + [("appendix", "資料與佐證")]
    return body + appendix, toc, count


def guide_card(root, school, name, all_profile, content, claims, topics, schools, public_text, markdown, subjects):
    """總覽頁的選校卡：Boss、個性第一句、標籤、各卷科目、第一關、進度與「還能補」。"""
    profile = all_profile["schools"][school]
    g = Guide(root, school, profile, all_profile["params"], claims, topics, schools, public_text, markdown)
    intro = g.fields(content.get("認識學校", ""))
    persona = REFERENCE.sub("", intro.get("個性", "")).strip()
    first = re.split(r"(?<=[。！？])", persona, 1)[0]
    tags = [t.strip() for t in re.split(r"[,，、]", intro.get("標籤", "")) if t.strip()]
    boss_name = intro.get("Boss", "").partition("｜")[0].strip() or f"{name}魔王"
    quest = re.search(r"^- 第一關[：:]\s*([^|｜\n]+?)\s*[|｜]", content.get("攻略卡", ""), re.M)
    stops = len(g.blocks(content.get("捷運圖", "")))
    ranked = sorted(profile["subject_points_share"].items(), key=lambda kv: -kv[1])
    share = [k for k, v in ranked if v >= 0.05]          # 主力科目
    minor = [k for k, v in ranked if 0.01 <= v < 0.05]   # 只占少量配分的科目
    entry = json.loads((root / "data/exam_schedule.json").read_text(encoding="utf-8"))["schools"][school]
    changed = ""
    if entry.get("subjects"):   # 116 考科與收錄卷不同：以簡章為準
        share, minor = entry["subjects"], [k for k in minor if k not in entry["subjects"]]
        changed = f'<p class="pick-change"><strong>116 考科有改</strong>：{"、".join(escape(subjects[s]) for s in share)}</p>'
    quest_html = ""
    if quest:
        topic = quest[1].strip()
        quest_html = (f'<p class="pick-quest"><span>第一關</span><strong>{g.topic_name(topic)}</strong>'
                      f'{chip(g.tier_of(topic))}</p>')
    return (f'<article class="info-card pick-card" id="{school}" data-school="{school}" data-stops="{stops}" '
            f'data-subjects="{" ".join(share)}" data-minor="{" ".join(minor)}">'
            f'<header class="pick-head"><div class="pick-sprite">{pixel_boss(school)}</div>'
            f'<div><h2>{escape(name)}</h2><p class="pick-boss"><span>BOSS</span>{escape(boss_name)}</p></div></header>'
            f'<p class="pick-persona">{g.inline(first)}</p>'
            f'<div class="guide-tags">{"".join(f"<span>{escape(t)}</span>" for t in tags)}</div>'
            f'<p class="pick-subjects">{"".join(f"<span>{escape(subjects[s])}</span>" for s in share)}'
            f'{"".join(f"<span class=minor>{escape(subjects[s])}</span>" for s in minor)}</p>'
            f'{changed}{quest_html}'
            f'<p class="pick-gap" data-pick-gap hidden></p>'
            f'<div class="pick-foot"><span class="pick-progress" data-pick-progress>還沒出發 · {stops} 步</span>'
            f'<a class="btn btn-go" href="school-{school}.html">看攻略 →</a></div></article>')
