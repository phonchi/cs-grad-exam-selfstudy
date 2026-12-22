#!/usr/bin/env python3
"""Check publication artifacts against the private NYCU text corpus."""
import argparse
from collections import defaultdict
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\U00020000-\U0002fa1f]+")
WORD = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
WORD_GAP = re.compile(r"[\s,.;:!?\"“”‘’()\[\]—–-]*")


def grams(value, han=8, eng=5):
    for run in HAN.findall(re.sub(r"\s+", "", value)):
        for i in range(len(run) - han + 1):
            yield run[i:i + han]
    # A run of English words may contain punctuation and whitespace. Numerical
    # data, LaTeX commands, operators, identifiers and isolated algebra symbols
    # break the run (they are not English words).
    words = []
    previous = 0
    for match in WORD.finditer(value):
        word = match[0].lower()
        if not WORD_GAP.fullmatch(value[previous:match.start()]):
            words.clear()
        previous = match.end()
        if len(word) == 1 and word not in {"a", "i"}:
            words.clear()
            continue
        if match.start() and value[match.start() - 1] == "\\":
            words.clear()
            continue
        words.append(word)
        if len(words) >= eng:
            yield " ".join(words[-eng:])


def json_text(value):
    if isinstance(value, str):
        yield value
        if re.search(r"<[a-zA-Z][^>]*>", value):
            yield from html_text(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from json_text(item)
    elif isinstance(value, list):
        for item in value:
            yield from json_text(item)


class PublicationText(HTMLParser):
    BLOCKS = {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6",
              "li", "td", "th", "tr", "br", "hr", "pre", "summary", "details",
              "nav", "header", "footer", "main", "text", "title", "option"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.visible = []
        self.document_text = []
        self.mode = None

    def flush(self):
        if self.visible:
            text = "".join(self.visible)
            self.parts.append(text)
            self.document_text.append(text)
            self.visible.clear()

    def handle_starttag(self, tag, attrs):
        self.parts.extend(value for _, value in attrs if value is not None)
        if tag in self.BLOCKS or tag in {"script", "style"}:
            self.flush()
        if tag == "script":
            self.mode = "json" if "json" in dict(attrs).get("type", "") else "script"
        elif tag == "style":
            self.mode = "style"

    def handle_endtag(self, tag):
        if tag in self.BLOCKS or tag in {"script", "style"}:
            self.flush()
        if tag in {"script", "style"}:
            self.mode = None

    def handle_data(self, data):
        if self.mode == "json":
            self.parts.extend(json_text(json.loads(data)))
        elif self.mode is None:
            self.visible.append(data)

    def handle_comment(self, data):
        self.parts.append(unescape(data))


def html_text(source):
    parser = PublicationText()
    parser.feed(source)
    parser.close()
    parser.flush()
    yield from parser.parts
    yield "\n".join(parser.document_text)


def sources(root, with_solutions=True):
    for path in sorted((root / "data/questions").glob("nycu-*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                yield json.loads(line).get("summary") or ""
    for path in sorted((root / "work/mineru/nycu").rglob("*")):
        if path.is_file():
            yield path.read_text(encoding="utf-8", errors="ignore")
    if with_solutions:
        for path in sorted((root / "solutions_full/src").glob("nycu-*.md")):
            yield path.read_text(encoding="utf-8")


def whitelist(root, han=8, eng=5):
    taxonomy = json.loads((root / "data/taxonomy.json").read_text(encoding="utf-8"))
    names = []
    for subject in taxonomy["subjects"]:
        names.append(subject["name"])
        for unit in subject["units"]:
            names.append(unit["name"])
            names.extend(topic["name"] for topic in unit["topics"])
    path = root / "tools/leak_whitelist.txt"
    if path.is_file():
        names.extend(line.strip() for line in path.read_text(encoding="utf-8").splitlines()
                     if line.strip() and not line.lstrip().startswith("#"))
    return {gram for name in names for gram in grams(name, han, eng)}


def artifacts(root):
    yield from sorted(root.glob("*.html"))
    yield from sorted((root / "analysis").glob("*.json"))
    for path in sorted((root / "data/schools").rglob("*")):
        # Private facts are explicitly excluded by publish.sh.
        if path.is_file() and path != root / "data/schools/facts-nycu.jsonl":
            yield path


def artifact_text(path):
    data = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        yield from html_text(data)
    elif path.suffix == ".json":
        yield from json_text(json.loads(data))
    elif path.suffix == ".jsonl":
        for line in data.splitlines():
            if line.strip():
                yield from json_text(json.loads(line))
    else:
        yield data


# 兩層檢查：
# 全站：中文 15 字／英文 8 詞，比對交大摘要與原卷 OCR（詳解是本站自撰的中文說明，與通用概念文字必然重疊，不列入全站比對）。
# 交大專屬輸出（交大校頁、交大結論檔）：中文 8 字／英文 5 詞，比對摘要、原卷與詳解。
TIERS = (
    ("全站", 15, 8, False, None),
    ("交大專屬", 8, 5, True, ("school-nycu.html", "data/schools/claims/nycu.json")),
)


def scan(root, published=None):
    published = published or root
    total = 0
    for label, han, eng, with_solutions, only in TIERS:
        source_grams = {gram for value in sources(root, with_solutions) for gram in grams(value, han, eng)}
        if not source_grams:
            print("無不公開卷來源")
            return True
        forbidden = source_grams - whitelist(root, han, eng)
        hits = defaultdict(set)
        for path in artifacts(published):
            rel = path.relative_to(published).as_posix()
            if only and rel not in only:
                continue
            for value in artifact_text(path):
                hits[rel].update(set(grams(value, han, eng)) & forbidden)
        for rel, matches in hits.items():
            if matches:
                print(f"[{label}] {rel}: {', '.join(sorted(matches))}")
        total += sum(map(len, hits.values()))
    print(f"防外洩檢查：{total} 筆片段命中" if total else "防外洩檢查通過")
    return not total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="私有來源所在 repo")
    parser.add_argument("--published", type=Path, help="待發布的快照目錄")
    args = parser.parse_args()
    raise SystemExit(0 if scan(args.root, args.published) else 1)


if __name__ == "__main__":
    main()
