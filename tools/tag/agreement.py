"""盲標一致性：比較 data/questions（原標）與 work/retag/<who>（重標）。
用法：python3 tools/tag/agreement.py <who> [...]
- 以 qno 對齊；只比兩邊都有、且兩邊 scope 都是 in 的列。
- 單元層級（科目.單元）與考點層級，各算主標一致率與 Cohen's κ。
- v1.1 新增的單元（dm.lang、os.dist）與該科 misc 視為同一類，避免重標者讀到 v1 而造成假差異。
輸出到 stdout，並把結果附加到 analysis/agreement.json。
"""
import json, sys, collections, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SAME = {"dm.lang": "dm.misc", "os.dist": "os.misc"}


def unit(t):
    u = ".".join(t.split(".")[:2])
    return SAME.get(u, u)


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs)
    cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def load(path):
    return {r["qno"]: r for r in (json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip())}


def run(who):
    d = ROOT / "work/retag" / who
    U, T, scope_pairs = [], [], []
    matched = total_a = total_b = 0
    per_paper = {}
    for f in sorted(d.glob("*.jsonl")):
        a, b = load(ROOT / "data/questions" / f.name), load(f)
        total_a += len(a)
        total_b += len(b)
        common = set(a) & set(b)
        matched += len(common)
        pu = []
        for q in common:
            scope_pairs.append((a[q]["scope"] == "in", b[q]["scope"] == "in"))
            if a[q]["scope"] == "in" and b[q]["scope"] == "in":
                U.append((unit(a[q]["topics"][0]), unit(b[q]["topics"][0])))
                T.append((a[q]["topics"][0], b[q]["topics"][0]))
                pu.append(U[-1][0] == U[-1][1])
        per_paper[f.stem] = {"rows_orig": len(a), "rows_retag": len(b), "matched": len(common),
                             "unit_agree": round(sum(pu) / len(pu), 3) if pu else None}
    res = {
        "who": who, "at": datetime.datetime.now().isoformat(timespec="seconds"), "papers": len(per_paper),
        "rows_orig": total_a, "rows_retag": total_b, "rows_matched": matched,
        "unit_agree": round(sum(x == y for x, y in U) / len(U), 3) if U else None, "unit_kappa": round(kappa(U), 3) if U else None,
        "topic_agree": round(sum(x == y for x, y in T) / len(T), 3) if T else None, "topic_kappa": round(kappa(T), 3) if T else None,
        "scope_agree": round(sum(x == y for x, y in scope_pairs) / len(scope_pairs), 3) if scope_pairs else None,
        "per_paper": per_paper,
        "top_unit_confusions": collections.Counter(f"{x} → {y}" for x, y in U if x != y).most_common(12),
    }
    return res


if __name__ == "__main__":
    out = ROOT / "analysis/agreement.json"
    hist = json.loads(out.read_text()) if out.exists() else []
    for who in sys.argv[1:]:
        r = run(who)
        hist.append(r)
        print(json.dumps({k: v for k, v in r.items() if k != "per_paper"}, ensure_ascii=False, indent=1))
    out.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
