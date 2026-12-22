"""P4 頻率分析：讀 data/papers.json、data/questions/*.jsonl、data/taxonomy.json，輸出 analysis/。

統計單位
- 「考次」slot = (學校, 學年, 科目)，只要該年該校有一份主組、已取得的卷涵蓋這一科就算一個考次。
  分母因此依學校實際有考的科目而定（例如政大不考計組、中山甲組不考線代，都不進分母）。
- 出現率 appear_rate = 該考點（作為主標）至少出現一次的考次數 ÷ 該科考次數；分子只取分母內的考次。
  跨科命中（例如中山資結卷裡的演算法題、政大 OS 卷裡的計組題）另列在 outside_hits，不進出現率。
- 配分占比 points_share = 該考點分到的分數 ÷ 該科總分（同一批考次）。
  題目有兩個考點時，主標分 70%、副標分 30%；只有一個考點則全拿。
  卷上沒寫配分的題，用該卷剩餘分數（以 100 計）平均分給沒寫配分的題。
- 趨勢：近五年（111–115）與前五年（106–110）的出現率差。
- v2 加考四科（prog、net、sec、prob）：這幾科常夾在別科的卷裡，所以考次依標註推導，
  某份卷中該科的配分達 derive_min_points 分以上，就替該卷的學校與學年記一個這科的考次。
  原六科仍只依 papers.json 的 subjects 判定。

用法：python3 tools/analyze.py   （參數寫在 analysis/params.json，結果在 analysis/summary.json，log 在 analysis/run.log）
"""
import json, glob, collections, datetime, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis"
PARAMS = {
    "primary_weight": 0.7,
    "secondary_weight": 0.3,
    "recent_years": [111, 115],
    "early_years": [106, 110],
    "tier_must": 0.5,      # 出現率 ≥ 50%：必考
    "tier_common": 0.25,   # 出現率 ≥ 25%：常考
    "rising_delta": 0.15,  # 近五年比前五年高 15 個百分點以上：上升
    "tiers": ["A", "B", "U"],
    "derive_subjects": ["prog", "net", "sec", "prob"],
    "derive_min_points": 5,
}
SUBJ = [s["id"] for s in json.load(open(ROOT / "data/taxonomy.json", encoding="utf-8"))["subjects"]]


def load():
    tax = json.load(open(ROOT / "data/taxonomy.json", encoding="utf-8"))
    papers = {p["paper_id"]: p for p in json.load(open(ROOT / "data/papers.json", encoding="utf-8"))
              if p["in_scope"] and p["status"] == "obtained" and p["tier"] in PARAMS["tiers"]}
    qs = []
    for f in sorted(glob.glob(str(ROOT / "data/questions/*.jsonl"))):
        pid = Path(f).stem
        if pid not in papers:
            continue
        rows = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
        known = sum(r["points"] for r in rows if r["points"] is not None)
        unk = [r for r in rows if r["points"] is None]
        fill = max(100 - known, 0) / len(unk) if unk else 0
        for r in rows:
            r["w"] = r["points"] if r["points"] is not None else fill
            qs.append(r)
    return tax, papers, qs


def main():
    tax, papers, qs = load()
    tagged = {q["paper_id"] for q in qs}
    topic_meta, unit_of = {}, {}
    for s in tax["subjects"]:
        for u in s["units"]:
            for t in u["topics"]:
                topic_meta[t["id"]] = {"name": t["name"], "unit": u["id"], "unit_name": u["name"], "subject": s["id"]}
                unit_of[t["id"]] = u["id"]
    # 考次：只用已標註的卷
    slots = collections.defaultdict(set)  # subj -> {(school, year)}
    paper_subj_pts = collections.defaultdict(float)  # (paper, subj) -> 該卷中這科的分數（主副標分攤）
    for q in qs:
        if q["scope"] == "in":
            ws = [1.0] if len(q["topics"]) == 1 else [PARAMS["primary_weight"], PARAMS["secondary_weight"]]
            for t, w in zip(q["topics"], ws):
                paper_subj_pts[(q["paper_id"], topic_meta[t]["subject"])] += q["w"] * w
    for pid in tagged:
        p = papers[pid]
        subs = set(p["subjects"]) | {s for s in PARAMS["derive_subjects"]
                                     if paper_subj_pts[(pid, s)] >= PARAMS["derive_min_points"]}
        for s in subs:
            slots[s].add((p["school"], p["year"]))
    # 每題配分分攤到考點
    hit = collections.defaultdict(set)            # topic -> {(school,year)}
    pts = collections.defaultdict(float)          # topic -> points
    cnt = collections.Counter()                   # topic -> 題數（主標）
    subj_pts = collections.defaultdict(float)     # subj -> 總分
    school_subj_pts = collections.defaultdict(float)
    fmt = collections.defaultdict(collections.Counter)
    out_scope = collections.defaultdict(float)
    examples = collections.defaultdict(list)
    for q in qs:
        p = papers[q["paper_id"]]
        key = (p["school"], p["year"])
        if q["scope"] != "in":
            out_scope[(p["school"], q["scope"])] += q["w"]
            continue
        ws = [1.0] if len(q["topics"]) == 1 else [PARAMS["primary_weight"], PARAMS["secondary_weight"]]
        hit[q["topics"][0]].add(key)      # 出現率只算主標（各模型副標習慣不同）
        for t, w in zip(q["topics"], ws):
            s = topic_meta[t]["subject"]
            pts[t] += q["w"] * w
            subj_pts[s] += q["w"] * w
            school_subj_pts[(p["school"], s)] += q["w"] * w
        t0 = q["topics"][0]
        cnt[t0] += 1
        fmt[p["school"]][q["format"]] += 1
        if p.get("public") is False:   # 不公開卷只計入統計，題目摘要不得寫進會公開的 summary.json
            continue
        examples[t0].append({"paper_id": q["paper_id"], "school": p["school"], "year": p["year"], "qno": q["qno"],
                             "points": q["points"], "difficulty": q["difficulty"], "summary": q["summary"],
                             "format": q["format"]})
    ry, ey = PARAMS["recent_years"], PARAMS["early_years"]
    topics = []
    for t, m in topic_meta.items():
        s = m["subject"]
        S = slots.get(s, set())
        Sr = {k for k in S if ry[0] <= k[1] <= ry[1]}
        Se = {k for k in S if ey[0] <= k[1] <= ey[1]}
        h_all = hit.get(t, set())
        h = h_all & S                      # 分子只算該科分母內的考次
        outside = h_all - S                # 出現在「該校該年沒有這科卷」的命中（跨科出題）
        rate = len(h) / len(S) if S else 0
        rr = len(h & Sr) / len(Sr) if Sr else None
        er = len(h & Se) / len(Se) if Se else None
        by_school = {}
        for sch in sorted({k[0] for k in S}):
            ss = {k for k in S if k[0] == sch}
            by_school[sch] = {"slots": len(ss), "hits": len(h & ss)}
        tier = "must" if rate >= PARAMS["tier_must"] else "common" if rate >= PARAMS["tier_common"] else "rare"
        topics.append({
            "id": t, **m, "slots": len(S), "hits": len(h), "appear_rate": round(rate, 4),
            "recent_rate": None if rr is None else round(rr, 4), "early_rate": None if er is None else round(er, 4),
            "rising": rr is not None and er is not None and rr - er >= PARAMS["rising_delta"],
            "points": round(pts.get(t, 0), 2),
            "points_share": round(pts.get(t, 0) / subj_pts[s], 4) if subj_pts.get(s) else 0,
            "outside_hits": sorted(f"{k[0]}-{k[1]}" for k in outside),
            "questions": cnt.get(t, 0), "schools_hit": sum(1 for v in by_school.values() if v["hits"]),
            "by_school": by_school, "tier": tier,
            "examples": sorted(examples.get(t, []), key=lambda e: (-e["year"], e["school"]))[:40],
        })
    topics.sort(key=lambda x: (SUBJ.index(x["subject"]), -x["appear_rate"], -x["points_share"]))
    units = collections.defaultdict(lambda: {"points": 0.0, "hits": set()})
    for t in topics:
        u = units[t["unit"]]
        u.update(subject=t["subject"], name=t["unit_name"])
        u["points"] += t["points"]
        u["hits"] |= hit.get(t["id"], set()) & slots.get(t["subject"], set())
    unit_list = []
    for uid, u in units.items():
        S = slots.get(u["subject"], set())
        unit_list.append({"id": uid, "name": u["name"], "subject": u["subject"],
                          "appear_rate": round(len(u["hits"]) / len(S), 4) if S else 0,
                          "points_share": round(u["points"] / subj_pts[u["subject"]], 4) if subj_pts.get(u["subject"]) else 0})
    schools = {}
    for sch in sorted({p["school"] for p in papers.values()}):
        tot = sum(school_subj_pts[(sch, s)] for s in SUBJ) + sum(v for (k, _), v in out_scope.items() if k == sch)
        schools[sch] = {
            "papers_tagged": sum(1 for pid in tagged if papers[pid]["school"] == sch),
            "subject_points_share": {s: round(school_subj_pts[(sch, s)] / tot, 4) if tot else 0 for s in SUBJ},
            "out_of_scope_share": {k2: round(v / tot, 4) for (k, k2), v in out_scope.items() if k == sch and tot},
            "formats": dict(fmt[sch]),
            "years": sorted({papers[pid]["year"] for pid in tagged if papers[pid]["school"] == sch}),
        }
    OUT.mkdir(exist_ok=True)
    summary = {
        "generated": datetime.datetime.now().isoformat(timespec="seconds"),
        "taxonomy_version": tax["version"], "params": PARAMS,
        "papers_tagged": len(tagged), "questions": len(qs),
        "questions_in_scope": sum(q["scope"] == "in" for q in qs),
        "slots": {s: len(slots[s]) for s in SUBJ if slots.get(s)},  # 只列有考次的科目
        "topics": topics, "units": unit_list, "schools": schools,
    }
    body = json.dumps(summary, ensure_ascii=False, indent=1, sort_keys=False)
    (OUT / "summary.json").write_text(body + "\n", encoding="utf-8")
    (OUT / "params.json").write_text(json.dumps(PARAMS, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    digest = hashlib.sha256(json.dumps({k: v for k, v in summary.items() if k != "generated"},
                                       ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
    line = (f"{summary['generated']} papers={len(tagged)} questions={len(qs)} in_scope={summary['questions_in_scope']} "
            f"slots={summary['slots']} content_sha={digest}")
    with open(OUT / "run.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)
    for s in SUBJ:
        top = [t for t in topics if t["subject"] == s][:8]
        print(f"[{s}] " + " | ".join(f"{t['id'].split('.',1)[1]} {t['appear_rate']:.0%}" for t in top))


if __name__ == "__main__":
    main()
