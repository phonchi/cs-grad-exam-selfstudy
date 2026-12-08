#!/usr/bin/env python3
"""Build the ten standalone pages for the graduate entrance exam study site."""

from collections import Counter, defaultdict
from html import escape
import json
import re
from pathlib import Path
from string import Template
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "site"))
from site_markup import front_matter, markdown, solution_sections, web_url


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "tools/site"
TMP = ROOT / "work/site_sol"
SUBJECT_SHORT = {"ds": "資結", "algo": "演算法", "co": "計組", "os": "作業系統", "dm": "離散", "la": "線代"}
TIER = {"must": "必考", "common": "常考", "rare": "較少出現"}
SOURCE_TIER = {"A": "A 官方", "B": "B 二手", "U": "U 使用者提供"}
FORMATS = {
    "mc_single": "單選", "mc_multi": "多選", "tf": "是非", "short": "簡答", "calc": "計算",
    "proof": "證明", "code": "程式", "design": "設計", "fill": "填充",
}
SCOPE = {
    "programming": "程式設計", "security": "資安", "network": "網路",
    "probability": "機率", "calculus": "微積分", "other": "其他",
}
SCHOOL_NOTES = {
    "nccu": "政大不考計組。其他試卷仍可能出現計組觀念。",
    "nsysu": "中山甲組不考線代，演算法觀念偶爾見於其他試卷。",
    "ntut": "北科計概含網路與資安。卷名的科目標記與實際題目範圍可能不同。",
}
SIMULATORS = {
    "os.sched.sched": "scheduler.html",
    "os.memory.replacement": "replacement.html",
    "co.memory.cache": "cache.html",
}


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def asset(name):
    return (SITE / name).read_text(encoding="utf-8")


def load(name):
    return json.loads(read(name))


def embedded(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def split_schedule(text):
    """把準備方向的「衝刺排程」一節抽出：回傳（其餘內文, [{title, items}], 每週固定事項）。
    排程改由首頁勾選表呈現，避免網站上有兩套排程。"""
    m = re.search(r"^## [^\n]*衝刺排程[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return text, [], []
    body = m.group(1)
    blocks, fixed = [], []
    for head, chunk in re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", body, re.S | re.M):
        items = [re.sub(r"\*\*|`", "", x).strip() for x in re.findall(r"^- (.+)$", chunk, re.M)]
        if head.startswith("第"):
            blocks.append({"title": head.strip(), "items": items})
        else:
            fixed += items
    rest = text[:m.start()] + "## 衝刺排程\n\n排程已整理成下方的「衝刺勾選表」，會依今天到考試日剩下的週數自動調整。\n\n" + text[m.end():]
    return rest, blocks, fixed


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


def links(paper, both=False):
    url, page = (web_url(paper.get(field)) for field in ("source_url", "source_page"))
    items = []
    if url:
        items.append(f'<a href="{escape(url)}">原始來源</a>')
    if page and (not url or (both and page != url)):
        items.append(f'<a href="{escape(page)}">來源頁</a>')
    return " · ".join(items) or "未提供公開連結"


def topic_link(topic):
    return f'<a href="{topic["subject"]}.html#{topic["id"]}">{escape(topic["name"])}</a>'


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
</article>'''


def build_solutions(selection, papers):
    solutions = []
    for entry in selection:
        metadata, sections = solution_sections(read(f"data/solutions/{entry['subject']}/{entry['id']}.md"))
        if metadata.get("id") != entry["id"] or metadata.get("topic") != entry["topic"]:
            raise ValueError(f"詳解與選題索引不符：{entry['id']}")
        paper = papers[entry["paper_id"]]
        source = {
            key: entry.get(key) or paper.get(key) for key in ("source_url", "source_page")
        }
        points = "配分未標示" if entry["points"] is None else f"{entry['points']:g} 分"
        solutions.append({
            "id": entry["id"], "subject": entry["subject"], "topic": entry["topic"], "title": entry["topic_name"],
            "credit": f"{entry['school_name']} {entry['year']} 學年 · 題號 {entry['qno']} · {points}",
            "source": links(source),
            "question": markdown(sections["題目"], heading_shift=2),
            "solution": "".join(
                f"<h4>{name}</h4>{markdown(sections[name], heading_shift=2)}" for name in ("解答", "答案", "常見錯誤")
            ),
        })
    return solutions


def exam_slots(papers, summary):
    """Use the same tagged, in-scope paper set and deduplication as analyze.py."""
    slots = defaultdict(set)
    tagged = set()
    for path in (ROOT / "data/questions").glob("*.jsonl"):
        paper = papers.get(path.stem)
        if (not paper or not paper["in_scope"] or paper["status"] != "obtained"
                or paper["tier"] not in summary["params"]["tiers"]):
            continue
        with path.open(encoding="utf-8") as source:
            if not any(line.strip() for line in source):
                continue
        tagged.add(path.stem)
        for subject in paper["subjects"]:
            slots[subject, paper["school"]].add(paper["year"])
    totals = Counter()
    for (subject, _school), period in slots.items():
        totals[subject] += len(period)
    if len(tagged) != summary["papers_tagged"] or totals != summary["slots"]:
        raise ValueError("試卷標註與 summary.json 的考次不符")
    return slots


def home_page(summary, subjects, schools, slots, all_years, must):
    params = summary["params"]
    periods = {"all": all_years, "recent": params["recent_years"], "early": params["early_years"]}
    heatmap = {key: [[
        sum(first <= year <= last for year in slots.get((subject, school), ()))
        for school in schools
    ] for subject in subjects] for key, (first, last) in periods.items()}
    heat_rows = []
    for subject, counts in zip(subjects, heatmap["all"]):
        total = all_years[1] - all_years[0] + 1
        heat_rows.append(row(
            f'<a href="{subject}.html">{escape(SUBJECT_SHORT[subject])}</a>',
            [school_heat(count, count / total) for count in counts],
        ))
    header = ["科目"] + [f'<a href="schools.html#{school}">{escape(name)}</a>' for school, name in schools.items()]
    top_rows = [
        row(topic_link(topic), [escape(SUBJECT_SHORT[topic["subject"]]), pct(topic["appear_rate"]),
                               pct(topic["points_share"])], f' data-topic-id="{topic["id"]}"')
        for topic in must[:20]
    ]
    direction_path = "content/direction.md"
    if not (ROOT / direction_path).is_file():
        direction_path = "work/direction/draft_neon.md"
        print(f"建置提示：找不到 content/direction.md，改用 {direction_path}")
    _, direction = front_matter(read(direction_path))
    if direction.startswith("# "):
        direction = direction.split("\n", 1)[1]
    print(f"準備方向：{direction_path}")
    direction, schedule, fixed = split_schedule(direction)
    return f'''
<section id="coverage">
  <div class="section-head"><div><h2>各校歷屆考次</h2>
    <p class="muted">每格顯示該校該科的有效考次，同校同年只算一次。</p></div>
    <label for="year-filter">學年區間
      <select id="year-filter">
        <option value="all">全部（{years_text(all_years)}）</option>
        <option value="recent">近五年（{years_text(periods['recent'])}）</option>
        <option value="early">前五年（{years_text(periods['early'])}）</option>
      </select>
    </label>
  </div>
  <div id="overview-heatmap">{table("各校歷屆考次", header, heat_rows, "heat-table")}</div>
  <p class="muted small" id="heat-status" aria-live="polite">目前顯示 {years_text(all_years)} 學年</p>
</section>
<section id="top-topics">
  <h2>前 {len(top_rows)} 大必考考點</h2>
  <p class="muted">出現率達 {pct(params['tier_must'])} 列入必考，依出現率排序，同率時先列配分占比較高者。</p>
  {table("必考考點", ["考點", "科目", "出現率", "配分占比"], top_rows)}
</section>
<section id="direction">
  <h2>準備方向</h2>
  <details class="reading">
    <summary>六科複習重點、各校特色與備考節奏</summary>
    <div class="markdown lazy-math">{markdown(direction)}</div>
  </details>
</section>
<section id="sprint">
  <h2>衝刺勾選表</h2>
  <p class="muted">以 <time datetime="2027-02-01">2027 年 2 月 1 日</time> 為衝刺終點。剩下的週數少於排程時，前段的讀書週會合併，最後兩週固定留給模擬與錯題重做。勾選會保存在此瀏覽器。</p>
  {('<div class="info-card"><h3 style="margin:0">每週固定要做的事</h3><ul>' + ''.join(f'<li>{escape(x)}</li>' for x in fixed) + '</ul></div>') if fixed else ''}
  <p id="sprint-status" class="status-banner" aria-live="polite"></p>
  <div id="sprint-weeks" class="week-grid"></div>
</section>''', {
        "periods": periods, "heatmap": heatmap, "deadline": "2027-02-01", "schedule": schedule,
        "priority": [[t["id"], t["name"], t["subject"]] for t in sorted(
            must, key=lambda t: t["appear_rate"] * t["points_share"], reverse=True
        )],
    }


def subject_page(subject, name, topics, schools, solutions, params):
    topic_rows, heat_rows, lessons = [], [], []
    for topic in topics:
        tid = topic["id"]
        recent, early = topic["recent_rate"], topic["early_rate"]
        delta = round(recent - early, 4) if recent is not None and early is not None else None
        if delta is None:
            trend = "—"
        elif abs(delta) < 0.15:
            trend = f'<span class="muted" aria-label="變化 {abs(delta) * 100:.0f} 個百分點，未達 15">持平</span>'
        else:
            arrow, direction = ("↑", "增加") if delta > 0 else ("↓", "減少")
            trend = f'<span class="trend {"up" if delta > 0 else "down"}" aria-label="{direction} {abs(delta) * 100:.0f} 個百分點">{arrow} {abs(delta) * 100:.0f}</span>'
        title = f'<a href="#{tid}">{escape(topic["name"])}</a>'
        topic_rows.append(f'''
<li class="rank-row" data-topic-id="{tid}">
  <div class="rank-name">{title}<small>{escape(topic['unit_name'])} · {TIER.get(topic['tier'], topic['tier'])}</small></div>
  <div class="rank-rate"><strong class="topic-rate" data-rate="{topic['appear_rate']}">{pct(topic['appear_rate'])}</strong>
    <span class="bar" aria-hidden="true"><span style="width:{pct(topic['appear_rate'])}"></span></span></div>
  <span class="rank-number"><span class="mobile-label">配分</span>{pct(topic['points_share'])}</span>
  <span class="rank-number"><span class="mobile-label">近五年</span>{pct(recent)}</span>
  <span class="rank-number"><span class="mobile-label">前五年</span>{pct(early)}</span>
  <span class="rank-number"><span class="mobile-label">趨勢</span>{trend}</span>
  <span class="rank-number"><span class="mobile-label">學校</span>{topic['schools_hit']} <span class="unit">校</span></span>
</li>''')
        cells = []
        for school in schools:
            counts = topic["by_school"].get(school)
            cells.append(school_heat(f'{counts["hits"]}/{counts["slots"]}', counts["hits"] / counts["slots"])
                         if counts and counts["slots"] else school_heat("", None))
        heat_rows.append(row(title, cells))

        concept_path = ROOT / f"content/concepts/{tid}.md"
        concept = ""
        if concept_path.is_file():
            _, content = front_matter(concept_path.read_text(encoding="utf-8"))
            if content.strip():
                concept = f'<div class="info-card markdown concept">{markdown(content, heading_shift=2)}</div>'
        simulator = asset(SIMULATORS[tid]) if tid in SIMULATORS else ""
        practice = "".join(solution_card(item) for item in solutions.get(tid, []))
        practice = f'<div class="practice"><h4>代表題</h4>{practice}</div>' if practice else ""
        content = concept + simulator + practice
        if content:
            lessons.append(f'<details class="topic reading" id="{tid}"><summary>{escape(topic["name"])}</summary>'
                           f'<div class="topic-content lazy-math">{content}</div></details>')
        else:
            # Empty topics still have a valid anchor in the distribution table.
            heat_rows[-1] = row(escape(topic["name"]), cells, f' id="{tid}"')

    counts = sum(len(solutions.get(t["id"], [])) for t in topics)
    return f'''
<section id="ranking">
  <h2>考點排名</h2>
  <p class="muted">依出現率排序。趨勢是近五年（{years_text(params['recent_years'])}）減前五年（{years_text(params['early_years'])}），以百分點表示。</p>
  <div class="rank-row rank-head" aria-hidden="true"><span>考點</span><span>出現率</span><span>配分占比</span>
    <span>近五年</span><span>前五年</span><span>趨勢</span><span>學校數</span></div>
  <ol class="ranking">{''.join(topic_rows)}</ol>
</section>
<section id="distribution">
  <h2>各校分布</h2>
  <p class="muted">格內為出現考次／有效考次，色深對應出現率。無有效考次以「—」表示。</p>
  {table(f'{name}各校考點出現率', ['考點'] + [escape(name) for name in schools.values()], heat_rows, 'heat-table subject-heat')}
</section>
<section id="practice">
  <h2>概念卡與代表題</h2>
  <p class="muted">本頁有 {counts} 題改寫練習。先作答，再展開詳解核對。</p>
  {''.join(lessons)}
</section>''', {
        "topics": [{key: t[key] for key in (
            "id", "appear_rate", "recent_rate", "early_rate", "points_share", "schools_hit", "by_school"
        )} for t in topics]
    }


def schools_page(summary, subjects, schools, slots):
    sections = []
    for school, name in schools.items():
        stats = summary["schools"][school]
        exam_subjects = [s for s in subjects if slots.get((s, school))]
        enrolled = "、".join(subjects[s] for s in exam_subjects)
        out = stats["out_of_scope_share"]
        out_desc = "、".join(f"{SCOPE.get(kind, kind)} {pct(share)}" for kind, share in
                            sorted(out.items(), key=lambda kv: -kv[1]))
        formats = stats["formats"]
        format_total = sum(formats.values())
        format_rows = [
            row(escape(FORMATS.get(key, key)), [str(count), pct(count / format_total)])
            for key, count in sorted(formats.items(), key=lambda kv: -kv[1])
        ]
        share_rows = [
            row(f'<a href="{s}.html">{escape(subjects[s])}</a>', [pct(stats["subject_points_share"][s]),
                str(len(slots.get((s, school), ())))])
            for s in subjects
        ]
        preferences = []
        for topic in summary["topics"]:
            counts = topic["by_school"].get(school)
            if counts and counts["hits"]:
                rate = counts["hits"] / counts["slots"]
                if rate > topic["appear_rate"]:
                    preferences.append((rate - topic["appear_rate"], rate, topic, counts))
        preferences.sort(key=lambda entry: (entry[0], entry[1]), reverse=True)
        preference_rows = [row(topic_link(t), [f'{pct(rate)}（{c["hits"]}/{c["slots"]}）', pct(t["appear_rate"])])
                           for _, rate, t, c in preferences[:5]]
        school_note = f'<p class="school-note">{SCHOOL_NOTES[school]}</p>' if school in SCHOOL_NOTES else ""
        sections.append(f'''
<section id="{school}">
  <h2>{escape(name)}</h2>
  <p class="muted">已標註 {stats['papers_tagged']} 份 · {escape("、".join(map(str, stats['years'])))} 學年</p>
  <p><strong>試卷標記科目</strong>　{escape(enrolled)}</p>
  {school_note}
  <div class="school-grid">
    <div><h3>配分比重</h3>{table('各科配分比重', ['科目', '配分', '考次'], share_rows)}
    <p class="small"><strong>範圍外 {pct(sum(out.values()))}</strong>{' · ' + escape(out_desc) if out else ''}</p></div>
    <div><h3>題型分布</h3>{table('範圍內題型分布', ['題型', '題數', '占比'], format_rows)}</div>
  </div>
  <h3>偏好的考點</h3>
  {table('偏好的考點', ['考點', '該校出現率', '全體出現率'], preference_rows) if preference_rows else '<p>目前沒有高於全體出現率的考點。</p>'}
</section>''')
    return '''
<p class="section-note">考科依已標註試卷的科目歸類。配分包含跨科考點，以該校試卷總分為分母。題型以六科範圍內的標註題數計算；偏好考點按該校出現率高於全體的差距排序。</p>
''' + "".join(sections), summary["schools"]


def sources_page(papers, subjects, summary, agreement, all_years):
    def paper_row(paper):
        title = escape(paper["subject_raw"])
        subjects_text = "、".join(subjects.get(s, s) for s in paper["subjects"])
        scope = "主組" if paper["in_scope"] else "範圍外"
        status = "缺件" if paper["status"] == "missing" else "已取得"
        return row(escape(paper["school_name"]), [str(paper["year"]),
                   f'{title}<small>{escape(subjects_text)}</small>' if subjects_text else title,
                   SOURCE_TIER.get(paper["tier"], "—"), f"{scope} · {status}", links(paper, both=True)],
                   f' data-paper-id="{escape(paper["paper_id"])}"')

    index = sorted(papers.values(), key=lambda p: (p["school"], -p["year"], not p["in_scope"], p["paper_id"]))
    missing = [p for p in index if p["status"] == "missing"]
    missing_rows = [
        row(escape(p["school_name"]), [str(p["year"]), escape(p["subject_raw"]),
                                       escape(p["group"]), "主組" if p["in_scope"] else "範圍外"])
        for p in missing
    ]
    method = summary["params"]
    stats = [
        row(f"第 {i} 批", [str(a["papers"]), str(a["rows_matched"]), f'{a["unit_kappa"]:.3f}',
                            f'{a["topic_kappa"]:.3f}', pct(a["scope_agree"])])
        for i, a in enumerate(agreement, 1)
    ]
    return f'''
<section id="method">
  <h2>統計方法</h2>
  <p>{years_text(all_years)} 學年共標註 {summary['papers_tagged']} 份卷、{summary['questions']:,} 題，其中 {summary['questions_in_scope']:,} 題在六科範圍內。</p>
  <dl class="method-list">
    <dt>考次與出現率</dt><dd>分母為該科有已取得且已標註主組試卷的「學校 × 學年」組合。主標至少出現一次即計為一個出現考次。跨科主標若落在該科考次之外，不計入出現率。</dd>
    <dt>配分占比</dt><dd>考點分數除以該科總分。有主、副標時各分 {pct(method['primary_weight'])}、{pct(method['secondary_weight'])}；單標分得全分。卷上未標配分時，依卷面一百分扣掉已知配分，餘額平均分配給未標分的題目。</dd>
    <dt>趨勢</dt><dd>近五年（{years_text(method['recent_years'])}）出現率減前五年（{years_text(method['early_years'])}）出現率。缺卷會降低考次，個別學校只有少量考次時，解讀百分比可先看格內分母。</dd>
  </dl>
  <h3>標註一致性</h3>
  <p>以抽樣重標的對齊題列計算 Cohen’s κ。單元與考點的 κ 衡量扣除偶然一致後的吻合程度。</p>
  {table('標註一致性', ['重標抽樣', '卷數', '對齊題列', '單元 κ', '考點 κ', '範圍一致率'], stats)}
  <h3>解讀限制</h3>
  <ul class="limitations">
    <li>自旋鎖與優先權反轉有時標作臨界區，有時歸在號誌與同步；中斷會落在計組的 I/O 或作業系統結構。</li>
    <li>資安題在作業系統保護與六科範圍外資安之間有界線重疊，相關比重宜作參考。</li>
    <li>標註者判斷難度的尺度不同，因此本網站省略難度分級。</li>
    <li>來源等級 A 為官方、B 為二手、U 為使用者提供。缺件與範圍外試卷均列在清單，便於核對樣本的涵蓋範圍。</li>
  </ul>
</section>
<section id="missing">
  <h2>缺件清單</h2><p class="muted">{len(missing)} 份缺件，其中 {sum(p['in_scope'] for p in missing)} 份屬本次主組範圍。</p>
  {table('缺件清單', ['學校', '學年', '卷名', '組別', '統計範圍'], missing_rows)}
</section>
<section id="papers">
  <h2>試卷來源</h2><p class="muted">共 {len(index)} 筆試卷紀錄。卷名沿用來源資料。</p>
  {table('試卷來源', ['學校', '學年', '卷名／科目', '等級', '狀態', '連結'], [paper_row(p) for p in index], 'papers-table')}
</section>''', {"papers": [
        {key: p[key] for key in ("paper_id", "school", "year", "subjects", "tier", "status", "in_scope")}
        for p in index
    ], "agreement": [{key: a[key] for key in (
        "papers", "rows_matched", "unit_kappa", "topic_kappa", "scope_agree"
    )} for a in agreement]}


def main():
    summary = load("analysis/summary.json")
    taxonomy = load("data/taxonomy.json")
    papers = {p["paper_id"]: p for p in load("data/papers.json")}
    subjects = {s["id"]: s["name"] for s in taxonomy["subjects"]}
    schools = {p["school"]: p["school_name"] for p in papers.values() if p["school"] in summary["schools"]}
    slots = exam_slots(papers, summary)
    params = summary["params"]
    all_years = [params["early_years"][0], params["recent_years"][1]]
    solutions = build_solutions(load("data/solutions/selection.json"), papers)
    by_topic = defaultdict(list)
    for solution in solutions:
        by_topic[solution["topic"]].append(solution)
    topics = sorted(summary["topics"], key=lambda t: (-t["appear_rate"], -t["points_share"], t["id"]))
    must = [t for t in topics if t["tier"] == "must"]
    nav = {
        "index": "總覽", **SUBJECT_SHORT,
        "schools": "各校", "quiz": "混題自測", "sources": "來源",
    }
    page_template = Template(asset("page.html"))
    css = asset("base.css")
    common = asset("shared.js")

    def save(page, title, subtitle, anchors, body, data, script=""):
        tabs = "".join(
            '<a href="{}.html"{}>{}</a>'.format(key, ' aria-current="page"' if key == page else "", label)
            for key, label in nav.items()
        )
        toc = "".join(f'<a href="#{key}">{escape(label)}</a>' for key, label in anchors)
        toc = f'<nav class="toc" aria-label="本頁導覽">{toc}</nav>' if toc else ""
        html = page_template.substitute(
            title=escape(title), doc_title=escape(title if title == "資工所考古題衝刺站" else f"{title}｜資工所考古題衝刺站"), subtitle=escape(subtitle), page=page, nav=tabs, toc=toc,
            css=css, body=body, data=embedded(data), script=common + "\n" + script,
        )
        temporary = TMP / f"{page}.html"
        temporary.write_text(html, encoding="utf-8")
        temporary.replace(ROOT / temporary.name)

    TMP.mkdir(parents=True, exist_ok=True)
    body, data = home_page(summary, subjects, schools, slots, all_years, must)
    save("index", "資工所考古題衝刺站",
         f"{years_text(all_years)} 學年 · {len(schools)} 校 · {summary['papers_tagged']} 份試卷",
         [("coverage", "各校考次"), ("top-topics", f"前 {min(20, len(must))} 大考點"), ("direction", "準備方向"),
          ("sprint", "衝刺勾選表")], body, data, asset("home.js"))
    for subject, name in subjects.items():
        subject_topics = [t for t in topics if t["subject"] == subject]
        body, data = subject_page(subject, name, subject_topics, schools, by_topic, params)
        save(subject, name, f"{summary['slots'][subject]} 個有效考次 · {len(subject_topics)} 個考點",
             [("ranking", "考點排名"), ("distribution", "各校分布"), ("practice", "概念卡與代表題")],
             body, data, asset("simulators.js") if subject in {"os", "co"} else "")
    body, data = schools_page(summary, subjects, schools, slots)
    save("schools", "各校考試輪廓", "考科、配分、題型和各校偏好的考點", list(schools.items()), body, data)
    save("quiz", "混題自測", f"從 {len(solutions)} 題跨科練習，作答後核對詳解。", [],
         asset("quiz.html"), {"questions": solutions, "subjects": subjects}, asset("quiz.js"))
    body, data = sources_page(papers, subjects, summary, load("analysis/agreement.json"), all_years)
    save("sources", "試卷來源與統計方法", "考次的計算方式、標註一致性與試卷清單",
         [("method", "統計方法"), ("missing", "缺件清單"), ("papers", "試卷來源")], body, data)
    (ROOT / ".nojekyll").touch()
    print(f"建置完成：{len(nav)} 頁、{len(solutions)} 題代表題")


if __name__ == "__main__":
    main()
