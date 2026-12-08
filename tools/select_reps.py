"""P5 代表題選題：每科取「出現率 × (1+配分占比)」前 N 個考點，每個考點選 2 題。
規則：主標＝該考點、scope=in、避開 ocr flag 與已知原卷疑義、配分 ≥ 4（或未標配分）、
兩題來自不同學校，各校題數平衡，優先計算、設計、證明題，其次申論、選擇題，最後是非題；同等級時近年優先。
輸出：data/solutions/selection.json
"""
import json, glob, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
N_TOPICS = 11
PER_TOPIC = 2
BAD = {("ntu-110-dm_la", "6(a)"), ("nchu-109-dm_la-A", "6"), ("nchu-111-ds_algo_co_os-A", "9-I")}
FMT_RANK = {"calc": 0, "design": 0, "proof": 0, "short": 1, "code": 1, "fill": 1, "mc_single": 1, "mc_multi": 1, "tf": 5}
SUBJ = ["ds", "algo", "co", "os", "dm", "la"]
# v2 加考四科：考點少、只有部分學校考，各取較少考點。用 --only 只重選指定科目，其他科的既有選題保留不動。
N_BY_SUBJ = {"prog": 6, "net": 5, "sec": 4, "prob": 3}
BAD |= {("ntut-113-prog", "*"), ("ntut-114-prog", "2-6"), ("ntut-112-prog", "5-2")}


def main(only=None):
    subjects = only or SUBJ
    summ = json.load(open(ROOT / "analysis/summary.json", encoding="utf-8"))
    papers = {p["paper_id"]: p for p in json.load(open(ROOT / "data/papers.json", encoding="utf-8"))}
    qs = []
    for f in glob.glob(str(ROOT / "data/questions/*.jsonl")):
        qs += [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    sel = []
    used = collections.Counter()   # 各校已選題數，用來平衡學校分布
    for s in subjects:
        topics = [t for t in summ["topics"] if t["subject"] == s and ".misc." not in t["id"]]
        topics.sort(key=lambda t: -(t["appear_rate"] * (1 + t["points_share"])))
        for rank, t in enumerate(topics[:N_BY_SUBJ.get(s, N_TOPICS)], 1):
            cands = []
            for q in qs:
                if q["scope"] != "in" or q["topics"][0] != t["id"]:
                    continue
                if (q["paper_id"], q["qno"]) in BAD or (q["paper_id"], "*") in BAD or {"ocr_figure", "ocr_garbled"} & set(q.get("flags", [])):
                    continue
                if q["points"] is not None and q["points"] < 4:
                    continue
                p = papers[q["paper_id"]]
                cands.append((FMT_RANK.get(q["format"], 4), -p["year"], -(q["points"] or 0), q, p))
            cands.sort(key=lambda c: (c[0], used[c[4]["school"]] // 3, c[1], c[2]))
            picked, schools = [], set()
            for c in cands:
                if c[4]["school"] in schools:
                    continue
                picked.append(c)
                schools.add(c[4]["school"])
                used[c[4]["school"]] += 1
                if len(picked) == PER_TOPIC:
                    break
            for i, (_, _, _, q, p) in enumerate(picked, 1):
                sel.append({
                    "id": f"{t['id']}-{i}", "subject": s, "topic": t["id"], "topic_name": t["name"], "topic_rank": rank,
                    "paper_id": q["paper_id"], "school": p["school"], "school_name": p["school_name"], "year": p["year"],
                    "qno": q["qno"], "points": q["points"], "format": q["format"], "summary": q["summary"],
                    "source_url": p["source_url"], "source_page": p["source_page"], "local_path": p["local_path"],
                    "md_path": "work/mineru/" + p["local_path"][4:-4] + ".md",
                })
            if len(picked) < PER_TOPIC:
                print(f"WARN {t['id']}: 只找到 {len(picked)} 題合格")
    out = ROOT / "data/solutions/selection.json"
    if only:
        keep = [x for x in json.load(open(out, encoding="utf-8")) if x["subject"] not in only]
        sel = keep + sel
    out.write_text(json.dumps(sel, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("selected", len(sel), dict(collections.Counter(x["subject"] for x in sel)))


if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    main(args[args.index("--only") + 1:] if "--only" in args else None)
