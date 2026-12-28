"""「學校 × 考點」表：哪些學校要讀這一科、各考什麼。數字由 data/questions 自動算出。"""
from collections import defaultdict
from html import escape
import json


def matrix(root, subject, topics, schools, papers, public_text):
    """topics：考點代號 → 考點資料（本科）。題數以小題計；一題對到多個考點時，各考點都算一題。"""
    lead_text = (root / f"content/matrix/{subject}.md")
    if not lead_text.is_file():
        return ""
    cells, years = defaultdict(set), sorted({p["year"] for p in papers.values()})
    recent = set(years[-5:])
    credit = defaultdict(float)
    for path in sorted((root / "data/questions").glob("*.jsonl")):
        paper = papers.get(path.stem)
        if not paper or paper["school"] not in schools:
            continue
        for q in map(json.loads, filter(None, map(str.strip, path.read_text(encoding="utf-8").splitlines()))):
            mine = [t for t in q["topics"] if t in topics]
            for topic in mine:
                cells[topic, paper["school"]].add((path.stem, q["qno"], paper["year"]))
            credit[paper["school"], paper["year"]] += (q["points"] or 0) * len(mine) / max(1, len(q["topics"]))
    total = {s: sum(len(cells[t, s]) for t in topics) for s in schools}
    columns = sorted((s for s in schools if total[s]), key=lambda s: -total[s])
    rows = []
    for topic in sorted(topics, key=lambda t: -sum(len(cells[t, s]) for s in columns)):
        found = [cells[topic, s] for s in columns]
        if not any(found) or topic.split(".")[1] == "misc":
            continue
        body = "".join(f'<td>{len(items)} 題<small>近五年 {sum(y in recent for _, _, y in items)}</small></td>' if items else "<td>—</td>"
                       for items in found)
        rows.append(f'<tr><th scope="row"><a href="#{topic}">{escape(public_text(topics[topic]["name"]))}</a></th>{body}</tr>')
    last = years[-3:]
    point = "".join("<td>" + "<br>".join(f'{y}：{credit[s, y]:g} 分' if credit[s, y] else f"{y}：無" for y in last) + "</td>"
                    for s in columns)
    none = [name for s, name in schools.items() if not total[s]]
    head = "".join(f'<th scope="col"><a href="school-{s}.html">{escape(schools[s])}</a></th>' for s in columns)
    return (f'<section id="who"><h2>哪些學校會考</h2><p>{escape(lead_text.read_text(encoding="utf-8").strip())}</p>'
            '<details class="reading"><summary>看各校、各考點的題數</summary><div class="table-scroll" tabindex="0" role="region" aria-label="各校考過的考點"><table class="cmp-table who-table">'
            f'<thead><tr><th scope="col">考點</th>{head}</tr></thead><tbody>{"".join(rows)}'
            f'<tr class="who-points"><th scope="row">近三年這科占幾分</th>{point}</tr></tbody></table></div>'
            f'<p class="small muted">題數是 {years[0]}–{years[-1]} 學年收錄卷的小題數，一題可能同時算進兩個考點。各校收錄年數不同。'
            + (f'收錄卷裡沒看到這科的學校：{"、".join(map(escape, none))}。' if none else "") + '</p></details></section>')
