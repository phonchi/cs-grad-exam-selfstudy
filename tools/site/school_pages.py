"""Render the data-driven school profiles using the site's existing components."""
from collections import defaultdict
from html import escape
import json
import re

from school_claims import REFERENCE, claim_directory, content_directory, private
from site_markup import front_matter, markdown, paper_links
from school_guide import guide_page

SKILLS = {"calc": "計算", "concept": "觀念", "proof": "證明", "trace": "讀程式",
          "code": "寫程式", "design": "設計"}
RULES = {"per_option": "逐選項計分", "all_or_nothing": "全對給分", "per_question": "逐題計分",
         "forbidden": "禁止使用", "allowed": "可使用", "unknown": "未載明"}
STATES = {"hit": ("●", "命中"), "miss": ("○", "未命中"),
          "no_slot": ("—", "無考次"), "missing": ("×", "缺卷")}


def number(value):
    return f"{value:g}"


def label(value):
    if value is None or value == "":
        return "未載明"
    return escape(RULES.get(value, str(value)))


def pct(value):
    return f"{value * 100:.1f}%"


def year_list(years):
    return "、".join(map(str, years))


def section(key, title, body):
    return f'<section id="{key}"><h2>{title}</h2>{body}</section>' if body else ""


def disclosure(title, body):
    return f'<details class="reading school-details"><summary>{title}</summary><div class="school-details-body">{body}</div></details>'


def table(title, headings, rows, classes=""):
    return (
        f'<div class="table-scroll" tabindex="0" role="region" aria-label="{escape(title)}">'
        f'<table class="cmp-table {classes}"><thead><tr>'
        + "".join(f'<th scope="col">{heading}</th>' for heading in headings)
        + '</tr></thead><tbody>'
        + "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
        + "</tbody></table></div>"
    )


def read_content(root, school):
    path = content_directory(root) / f"{school}.md"
    if not path.is_file():
        return {}
    _, text = front_matter(path.read_text(encoding="utf-8"))
    parts = re.split(r"^## ([^\n]+)\n", text, flags=re.M)
    return {title.strip(): body.strip() for title, body in zip(parts[1::2], parts[2::2])}


def read_claims(root, school):
    path = claim_directory(root) / f"{school}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def evidence(claim):
    slots = (claim.get("template") or {}).get("slots")
    if slots:   # 題型卡：分母是該科全部有效考次，和卡頭一致（spec §3「m/n 考次」）
        head = f'{len(claim["hit_years"])}/{slots} 考次'
    else:       # 其他結論：分母是讀題時查過的學年
        head = f'查過 {claim["checked_years_count"]} 個學年，{len(claim["hit_years"])} 個學年命中'
    summary = (f'{head}（{year_list(claim["hit_years"])}）· 共 {claim["hit_count"]} {claim.get("unit", "題")} · 反例 {claim["counter_count"]} {claim.get("unit", "題")}')
    hits = claim.get("hits", [])
    if not hits:
        return f'<span class="claim-summary">{summary}</span>', ""
    rows = "".join(f'<li>{hit["year"]} 學年 · 題號 {escape(str(hit["qno"]))} · {hit["link"]}</li>'
                   for hit in hits)
    return f'<span class="claim-summary">{summary}</span>', disclosure("查閱佐證題", f"<ul>{rows}</ul>")


def prose(text, claims, public_text):
    if not text:
        return ""
    for cid in REFERENCE.findall(text):
        if cid not in claims:
            raise ValueError(f"找不到 claim：{cid}")
    rendered = markdown(public_text(text), heading_shift=1)

    def replace_paragraph(match):
        extra = []

        def replace(reference):
            summary, details = evidence(claims[reference[1]])
            extra.append(details)
            return summary

        return REFERENCE.sub(replace, match[0]) + "".join(extra)

    rendered = re.sub(r"<p>.*?</p>", replace_paragraph, rendered, flags=re.S)
    # Also support a reference in a list heading or table cell.
    rendered = REFERENCE.sub(lambda m: "".join(evidence(claims[m[1]])), rendered)
    return f'<div class="markdown">{rendered}</div>'


def exam_structure(profile, papers, restricted):
    facts = profile["facts"]
    segments = defaultdict(list)
    for segment in facts.get("segments", []):
        segments[segment["paper_id"]].append(segment)
    structure = {item["paper_id"]: item for item in profile.get("papers", [])}
    rows = []
    rule_groups = defaultdict(list)
    for paper in sorted(papers, key=lambda p: (p["year"], p["subject_raw"], p["paper_id"])):
        pid = paper["paper_id"]
        record = structure.get(pid)
        rules = segments.get(pid, [])
        available = paper["status"] == "obtained"
        displayed = "已取得" if available else "缺卷"
        if available and not private(paper) and record is None:
            displayed = "已取得，未列入考點統計"
        minutes = sorted({r["time_min"] for r in rules if r["time_min"] is not None})
        rows.append([
            str(paper["year"]), escape(paper["subject_raw"]),
            displayed, "、".join(f"{m} 分鐘" for m in minutes) or "未載明",
            str(record["questions"]) if record else "—",
            (number(record["points"]) + " 分<small>" +
             "、".join(f"{escape(points)} 分 × {count}" for points, count in record["point_counts"].items()) +
             "</small>") if record else "—",
            paper_links(paper) if not private(paper) else "官方不公開",
        ])
        if private(paper) or not available:
            continue
        if not rules:
            rules = [{}]
        for r in rules:
            bounds = (f'（題號 {escape(str(r["qno_from"]))}–{escape(str(r["qno_to"]))}）'
                      if r.get("qno_from") is not None and r.get("qno_to") is not None else "")
            fields = [label(r.get("scoring")), label(r.get("penalty")), label(r.get("penalty_unit")),
                      label(r.get("floor")), label(r.get("blank_rule")), label(r.get("calculator")),
                      label(r.get("medium"))]
            rule_groups[paper["year"]].append([
                escape(paper["subject_raw"]), label(r.get("section")) + bounds, *fields,
            ])
    columns = ["學年", "卷別", "取得狀況", "時間", "題數", "配分", "來源"]
    if restricted:
        # Restricted-only schools expose metadata and aggregate facts; no question ranges.
        columns = columns[:4]
        rows = [r[:4] for r in rows]
    result = table("各學年卷別", columns, rows)
    if rule_groups:
        headers = ["卷別", "段落", "計分", "倒扣", "扣分單位", "下限", "未作答", "計算機", "作答媒介"]
        result += "<h3>卷面計分規則</h3>" + "".join(
            disclosure(f"{year} 學年", table(f"{year} 學年計分規則", headers, rows))
            for year, rows in sorted(rule_groups.items(), reverse=True))
    if restricted:
        names = {**RULES, "other": "其他明文規則", "deduction": "有倒扣", "none": "不倒扣"}
        result += "<h3>卷面規則彙整</h3>"
        result += table("計分方式", ["計分方式", "段數"],
                        [[names.get(k, k), str(v)] for k, v in facts["scoring_segment_counts"].items()])
        result += table("扣分方式", ["扣分方式", "段數"],
                        [[names.get(k, k), str(v)] for k, v in facts["penalty_segment_counts"].items()])
        result += table("考試時間", ["時間", "卷數"],
                        [[names.get(k, k + " 分鐘"), str(v)] for k, v in facts["minutes_by_paper_count"].items()])
    return result


def stacked(title, breakdown, labels):
    blocks, legend = [], []
    for i, (key, item) in enumerate(breakdown.items()):
        share = item["share"]
        name = labels[key]
        if share:
            blocks.append(f'<span class="stack-piece tone-{i % 9}" style="width:{share * 100:.6f}%" '
                          f'title="{name} {pct(share)}"></span>')
        legend.append(f'<li><span class="stack-swatch tone-{i % 9}"></span><span>{name}</span>'
                      f'<strong>{pct(share) if share else "收錄卷未見"}</strong><span>{item["questions"]} 題</span></li>')
    aria = "、".join(f'{labels[k]} {pct(v["share"])}，{v["questions"]} 題' for k, v in breakdown.items())
    return (f'<div class="info-card school-chart"><h3>{title}</h3>'
            f'<div class="school-stack" role="img" aria-label="{escape(aria)}">{"".join(blocks)}</div>'
            f'<ul class="stack-legend">{"".join(legend)}</ul></div>')


def subject_bars(profile, subjects, baseline=None):
    rows = []
    for key, name in subjects.items():
        value = profile["subject_points_share"][key]
        def bar(share, peer=False):
            return (f'<div class="school-bar-line"><span class="school-bar-track">'
                    f'<span class="school-bar-fill {"peer" if peer else ""}" style="width:{share*100:.6f}%"></span>'
                    f'</span><span>{pct(share) if share else "收錄卷未見"}</span></div>')
        body = bar(value)
        if baseline is not None:
            body += bar(baseline[key], True)
        sample = profile["samples"][key]
        rows.append(f'<li><div><strong>{escape(name)}</strong><small>{sample["slots"]} 考次 · {sample["level"]}</small></div>{body}</li>')
    legend = '<p class="small muted">藍｜本校配分　綠｜本站各校平均</p>' if baseline is not None else ""
    return legend + '<ul class="school-bars">' + "".join(rows) + '</ul>'


def preferences(profile, cfg, topics):
    result = []
    for side, title in (("high", "偏高"), ("low", "偏低")):
        items = profile["preferences"][side][:cfg["preference_limit"]]
        def rows(entries):
            return [[escape(topics[x["id"]]["name"]), f'{x["hits"]}/{x["slots"]}' +
                     ('<small>跨卷出題，本頁自算分母</small>' if x["denominator"] == "cross_subject" else ""),
                     pct(x["baseline"]), f'{x["gap"]*100:+.1f} 個百分點'] for x in entries]
        header = ["考點", "本校命中／考次", "本站其他校比例", "差距"]
        preview = cfg["preference_preview"]
        content = table(title, header, rows(items[:preview])) if items else '<p class="muted">無達門檻考點。</p>'
        if len(items) > preview:
            content += disclosure(f"其餘 {len(items) - preview} 項", table(title, header, rows(items[preview:])))
        result.append(f"<h3>{title}</h3>{content}")
    return "".join(result)


def cross_subjects(profile, subjects, topics):
    if not profile["cross_subjects"]:
        return ""
    body = "<h3>跨卷出題</h3><p>以下科目未獨立列於卷面考科，配分來自其他考卷。</p>"
    for key, cross in profile["cross_subjects"].items():
        rows = [[year, number(data["points"]) + " 分" if data["points"] else "收錄卷未見",
                 "、".join(escape(topics[t]["name"]) for t in data["topics"]) or "收錄卷未見"]
                for year, data in sorted(cross["annual"].items())]
        body += disclosure(escape(subjects[key]), table(subjects[key], ["學年", "配分", "命中考點"], rows))
    return body


def dot_table(profile, trends, years, topics):
    rows = []
    for item in trends:
        topic = profile["topics"][item["id"]]
        dots = []
        for year, state in zip(years, topic["dots"]):
            symbol, name = STATES[state]
            dots.append(f'<span class="trend-dot {state}" title="{year}：{name}" aria-label="{year}：{name}">{symbol}</span>')
        rows.append([escape(topics[item["id"]]["name"]), *dots, f'{item["delta_hits"]:+d}'])
    return table("考點十年點陣", ["考點", *map(str, years), "次數差"], rows, "school-dots")


def trends(profile, all_profile, papers, subjects, topics):
    years = all_profile["years"]
    if profile["trend_mode"] == "coverage":
        names = sorted({p["subject_raw"] for p in papers})
        rows = []
        for name in names:
            cells = []
            for year in years:
                entries = [p for p in papers if p["year"] == year and p["subject_raw"] == name]
                state = "hit" if any(p["status"] == "obtained" for p in entries) else "missing" if entries else "no_slot"
                symbol, title = {"hit": ("●", "已取得"), "missing": ("×", "缺卷"), "no_slot": ("—", "無考次")}[state]
                cells.append(f'<span class="trend-dot {state}" aria-label="{year}：{title}" title="{title}">{symbol}</span>')
            rows.append([escape(name), *cells])
        return "<p>● 已取得　× 缺卷　— 無考次</p>" + table("取得卷別", ["取得卷別", *map(str, years)], rows, "school-dots")
    body = ""
    changes = profile["structure_changes"]
    if changes:
        rows = []
        for change in changes:
            def bundles(key):
                return "；".join("＋".join(subjects[s] for s in group) for group in change[key])
            rows.append([str(change["year"]), escape(bundles("before")), escape(bundles("after"))])
        body += "<h3>卷制變化</h3>" + table("卷制變化", ["學年", "前一年", "當年"], rows)
    body += '<p class="small muted">● 命中　○ 未命中　— 無考次　× 缺卷</p>'
    body += (dot_table(profile, profile["trends"]["main"], years, topics)
             if profile["trends"]["main"] else '<p>無達正文門檻考點。</p>')
    if profile["trends"]["detail"]:
        body += disclosure("其他考點", dot_table(profile, profile["trends"]["detail"], years, topics))
    return body


def template_cards(text, claims, cfg, public_text):
    if not text:
        return ""
    refs = list(dict.fromkeys(REFERENCE.findall(text)))
    templates = [cid for cid in refs if claims[cid]["section"] == "template"]
    if not templates:
        return prose(text, claims, public_text)
    if len(templates) > cfg["template_display_limit"]:
        raise ValueError("常態與重現題型超過頁面上限")
    labels = {"regular": "常態題型", "recurring": "重現題型", "repeated": "曾重複"}
    counted = set()

    def card_header(found):
        stats = []
        for cid in found:
            counted.add(cid)
            claim = claims[cid]
            template = claim.get("template", {})
            grade = template.get("grade")
            title = labels.get(grade, "重現題型" if len(claim["hit_years"]) >= cfg["template_recurring_hits"] else "曾重複")
            count = f'{len(claim["hit_years"])}/{template["slots"]} 考次' if "slots" in template else ""
            stats.append(f'<strong>{title} {count}</strong>')
        return " · ".join(stats)

    # Keep heading-led templates together as cards, including their evidence.
    blocks = re.split(r"(?m)(?=^### )", text)
    if len(blocks) > 1:
        cards = []
        for block in blocks:
            found = list(dict.fromkeys(cid for cid in REFERENCE.findall(block) if cid in templates and cid not in counted))
            body = prose(block, claims, public_text)
            if found:
                cards.append(f'<article class="info-card school-chart">{card_header(found)}{body}</article>')
            else:
                cards.append(body)
        return '<div class="school-template-content">' + "".join(cards) + '</div>'

    # A marker on a paragraph or list item attaches its frequency and evidence
    # to that block. The writer's wording is preserved.
    rendered = markdown(public_text(text), heading_shift=1)
    pattern = re.compile(r"<p>.*?</p>", re.S)

    def render_card(match):
        paragraph = match[0]
        found = list(dict.fromkeys(cid for cid in REFERENCE.findall(paragraph) if cid in templates and cid not in counted))
        extra = []
        def replace(reference):
            summary, details = evidence(claims[reference[1]])
            extra.append(details)
            return summary
        body = REFERENCE.sub(replace, paragraph) + "".join(extra)
        if not found:
            return body
        return f'<div class="info-card school-chart">{card_header(found)}{body}</div>'

    rendered = pattern.sub(render_card, rendered)
    rendered = REFERENCE.sub(lambda m: "".join(evidence(claims[m[1]])), rendered)
    return '<div class="markdown school-template-content">' + rendered + '</div>'


def similar_cards(profile, schools, restricted=False):
    if not profile["similar_schools"]:
        return "<p>無相近學校</p>"
    cards = []
    for peer in profile["similar_schools"]:
        entry = profile["similarities"][peer]
        name = escape(schools[peer]) if restricted else f'<a href="school-{peer}.html">{escape(schools[peer])}</a>'   # 交大頁正文不放連結
        cards.append(f'<article class="info-card school-chart"><h3>{name}</h3>'
                     f'<dl class="school-metrics"><dt>考點相關</dt><dd>{entry["correlation"]:.2f}</dd>'
                     f'<dt>作答形式總變差</dt><dd>{entry["format_tv"]:.2f}</dd>'
                     f'<dt>科目配分總變差</dt><dd>{entry["subject_tv"]:.2f}</dd></dl></article>')
    return '<div class="school-card-grid">' + "".join(cards) + '</div>'


def priority_topics(profile, topics, cfg, restricted=False):
    must = [t for t in topics.values() if t["tier"] == "must"
            and profile["topics"][t["id"]]["slots"] >= cfg["sample_full"]]
    if not must:
        return ""
    rows = []
    for topic in must:
        data = profile["topics"][topic["id"]]
        name = escape(topic["name"]) if restricted else f'<a href="{topic["subject"]}.html#{topic["id"]}">{escape(topic["name"])}</a>'
        rows.append(f'<li>{name} '
                    f'<span class="muted small">{data["hits"]}/{data["slots"]} 考次</span></li>')
    return disclosure("本站必考考點", "<ul>" + "".join(rows) + "</ul>")


def methodology(profile, all_profile):
    cfg = all_profile["params"]
    body = (f'<p>資料範圍為 {year_list(all_profile["years"])} 學年已取得且有考點資料的收錄卷。'
            f'本校 {len(profile["years"])} 學年、{profile["papers_tagged"]} 卷，樣本等級 {profile["sample_level"]}。'
            '作答形式及能力依配分加權，題數另列；雙考點依主次權重分配。</p>'
            f'<p>樣本充足 ≥ {cfg["sample_full"]} 考次，偏少 ≥ {cfg["sample_partial"]} 考次，其餘不足。'
            f'同卷衍生科目以 {cfg["derive_min_points"]} 分為門檻。跨卷科目如未列於卷面，偏好以本頁考次為分母。</p>'
            f'<p>偏好須本校 ≥ {cfg["preference_min_slots"]} 考次、其他校合計 ≥ {cfg["other_min_slots"]} 考次，'
            f'至少 {cfg["other_min_schools"]} 校各 ≥ {cfg["other_min_slots_per_school"]} 考次。'
            f'偏高須命中 ≥ {cfg["high_min_hits"]}、差距 ≥ {pct(cfg["high_min_gap"])}、平滑倍數 ≥ {cfg["high_min_lift"]}；'
            f'偏低須其他校比例 ≥ {pct(cfg["low_min_baseline"])}、差距 ≤ −{pct(cfg["low_min_gap"])}、命中 ≤ {cfg["low_max_hits"]}。</p>'
            f'<p>常態題型須 ≥ {cfg["template_min_slots"]} 考次、命中率 ≥ {pct(cfg["template_min_rate"])}，'
            f'兩期各命中 ≥ {cfg["template_min_hits_per_period"]} 次、最近 {cfg["template_last_slots"]} 次至少命中 {cfg["template_min_last_hits"]} 次，並查遍有效學年。'
            f'重現題型 ≥ {cfg["template_recurring_hits"]} 學年，曾重複 ≥ {cfg["template_repeated_hits"]} 學年。</p>'
            f'<p>趨勢兩期各 ≥ {cfg["trend_min_slots_per_period"]} 考次；差 ≥ {cfg["trend_main_gap"]} 次列正文，'
            f'差 {cfg["trend_detail_gap"]} 次列收合明細。'
            f'相似校須至少 {cfg["similar_min_subjects"]} 個共同核心科，各 ≥ {cfg["similar_min_slots"]} 考次，'
            f'考點相關 ≥ {cfg["similar_min_correlation"]:.2f}、科目配分總變差 ≤ {cfg["similar_max_subject_tv"]:.2f}。'
            f'相關計算納入兩校各 ≥ {cfg["correlation_min_slots"]} 考次的核心考點。</p>')
    return disclosure("口徑說明", body)


def school_page(root, school, all_profile, papers, schools, subjects, topics, formats, public_text):
    profile = all_profile["schools"][school]
    papers = [p for p in papers.values() if p["school"] == school and p["in_scope"]]
    restricted = all(private(p) for p in papers)
    content, claims = read_content(root, school), read_claims(root, school)
    for text in content.values():
        for cid in REFERENCE.findall(text):
            if cid not in claims:
                raise ValueError(f"{school}: 找不到 claim {cid}")
    if "攻略卡" in content:
        return guide_school_page(root, school, all_profile, profile, papers, restricted, content, claims,
                                 schools, subjects, topics, formats, public_text)
    def written(title):
        return prose(content.get(title, ""), claims, public_text)
    links = "".join(f'<a class="btn" href="school-{key}.html"'
                    + (' aria-current="page"' if key == school else "") + f'>{escape(name)}</a>'
                    for key, name in schools.items())
    year_span = f'{profile["years"][0]}–{profile["years"][-1]} 學年' if profile["years"] else "收錄卷未見"
    intro = (f'<nav class="school-switch" aria-label="各校切換"><a class="btn" href="schools.html#{school}">← 返回總覽</a>{links}</nav>'
             f'<div class="school-hero info-card"><strong>{year_span}</strong>'
             f'<span>樣本{profile["sample_level"]} · {profile["papers_tagged"]} 卷</span>{written("首屏")}</div>')
    style = stacked("作答形式（配分占比）", profile["formats"], formats)
    if profile["skills"] is not None:
        style += stacked("能力比重（配分占比）", profile["skills"], SKILLS)
    else:
        coverage = profile["skills_coverage"]
        style += (f'<div class="info-card school-chart"><h3>能力比重</h3>'
                  f'<p class="muted">尚未完成核對（待核 {coverage["pending"] + coverage["missing"]} 題）。</p></div>')
    distribution = (subject_bars(profile, subjects, all_profile["subject_share_mean"])
                    + preferences(profile, all_profile["params"], topics) + cross_subjects(profile, subjects, topics))
    blocks = [
        ("structure", "考試結構", exam_structure(profile, papers, restricted)),
        ("style", "出題風格", style + written("出題風格")),
        ("distribution", "考點分布", distribution),
        ("templates", "常態與重現題型", template_cards(content.get("常態與重現題型", ""), claims,
                                                       all_profile["params"], public_text)),
        ("trend", "趨勢解讀" if profile["trend_mode"] != "coverage" else "取得卷別",
         trends(profile, all_profile, papers, subjects, topics) + written("趨勢解讀")),
        ("traps", "陷阱與答題慣例", written("陷阱與答題慣例")),
        ("priority", "準備優先序", subject_bars(profile, subjects) + priority_topics(profile, topics, all_profile["params"], restricted) + written("準備優先序")),
        ("strategy", "作答策略", written("作答策略")),
        ("similar", "相似學校", similar_cards(profile, schools, restricted) + written("相似學校")),
    ]
    toc = [(key, title) for key, title, body in blocks if body]
    return intro + "".join(section(*block) for block in blocks) + methodology(profile, all_profile), toc


def guide_school_page(root, school, all_profile, profile, papers, restricted, content, claims,
                      schools, subjects, topics, formats, public_text):
    """攻略版校頁（GUIDE_BRIEF）：正文是攻略，統計與佐證收進附錄。"""
    style = stacked("作答形式（配分占比）", profile["formats"], formats)
    if profile["skills"] is not None:
        style += stacked("能力比重（配分占比）", profile["skills"], SKILLS)
    appendix = [
        ("考試結構與卷面規則", exam_structure(profile, papers, restricted)),
        ("作答形式與能力", style),
        ("科目配分與考點偏好", subject_bars(profile, subjects, all_profile["subject_share_mean"])
         + preferences(profile, all_profile["params"], topics) + cross_subjects(profile, subjects, topics)),
        ("十年點陣與趨勢" if profile["trend_mode"] != "coverage" else "取得卷別",
         trends(profile, all_profile, papers, subjects, topics)),
        ("本站必考考點", priority_topics(profile, topics, all_profile["params"], restricted)),
        ("相似學校指標", similar_cards(profile, schools, restricted)),
        ("口徑說明", methodology(profile, all_profile)),
    ]
    links = "".join(f'<a class="btn" href="school-{key}.html"'
                    + (' aria-current="page"' if key == school else "") + f'>{escape(name)}</a>'
                    for key, name in schools.items())
    switch = (f'<nav class="school-switch guide-switch" aria-label="各校切換"><a class="btn" href="schools.html#{school}">← 選校導覽</a>'
              f'<details class="switch-more"><summary>換校</summary><div>{links}</div></details></nav>')
    body, toc, _ = guide_page(root, school, all_profile, content, claims, topics, schools, public_text,
                              markdown, evidence, appendix, subjects)
    return switch + body, toc
