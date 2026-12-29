"""Render the study guide and the reference list of a subject page.

Content: content/subjects/<subject>.md and data/references.json. The step cards reuse the school guide's markup,
so both kinds of page share one stylesheet and one vocabulary.
"""
from html import escape
import json
import re

from school_guide import Guide, TIER_RANK, chip
from overview_figures import MAPS, place, step_figure
from site_markup import web_url

BASIS = {"exam": "考試公告", "course": "課程用書"}
TIER_KEY = {"must": "must", "common": "often"}
DETAILS = ("先備", "讀到", "先跳過")


class SubjectGuide(Guide):
    def __init__(self, root, subject, topics, schools, public_text, markdown):
        selection = json.loads((root / "data/solutions/selection.json").read_text(encoding="utf-8"))
        self.subject, self.school, self.claims, self.used = subject, None, {}, []
        self.topics, self.schools, self.public_text, self.md = topics, schools, public_text, markdown
        self.reps = {item["id"]: item for item in selection}

    def tier_of(self, topic):
        return TIER_KEY.get(self.topics[topic]["tier"])

    def practice(self, spec):
        """概念卡連到卡片開頭，白話導讀才不會被跳過。"""
        return re.sub(r'(#[a-z_0-9.]+)-concept"', r'\1"', super().practice(spec))

    def pairs(self, text):
        return [(m[1], m[2]) for m in re.finditer(r"^- (.+?)\s*[|｜]\s*(.+)$", text, re.M)]

    def intro(self, text):
        f = self.fields(text)
        hurdles = "".join(f'<li><strong>{self.inline(head)}</strong><span>{self.inline(body)}</span></li>'
                          for head, body in self.pairs(text))
        ready = f'<p class="guide-ready"><strong>開始前先會這些</strong>{self.inline(f["先備"])}</p>' if f.get("先備") else ""
        return (f'<div class="info-card subject-intro"><p class="guide-persona">{self.inline(f["定位"])}</p>'
                f'<p>{self.inline(f.get("主線", ""))}</p>'
                f'<div class="guide-cta"><a class="btn btn-go" href="#route" data-guide-cta>從第 1 步開始 ↓</a></div>{ready}'
                + (f'<p class="guide-h">卡住的地方，這樣拆</p><ul class="hurdles">{hurdles}</ul>' if hurdles else "")
                + '</div>')

    def terms(self, spec):
        """「詞＝解釋 | 詞＝解釋」：步驟會用到的詞，先用一句話帶過。"""
        items = []
        for item in filter(None, (part.strip() for part in re.split(r"\s[|｜]\s", spec or ""))):
            word, sep, meaning = item.partition("＝")
            if not sep or not meaning.strip():
                raise ValueError(f"{self.subject}: 名詞缺解釋：{item}")
            items.append(f"<div><dt>{self.inline(word.strip())}</dt><dd>{self.inline(meaning.strip())}</dd></div>")
        if items and self.subject in MAPS:  # 有全貌圖的科目：圖上已有中英並列，名詞收合
            return (f'<details class="step-terms"><summary>這一步的 {len(items)} 個名詞（中英對照）</summary>'
                    f'<dl>{"".join(items)}</dl></details>')
        return f'<div class="step-terms"><strong>先認得這些詞</strong><dl>{"".join(items)}</dl></div>' if items else ""

    def detail(self, key, value):
        """有全貌圖的科目，「讀到」一句一條，不擠成一段。"""
        parts = [p for p in re.split(r"(?<=。)(?![^（]*）)", value) if p.strip()]
        if key != "讀到" or self.subject not in MAPS or len(parts) < 2:
            return self.inline(value)
        return "<ul>" + "".join(f"<li>{self.inline(p.strip().removesuffix('。'))}</li>" for p in parts) + "</ul>"

    def steps(self, text):
        stops, cards, codes = [], [], []
        for i, (title, block) in enumerate(self.blocks(text), 1):
            f = self.fields(block)
            code = f.get("代號", "")
            if not re.fullmatch(r"[a-z][a-z0-9-]*", code) or code in codes:
                raise ValueError(f"{self.subject}: 步驟「{title}」的代號缺漏或重複")
            codes.append(code)
            topics = [t.strip() for t in re.split(r"[,，、]", f.get("考點", "")) if t.strip()]
            for topic in topics:
                if topic not in self.topics or self.topics[topic]["subject"] != self.subject:
                    raise ValueError(f"{self.subject}: 步驟「{title}」的考點 {topic} 不屬於本科")
            if not f.get("過關"):
                raise ValueError(f"{self.subject}: 步驟「{title}」沒有過關條件")
            best = min(filter(None, map(self.tier_of, topics)), key=TIER_RANK.get, default="none")
            stops.append(f'<li class="metro-stop stop-{best}" data-step="{code}"><a href="#step-{code}">'
                         f'<span class="metro-dot" aria-hidden="true"></span>'
                         f'<span class="metro-name">{escape(f.get("站名") or title)}</span></a></li>')
            names = "".join(f'<li><a href="#{t}">{self.topic_name(t)}</a>{chip(self.tier_of(t))}</li>' for t in topics)
            rows = "".join(f'<dt>{key}</dt><dd>{self.detail(key, f[key])}</dd>' for key in DETAILS if f.get(key))
            figures = "".join(step_figure(name.strip()) for name in f.get("圖", "").split("、") if name.strip())
            cards.append(
                f'<article class="info-card stop-card" id="step-{code}" data-step="{code}">'
                f'<header><span class="stop-no">第 {i} 步</span><h3>{escape(title.strip())}</h3>'
                f'<span class="stop-stamp" aria-hidden="true">通關</span></header>'
                f'<ul class="stop-topics">{names}</ul>{place(self.subject, f.get("位置"))}'
                + (f'<div class="step-body{" many" if f["圖"].count("、") else ""}"><div class="step-figures">{figures}</div><div class="step-text">' if figures else "")
                + f'<p>{self.inline(f.get("說明", ""))}</p>'
                f'{self.terms(f.get("名詞"))}<dl class="step-details">{rows}</dl>{self.practice(f.get("練習"))}'
                f'<label class="stop-check"><input type="checkbox" data-step-key="{self.subject}:{code}">'
                f'<span><strong>過關條件</strong>{self.inline(f["過關"])}</span></label>'
                + ("</div></div>" if figures else "") + '</article>')
        self.step_names = {code: i for i, code in enumerate(codes, 1)}
        head = (f'<p class="metro-progress" aria-live="polite"><span>已完成 <strong data-guide-count>0</strong>／{len(cards)} 步</span>'
                '<span class="metro-tip">做到過關條件再打勾，看懂不算。進度只存在這台裝置的瀏覽器。</span></p>')
        return (head + f'<div class="metro-scroll"><ol class="metro-line">{"".join(stops)}</ol></div>'
                f'<div class="stop-cards{" with-map" if self.subject in MAPS else ""}">{"".join(cards)}</div>')

    def habits(self, text):
        rows = "".join(f'<li><strong>{self.inline(wrong)}</strong><span>{self.inline(right)}</span></li>'
                       for wrong, right in self.pairs(text))
        return f'<ul class="hurdles habits">{rows}</ul>' if rows else ""

    def step_links(self, codes):
        for code in codes:
            if code not in self.step_names:
                raise ValueError(f"{self.subject}: 參考資料指向不存在的步驟 {code}")
        return "、".join(f'<a href="#step-{code}">第 {self.step_names[code]} 步</a>' for code in codes)

    def references(self, data):
        def link(url, text):
            return f'<a href="{escape(web_url(url))}" target="_blank" rel="noopener noreferrer">{escape(text)}</a>'

        books = []
        for book in data["books"]:
            rows = "".join(f'<li>{self.step_links(c["steps"])}：{escape(c["text"])}</li>' for c in book.get("chapters", []))
            books.append(f'<article class="info-card ref-card"><h4>{escape(book["title"])}</h4>'
                         f'<p class="small muted">{escape(book["authors"])} · {escape(book["edition"])} · {link(book["source"], "書籍資料")}</p>'
                         f'<p>{escape(book["note"])}</p>' + (f'<ul>{rows}</ul>' if rows else "") + '</article>')
        rows = []
        for school, name in self.schools.items():
            record = data["schools"][school]
            cells = []
            for item in record.get("entries", []):
                where = " · ".join(filter(None, (item.get("course"), item.get("teacher"), item.get("term"))))
                how = f'<span class="small muted">（{escape(item["steps"])}）</span>' if item.get("steps") else ""
                cells.append(f'<li><span class="ref-basis ref-{item["basis"]}">{BASIS[item["basis"]]}</span> '
                             f'{escape(item["title"])}<br><span class="small muted">{escape(item["authors"])}'
                             f'{"，" + escape(item["edition"]) if item.get("edition") else ""} · {escape(where)} · '
                             f'{link(item["source"], "來源")}</span>{how}</li>')
            body = f'<ul class="ref-list">{"".join(cells)}</ul>' if cells else ""
            if record.get("note"):
                body += f'<p class="small muted">{escape(record["note"])}</p>'
            rows.append(f'<tr data-ref-school="{school}"><th scope="row">{escape(name)}</th><td>{body}</td></tr>')
        courses = "".join(
            f'<article class="info-card ref-card"><h4>{link(c["url"], c["title"])}</h4>'
            f'<p class="small muted">{escape(c["teacher"])} · {escape(c["org"])} · {escape(c["lang"])}'
            f'{" · " + escape(c["year"]) if c.get("year") else ""}</p><p>{escape(c["note"])}</p>'
            + (f'<p class="small">可搭配 {self.step_links(c["steps"])}</p>' if c.get("steps") else "") + '</article>'
            for c in data["courses"])
        return (f'<section id="references"><h2>參考書與課程</h2><h3>教科書怎麼搭配步驟讀</h3><div class="ref-grid">{"".join(books)}</div>'
                f'<h3>各校參考書</h3><p class="small muted">「考試公告」是碩士班招生公告列出的書；「課程用書」是該校課綱列的書，'
                f'不是考試指定範圍。查核日：{escape(data["checked"])}。</p>'
                f'<div class="table-scroll" tabindex="0" role="region" aria-label="各校參考書"><table class="cmp-table ref-table">'
                f'<thead><tr><th scope="col">學校</th><th scope="col">參考書與來源</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
                f'<h3>免費公開課程</h3><div class="ref-grid">{courses}</div></section>')


def subject_guide(root, subject, topics, schools, public_text, markdown, sections, ranking):
    """Return (guide_html, references_html, anchors); empty when the subject has no guide file yet."""
    path = root / f"content/subjects/{subject}.md"
    if not path.is_file():
        return "", "", []
    content = sections(path.read_text(encoding="utf-8"), 2)
    g = SubjectGuide(root, subject, topics, schools, public_text, markdown)
    route = g.steps(content["步驟"])
    habits = g.habits(content.get("讀法", ""))
    listed = (f'<details class="reading subject-guide"><summary>出現率清單：哪些考點最常考</summary>'
              f'<div class="markdown lazy-math">{ranking}</div></details>') if ranking else ""
    guide = (f'<section id="guide"><h2>本科攻略</h2>{g.intro(content["總覽"])}</section>'
             f'<section id="route"><h2>建議攻略順序</h2>{route}</section>'
             + (f'<section id="habits"><h2>常見的讀法錯誤</h2>{habits}</section>' if habits else "") + listed)
    references = json.loads((root / "data/references.json").read_text(encoding="utf-8")).get(subject)
    refs = g.references(references) if references else ""
    anchors = [("guide", "本科攻略"), ("route", "攻略順序")] + ([("habits", "讀法錯誤")] if habits else [])
    anchors += [("topics", "考點卡")] + [("simulators", "模擬器")]
    return guide, refs, anchors + ([("references", "參考書與課程")] if refs else [])
