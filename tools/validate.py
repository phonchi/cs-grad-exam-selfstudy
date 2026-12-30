#!/usr/bin/env python3
"""Validate generated pages against the published inputs."""

from collections import Counter, defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit


sys.dont_write_bytecode = True
from school_claims import REFERENCE, claim_directory, content_directory, private

ROOT = Path(__file__).resolve().parents[1]
from abbr_check import missing  # noqa: E402
FORBIDDEN = ("本題考", "根據統計", "本報告", "κ", "一致性", "標註", "資料限制", "統計方法", "主標", "副標")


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
        self.history_cards = Counter()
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
        if "data-topic-id" in attrs:
            self.current_topic = attrs["data-topic-id"]
        if "history-index" in attrs.get("class", "").split():
            self.history_cards[self.current_topic] += 1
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

    summary = read_json("analysis/summary.json")
    taxonomy = read_json("data/taxonomy.json")
    subjects = tuple(s["id"] for s in taxonomy["subjects"] if summary["slots"].get(s["id"]))
    papers = read_json("data/papers.json")
    schools = {p["school"] for p in papers if p["in_scope"]}
    school_pages = {f"school-{school}" for school in schools}
    private_prefixes = tuple(p["paper_id"].lower() + "#" for p in papers if private(p))
    pages = {}
    for page in ("index", *subjects, "schools", "quiz", "tips", "sources", *sorted(school_pages)):
        filename = ROOT / f"{page}.html"
        if not filename.is_file():
            check(False, f"未產生 {filename.name}")
            continue
        source = filename.read_text(encoding="utf-8")
        decoded = unquote(source).lower()
        check(not re.search(r"(?<![a-z])raw/", decoded), f"{filename.name} 包含 raw 路徑")
        # 中興 ShowPdf 網址要先在同一工作階段選系所與學年才會出檔，直連只會看到錯誤頁（含 page-data 內的 HTML 片段）
        check("/showpdf/" not in decoded, f"{filename.name} 含無法直連的中興 ShowPdf 網址")
        for word in FORBIDDEN:
            check(word not in source, f"{filename.name} 包含禁用字樣「{word}」")
        check(not re.search(r"nycu-\d{3}-[a-z_0-9-]+#", decoded), f"{filename.name} 含交大題鍵")
        if page in school_pages:
            check(not any(key in decoded for key in private_prefixes), f"{filename.name} 含不公開卷題鍵")
            check(not REFERENCE.search(source), f"{filename.name} 有未解析的 claim 引用")
            if 'class="guide-hero' in source:
                # 攻略頁正文（附錄以外）不放數字統計與禁用詞（GUIDE_BRIEF）
                main = source.split('<section id="appendix">', 1)[0]
                main = re.sub(r"<script.*?</script>|<style.*?</style>", "", main, flags=re.S)
                text = re.sub(r"<[^>]+>", " ", main)
                for pattern, name in ((r"\d+\s*/\s*\d+", "h/n"), (r"\d+(\.\d+)?\s*%", "百分比"),
                                      (r"未載明|一定|穩拿|必出|明年|保證|不考|每年都|幾乎年年", "禁用詞")):
                    found = re.search(pattern, text)
                    check(not found, f"{filename.name} 攻略正文含{name}：{found and found[0]}")
            if page == "school-nycu":
                check("q-nycu-" not in decoded, f"{filename.name} 含交大代表題連結")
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

    for school in sorted(schools):
        content_path = content_directory(ROOT) / f"{school}.md"
        claims_path = claim_directory(ROOT) / f"{school}.json"
        claims = json.loads(claims_path.read_text(encoding="utf-8")) if claims_path.exists() else {}
        if content_path.exists():
            content = content_path.read_text(encoding="utf-8")
            check(all(cid in claims for cid in REFERENCE.findall(content)), f"{school} 有未定義的 claim")
        if school == "nycu":
            check(all("hits" not in claim for claim in claims.values()), "交大 claims 含題目明細")
        for claim in claims.values():
            for hit in claim.get("hits", []):
                pid = hit["key"].split("#", 1)[0]
                paper = next((p for p in papers if p["paper_id"] == pid), None)
                check(paper is not None and not private(paper), f"{school} claims 含不公開卷題目明細")

    # 科目攻略：必考考點都要排進步驟；攻略正文與導讀不放考次與百分比；參考書每筆都要有來源或說明
    references = read_json("data/references.json")
    for subject in subjects:
        guide_path = ROOT / f"content/subjects/{subject}.md"
        if not guide_path.is_file():
            continue
        guide = guide_path.read_text(encoding="utf-8")
        for block in re.split(r"^### ", guide, flags=re.M)[1:]:
            check(re.search(r"^名詞：.+＝", block, re.M), f"{guide_path.name} 步驟「{block.splitlines()[0]}」沒有名詞解釋")
        placed = set(re.findall(r"[a-z]+(?:\.[a-z_0-9]+){2}", "\n".join(re.findall(r"^考點：(.+)$", guide, re.M))))
        must = {t["id"] for t in summary["topics"] if t["subject"] == subject and t["tier"] == "must"}
        check(must <= placed, f"{guide_path.name} 必考考點沒排進步驟：{sorted(must - placed)}")
        plains = [m[1] for p in sorted((ROOT / "content/concepts").glob(f"{subject}.*.md"))
                  if (m := re.search(r"^## 白話導讀\n(.*?)(?=^## )", p.read_text(encoding="utf-8"), re.S | re.M))]
        for pattern, name in ((r"\d+(\.\d+)?\s*\\?[%％]", "百分比"), (r"\d+\s*考次", "考次"), (r"穩拿|必出|保證會考", "禁用詞")):
            found = re.search(pattern, re.sub(r"`[^`\n]*`", "", "\n".join([guide, *plains])))  # 程式碼裡的 % 是取餘數
            check(not found, f"{guide_path.name} 或導讀含{name}：{found and found[0]}")
        for path in sorted((ROOT / "content/concepts").glob(f"{subject}.*.md")):
            parts = dict(re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", path.read_text(encoding="utf-8"), re.S | re.M))
            terms = [line for line in parts.get("名詞解釋", "").splitlines() if line.strip()]
            check("白話導讀" in parts, f"{path.name} 缺白話導讀")
            check(len(terms) >= 4 and all("＝" in line for line in terms), f"{path.name} 名詞解釋不足 4 項或格式不對")
            if parts.get("名詞解釋") and subject in ("net", "sec"):
                check(all(h in parts for h in ("核心觀念", "必背公式與結論", "易混淆", "考前速查")), f"{path.name} 段落不齊")
        for word, _, samples in sum(missing(subject), []):
            check(False, f"{subject}.html 的縮寫 {word} 沒有定義：{samples[0]}")
        glossary = ROOT / f"content/glossary/{subject}.md"
        check(glossary.is_file(), f"{subject} 缺中英對照表")
        if glossary.is_file():
            seen = set()
            for line in glossary.read_text(encoding="utf-8").splitlines():
                if not line.startswith("- "):
                    continue
                cells = [c.strip() for c in line[2:].split("|")]
                check(len(cells) == 6 and re.search(r"[A-Za-z]", cells[0]) and cells[2],
                      f"{glossary.name} 欄位不齊或缺英文、中文：{line[:50]}")
                key = (cells[0].lower(), cells[2])
                check(key not in seen, f"{glossary.name} 重複：{cells[0]}")
                seen.add(key)
                check(cells[-1] in {t["id"] for t in summary["topics"]}, f"{glossary.name} 的考點不存在：{cells[-1]}")
        record = references.get(subject)
        check(record is not None, f"{subject} 缺參考書資料")
        if record:
            check(set(record["schools"]) == schools, f"{subject} 參考書的學校清單不完整")
            for school, item in record["schools"].items():
                check(bool(item.get("entries") or item.get("note")), f"{subject}/{school} 參考書沒有資料也沒有說明")
                check(all(e.get("basis") in ("exam", "course") and e.get("source", "").startswith("http") and e.get("term")
                          for e in item.get("entries", [])), f"{subject}/{school} 參考書缺性質、學期或來源")
            check(all(e.get("source", "").startswith("http") for e in record["books"]), f"{subject} 教科書缺來源")
            check(all(e.get("url", "").startswith("http") for e in record["courses"]), f"{subject} 課程缺網址")

    selected = read_json("data/solutions/selection.json")
    expected_ids = Counter(item["id"] for item in selected)
    check(len(selected) == len(expected_ids) and all(n == 1 for n in expected_ids.values()), "代表題索引的 ID 須唯一")
    found = Counter()
    for subject in subjects:
        if subject in pages:
            expected_subject = Counter(item["id"] for item in selected if item["subject"] == subject)
            check(pages[subject].solutions == expected_subject, f"{subject}.html 的代表題 ID 與索引不符")
            found.update(pages[subject].solutions)
    check(found == expected_ids, f"科目頁未完整渲染 {len(expected_ids)} 題代表題")
    if "quiz" in pages:
        quiz_questions = pages["quiz"].dataset["questions"]
        check(Counter(q["id"] for q in quiz_questions) == expected_ids, "自測題庫與選題索引不符")
        check(all(q["question"].strip() and q["solution"].strip() for q in quiz_questions), "自測有空白題目或詳解")

    topics = summary["topics"]
    expected_history = defaultdict(Counter)
    for filename in (ROOT / "data/questions").glob("*.jsonl"):
        for line in filename.read_text(encoding="utf-8").splitlines():
            if line.strip():
                item = json.loads(line)
                if item["scope"] == "in":
                    expected_history[item["topics"][0]][(item["paper_id"], item["qno"], item["points"])] += 1
    indexed = 0
    checked = 0
    for subject in subjects:
        if subject not in pages:
            continue
        subject_topics = [t for t in topics if t["subject"] == subject]
        page = pages[subject]
        history = page.dataset.get("history", {})
        topic_ids = {t["id"] for t in subject_topics}
        check(set(history) == topic_ids and page.history_cards == Counter(topic_ids),
              f"{subject}.html 的歷年題目索引與考點不符")
        check(set(pages[subject].rates) == {t["id"] for t in subject_topics}, f"{subject}.html 的考點 ID 不符")
        for topic in subject_topics:
            topic_id = topic["id"]
            rate, displayed = pages[subject].rates.get(topic_id, (None, ""))
            expected = topic["appear_rate"]
            check(rate == expected and displayed.endswith("%") and
                  float(displayed[:-1]) == round(expected * 100),
                  f"{subject}.html {topic_id} 出現率錯誤")
            entries = history.get(topic_id, [])
            check(Counter((pid, qno, points) for pid, qno, _format, _summary, points in entries)
                  == expected_history[topic_id], f"{subject}.html {topic_id} 歷年題目不完整")
            paper_data = page.dataset.get("papers", {})
            check(all(pid in paper_data and fmt and description.strip()
                      for pid, _, fmt, description, _ in entries),
                  f"{subject}.html {topic_id} 缺題目摘要、題型或出處")
            hidden = {p["paper_id"] for p in papers if private(p)}
            check(all(description == "不公開卷，只列考點" for pid, _, _, description, _ in entries if pid in hidden),
                  f"{subject}.html {topic_id} 不公開卷出現題目摘要")
            ordered = [paper_data[pid][1] for pid, *_ in entries if pid in paper_data]
            check(ordered == sorted(ordered, reverse=True), f"{subject}.html {topic_id} 學年順序錯誤")
            indexed += len(entries)
            checked += 1
    if "sources" in pages:
        papers = read_json("data/papers.json")
        check(pages["sources"].papers == Counter(p["paper_id"] for p in papers), "來源頁試卷清單不完整")
        rows = re.findall(r'<tr[^>]*data-paper-id="[^"]+"[^>]*>(.*?)</tr>', (ROOT / "sources.html").read_text(encoding="utf-8"), re.S)
        check(rows and all("<a " in r or "未提供公開連結" in r or "官方不公開" in r for r in rows), "來源頁有試卷沒有原卷連結也沒有標示")

    # 題目不得逐字照抄原卷：去掉數學式、程式碼與表格（數據本來就要保留）後，
    # 不得有 30 字以上的敘述與 MinerU 原卷文字相同。原卷轉檔不在 repo 內時略過。
    copied = []
    checked_originals = 0
    for item in selected:
        source = ROOT / item["md_path"]
        if not source.is_file():
            continue
        checked_originals += 1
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

    # Same prose-only 30-character rule for school descriptions.
    compared_school_sources = 0
    for school in sorted(schools - {"nycu"}):
        path = content_directory(ROOT) / f"{school}.md"
        if not path.is_file():
            continue
        prose = path.read_text(encoding="utf-8")
        prose = re.sub(r"```.*?```|\$\$.*?\$\$|\$[^$]*\$|^\|.*$|`[^`]*`", "", prose, flags=re.S | re.M)
        prose = re.sub(r"\s+", "", prose)
        candidates = {prose[i:i + 30] for i in range(max(0, len(prose) - 29))
                      if len(re.findall(r"[\u4e00-\u9fff]", prose[i:i + 30])) >= 10}
        for original_path in (ROOT / "work/mineru" / school).rglob("*.md"):
            compared_school_sources += 1
            original = re.sub(r"\s+", "", original_path.read_text(encoding="utf-8", errors="ignore"))
            matches = sorted(fragment for fragment in candidates if fragment in original)
            check(not matches, f"{path.name} 與 {original_path.relative_to(ROOT)} 有 30 字以上相同：{matches[:1]}")

    if not errors:
        print(f"頁面與資料檢查通過：{len(pages)} 頁、{checked} 個考點、{indexed} 筆歷年題、{len(found)} 題代表題", flush=True)
    leak = subprocess.run([sys.executable, str(ROOT / "tools/leak_scan.py")], cwd=ROOT)
    check(leak.returncode == 0, "防外洩檢查未通過")

    print(f"校頁逐字抄錄檢查：已比對 {compared_school_sources} 份原卷轉檔")
    if errors:
        for message in dict.fromkeys(errors):
            print(f"錯誤：{message}")
        raise SystemExit(1)
    print(f"驗證通過：{len(pages)} 頁、{checked} 個考點出現率與索引、{indexed} 筆歷年題、{len(found)} 題代表題")
    print(f"逐字抄錄檢查：已比對 {checked_originals} 題，缺原卷轉檔 {len(selected) - checked_originals} 題")


if __name__ == "__main__":
    main()
