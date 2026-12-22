#!/usr/bin/env python3
"""Compile the final YAML block of each school's reading notes."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

import yaml

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "site"))
from site_markup import paper_links
from school_profile import template_grade

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = re.compile(r"\{\{claim:([^{}\s]+)\}\}")
YAML_BLOCK = re.compile(r"^\s*```yaml[ \t]*\n(.*?)^\s*```[ \t]*$", re.M | re.S)


def private(paper):
    return paper["school"] == "nycu" or paper.get("public") is False


def compile_claims(root, notes_dir):
    papers = {p["paper_id"]: p for p in json.loads((root / "data/papers.json").read_text())}
    schools = {p["school"] for p in papers.values()}
    private_prefixes = tuple(p["paper_id"] + "#" for p in papers.values() if private(p))
    questions = {}
    for path in sorted((root / "data/questions").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                q = json.loads(line)
                questions[q["paper_id"] + "#" + str(q["qno"])] = q
    selected = {
        (item["school"], item["paper_id"], str(item["qno"])): item
        for item in json.loads((root / "data/solutions/selection.json").read_text())
    }

    profile_path = root / "analysis/school_profile.json"
    profiles = json.loads(profile_path.read_text(encoding="utf-8")) if profile_path.is_file() else None
    tax_path = root / "data/taxonomy.json"
    topic_subject = {}
    if tax_path.is_file():
        taxonomy = json.loads(tax_path.read_text(encoding="utf-8"))
        topic_subject = {t["id"]: s["id"] for s in taxonomy["subjects"]
                         for u in s["units"] for t in u["topics"]}

    results = {}
    ids = set()
    for school in sorted(schools):
        note = notes_dir / f"{school}.md"
        if not note.is_file():
            continue
        text = note.read_text(encoding="utf-8")
        blocks = YAML_BLOCK.findall(text)
        if not blocks:
            # Notes may still be in progress. Once the final conclusion section
            # is present, a missing or unfinished YAML block is an error.
            if re.search(r"^## .*結論記錄", text, re.M):
                raise ValueError(f"{note}: 缺結論 YAML 區塊")
            print(f"{school}: 尚未提供結論記錄")
            continue
        records = yaml.safe_load(blocks[-1])
        if not isinstance(records, list):
            raise ValueError(f"{note}: 結論須為 YAML 列表")
        claims = {}
        for record in records:
            cid = record["id"]
            if not isinstance(cid, str) or not cid.strip():
                raise ValueError(f"{note}: claim id 無效")
            if record["section"] not in {"style", "template", "trap", "strategy"} or not isinstance(record["claim"], str):
                raise ValueError(f"{note}: claim 欄位無效")
            if any(prefix in record["claim"] or prefix in cid for prefix in private_prefixes):
                raise ValueError(f"{note}: 結論文字包含不公開卷題鍵")
            if cid in ids:
                raise ValueError(f"{note}: 重複 claim id {cid}")
            ids.add(cid)
            where = f"{school}/{cid}"
            keys = {}
            for field in ("checked_keys", "hit_keys", "counter_keys"):
                raw = record[field]
                if not isinstance(raw, list) or any(not isinstance(k, str) for k in raw):
                    raise ValueError(f"{where}: {field} 必須是題鍵列表")
                keys[field] = set(raw)
                if len(keys[field]) != len(raw):
                    raise ValueError(f"{where}: {field} 有重複題鍵")
                for key in raw:
                    q = questions.get(key)
                    if q is None or papers[q["paper_id"]]["school"] != school:
                        raise ValueError(f"{where}: 題鍵不存在或校別不符")
            checked, hits, counters = (keys[f] for f in ("checked_keys", "hit_keys", "counter_keys"))
            if not hits <= checked or not counters <= checked or hits & counters:
                raise ValueError(f"{where}: 支持題與反例須在查核集合且互斥")

            def years(items):
                return sorted({papers[questions[k]["paper_id"]]["year"] for k in items})

            hit_years = years(hits)
            if len(hit_years) < 2:
                raise ValueError(f"{where}: 支持題未跨至少兩個學年")
            claim = {
                "section": record["section"], "claim": record["claim"],
                "hit_years": hit_years, "hit_count": len(hits),
                "checked_years_count": len(years(checked)), "counter_count": len(counters),
                "unit": "卷" if "以卷計" in record["claim"] else "題",   # 以卷計的結論每卷一個題鍵
            }
            if record["section"] == "template" and profiles and topic_subject:
                school_profile = profiles["schools"][school]
                subjects = {topic_subject[questions[k]["topics"][0]] for k in hits   # 範圍外題沒有考點，改用全校年份
                            if questions[k].get("topics") and questions[k]["topics"][0] in topic_subject}
                effective = set()
                for subject in subjects:
                    effective.update(school_profile["cross_subjects"].get(subject, {}).get(
                        "years", profiles["coverage_slots"][school][subject]))
                if not subjects or not set(hit_years) <= effective:
                    # Incidental cross-subject observations use the school-wide
                    # exam years when the normal subject denominator omits them.
                    effective = set(school_profile["years"])
                cfg = profiles["params"]
                periods = [set(range(start, end + 1)) for start, end in
                           (profiles["early_years"], profiles["recent_years"])]
                grade = template_grade(set(hit_years), effective, periods, cfg)
                if grade == "regular" and not effective <= set(years(checked)):
                    grade = "recurring"
                claim["template"] = {"slots": len(effective), "grade": grade}
            # If any checked question is restricted, publish only aggregate evidence.
            if school != "nycu" and all(not private(papers[questions[k]["paper_id"]]) for k in checked):
                claim["hits"] = []
                for key in sorted(hits, key=lambda k: (papers[questions[k]["paper_id"]]["year"], k)):
                    q = questions[key]
                    paper = papers[q["paper_id"]]
                    rep = selected.get((school, q["paper_id"], str(q["qno"])))
                    link = (f'<a href="{rep["subject"]}.html#q-{rep["id"]}">代表題</a>'
                            if rep else paper_links(paper))
                    claim["hits"].append({"key": key, "year": paper["year"], "qno": q["qno"],
                                          "link": link})
            claims[cid] = claim
        results[school] = claims
    return results


def write_claims(results, output):
    output.mkdir(parents=True, exist_ok=True)
    for school, claims in results.items():
        (output / f"{school}.json").write_text(
            json.dumps(claims, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--notes-dir", type=Path)
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        notes = args.notes_dir or root / "reviews/schools/notes"
        results = compile_claims(root, notes)
        write_claims(results, args.out_dir or root / "data/schools/claims")
    except (ValueError, KeyError, TypeError, IndexError, yaml.YAMLError) as error:
        parser.exit(1, f"結論驗證失敗：{error}\n")
    print(f"結論驗證通過：{len(results)} 校、{sum(map(len, results.values()))} 條")


def content_directory(root):
    return Path(os.environ.get("SCHOOL_CONTENT_DIR", root / "content/schools"))


def claim_directory(root):
    return Path(os.environ.get("SCHOOL_CLAIMS_DIR", root / "data/schools/claims"))


if __name__ == "__main__":
    main()
