#!/usr/bin/env python3
"""Build the standalone pages for the graduate entrance exam study site."""

from collections import defaultdict
from datetime import date
from html import escape
import json
import os
import re
from pathlib import Path
from string import Template
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "site"))
from site_markup import SEARCH_DOWN, SEARCH_DOWN_NOTE, front_matter, markdown, needs_search, paper_links, solution_sections, web_url
from concept_visuals import render_visual
from overview_figures import subject_map
from hw_figures import HW_CSS
from figure_blocks import FIG_CSS, with_figures
from school_pages import read_claims, read_content, school_page
from school_guide import guide_card, pixel_boss
from subject_guide import subject_guide
from abbr import link_terms
from glossary import exam_english, glossary_section
from exam_matrix import matrix
from pacing import all_schools_table


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "tools/site"
TMP = ROOT / "work/v2/sol" / f"build-{os.getpid()}"  # 每個建置程序各用一個暫存夾，平行建置不會互踩
SUBJECT_SHORT = {
    "ds": "資結", "algo": "演算法", "co": "計組", "os": "作業系統", "dm": "離散", "la": "線代",
    "prog": "程式", "net": "網路", "sec": "資安", "prob": "機率",
}
EXTRA = {"prog", "net", "sec", "prob"}
TIER = {"must": "必考", "common": "常考", "rare": "較少"}
FORMATS = {
    "mc_single": "單選", "mc_multi": "多選", "tf": "是非", "short": "簡答", "calc": "計算",
    "proof": "證明", "code": "程式", "design": "設計", "fill": "填充",
}
SIMULATORS = {
    "co": (("pipeline", "管線危障時序"), ("cache", "快取命中")),
    "os": (("paging", "分頁位址轉換與有效存取時間"), ("scheduler", "行程排程"), ("replacement", "頁面置換")),
    "algo": (("dijkstra", "Dijkstra 逐步"),),
    "net": (("subnet", "子網切割"),),
}

PUBLIC_TERMS = {
    "未命中": "失誤",
    "直接對映": "直接映射",
    "以主標出現": "出題",
    "標註": "標出",
    "監聽式一致性協定": "監聽式快取同調協定",
    "一致性狀態位元": "快取同調狀態位元",
    "循序一致性": "循序一致模型（sequential consistency）",
    "當機一致性": "當機後資料完整性",
    "檔案系統一致性": "檔案系統的更新可見性",
    "檔案一致性": "檔案更新可見性",
    "恢復一致性": "恢復檔案系統的正確狀態",
    "記憶體一致性": "記憶體存取順序（memory consistency）",
    "快取一致性": "快取同調",
    "一致性": "同步",
}


def public_text(text):
    for original, visible in PUBLIC_TERMS.items():
        text = text.replace(original, visible)
    return text


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def asset(name):
    return (SITE / name).read_text(encoding="utf-8")


def load(name):
    return json.loads(read(name))


def embedded(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def pct(value):
    return "—" if value is None else f"{value * 100:.0f}%"


def years_text(bounds):
    first, last = bounds
    return f"{first}–{last}" if first != last else str(first)


def table(label, header, rows, classes=""):
    return (
        f'<div class="table-scroll" tabindex="0" role="region" aria-label="{escape(label)}">'
        f'<table class="cmp-table {classes}"><thead><tr>'
        + "".join(f'<th scope="col">{item}</th>' for item in header)
        + '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>'
    )


def row(title, cells, attributes=""):
    return f'<tr{attributes}><th scope="row">{title}</th>' + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>"


def school_heat(count, value, empty="—"):
    if value is None:
        return f'<span class="heat empty">{empty}</span>'
    return (
        f'<span class="heat" data-level="{min(5, int(value * 5 + .5))}" '
        f'title="{pct(value)}">{count}</span>'
    )


def solution_card(item):
    return f'''
<article class="exercise" id="q-{item['id']}" data-solution-id="{item['id']}">
  <h4>{escape(item['title'])}</h4>
  <p class="provenance">{escape(item['credit'])} · {item['source']}</p>
  <div class="markdown exercise-question">{item['question']}</div>
  <details class="solution">
    <summary><span class="expand-label">展開詳解</span><span class="collapse-label">收合詳解</span></summary>
    <div class="markdown lazy-math">{item['solution']}</div>
  </details>
  <div class="review-actions" data-review-id="{item['id']}"></div>
</article>'''


def build_solutions(selection, papers):
    solutions = []
    for entry in selection:
        metadata, sections = solution_sections(read(f"data/solutions/{entry['subject']}/{entry['id']}.md"))
        if metadata.get("id") != entry["id"] or metadata.get("topic") != entry["topic"]:
            raise ValueError(f"詳解與選題索引不符：{entry['id']}")
        paper = papers[entry["paper_id"]]
        points = "配分未標示" if entry["points"] is None else f"{entry['points']:g} 分"
        solutions.append({
            "id": entry["id"], "subject": entry["subject"], "topic": entry["topic"], "title": public_text(entry["topic_name"]),
            "credit": f"{entry['school_name']} {entry['year']} 學年 · 題號 {entry['qno']} · {points}",
            "school": entry["school"], "source": paper_links(paper),
            "question": markdown(public_text(sections["題目"]), heading_shift=2),
            "solution": "".join(
                f"<h4>{name}</h4>" + with_figures(public_text(sections[name]), lambda text: markdown(text, heading_shift=2)) for name in ("解答", "答案", "常見錯誤")
            ),
        })
    return solutions


def sections(text, level):
    parts = re.split(rf"^{'#' * level} ([^\n]+)\n", text, flags=re.M)
    return {title.strip(): body.strip() for title, body in zip(parts[1::2], parts[2::2])}


def direction_data():
    _, direction = front_matter(public_text(read("content/direction.md")))
    return {title.split("、", 1)[0]: body for title, body in sections(direction, 2).items()}


def ranking_data(topic):
    return {
        "id": topic["id"], "name": public_text(topic["name"]), "subject": topic["subject"],
        "tier": topic["tier"], "rate": topic["appear_rate"], "points": topic["points_share"],
        "counts": {school: [counts["hits"], counts["slots"]] for school, counts in topic["by_school"].items()},
    }


def exam_timeline(schools, schedule):
    by_day = defaultdict(list)
    for school, entry in schedule.items():
        exam = date.fromisoformat(entry["date"])
        url = web_url(entry["source"])
        if not url:
            raise ValueError(f"{school} 筆試缺少簡章或節次連結")
        name = escape(schools[school])
        label = escape(entry.get("source_label", "筆試時程"))
        by_day[exam].append(f'<span class="exam-school"><a class="exam-boss" href="school-{school}.html" '
                            f'aria-label="{name}攻略">{pixel_boss(school)}</a>'
                            f'<a href="{escape(url)}" data-exam-school="{school}" '
                            f'aria-label="{name}{label}">{name}</a></span>')

    dates = sorted(by_day)
    first, last = dates[0], dates[-1]
    gap, before_gap = max((((b - a).days, a) for a, b in zip(dates, dates[1:])), default=(0, first))
    if gap >= 7:
        left = (before_gap - first).days + 1
        right = (last - before_gap).days - gap + 1
        columns = f"repeat({left}, minmax(0, 1fr)) minmax(3.35rem, 1.45fr) repeat({right}, minmax(0, 1fr))"
    else:
        columns = f"repeat({(last - first).days + 1}, minmax(0, 1fr))"

    steps = []
    for exam in dates:
        column = (exam - first).days + 1
        if gap >= 7 and exam > before_gap:
            column -= gap - 2
        weekday = "一二三四五六日"[exam.weekday()]
        classes = 'exam-event exam-first' if exam == first else 'exam-event'
        steps.append(f'<li class="{classes}" style="--exam-column:{column}">'
                     f'<time datetime="{exam.isoformat()}">{exam.month}/{exam.day}<small>（{weekday}）</small></time>'
                     f'<span class="exam-dot" aria-hidden="true"></span>'
                     f'<div class="exam-schools">{"".join(by_day[exam])}</div></li>')
        if gap >= 7 and exam == before_gap:
            steps.append(f'<li class="exam-gap" style="--exam-column:{column + 1}"><span>相隔 {gap} 天</span></li>')
    return f'<ol class="exam-track" style="--exam-columns:{columns}">{"".join(steps)}</ol>', first


def home_page(direction, schools, topics, params, bosses=None):
    admissions = load("data/exam_schedule.json")
    school_exams = admissions["schools"]
    if school_exams.keys() != schools.keys():
        raise ValueError("筆試行程與網站校別不符")
    timeline, first_exam = exam_timeline(schools, school_exams)
    first_schools = "、".join(escape(schools[school]) for school, row in school_exams.items()
                            if row["date"] == first_exam.isoformat())
    first_weekday = "一二三四五六日"[first_exam.weekday()]
    bosses = bosses or {}
    ordered = sorted(school_exams, key=lambda s: (school_exams[s]["date"], s))
    boss_cards = "".join(
        f'<li><a class="boss-pick" href="school-{s}.html" data-boss-school="{s}">'
        f'<span class="boss-pick-sprite">{pixel_boss(s)}</span>'
        f'<span class="boss-pick-school">{escape(schools[s])}</span>'
        f'<span class="boss-pick-name">{escape(bosses.get(s, schools[s] + "魔王"))}</span>'
        f'<span class="boss-pick-date">{int(school_exams[s]["date"][5:7])}/{int(school_exams[s]["date"][8:10])} 開戰</span>'
        f'<span class="boss-pick-progress" data-boss-progress></span></a></li>' for s in ordered)
    return f'''
<section id="sprint" aria-label="衝刺面板">
  <div class="sprint-grid">
    <div class="sprint-today">
      <p id="countdown-label" class="countdown-label">距本站首場筆試</p>
      <div class="countdown"><strong id="days-left">—</strong><span>天</span></div>
      <p class="countdown-date"><time datetime="{first_exam.isoformat()}">{first_exam.year}/{first_exam.month}/{first_exam.day}（{first_weekday}）</time> · {first_schools}</p>
    </div>
    <div class="exam-card info-card" id="exam-timeline">
      <h2>{admissions['academic_year']} 學年度筆試時間軸</h2>
      <p class="exam-subtitle">本站 {len(schools)} 校資工碩士班一般生主要組別</p>
      {timeline}
      <span id="exam-target-label" hidden>已選為我的學校</span>
      <p class="exam-note">點校名查看筆試時程。場次異動以各校公告為準。</p>
    </div>
  </div>
  <div class="sprint-recommendations">
    <div class="section-head">
      <h2>今天先做的 3 個考點</h2>
      <div class="controls-bar sprint-actions">
        <a class="btn btn-step" id="redo-wrong" href="quiz.html?mode=wrong">重做錯題（0）</a>
        <a class="btn" id="resume-study" href="quiz.html">繼續上次</a>
      </div>
    </div>
    <ol id="today-topics" class="today-topics"></ol>
  </div>
</section>
<section id="bosses" aria-label="選你的 Boss">
  <div class="section-head"><h2>選你的 Boss</h2><a class="btn" href="schools.html">選校導覽 →</a></div>
  <p class="muted">每間學校是一隻 Boss，依筆試日期排。點進去看它的出題個性、建議攻略順序和第一關。</p>
  <ol class="boss-strip">{boss_cards}</ol>
</section>
<section id="top-topics">
  <h2>前 20 大必考考點</h2>
  <p class="muted">所選學校最常出現的考點，依科目分組；點卡片直接進考點。</p>
  <p id="top-empty" hidden>所選學校目前沒有達到必考門檻的考點。</p>
  <div id="top-cards" class="top-cards"></div>
</section>
<section id="direction" aria-label="準備方向">
  <details class="reading"><summary>近五年趨勢</summary>
    <div class="markdown lazy-math">{markdown(direction["二"])}</div>
  </details>
  <details class="reading"><summary>常被忽略但近年有考的考點</summary>
    <div class="markdown lazy-math">{markdown(direction["五"])}</div>
  </details>
</section>
<section id="top-data"><details class="appendix"><summary>附錄：前 20 大必考考點數據（給想查證的人）</summary><div class="appendix-body">
  <p class="muted">出現率是所選學校有考該考點的考次比例。達 {pct(params['tier_must'])} 列入必考。</p>
  {table("前 20 大必考考點", ["考點", "科目", "出現率", "配分占比"], [], "top-table")}
</div></details></section>''', {
        "topics": [ranking_data(t) for t in topics], "mustRate": params["tier_must"],
        "deadline": first_exam.isoformat(),
    }


def question_index(papers):
    """Group every in-scope question by its first topic, keeping URLs once per paper."""
    index = defaultdict(list)
    for path in sorted((ROOT / "data/questions").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            question = json.loads(line)
            if question["scope"] != "in":
                continue
            paper = papers[question["paper_id"]]
            index[question["topics"][0]].append([
                paper["paper_id"], question["qno"], FORMATS.get(question["format"], question["format"]),
                "不公開卷，只列考點" if paper["school"] == "nycu" or paper.get("public") is False else public_text(question["summary"]), question["points"],
            ])
    for entries in index.values():
        entries.sort(key=lambda entry: -papers[entry[0]]["year"])
    return index


def term_list(topic_id, text):
    """概念卡的名詞解釋：每行「- 詞＝解釋」。"""
    rows = []
    for line in filter(None, map(str.strip, text.splitlines())):
        word, sep, meaning = line.removeprefix("- ").partition("＝")
        if not sep or not meaning.strip():
            raise ValueError(f"{topic_id}: 名詞缺解釋：{line}")
        inline = [re.sub(r"^<p>|</p>$", "", markdown(part.strip()).strip()) for part in (word, meaning)]
        rows.append(f"<div><dt>{inline[0]}</dt><dd>{inline[1]}</dd></div>")
    return (f'<details class="card-terms" open><summary>名詞解釋（{len(rows)}）</summary>'
            f'<dl class="markdown">{"".join(rows)}</dl></details>')


def card_tabs(topic_id, concept, practice):
    history = '<div class="history-index"><p class="muted">開啟考點後即可瀏覽歷年題目。</p></div>'
    if not concept:
        return '<h4>歷年怎麼考</h4>' + history
    labels = {
        "quick": ("速查", ("考前速查", "易混淆")),
        "concept": ("概念", ("核心觀念", "必背公式與結論")),
        "history": ("歷年怎麼考", ()),
    }
    if practice:
        labels["practice"] = ("代表題", ())
    if concept.get("白話導讀"):  # 有導讀的卡先看概念，速查留到複習
        labels = {key: labels[key] for key in ("concept", "quick", "history", "practice") if key in labels}
    default = next(iter(labels))
    tabs, panels = [], []
    for key, (label, headings) in labels.items():
        prefix = f"{topic_id}-{key}"
        selected = key == default
        tabs.append(
            f'<button type="button" class="btn" id="{prefix}-tab" role="tab" '
            f'aria-selected="{str(selected).lower()}" aria-controls="{prefix}" '
            f'tabindex="{0 if selected else -1}">{label}</button>'
        )
        if key == "practice":
            content = practice
        elif key == "history":
            content = history
        else:
            blocks = [markdown(f"## {h}\n\n{concept[h]}", heading_shift=2) for h in headings if h in concept]
            if key == "concept":
                blocks.insert(1, render_visual(topic_id))
            content = "\n".join(filter(None, blocks))
        hidden = "" if selected else " hidden"
        panels.append(
            f'<div class="markdown topic-panel lazy-math" id="{prefix}" role="tabpanel" '
            f'aria-labelledby="{prefix}-tab" tabindex="0"{hidden}>{content}</div>'
        )
    plain = concept.get("白話導讀")
    intro = (f'<aside class="plain-intro" aria-label="白話導讀"><p class="plain-label">白話導讀</p>'
             f'<div class="markdown">{markdown(plain)}</div></aside>') if plain else ""
    if concept.get("名詞解釋"):
        intro += term_list(topic_id, concept["名詞解釋"])
    return intro + '<div class="topic-tabs" role="tablist" aria-label="考點內容">' + "".join(tabs) + '</div>' + "".join(panels)


def read_concept(topic_id):
    path = ROOT / f"content/concepts/{topic_id}.md"
    if not path.is_file():
        return {}
    fields, text = front_matter(public_text(path.read_text(encoding="utf-8")))
    concept = sections(text, 2)
    if fields.get("priority"):
        concept["priority"] = fields["priority"]
    return concept


def topic_card(topic, schools, solutions, concept):
    tid = topic["id"]
    recent, early = topic["recent_rate"], topic["early_rate"]
    delta = round(recent - early, 4) if recent is not None and early is not None else 0
    trend = ""
    if abs(delta) >= .15:
        arrow, direction = ("↑", "增加") if delta > 0 else ("↓", "減少")
        trend = (f'<span class="trend {"up" if delta > 0 else "down"}" '
                 f'title="近五年較前五年{direction} {round(abs(delta) * 100)} 個百分點">{arrow} {round(abs(delta) * 100)} 個百分點</span>')

    cells = []
    for school, name in schools.items():
        counts = topic["by_school"].get(school)
        rate = counts["hits"] / counts["slots"] if counts and counts["slots"] else None
        cells.append(f'<span class="school-cell"><small>{escape(name)}</small>{school_heat(pct(rate), rate)}</span>')
    stats = (f'<span class="topic-detail">{escape(topic["unit_name"])} · 配分占比 {pct(topic["points_share"])}</span> '
             + trend + '<span class="topic-schools">' + "".join(cells) + '</span>')

    practice = "".join(solution_card(item) for item in solutions)
    last = '<span class="priority-last">比重不高，最後再讀</span>' if concept.get("priority") == "last" else ""
    heading = f'<span class="topic-name">{escape(public_text(topic["name"]))}</span>{last}'
    counts = f'<span class="selected-hits">所選學校命中 {topic["hits"]}/{topic["slots"]}</span>'
    return f'''
<details class="topic reading" id="{tid}" data-topic-id="{tid}" data-unit="{escape(topic['unit'])}">
  <summary>
    <span class="topic-heading">{heading}
      <span class="topic-score">出現率 <strong data-rate="{topic['appear_rate']}">{pct(topic['appear_rate'])}</strong> · {counts}</span>
    </span>
    <span class="topic-stats">{stats}</span>
  </summary>
  <div class="topic-content">{card_tabs(tid, concept, practice)}</div>
</details>'''


def select_options(choices):
    return "".join(f'<option value="{escape(str(key))}">{escape(str(name))}</option>' for key, name in choices)


def subject_page(subject, name, topics, schools, solutions, concepts, index, papers, direction,
                 topic_lookup):
    units = dict.fromkeys((t["unit"], t["unit_name"]) for t in topics)
    tiers = []
    for tier, label in TIER.items():
        cards = [topic_card(t, schools, solutions[t["id"]], concepts[t["id"]]) for t in topics if t["tier"] == tier]
        if not cards:
            continue
        count = f'<span class="tier-count">{len(cards)}</span>'
        if tier == "rare":
            tiers.append(f'<details class="topic-tier rare-tier"><summary>{label} {count}</summary>'
                         f'<div class="tier-cards">{"".join(cards)}</div></details>')
        else:
            tiers.append(f'<section class="topic-tier"><h2>{label} {count}</h2>'
                         f'<div class="tier-cards">{"".join(cards)}</div></section>')

    directions = sections(direction, 3)
    notes = directions.get(name, "")
    if subject == "algo" and directions.get("動態規劃要當成必考準備"):
        notes += "\n\n### 動態規劃要當成必考準備\n\n" + directions["動態規劃要當成必考準備"]
    ranking = markdown(notes) if notes else ""
    guide, references, anchors = subject_guide(ROOT, subject, topic_lookup, schools, public_text, markdown, sections, ranking)
    if not guide and notes:
        guide = (f'<details class="reading subject-guide"><summary>本科準備方向</summary>'
                 f'<div class="markdown lazy-math">{ranking}</div></details>')
    if anchors and subject not in SIMULATORS:
        anchors = [item for item in anchors if item[0] != "simulators"]
    terms = glossary_section(ROOT, subject, name, topic_lookup, public_text, markdown)
    if terms and anchors:
        at = next((i for i, item in enumerate(anchors) if item[0] == "topics"), len(anchors))
        anchors.insert(at, ("glossary-list", "中英對照"))
    who = matrix(ROOT, subject, {t["id"]: t for t in topics}, schools, papers, public_text)
    if who and anchors:
        anchors.insert(0, ("who", "哪些學校會考"))
    overview = subject_map(subject)
    if overview and anchors:
        anchors.insert(0, ("map", "整科全貌"))
    sims = SIMULATORS.get(subject, ())
    entrances = "".join(f'<a class="btn" href="#{key}">{label}</a>' for key, label in sims)
    simulator_links = f'<div class="controls-bar"><strong>模擬器</strong>{entrances}</div>' if sims else ""
    simulators = ("<section id=\"simulators\" aria-label=\"模擬器\">" +
                  "".join(asset(f"{key}.html") for key, _ in sims) + "</section>") if sims else ""

    history = {t["id"]: index[t["id"]] for t in topics}
    referenced = {entry[0] for entries in history.values() for entry in entries}
    return f'''
<p id="subject-unavailable" class="info-card subject-unavailable" hidden>所選學校的收錄卷未見此科考次</p>
<p id="subject-added" class="info-card" hidden></p>
<div id="subject-body">
{overview}
{who}
{guide}
{terms}
  <section class="subject-tools" id="topics" aria-label="考點索引">
    <div class="controls-bar">
      <label>單元索引 <select id="unit-filter">{select_options([("", "全部單元"), *units])}</select></label>
      <label>搜尋考點 <input type="search" id="topic-search" placeholder="輸入考點名稱"></label>
    </div>
    {simulator_links}
  </section>
  <p class="small muted">出現率是所選學校有考該考點的考次比例。各校色格可對照各自的出現率。</p>
  <p id="topics-empty" hidden>找不到符合條件的考點。</p>
  {''.join(tiers)}
{simulators}
{references}
</div>''', {
        "subject": subject,
        "topics": [ranking_data(t) for t in topics],
        "history": history,
        "papers": {pid: [papers[pid]["school"], papers[pid]["year"], paper_links(papers[pid])]
                   for pid in sorted(referenced)},
    }, anchors


def schools_page(subjects, schools, profile, periods, direction, guide_cards=None, all_subjects=None):
    heatmap = {key: [[
        sum(first <= year <= last for year in profile["coverage_slots"][school].get(subject, ())) for school in schools
    ] for subject in subjects] for key, (first, last) in periods.items()}
    first, last = periods["all"]
    heat_rows = [
        row(f'<a href="{subject}.html">{escape(SUBJECT_SHORT.get(subject, subjects[subject]))}</a>',
            [school_heat(count, count / (last - first + 1)) for count in counts])
        for subject, counts in zip(subjects, heatmap["all"])
    ]
    header = ["科目"] + [f'<a href="school-{school}.html">{escape(name)}</a>' for school, name in schools.items()]
    guide_cards = guide_cards or {}
    profiles = sections(direction, 3)
    overview = ""
    for school, name in schools.items():
        if school in guide_cards:
            overview += guide_cards[school]
            continue
        outline = profiles.get(name, "")
        bullets = list(re.finditer(r"^[-*] ", outline, re.M))
        if len(bullets) > 4:
            outline = outline[:bullets[4].start()].rstrip()
        content = markdown(outline)
        level = profile["schools"][school]["sample_level"]
        overview += (f'<article class="info-card school-overview-card" id="{school}"><h2>{escape(name)}</h2>'
                     f'<p class="muted small">樣本{level}</p><div class="markdown">{content}</div>'
                     f'<a class="btn" href="school-{school}.html">詳細分析 →</a></article>')
    names = all_subjects or subjects
    used = [s for s in names if any(profile["schools"][school]["subject_points_share"].get(s, 0) >= 0.01
                                    for school in schools)]
    picker = "".join(f'<label class="prep-chip"><input type="checkbox" value="{s}"><span>{escape(names[s])}</span></label>'
                     for s in used)
    options = [("all", "全部"), ("recent", "近五年"), ("early", "前五年")]
    return f'''
<section id="pick" class="pick-intro">
  <p class="pick-lead">先挑一間想挑戰的學校，看它的出題個性、Boss 和第一關，再點進去看完整攻略。</p>
  <fieldset class="prep-filter"><legend>我已經準備的科目</legend>
    <div class="prep-chips">{picker}</div>
    <p class="small muted">勾選後，每張卡會列出這間學校還能補哪些科（依本站收錄卷），並把要補最少的學校排在前面。</p>
  </fieldset>
</section>
<div class="school-card-grid pick-grid" id="pick-grid">{overview}</div>
<section id="coverage"><details class="appendix"><summary>附錄：各校歷屆考次（給想查證的人）</summary><div class="appendix-body">
  <div class="section-head">
    <h2>各校歷屆考次</h2>
    <label>學年區間 <select id="year-filter">
      {select_options((key, f"{label}（{years_text(periods[key])}）") for key, label in options)}
    </select></label>
  </div>
  <div id="overview-heatmap">{table("各校歷屆考次", header, heat_rows, "heat-table")}</div>
  <p class="muted small" id="heat-status" aria-live="polite">目前顯示 {years_text(periods['all'])} 學年</p>
</div></details></section>''', {"periods": periods, "heatmap": heatmap, "subjectNames": dict(names)}


def sources_page(papers, schools):
    index = sorted(papers.values(), key=lambda p: (-p["year"], p["school"], p["paper_id"]))
    rows = [row(
        escape(p["school_name"]),
        [str(p["year"]), escape(p["subject_raw"]), paper_links(p, full=True)],
        f' data-paper-id="{escape(p["paper_id"])}" data-school="{escape(p["school"])}" data-year="{p["year"]}"'
        + (' data-search="1"' if needs_search(p) else ""),
    ) for p in index]
    years = [(year, year) for year in sorted({p["year"] for p in index}, reverse=True)]
    down = f'<p class="small notice" id="search-down">{escape(SEARCH_DOWN_NOTE)}</p>' if SEARCH_DOWN else ""
    return f'''
<section id="papers" aria-label="歷屆考卷">
  <div class="controls-bar">
    <label>學校 <select id="paper-school">{select_options([("", "全部學校"), *schools.items()])}</select></label>
    <label>學年 <select id="paper-year">{select_options([("", "全部學年"), *years])}</select></label>
  </div>
  <p class="small muted" id="paper-count" aria-live="polite"></p>
  <p class="small muted">原卷連結由各校主機提供，偶爾會暫時打不開，請稍後再試。中興大學的試題要在官方查詢頁依括號內的步驟選取，無法直接連到單一考卷。</p>
  {down}
  {table('歷屆考卷', ['學校', '學年', '科目', '原卷連結'], rows, 'papers-table')}
</section>'''


def tips_page(schools):
    """考場心法：配速、倒扣算法、練習方法與題目常見英文。"""
    text = read("content/exam_tips.md")
    parts = sections(text, 2)
    ids = ("budget", "rules", "guess", "habits", "practice")
    if len(parts) != len(ids):
        raise ValueError("考場心法的段落數與錨點不符")
    schedule = load("data/exam_schedule.json")["schools"]
    blocks, anchors = [], []
    for key, (title, body) in zip(ids, parts.items()):
        before, mark, after = body.partition("{{各校時間}}")
        html = f'<div class="markdown">{markdown(before)}</div>'
        if mark:
            html += all_schools_table(schools, schedule) + f'<div class="markdown">{markdown(after)}</div>'
        blocks.append(f'<section id="{key}"><h2>{escape(title)}</h2>{html}</section>')
        anchors.append((key, title))
    blocks.append('<section id="exam-english"><h2>題目常見英文</h2><p class="section-lead">專有名詞在各科頁的「名詞中英對照」，'
                  '這裡是題目在下指令時用的字。看錯一個字，整題就白寫。</p>' + exam_english(ROOT, markdown) + '</section>')
    return "\n".join(blocks), anchors + [("exam-english", "題目常見英文")]


def main():
    summary = load("analysis/summary.json")
    taxonomy = load("data/taxonomy.json")
    papers = {p["paper_id"]: p for p in load("data/papers.json")}
    subjects = {s["id"]: s["name"] for s in taxonomy["subjects"] if summary["slots"].get(s["id"])}
    schools = {p["school"]: p["school_name"] for p in papers.values() if p["in_scope"]}
    profile = load("analysis/school_profile.json")
    if set(schools) != set(profile["schools"]):
        raise ValueError("各校資料與 school_profile 不符")
    params = summary["params"]
    periods = {"all": [params["early_years"][0], params["recent_years"][1]],
               "recent": params["recent_years"], "early": params["early_years"]}
    direction = direction_data()
    history = question_index(papers)
    solutions = build_solutions(load("data/solutions/selection.json"), papers)
    by_topic = defaultdict(list)
    for solution in solutions:
        by_topic[solution["topic"]].append(solution)
    topics = sorted((t for t in summary["topics"] if t["subject"] in subjects),
                    key=lambda t: (-t["appear_rate"], -t["points_share"], t["id"]))
    concepts = {t["id"]: read_concept(t["id"]) for t in topics}
    topic_tiers = {t["id"]: t["tier"] for t in topics}
    for solution in solutions:
        topic_id = solution["topic"]
        solution["tier"] = topic_tiers[topic_id]
        solution["hasConcept"] = bool(concepts[topic_id])

    school_subjects = defaultdict(set)
    for topic in topics:
        for school, counts in topic["by_school"].items():
            if counts["slots"]:
                school_subjects[school].add(topic["subject"])
    offered = {subject: [school for school in schools if subject in school_subjects[school]]
               for subject in subjects}
    added = {subject: [] for subject in subjects}  # 116 新考、收錄卷還沒有題目的學校
    for school, entry in load("data/exam_schedule.json")["schools"].items():
        for subject in entry.get("subjects") or ():
            if school in schools and school not in offered[subject]:
                added[subject].append(school)
                offered[subject].append(school)
    school_slots = defaultdict(int)  # (subject, school) -> 考次數
    for topic in topics:
        for school, counts in topic["by_school"].items():
            school_slots[(topic["subject"], school)] = max(school_slots[(topic["subject"], school)], counts["slots"])
    regular = {subject: [school for school in offered[subject] if school_slots[(subject, school)] >= 3]
               for subject in subjects}  # 導覽說明只列十年內至少 3 年有考的學校
    primary = {"index": "首頁", "schools": "各校", "quiz": "自測", "tips": "考場心法", "sources": "考古題"}
    short = {subject: SUBJECT_SHORT.get(subject, name) for subject, name in subjects.items()}
    page_template = Template(asset("page.html"))
    css = asset("base.css")
    common = asset("shared.js")

    def nav_link(key, label, page):
        current = ' aria-current="page"' if key == page or (key == "schools" and page.startswith("school-")) else ""
        subject = f' data-nav-subject="{key}"' if key in subjects else ""
        caption = '<small>' + escape('、'.join(schools[s] for s in regular[key])) + '</small>' if key in EXTRA else ""
        return f'<a href="{key}.html"{current}{subject}>{escape(label)}{caption}</a>'

    def save(page, title, subtitle, anchors, body, data, script=""):
        tabs = "".join(nav_link(key, label, page) for key, label in primary.items())
        for label, entries in (("核心六科", [s for s in subjects if s not in EXTRA]),
                               ("加考", [s for s in subjects if s in EXTRA])):
            if entries:
                tabs += (f'<div class="nav-group" role="group" aria-label="{label}"><span>{label}</span>' +
                         "".join(nav_link(key, short[key], page) for key in entries) + '</div>')
        toc = "".join(f'<a href="#{key}">{escape(label)}</a>' for key, label in anchors)
        toc = f'<nav class="toc" aria-label="本頁導覽">{toc}</nav>' if toc else ""
        hw_css = FIG_CSS if page in subjects or page == "quiz" else ""   # 自測頁的詳解也有同一套圖
        page_css = "home.css" if page == "index" else "concept_visuals.css" if page in subjects else None
        html = page_template.substitute(
            title=escape(title), doc_title=escape(title if page == "index" else f"{title}｜資工所考古題衝刺站"),
            subtitle=f'<p>{escape(subtitle)}</p>' if subtitle else "", page=page, nav=tabs, toc=toc,
            school_choices="".join(f'<label><input type="checkbox" value="{key}">{escape(name)}</label>'
                                   for key, name in schools.items()),
            css=css + ("\n" + asset(page_css) if page_css else "") + hw_css, body=body, data=embedded({
                "schools": schools, "subjects": subjects, "short": short, "offered": offered, "added": added, **data,
            }), script=common + "\n" + script,
        )
        temporary = TMP / f"{page}.html"
        temporary.write_text(html, encoding="utf-8")
        temporary.replace(ROOT / temporary.name)

    TMP.mkdir(parents=True, exist_ok=True)
    bosses = {}
    for school in schools:
        intro = read_content(ROOT, school).get("認識學校", "")
        found = re.search(r"^Boss[：:]\s*([^｜|\n]+)", intro, re.M)
        if found:
            bosses[school] = found[1].strip()
    body, data = home_page(direction, schools, topics, params, bosses)
    # 各校各科的總配分占比：首頁「今天先做」依此加權，讓分數少的加考科目不會因考點少而排到最前面
    data["subjectShare"] = {school: summary["schools"][school]["subject_points_share"] for school in schools}
    for school, entry in load("data/exam_schedule.json")["schools"].items():
        if entry.get("subjects"):  # 116 已不考的科目，不拿來加權今天的考點
            data["subjectShare"][school] = {s: v for s, v in data["subjectShare"][school].items()
                                            if s in entry["subjects"] or s == "algo"}
    data["questionIds"] = [question["id"] for question in solutions]  # 錯題數只算本站有的題目
    save("index", "資工所考古題衝刺站", "", [], body, data, asset("home.js"))
    topic_lookup = {t["id"]: {**t, "name": public_text(t["name"])} for t in summary["topics"]}
    for subject, name in subjects.items():
        subject_topics = [t for t in topics if t["subject"] == subject]
        body, data, anchors = subject_page(subject, name, subject_topics, schools, by_topic, concepts, history, papers,
                                           direction["一"], topic_lookup)
        script = asset("subject.js") + ("\n" + asset("simulators.js") if subject in SIMULATORS else "")
        script += "\n" + asset("concept_visuals.js")
        script += "\n" + asset("glossary.js") + "\n" + asset("terms.js")
        body, data["terms"] = link_terms(body, subject)  # 每張卡第一次出現的縮寫可以點
        save(subject, name, f"{summary['slots'][subject]} 個考次 · {len(subject_topics)} 個考點", anchors,
             body, data, script)
    all_subjects = {s["id"]: s["name"] for s in taxonomy["subjects"]}
    cards = {}
    for school, name in schools.items():
        content = read_content(ROOT, school)
        if "認識學校" in content:
            cards[school] = guide_card(ROOT, school, name, profile, content, read_claims(ROOT, school),
                                       topic_lookup, schools, public_text, markdown, all_subjects)
    body, data = schools_page(subjects, schools, profile, periods, direction["三"], cards, all_subjects)
    save("schools", "選校導覽", "", [("pick", "挑學校"), ("coverage", "各校歷屆考次")],
         body, data, asset("schools.js"))
    for school, name in schools.items():
        body, anchors = school_page(ROOT, school, profile, papers, schools, all_subjects,
                                    topic_lookup, FORMATS, public_text)
        save(f"school-{school}", f"{name}｜考試攻略", "", anchors, body, {}, asset("guide.js"))
    save("quiz", "自測", "", [], asset("quiz.html"), {"questions": solutions}, asset("quiz.js"))
    body, anchors = tips_page(schools)
    save("tips", "考場心法", "考試時間不夠怎麼辦，題目英文怎麼看", anchors, body, {})
    save("sources", "考古題", "", [], sources_page(papers, schools), {}, asset("sources.js"))
    TMP.rmdir()
    print(f"建置完成：{len(primary) + len(subjects) + len(schools)} 頁、{len(solutions)} 題代表題")


if __name__ == "__main__":
    main()
