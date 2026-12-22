"""Render the Markdown subset used by the site content."""

from html import escape
import re
from urllib.parse import unquote, urlsplit


ATOMS = re.compile(
    r"(?m)^( *)(`{3,}|~{3,})[^\n]*\n(.*?)^ *\2[ \t]*$"
    r"|(`+)[^\n]*?\4(?!`)"
    r"|(?<!\\)\$\$[\s\S]+?(?<!\\)\$\$"
    r"|(?<![\\$])\$(?!\$)[^\n]+?(?<!\\)\$(?!\$)",
    re.S,
)
MARKER = re.compile(r"@@(\d+)@@")
BOLD_LINK = re.compile(
    r"\*\*(?=\S)(.+?)(?<=\S)\*\*|\[([^\]]+)\]\((https?://[^\s)]+)\)"
)
LIST_ITEM = re.compile(r"^( *)([-+*]|\d+\.) +(.+)")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
TABLE_DIVIDER = re.compile(r":?-{3,}:?")
DIVIDER = re.compile(r" {0,3}(?:-{3,}|\*{3,}|_{3,})\s*$")


def web_url(value):
    if value:
        url = urlsplit(value)
        if url.scheme in {"https", "http"} and url.netloc:
            return value
    return ""


# 中興官方試題資料庫（histud）的 ShowPdf 網址要先在同一工作階段選系所與學年才會出檔，不能直連；
# 這類卷一律改連查詢頁並列出選單步驟。對方恢復服務後，把 SEARCH_DOWN 改成 False 即可撤下維護提示。
SEARCH_DOWN = False  # 2026-12-20 以瀏覽器查核：查詢頁正常，可選到 111–115 學年並下載
SEARCH_DOWN_NOTE = "2026-12-20 查核時，中興大學官方試題資料庫維護中，暫時無法下載；恢復後請依步驟查詢。"
SEARCH_PATH = "/ShowPdf/"


def needs_search(paper):
    url = web_url(paper.get("source_url"))
    return bool(url) and urlsplit(url).path.startswith(SEARCH_PATH)


def search_steps(paper):
    name = unquote(urlsplit(paper["source_url"]).path[len(SEARCH_PATH):])
    return f"{paper['dept']} → 碩士班 → {paper['year']} 學年 → {name}"


def _link(url, text):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(text)}</a>'


def paper_links(paper, full=False):
    """原卷連結的 HTML。full=True 用在來源表，另外附來源頁；題目旁的出處只放主要連結。"""
    url = web_url(paper.get("source_url"))
    page = web_url(paper.get("source_page"))
    if paper["school"] == "nycu" or paper.get("public") is False:
        # 交大全部與清大 110 起：官方不公開，網站只列考點索引，不提供原卷或題目
        return "官方不公開（只列考點）" if paper.get("status") == "obtained" else "官方不公開、未取得"
    if needs_search(paper):
        if not page:
            raise ValueError(f"{paper['paper_id']} 需要查詢頁卻沒有 source_page")
        html = (_link(page, "原卷查詢頁") + f'<span class="paper-steps">（{escape(search_steps(paper))}）</span>')
        if SEARCH_DOWN:
            html += '<span class="paper-down">（維護中）</span>'
        return html
    if not url:
        return "未提供公開連結"
    parts = [_link(url, "原卷（zip）" if urlsplit(url).path.lower().endswith(".zip") else "原卷")]
    mirror = web_url(paper.get("mirror_url"))
    if mirror:
        parts.append(_link(mirror, "備份"))
    if full and page and page != url:
        parts.append(_link(page, "來源頁"))
    return " · ".join(parts)


def front_matter(source):
    if not source.startswith("---\n"):
        return {}, source
    fields, body = source[4:].split("\n---\n", 1)
    return dict(line.split(": ", 1) for line in fields.splitlines() if ": " in line), body


def solution_sections(source):
    metadata, body = front_matter(source)
    parts = re.split(r"(?m)^## (題目|解答|答案|常見錯誤)\s*$", body)
    sections = dict(zip(parts[1::2], parts[2::2]))
    if list(sections) != ["題目", "解答", "答案", "常見錯誤"] or not all(
        value.strip() for value in sections.values()
    ):
        raise ValueError(f"詳解節次不完整：{metadata.get('id')}")
    return metadata, sections


# 用字元排出來的圖（方框、樹狀、甘特圖），折行就看不懂，改在框內左右捲動
TEXT_DIAGRAM = re.compile(r"\+-{3,}|[├└│┌]|\|<-|^\s*\|.*\|\s*$", re.M)


def markdown(source, heading_shift=0):
    atoms = []

    def protect(match):
        raw = match[0]
        indent = ""
        if match[2]:
            indent = match[1]
            code = "\n".join(re.sub(rf"^ {{0,{len(indent)}}}", "", line) for line in match[3].splitlines())
            entry = ("code-block", code)
        elif match[4]:
            width = len(match[4])
            entry = ("code", raw[width:-width])
        else:
            entry = ("math", raw)
        atoms.append(entry)
        marker = f"@@{len(atoms) - 1}@@"
        return indent + marker

    def restore(match):
        kind, raw = atoms[int(match[1])]
        if kind == "code":
            return f"<code>{escape(raw)}</code>"
        return escape(raw)

    def inline(line):
        parts = []
        pos = 0
        for match in BOLD_LINK.finditer(line):
            parts.append(escape(line[pos:match.start()]))
            if match[1]:
                parts.append(f"<strong>{inline(match[1])}</strong>")
            else:
                parts.append(f'<a href="{escape(web_url(match[3]))}">{escape(match[2])}</a>')
            pos = match.end()
        parts.append(escape(line[pos:]))
        return MARKER.sub(restore, "".join(parts))

    def cells(line):
        line = line.strip().removeprefix("|").removesuffix("|")
        return [cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", line)]

    def table_at(lines, i):
        return (
            i + 1 < len(lines) and "|" in lines[i]
            and all(TABLE_DIVIDER.fullmatch(cell) for cell in cells(lines[i + 1]))
            and len(cells(lines[i])) == len(cells(lines[i + 1]))
        )

    def blocks(lines):
        result = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            atom = MARKER.fullmatch(line.strip())
            if atom and atoms[int(atom[1])][0] == "code-block":
                code = atoms[int(atom[1])][1]
                kind = ' class="text-diagram"' if TEXT_DIAGRAM.search(code) else ""
                result.append(f"<pre{kind}><code>{escape(code)}</code></pre>")
                i += 1
            elif heading := HEADING.match(line):
                level = min(6, len(heading[1]) + heading_shift)
                result.append(f"<h{level}>{inline(heading[2])}</h{level}>")
                i += 1
            elif DIVIDER.fullmatch(line):
                result.append("<hr>")
                i += 1
            elif line.lstrip().startswith(">"):
                quote = []
                while i < len(lines) and lines[i].lstrip().startswith(">"):
                    quote.append(lines[i].lstrip()[1:].removeprefix(" "))
                    i += 1
                result.append(f"<blockquote>{blocks(quote)}</blockquote>")
            elif table_at(lines, i):
                headings, columns = cells(line), []
                i += 2
                while i < len(lines) and "|" in lines[i] and len(row := cells(lines[i])) == len(headings):
                    columns.append("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>")
                    i += 1
                header = "".join(f'<th scope="col">{inline(cell)}</th>' for cell in headings)
                result.append(
                    f'<div class="table-scroll" tabindex="0" role="region" aria-label="表格">'
                    f'<table class="cmp-table"><thead><tr>{header}</tr></thead>'
                    f'<tbody>{"".join(columns)}</tbody></table></div>'
                )
            elif item := LIST_ITEM.match(line):
                indent = len(item[1])
                ordered = item[2].endswith(".")
                tag = "ol" if ordered else "ul"
                start = f' start="{int(item[2][:-1])}"' if ordered else ""
                result.append(f"<{tag}{start}>")
                while (
                    i < len(lines) and (item := LIST_ITEM.match(lines[i]))
                    and len(item[1]) == indent and item[2].endswith(".") == ordered
                ):
                    child_indent = item.start(3)
                    content = [item[3]]
                    i += 1
                    while i < len(lines):
                        following = lines[i]
                        if not following.strip():
                            i += 1
                            content.append("")
                        elif len(following) - len(following.lstrip(" ")) > indent:
                            content.append(following[min(child_indent, len(following) - len(following.lstrip(" "))) :])
                            i += 1
                        else:
                            break
                    result.append(f"<li>{blocks(content)}</li>")
                result.append(f"</{tag}>")
            else:
                paragraph = [line.strip()]
                i += 1
                while i < len(lines) and lines[i].strip():
                    following = lines[i]
                    marker = MARKER.fullmatch(following.strip())
                    if (HEADING.match(following) or LIST_ITEM.match(following) or DIVIDER.fullmatch(following)
                            or following.lstrip().startswith(">") or table_at(lines, i)
                            or (marker and atoms[int(marker[1])][0] == "code-block")):
                        break
                    paragraph.append(following.strip())
                    i += 1
                result.append("<p>" + inline(" ".join(paragraph)) + "</p>")
        return "\n".join(result)

    return blocks(ATOMS.sub(protect, source.expandtabs(4)).splitlines())
