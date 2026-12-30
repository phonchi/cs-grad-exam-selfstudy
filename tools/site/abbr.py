"""內文縮寫：判斷有沒有定義（給 abbr_check、validate 用），並讓每張卡第一次出現的縮寫可以點。

定義先找本科對照表；本科沒有時，別科剛好只有一個意思才借用，借用的字要列在 content/glossary/_borrow.md 確認過。
"""
from functools import lru_cache
from html import escape, unescape
from pathlib import Path
import re

from glossary import read_rows

ROOT = Path(__file__).resolve().parents[2]
SUBJECTS = ("ds", "algo", "co", "os", "dm", "la", "net", "sec", "prob", "prog")
ABBR = re.compile(r"(?<![A-Za-z0-9_$\\'’.])[A-Z][A-Za-z]?[A-Z0-9]*[A-Z][A-Z0-9]*(?:/[A-Z][A-Z0-9]*)*(?![A-Za-z0-9_])")
MATH = re.compile(r"(\$\$.*?\$\$|\\\[.*?\\\]|\\\(.*?\\\)|\$[^$\n]{1,200}\$)", re.S)
VOID = {"br", "img", "input", "hr", "meta", "link", "wbr", "path", "rect", "circle", "col"}
# 這些標籤裡不加連結：程式碼、連結與按鈕、標題、圖（圖下已有名詞列）、對照表本身
OFF = {"a", "button", "code", "pre", "h1", "h2", "h3", "h4", "h5", "h6", "summary", "label", "script", "style", "svg", "figure", "select", "nav", "dt"}
SCOPE = re.compile(r'<(?:article|details)\b[^>]*\bid="')     # 每張步驟卡、考點卡各算一次「第一次出現」


@lru_cache(None)
def books():
    """{科目: {縮寫或英文: 對照表的一列}}"""
    return {s: {word: row for row in read_rows(ROOT, s) for word in (row["en"], *row["alts"])} for s in SUBJECTS}


@lru_cache(None)
def listed(pattern):
    """讀 _skip*.md 或 _borrow.md：{(科目或 *, 字): 理由}"""
    out = {}
    for path in sorted((ROOT / "content/glossary").glob(pattern)):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("- "):
                subject, words, why = (c.strip() for c in line[2:].split("|"))
                if not why:
                    raise ValueError(f"{path.name} 沒寫理由：{line}")
                out.update({(subject, word): why for word in words.split()})
    return out


def define(word, subject):
    """回傳 (對照表的一列, 是不是向別科借的)；沒有定義回傳 (None, False)。"""
    for form in (word, word[:-1] if word.endswith("s") else word):
        if form in books()[subject]:
            return books()[subject][form], False
        found = {id(b[form]): b[form] for b in books().values() if form in b}
        if found and len({row["zh"] for row in found.values()}) == 1:
            return next(iter(found.values())), True
    return None, False


def skipped(word, subject):
    skip = listed("_skip*.md")
    return (subject, word) in skip or ("*", word) in skip


def link_terms(html, subject):
    """回傳 (加了可點縮寫的 HTML, {縮寫: [英文, 中文, 說明]})。"""
    used, seen, stack, out = {}, set(), [], []

    def replace(match):
        word = match[0]
        if word in seen or len(word) < 2 or skipped(word, subject):
            return word
        row, _ = define(word, subject)
        if not row:
            return word
        seen.add(word)
        used[word] = [row["en"], row["zh"], re.sub(r"`([^`]+)`", r"\1", row["note"])]
        return f'<button type="button" class="term" data-term="{escape(word)}">{word}</button>'

    for part in re.split(r"(<!--.*?-->|<[^>]+>)", html, flags=re.S):
        tag = re.match(r"<(/?)([a-zA-Z][\w-]*)", part)
        if not tag:
            if stack and any(off for _, off in stack) or part.startswith("<!--"):
                out.append(part)
            else:
                out.append("".join(p if i % 2 else ABBR.sub(replace, p) for i, p in enumerate(MATH.split(part))))
            continue
        name = tag[2].lower()
        if tag[1]:
            while stack and stack.pop()[0] != name:
                pass
        elif name not in VOID and not part.endswith("/>"):
            if SCOPE.match(part):
                seen.clear()
            stack.append((name, name in OFF or 'id="glossary"' in part or 'class="mjx' in part))
        out.append(part)
    return "".join(out), used
