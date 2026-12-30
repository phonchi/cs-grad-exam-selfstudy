#!/usr/bin/env python3
"""統計對照表每個英文詞出現在幾份考卷（只用本機的考卷轉檔；結果存進 data/glossary_counts.json）。

只數有考該科的卷；不公開的卷不列入。原卷轉檔不在 repo，所以這支程式只在更新對照表時手動執行。
"""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/site")]
from glossary import read_rows
from school_claims import private


def pattern(word):
    """縮寫分大小寫、整字比對；一般詞不分大小寫，字尾容許複數，空白與連字號互通。"""
    body = r"[\s\-]+".join(map(re.escape, re.split(r"[\s\-]+", word)))
    if re.search(r"[A-Z].*[A-Z]", word) and " " not in word:
        return re.compile(rf"(?<![A-Za-z]){body}s?(?![A-Za-z])")
    if body.endswith("y"):
        body = body[:-1] + "(?:y|ies)"
    return re.compile(rf"(?<![a-z]){body}(?:s|es)?(?![a-z])", re.I)


def main():
    papers = [p for p in json.loads((ROOT / "data/papers.json").read_text(encoding="utf-8"))
              if p["in_scope"] and not private(p)]
    texts, missing = {}, []
    for paper in papers:
        if not paper["local_path"]:  # 沒取得檔案的卷
            continue
        source = ROOT / Path(paper["local_path"].replace("raw/", "work/mineru/", 1)).with_suffix(".md")
        questions = ROOT / f'data/questions/{paper["paper_id"]}.jsonl'
        if not source.is_file() or not questions.is_file():
            missing.append(paper["paper_id"])
            continue
        rows = [json.loads(line) for line in questions.read_text(encoding="utf-8").splitlines() if line.strip()]
        found = {t.split(".")[0] for q in rows if q["scope"] == "in" for t in q["topics"]}
        texts[paper["paper_id"]] = (found, source.read_text(encoding="utf-8", errors="ignore"))
    if missing:
        print("缺轉檔，未列入：", "、".join(missing))
    result = {}
    for path in sorted((ROOT / "content/glossary").glob("[!_]*.md")):
        subject = path.stem
        if subject == "exam_english":
            continue
        corpus = [text for subjects, text in texts.values() if subject in subjects]
        counts = {}
        for item in read_rows(ROOT, subject):
            words = [w for w in [item["en"], *item["alts"]] if len(w) >= 2]
            tests = [pattern(w) for w in words]
            counts[item["en"]] = sum(any(t.search(text) for t in tests) for text in corpus)
        result[subject] = {"papers": len(corpus), "counts": counts}
        print(subject, len(corpus), "卷", len(counts), "詞，未出現", sum(not n for n in counts.values()))
    (ROOT / "data/glossary_counts.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
