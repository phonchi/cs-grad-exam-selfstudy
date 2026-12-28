"""各科名詞中英對照表與「題目常見英文」。

content/glossary/<科>.md 每列：- 英文 | 縮寫或其他寫法 | 中文 | 其他譯名 | 說明 | 考點
說明留空時沿用概念卡「名詞解釋」或步驟「名詞：」的同名解釋，同一個詞不寫兩份。
"""
from html import escape
import json
import re

FIELDS = ("en", "alts", "zh", "others", "note", "topic")


def split_list(text):
    return [part.strip() for part in text.split(";") if part.strip()]


def existing_terms(root, subject):
    """站上已有的名詞解釋：{中文詞: 解釋}。概念卡優先於步驟。"""
    found = {}

    def add(word, meaning):
        plain = re.sub(r"[（(][^（）()]*[）)]", "", word).strip()
        for key in {word.strip(), plain}:
            found.setdefault(key, meaning.strip())

    for path in sorted((root / "content/concepts").glob(f"{subject}.*.md")):
        part = re.search(r"^## 名詞解釋\n(.*?)(?=^## |\Z)", path.read_text(encoding="utf-8"), re.S | re.M)
        for line in part[1].splitlines() if part else ():
            word, sep, meaning = line.strip().removeprefix("- ").partition("＝")
            if sep:
                add(word, meaning)
    guide = root / f"content/subjects/{subject}.md"
    if guide.is_file():
        for line in re.findall(r"^名詞：(.+)$", guide.read_text(encoding="utf-8"), re.M):
            for item in re.split(r"\s[|｜]\s", line):
                word, sep, meaning = item.partition("＝")
                if sep:
                    add(word, meaning)
    return found


def read_rows(root, subject):
    path = root / f"content/glossary/{subject}.md"
    if not path.is_file():
        return []
    rows, group, seen = [], "", set()
    terms = existing_terms(root, subject)
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            group = line[3:].strip()
        elif line.startswith("- "):
            cells = [cell.strip() for cell in line[2:].split("|")]
            if len(cells) != len(FIELDS):
                raise ValueError(f"{path.name}:{number} 欄數應為 {len(FIELDS)}")
            item = dict(zip(FIELDS, cells))
            if not group or not item["en"] or not item["zh"]:
                raise ValueError(f"{path.name}:{number} 缺組名、英文或中文")
            if item["en"].lower() in seen:
                raise ValueError(f"{path.name}:{number} 英文重複：{item['en']}")
            if not item["topic"].startswith(subject + "."):
                raise ValueError(f"{path.name}:{number} 考點不屬於本科：{item['topic']}")
            seen.add(item["en"].lower())
            item["note"] = item["note"] or terms.get(item["zh"], "")
            if not item["note"]:
                raise ValueError(f"{path.name}:{number} 說明留空，但站上沒有「{item['zh']}」的解釋")
            item.update(group=group, alts=split_list(item["alts"]), others=split_list(item["others"]))
            rows.append(item)
    return rows


def glossary_section(root, subject, name, topics, public_text, markdown):
    """Return section HTML, or '' when the subject has no glossary file."""
    rows = read_rows(root, subject)
    if not rows:
        return ""
    path = root / "data/glossary_counts.json"
    counts = json.loads(path.read_text(encoding="utf-8")).get(subject, {}).get("counts", {}) if path.is_file() else {}

    def inline(text):
        return re.sub(r"^<p>|</p>$", "", markdown(public_text(text)).strip())

    groups = {}
    for item in rows:
        groups.setdefault(item["group"], []).append(item)
    bodies = []
    for group, items in groups.items():
        items.sort(key=lambda item: -counts.get(item["en"], 0))
        lines = []
        for item in items:
            if item["topic"] not in topics:
                raise ValueError(f"{subject}: 對照表找不到考點 {item['topic']}")
            alts = f'<small>{escape("、".join(item["alts"]))}</small>' if item["alts"] else ""
            taiwan = [w for w in item["others"] if not w.startswith("陸：")]
            china = [w[2:] for w in item["others"] if w.startswith("陸：")]
            others = "".join(f"<small>{label} {escape('、'.join(words))}</small>"
                             for label, words in (("也叫", taiwan), ("中國譯", china)) if words)
            seen = counts.get(item["en"], 0)
            badge = f'<span class="term-count" title="在有考本科的收錄卷中，出現在 {seen} 份">{seen} 卷</span>' if seen else ""
            lines.append(
                f'<tr><th scope="row" lang="en"><span class="term-word">{escape(item["en"])}</span>{alts}</th>'
                f'<td class="term-zh"><span class="term-word">{escape(public_text(item["zh"]))}</span>{others}</td>'
                f'<td>{inline(item["note"])}</td>'
                f'<td class="term-link">{badge}<a href="#{item["topic"]}">考點</a></td></tr>')
        bodies.append(f'<tbody><tr class="term-group"><th colspan="4" scope="colgroup">{escape(group)}</th></tr>{"".join(lines)}</tbody>')
    return f'''<section id="glossary" class="glossary" data-glossary>
  <h2>名詞中英對照</h2>
  <p class="section-lead">考卷多半用英文出題。先遮住中文，看英文能說出意思，再反過來練。</p>
  <details class="reading" id="glossary-list"><summary>打開{escape(name)}對照表（<span data-term-total>{len(rows)}</span> 詞）</summary>
    <div class="controls-bar">
      <label>搜尋 <input type="search" data-term-search placeholder="英文或中文都可以"></label>
      <button type="button" class="btn" data-term-hide="zh" aria-pressed="false">遮中文</button>
      <button type="button" class="btn" data-term-hide="en" aria-pressed="false">遮英文</button>
      <button type="button" class="btn" data-term-print>列印這張表</button>
    </div>
    <p class="small muted" data-term-status role="status">遮住後，點格子可以看答案。「卷」是這個字出現在幾份收錄卷，同一個字在別科的用法也算在內。</p>
    <div class="lazy-math"><table class="cmp-table term-table"><thead><tr><th scope="col">英文</th><th scope="col">中文</th><th scope="col">白話與提醒</th><th scope="col">去哪裡讀</th></tr></thead>
    {"".join(bodies)}</table></div>
  </details>
</section>'''


def exam_english(root, markdown):
    """題目常見英文：- 英文 | 中文 | 看到它時要做什麼"""
    path = root / "content/glossary/exam_english.md"
    groups, group = {}, ""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            group = line[3:].strip()
        elif line.startswith("- "):
            cells = [cell.strip() for cell in line[2:].split("|")]
            if len(cells) != 3 or not all(cells) or not group:
                raise ValueError(f"{path.name}:{number} 應有英文、中文、提醒三欄")
            groups.setdefault(group, []).append(cells)
    bodies = "".join(
        f'<tbody><tr class="term-group"><th colspan="3" scope="colgroup">{escape(name)}</th></tr>' + "".join(
            f'<tr><th scope="row" lang="en"><span class="term-word">{escape(en)}</span></th>'
            f'<td class="term-zh"><span class="term-word">{escape(zh)}</span></td>'
            f'<td>{re.sub(r"^<p>|</p>$", "", markdown(note).strip())}</td></tr>' for en, zh, note in rows) + '</tbody>'
        for name, rows in groups.items())
    return ('<table class="cmp-table term-table"><thead><tr><th scope="col">英文</th><th scope="col">中文</th>'
            f'<th scope="col">看到時要注意</th></tr></thead>{bodies}</table>')
