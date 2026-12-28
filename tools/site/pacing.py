"""作答節奏：各校每節時間、近年題型與配速。時間來自 data/exam_schedule.json（116 簡章），題型與倒扣來自收錄卷。"""
from html import escape
import json
import re

from school_claims import REFERENCE
from site_markup import web_url

KINDS = {"mc_single": "單選", "mc_multi": "複選", "tf": "是非", "short": "簡答", "calc": "計算",
         "proof": "證明", "code": "程式", "design": "設計", "fill": "填充"}
RESERVE = 10  # 留給檢查與謄答案的分鐘數


def minutes_text(value):
    return f"{value:.1f}".rstrip("0").rstrip(".")


def per_point(minutes):
    return (minutes - RESERVE) / 100


def lead(entry):
    minutes = entry.get("minutes")
    if not minutes:
        return '<p class="pace-lead">116 學年每節考幾分鐘：未查到，請以簡章為準。</p>'
    rate = per_point(minutes)
    link = (f'<a href="{escape(web_url(entry["minutes_source"]))}" target="_blank" rel="noopener noreferrer">'
            f'{escape(entry["minutes_basis"])}</a>')
    return (f'<p class="pace-lead">每節 {minutes} 分鐘。留 {RESERVE} 分鐘檢查，5 分的題大約 {minutes_text(rate * 5)} 分鐘，'
            f'10 分的題大約 {minutes_text(rate * 10)} 分鐘。</p><p class="small muted">時間依據：{link}。以滿分 100 分換算。</p>')


def recent_papers(root, profile, entry, keep=3):
    """最近幾個收錄學年的卷；116 已不考的科目不列。"""
    allowed = set(entry.get("subjects") or [])
    core = {"ds", "algo", "co", "os", "dm", "la"}
    papers = [p for p in profile["papers"]
              if not allowed or not (set(p["subjects"]) & core) - allowed - {"algo"}]
    years = sorted({p["year"] for p in papers}, reverse=True)[:keep]
    return [p for p in papers if p["year"] in years], sorted(years)


def pace_table(root, papers):
    facts = {}
    for line in (root / "data/schools/facts.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            item = json.loads(line)
            facts.setdefault(item["paper_id"], []).append(item.get("penalty") or "")
    groups = {}
    for paper in papers:
        groups.setdefault(paper["name"], []).append(paper)
    rows = []
    for name, items in groups.items():
        points, penalties, free = {}, [], []
        for paper in items:
            text = (root / f'data/questions/{paper["paper_id"]}.jsonl').read_text(encoding="utf-8")
            for q in map(json.loads, filter(None, map(str.strip, text.splitlines()))):
                points[q["format"]] = points.get(q["format"], 0) + (q["points"] or 0)
            if any(re.search(r"扣", p) and not re.search(r"不倒扣|規定扣分", p) for p in facts.get(paper["paper_id"], ())):
                penalties.append(paper["year"])
            elif any(re.search(r"不倒扣|零分|得0分", p) for p in facts.get(paper["paper_id"], ())):
                free.append(paper["year"])
        total = sum(points.values()) or 1
        main = [KINDS[k] for k, v in sorted(points.items(), key=lambda kv: -kv[1]) if v / total >= .15][:3]
        notes = [f'{"、".join(map(str, y))} {word}' for y, word in ((penalties, "有"), (free, "寫明不倒扣")) if y]
        latest = max(items, key=lambda p: p["year"])
        rows.append(f'<tr><th scope="row">{escape(name)}</th><td>{"、".join(main)}</td>'
                    f'<td>{latest["questions"]} 小題<small>{latest["year"]} 學年</small></td>'
                    f'<td>{"<br>".join(notes) or "卷面未寫"}</td></tr>')
    return ('<div class="table-scroll" tabindex="0" role="region" aria-label="各卷題型與倒扣">'
            '<table class="cmp-table pace-table"><thead><tr><th scope="col">卷</th><th scope="col">主要題型</th>'
            '<th scope="col">題量</th><th scope="col">答錯倒扣</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def pace_section(guide, root, text, profile, entry):
    """校頁的「作答節奏」。text 是 content/schools 裡的同名段落。"""
    if not text:
        return ""
    tips = "".join(f'<li><strong>{guide.inline(m[1])}</strong>：{guide.inline(m[2])}{guide.basis(m[0])}</li>'
                   for m in re.finditer(r"^- (.+?)\s*[|｜]\s*(.+)$", text, re.M))
    drill = re.search(r"^練法[：:]\s*(.+)$", text, re.M)
    if not tips or not drill:
        raise ValueError(f"{guide.school}: 作答節奏缺條列或練法")
    papers, years = recent_papers(root, profile, entry)
    span = "、".join(map(str, years))
    return (lead(entry) + f'<p class="small muted">題型與倒扣整理自 {span} 學年收錄卷，考場上以當天卷面為準。</p>'
            + pace_table(root, papers) + f'<ul class="pace-tips">{tips}</ul>'
            f'<p class="pace-drill"><strong>這樣練</strong>：{guide.inline(drill[1])}</p>')


def change_notice(guide, text):
    """考科異動公告：放在校頁最上方。"""
    if not text:
        return ""
    return f'<div class="exam-change" id="exam-change">{guide.md(guide.public_text(REFERENCE.sub("", text)))}</div>'


def all_schools_table(schools, schedule):
    rows = []
    for school, name in schools.items():
        entry = schedule[school]
        minutes = entry.get("minutes")
        source = f'<a href="{escape(web_url(entry["minutes_source"]))}" target="_blank" rel="noopener noreferrer">{escape(entry["minutes_basis"])}</a>'
        cells = ([f"{minutes} 分鐘", f"{minutes_text(per_point(minutes) * 5)} 分鐘", f"{minutes_text(per_point(minutes) * 10)} 分鐘", source]
                 if minutes else ["未查到", "—", "—", f'<a href="{escape(web_url(entry["source"]))}" target="_blank" rel="noopener noreferrer">請查簡章</a>'])
        rows.append(f'<tr data-school="{school}"><th scope="row"><a href="school-{school}.html">{escape(name)}</a></th>'
                    + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    return ('<div class="table-scroll" tabindex="0" role="region" aria-label="各校每節時間"><table class="cmp-table">'
            '<thead><tr><th scope="col">學校</th><th scope="col">專業科目每節</th><th scope="col">5 分題</th>'
            f'<th scope="col">10 分題</th><th scope="col">依據</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
