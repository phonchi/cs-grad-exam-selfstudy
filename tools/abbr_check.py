"""找出科目頁上沒有定義的大寫縮寫（含圖上的字）。

用法：python3 tools/abbr_check.py [科目…]，掃描已建置的 <科目>.html；ABBR_PAGES 可改查別的站的頁面。
不是名詞的字（節點名、範例字串）寫在 content/glossary/_skip*.md；向別科借的定義要在 _borrow.md 確認過。兩者都逐筆附理由。
"""
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
import os
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = Path(os.environ.get("ABBR_PAGES", ROOT))
sys.path.insert(0, str(ROOT / "tools/site"))
from abbr import ABBR, MATH, SUBJECTS, VOID, books, define, listed, skipped  # noqa: E402

QUIET = {"code", "pre", "script", "style", "mjx-container", "nav", "select"}


class Words(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.text = [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in VOID:
            quiet = tag in QUIET or attrs.get("id") == "glossary" or "code" in (attrs.get("class") or "").split()
            self.stack.append((tag, quiet))
        if tag not in {"b", "i", "em", "strong", "span", "tspan", "button", "sub", "sup"}:
            self.text.append("\n")

    def handle_endtag(self, tag):
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, data):
        self.text.append(" " if any(q for _, q in self.stack) else data)


def missing(subject):
    """回傳 (沒有定義, 向別科借但沒確認)，各為 [(字, 次數, 例子)]。"""
    parser = Words()
    parser.feed((PAGES / f"{subject}.html").read_text(encoding="utf-8"))
    text = MATH.sub(" ", "".join(parser.text))
    count, where = {False: Counter(), True: Counter()}, defaultdict(list)
    for m in ABBR.finditer(text):
        for word in (m[0],) if m[0] in books()[subject] else m[0].split("/"):
            if len(word) < 2 or re.fullmatch(r"[A-Z]\d+", word) or skipped(word, subject):
                continue
            row, borrowed = define(word, subject)
            if row and (not borrowed or (subject, word) in listed("_borrow.md") or ("*", word) in listed("_borrow.md")):
                continue
            count[borrowed][word] += 1
            if len(where[word]) < 2:
                where[word].append(re.sub(r"\s+", " ", text[max(0, m.start() - 24):m.end() + 24]).strip())
    return [[(w, n, where[w]) for w, n in count[kind].most_common()] for kind in (False, True)]


def main(names):
    bad = 0
    for subject in names or [s for s in SUBJECTS if (PAGES / f"{s}.html").is_file()]:
        none, borrowed = missing(subject)
        bad += len(none) + len(borrowed)
        print(f"== {subject}：{len(none)} 個沒有定義，{len(borrowed)} 個借別科的定義還沒確認")
        for word, n, samples in none:
            print(f"缺\t{word}\t{n}\t{'｜'.join(samples)}")
        for word, n, samples in borrowed:
            print(f"借\t{word}＝{define(word, subject)[0]['zh']}\t{n}\t{'｜'.join(samples)}")
    return bad


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1:])))
