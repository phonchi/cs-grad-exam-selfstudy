"""檢查 data/questions/<paper_id>.jsonl。用法：check_questions.py [paper_id ...]（不帶參數 = 全部）"""
import json, sys, glob, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAX = json.load(open(ROOT / "data/taxonomy.json", encoding="utf-8"))
TOPICS = {t["id"] for s in TAX["subjects"] for u in s["units"] for t in u["topics"]}
PAPERS = {p["paper_id"]: p for p in json.load(open(ROOT / "data/papers.json", encoding="utf-8"))}
FORMATS = {"mc_single", "mc_multi", "tf", "fill", "calc", "proof", "short", "code", "design"}
# v2 停用 programming、network、security、probability。保留舊值供轉換期間檢查既有資料。
SCOPES = {"in", "calculus", "other", "programming", "network", "security", "probability"}
FLAGS = {"ocr_figure", "ocr_garbled", "points_split", "ambiguous_topic", "gap"}
KEYS = {"paper_id", "qno", "points", "format", "topics", "scope", "difficulty", "summary"}


def check(pid):
    errs, warns = [], []
    f = Path(os.environ.get("QDIR", ROOT / "data/questions")) / f"{pid}.jsonl"
    if pid not in PAPERS:
        errs.append("paper_id 不在 data/papers.json")
    if not f.exists():
        return [f"找不到 {f}"], [], 0, 0
    rows, qnos = [], set()
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            errs.append(f"第 {i} 列 JSON 錯誤：{e}")
            continue
        rows.append(r)
        miss = KEYS - r.keys()
        if miss:
            errs.append(f"第 {i} 列缺欄位 {sorted(miss)}")
            continue
        if r["paper_id"] != pid:
            errs.append(f"第 {i} 列 paper_id 不符")
        if r["qno"] in qnos:
            errs.append(f"qno 重複：{r['qno']}")
        qnos.add(r["qno"])
        if r["format"] not in FORMATS:
            errs.append(f"{r['qno']}: format 不合法 {r['format']}")
        if r["scope"] not in SCOPES:
            errs.append(f"{r['qno']}: scope 不合法 {r['scope']}")
        if r["scope"] == "in":
            if not 1 <= len(r["topics"]) <= 2:
                errs.append(f"{r['qno']}: scope=in 時 topics 要 1–2 個")
            bad = [t for t in r["topics"] if t not in TOPICS]
            if bad:
                errs.append(f"{r['qno']}: 未知考點 {bad}")
        elif r["topics"]:
            errs.append(f"{r['qno']}: scope≠in 時 topics 要空")
        if r["difficulty"] not in (1, 2, 3):
            errs.append(f"{r['qno']}: difficulty 要 1–3")
        if not isinstance(r["points"], (int, float, type(None))):
            errs.append(f"{r['qno']}: points 要是數字或 null")
        if not r["summary"] or len(r["summary"]) > 60:
            warns.append(f"{r['qno']}: summary 空白或過長（{len(r['summary'] or '')} 字）")
        bad_flags = set(r.get("flags", [])) - FLAGS
        if bad_flags:
            errs.append(f"{r['qno']}: 未知 flag {sorted(bad_flags)}")
    total = sum(r.get("points") or 0 for r in rows)
    if rows and all(r.get("points") is not None for r in rows) and abs(total - 100) > 0.5:
        warns.append(f"配分總和 {total}（不是 100；若卷面總分本來就不是 100 或有範圍外題目未列，可忽略）")
    if not rows:
        errs.append("沒有任何題目")
    return errs, warns, len(rows), total


def main(ids):
    if not ids:
        ids = sorted(Path(p).stem for p in glob.glob(str(Path(os.environ.get("QDIR", ROOT / "data/questions")) / "*.jsonl")))
    bad = 0
    for pid in ids:
        e, w, n, tot = check(pid)
        print(f"{pid}: rows={n} points={tot:g}" + (" OK" if not e else ""))
        for x in e:
            print("  ERROR", x)
        for x in w:
            print("  WARN ", x)
        bad += bool(e)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
