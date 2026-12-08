#!/usr/bin/env python3
"""Validate generated pages against the published inputs."""

from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SUBJECTS = ("ds", "algo", "co", "os", "dm", "la")
PAGES = ("index", *SUBJECTS, "schools", "quiz", "sources")
FORBIDDEN = ("本題考", "根據統計", "本報告")


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.ids = Counter()
        self.solutions = Counter()
        self.papers = Counter()
        self.links = []
        self.violations = []
        self.rates = {}
        self.dataset = {}
        self.reading_data = False
        self.feed(source)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids[attrs["id"]] += 1
        if "data-solution-id" in attrs:
            self.solutions[attrs["data-solution-id"]] += 1
        if "data-paper-id" in attrs:
            self.papers[attrs["data-paper-id"]] += 1
        if tag == "img":
            self.violations.append("包含 <img>")
        for attr in ("href", "src"):
            if not attrs.get(attr):
                continue
            reference = attrs[attr]
            url = urlsplit(reference)
            if tag == "a" and attr == "href" and not url.scheme and not url.netloc:
                self.links.append(reference)
            local = not (url.scheme or url.netloc)
            if local and unquote(url.path).lower().endswith(".pdf"):
                self.violations.append(f"包含本機 PDF 連結 {reference}")
            if not local and (tag, attr) in {("script", "src"), ("link", "href")} and (
                reference != "https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"
                and not reference.startswith("https://fonts.googleapis.com/css2?")
            ):
                self.violations.append(f"未允許的外部依賴 {reference}")
        if tag == "script" and attrs.get("id") == "page-data":
            self.reading_data = True
        if tag == "li" and "data-topic-id" in attrs:
            self.current_topic = attrs["data-topic-id"]
        if "data-rate" in attrs:
            self.rates[self.current_topic] = [float(attrs["data-rate"]), ""]
            self.reading_rate = True

    def handle_data(self, content):
        if self.reading_data:
            self.dataset = json.loads(content)
        if getattr(self, "reading_rate", False):
            self.rates[self.current_topic][1] += content

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading_data = False
        if tag == "strong":
            self.reading_rate = False


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    errors = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    pages = {}
    for page in PAGES:
        filename = ROOT / f"{page}.html"
        if not filename.is_file():
            check(False, f"未產生 {filename.name}")
            continue
        source = filename.read_text(encoding="utf-8")
        decoded = unquote(source).lower()
        check(not re.search(r"(?<![a-z])raw/", decoded), f"{filename.name} 包含 raw 路徑")
        for word in FORBIDDEN:
            check(word not in source, f"{filename.name} 包含禁用字樣「{word}」")
        page_data = Page(source)
        pages[page] = page_data
        errors.extend(f"{filename.name} {issue}" for issue in page_data.violations)
        check(all(count == 1 for count in page_data.ids.values()), f"{filename.name} 有重複 HTML ID")
    check((ROOT / ".nojekyll").is_file(), "未產生 .nojekyll")
    for name, page in pages.items():
        for reference in page.links:
            url = urlsplit(reference)
            target = Path(url.path).stem if url.path else name
            check(target in pages, f"{name}.html 找不到頁面 {reference}")
            if target in pages and url.fragment:
                check(unquote(url.fragment) in pages[target].ids, f"{name}.html 找不到錨點 {reference}")

    selected = read_json("data/solutions/selection.json")
    expected_ids = Counter(item["id"] for item in selected)
    check(len(selected) == 132 and all(n == 1 for n in expected_ids.values()), "代表題索引須有 132 個唯一 ID")
    found = Counter()
    for subject in SUBJECTS:
        if subject in pages:
            expected_subject = Counter(item["id"] for item in selected if item["subject"] == subject)
            check(pages[subject].solutions == expected_subject, f"{subject}.html 的代表題 ID 與索引不符")
            found.update(pages[subject].solutions)
    check(found == expected_ids, "科目頁未完整渲染 132 題")
    if "quiz" in pages:
        quiz_questions = pages["quiz"].dataset["questions"]
        check(Counter(q["id"] for q in quiz_questions) == expected_ids, "自測題庫與選題索引不符")
        check(all(q["question"].strip() and q["solution"].strip() for q in quiz_questions), "自測有空白題目或詳解")

    topics = read_json("analysis/summary.json")["topics"]
    checked = 0
    for subject in SUBJECTS:
        if subject not in pages:
            continue
        subject_topics = [t for t in topics if t["subject"] == subject]
        check(set(pages[subject].rates) == {t["id"] for t in subject_topics}, f"{subject}.html 的考點 ID 不符")
        for topic in subject_topics:
            topic_id = topic["id"]
            rate, displayed = pages[subject].rates.get(topic_id, (None, ""))
            expected = topic["appear_rate"]
            check(rate == expected and displayed.endswith("%") and
                  float(displayed[:-1]) == round(expected * 100),
                  f"{subject}.html {topic_id} 出現率錯誤")
            checked += 1
    if "sources" in pages:
        papers = read_json("data/papers.json")
        check(pages["sources"].papers == Counter(p["paper_id"] for p in papers), "來源頁試卷清單不完整")

    # 題目不得逐字照抄原卷：去掉數學式、程式碼與表格（數據本來就要保留）後，
    # 不得有 30 字以上的敘述與 MinerU 原卷文字相同。原卷轉檔不在 repo 內時略過。
    copied = []
    for item in selected:
        source = ROOT / item["md_path"]
        if not source.is_file():
            continue
        text = (ROOT / "data/solutions" / item["subject"] / f'{item["id"]}.md').read_text(encoding="utf-8")
        question = re.search(r"## 題目\s*(.*?)\n## ", text, re.S)
        prose = question.group(1) if question else ""
        prose = re.sub(r"```.*?```|\$\$.*?\$\$|\$[^$]*\$|^\|.*$|`[^`]*`", "", prose, flags=re.S | re.M)
        prose = re.sub(r"\s+", "", prose)
        original = re.sub(r"\s+", "", source.read_text(encoding="utf-8", errors="ignore"))
        if any(prose[i:i + 30] in original and len(re.findall(r"[\u4e00-\u9fff]", prose[i:i + 30])) >= 10
               for i in range(max(0, len(prose) - 29))):   # 只算中文敘述，英文術語相同不算
            copied.append(item["id"])
    check(not copied, f"題目敘述與原卷有 30 字以上相同：{copied}")

    if errors:
        for message in dict.fromkeys(errors):
            print(f"錯誤：{message}")
        raise SystemExit(1)
    print(f"驗證通過：{len(pages)} 頁、{checked} 個考點出現率、{len(found)} 題代表題")


if __name__ == "__main__":
    main()
