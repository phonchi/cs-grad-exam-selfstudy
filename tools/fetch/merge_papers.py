"""合併 data/papers/<school>.json → data/papers.json，加上 in_scope 判定並從磁碟驗證 sha256。

收錄規則（2026-12-07 定案）：只收各校資工所一般考試「主組」的卷。
- 排除：只屬乙組的卷（中興乙組 AI 資安、中山乙組工程數學）、中山資訊安全碩士班。
- 甲乙組共用的卷算主組。
來源等級：A 官方、B 公開二手、U 使用者提供（來源未載明）。
"""
import json, hashlib, glob, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHOOLS = {"ntu": "臺大", "ntnu": "臺師大", "ncu": "中央", "nccu": "政大",
           "nchu": "中興", "ccu": "中正", "nsysu": "中山", "ntut": "北科"}


def in_scope(p):
    g = p["group"] or ""
    if "資訊安全碩士班" in g:
        return False, "中山資訊安全碩士班，非資工所主組"
    if "乙組" in g and "甲組" not in g:
        return False, "只屬乙組，非主組"
    return True, None


def main():
    papers, errors = [], []
    for f in sorted(glob.glob(str(ROOT / "data/papers/*.json"))):
        for p in json.load(open(f, encoding="utf-8")):
            ok, why = in_scope(p)
            p["in_scope"], p["scope_note"] = ok, why
            p["school_name"] = SCHOOLS[p["school"]]
            if p["status"] == "obtained":
                lp = ROOT / p["local_path"]
                if not lp.exists():
                    errors.append(f"{p['paper_id']}: 檔案不存在 {lp}")
                elif hashlib.sha256(lp.read_bytes()).hexdigest() != p["sha256"]:
                    errors.append(f"{p['paper_id']}: sha256 不符")
            papers.append(p)
    ids = [p["paper_id"] for p in papers]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        errors.append(f"重複 paper_id: {sorted(dup)}")
    papers.sort(key=lambda p: (p["school"], -p["year"], p["paper_id"]))
    (ROOT / "data/papers.json").write_text(json.dumps(papers, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"papers={len(papers)} in_scope={sum(p['in_scope'] for p in papers)} "
          f"obtained_in_scope={sum(p['in_scope'] and p['status']=='obtained' for p in papers)}")
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
