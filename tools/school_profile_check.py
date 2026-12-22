"""Read-only integrity checks for the school profile, including scratch builds.

python3 tools/school_profile_check.py [--root REPO] [--out PROFILE_JSON]
"""
import argparse
from collections import Counter, defaultdict
import json
from math import isclose
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_private(data, papers):
    # Check the whole serialized object, including keys and references from other schools.
    body = json.dumps(data, ensure_ascii=False)
    require(not re.search(r"nycu[-_/]\d{3}|nycu#", body, re.I), "private NYCU identifier")
    for p in papers:
        if p["school"] == "nycu" or p.get("public") is False:
            require(p["paper_id"] not in body, "private paper reference")
    if "nycu" in data["schools"]:
        school = data["schools"]["nycu"]
        forbidden = {"qno", "qno_from", "qno_to", "paper_id", "keys", "variants", "summary", "segments",
                     "papers", "source_url", "source_lines", "question", "point_counts"}

        def scan(node):
            if isinstance(node, dict):
                require(forbidden.isdisjoint(node), "NYCU detail field")
                for value in node.values():
                    scan(value)
            elif isinstance(node, list):
                for value in node:
                    scan(value)
            elif isinstance(node, str):
                require("#" not in node and "://" not in node, "NYCU question key or link")
        scan(school)
        require(all("points" not in t for t in school["topics"].values()), "private topic scores")


def check(root, path):
    data = read(path)
    summary = read(root / "analysis/summary.json")
    papers = read(root / "data/papers.json")
    params = read(root / "analysis/params.json")
    profiles, slots = data["schools"], data["coverage_slots"]
    cfg = data["params"]
    if "school_profile" in params:
        require(all(cfg[k] == v for k, v in params["school_profile"].items()), "stale parameters")
    require(set(profiles) == set(slots) == set(summary["schools"]) ==
            {p["school"] for p in papers if p["in_scope"]}, "school scope")
    check_private(data, papers)

    # Re-read questions without importing the generator. Check yearly primary
    # hits, score distributions and the two specific regression cases.
    hits, network, formats, algo = defaultdict(set), set(), defaultdict(Counter), Counter()
    skill_counts, skill_points = defaultdict(Counter), defaultdict(Counter)
    manual_formats = {"mc_single", "mc_multi", "tf", "fill", "short"}
    for p in papers:
        if not p["in_scope"] or p["status"] != "obtained" or p["tier"] not in params["tiers"]:
            continue
        file = root / "data/questions" / (p["paper_id"] + ".jsonl")
        if not file.is_file():
            continue
        rows = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines() if line.strip()]
        sc, y = p["school"], p["year"]
        skills_file = root / "data/skills" / (p["paper_id"] + ".jsonl")
        labels = {}
        if skills_file.exists():
            for line in skills_file.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    label = json.loads(line)
                    labels[label["qno"]] = label["skill"]
        missing = sum(q["points"] is None for q in rows)
        remain = max(100 - sum(q["points"] or 0 for q in rows), 0)
        net = 0
        for q in rows:
            if q["scope"] != "in":
                continue
            w = q["points"] if q["points"] is not None else remain / missing
            hits[sc, q["topics"][0]].add(y)
            formats[sc][q["format"]] += w
            skill = labels.get(q["qno"], "missing") if q["format"] in manual_formats else q["format"]
            skill_counts[sc][skill] += 1
            skill_points[sc][skill] += w
            for i, tid in enumerate(q["topics"]):
                weight = 1 if len(q["topics"]) == 1 else params[("primary_weight", "secondary_weight")[i]]
                if tid.startswith("net."):
                    net += w * weight
                if tid.startswith("algo."):
                    algo[sc, y] += w * weight
        if sc == "ntut" and rows and ("net" in p["subjects"] or net >= cfg["derive_min_points"]):
            network.add(y)

    require(hits["ncu", "ds.hash.open_addressing"] & set(slots["ncu"]["ds"]) == set(range(108, 116))
            and len(slots["ncu"]["ds"]) == 10, "NCU open addressing must be 8/10")
    require(network == set(slots["ntut"]["net"]) == set(range(106, 116)), "NTUT network must be 10/10")
    for subject, total in summary["slots"].items():
        require(sum(len(v[subject]) for v in slots.values()) == total, subject + " total slots")
    for t in summary["topics"]:
        tid, s = t["id"], t["subject"]
        for sc, profile in profiles.items():
            key = f"{sc} {tid}"
            counts = t["by_school"].get(sc, {"hits": 0, "slots": 0})
            local = profile["topics"][tid]
            years = set(slots[sc][s])
            require(sorted(years) == slots[sc][s] and len(years) == local["slots"] == counts["slots"],
                    key + " denominator")
            observed = hits[sc, tid] & years
            require(sorted(observed) == local["years"] and len(observed) == local["hits"] == counts["hits"],
                    key + " hits")
            missing_years = {p["year"] for p in profile["missing_papers"] if s in p["subjects"]}
            dots = ["hit" if y in observed else "miss" if y in years else
                    "missing" if y in missing_years else "no_slot" for y in data["years"]]
            require(dots == local["dots"], key + " dot states")
            for name in ("early", "recent"):
                start, end = params[name + "_years"]
                period = set(range(start, end + 1))
                require(local[name] == {"hits": len(observed & period), "slots": len(years & period)},
                        key + " " + name)

    for sc, profile in profiles.items():
        baseline = summary["schools"][sc]
        require(profile["years"] == baseline["years"] and profile["papers_tagged"] == baseline["papers_tagged"],
                sc + " paper scope")
        # Summary uses the whole paper as denominator, §2.3 uses only scope=in.
        # Compare normalized scores allowing for the summary's 4-decimal rounding.
        in_scope = 1 - sum(baseline["out_of_scope_share"].values())
        for subject, ratio in profile["subject_points_share"].items():
            tolerance = (1 + len(baseline["out_of_scope_share"])) * 0.00005
            require(abs(ratio * in_scope - baseline["subject_points_share"][subject]) <= tolerance,
                    sc + " subject scores " + subject)
        for fmt, record in profile["formats"].items():
            require(record["questions"] == baseline["formats"].get(fmt, 0)
                    and isclose(record["points"], formats[sc][fmt], abs_tol=1e-6), sc + " " + fmt)
        cov = profile["skills_coverage"]
        for status in ("missing", "pending"):
            require(cov[status] == skill_counts[sc][status], sc + " skill " + status)
        require(cov["total"] == sum(baseline["formats"].values()) ==
                cov["covered"] + cov["missing"] + cov["pending"], sc + " coverage")
        require((profile["skills"] is not None) == cov["complete"] ==
                (cov["covered"] == cov["total"]), sc + " premature skills publication")
        if profile["skills"]:
            for skill, record in profile["skills"].items():
                require(record["questions"] == skill_counts[sc][skill] and
                        isclose(record["share"], skill_points[sc][skill] / sum(formats[sc].values())),
                        sc + " skill " + skill)
        regular = set()
        for t in summary["topics"]:
            tid = t["id"]
            topic = profile["topics"][tid]
            years = slots[sc][t["subject"]]
            if (len(years) >= cfg["template_min_slots"]
                    and topic["hits"] >= cfg["template_min_rate"] * len(years)
                    and min(topic["early"]["hits"], topic["recent"]["hits"]) >= cfg["template_min_hits_per_period"]
                    and sum(y in topic["years"] for y in years[-cfg["template_last_slots"]:])
                    >= cfg["template_min_last_hits"]):
                regular.add(tid)
        require(regular == {r["id"] for r in profile["template_candidates"] if r["grade"] == "regular"},
                sc + " regular candidates")
        require(len(profile["similar_schools"]) <= cfg["similar_limit"], sc + " recommendation count")
        for other in profile["similar_schools"]:
            pair = profile["similarities"][other]
            require("nthu" not in (sc, other) and len(pair["common_subjects"]) >= cfg["similar_min_subjects"]
                    and pair["correlation"] >= cfg["similar_min_correlation"]
                    and pair["subject_tv"] <= cfg["similar_max_subject_tv"], sc + " recommendation")
        if sc in {"nsysu", "ncku"}:
            cross = profile["cross_subjects"]["algo"]
            require(not slots[sc]["algo"] and cross["slots"] == len(baseline["years"]), sc + " cross slots")
            for y in baseline["years"]:
                require(isclose(cross["annual"][str(y)]["points"], algo[sc, y], abs_tol=1e-6),
                        sc + " cross points")
        for side, items in profile["preferences"].items():
            for item in items:
                subject, tid = item["subject"], item["id"]
                require(subject not in params["derive_subjects"], sc + " non-core preference")
                years = set(baseline["years"] if item["denominator"] == "cross_subject" else slots[sc][subject])
                peers = [(k, set(v[subject])) for k, v in slots.items() if k != sc]
                h, n = len(hits[sc, tid] & years), len(years)
                b = sum(len(hits[k, tid] & y) for k, y in peers) / sum(len(y) for k, y in peers)
                require((item["hits"], item["slots"]) == (h, n) and isclose(item["baseline"], b)
                        and isclose(item["gap"], h / n - b) and ((item["gap"] > 0) == (side == "high")),
                        sc + " preference " + tid)
    print(f"OK {len(profiles)} schools, {len(summary['topics'])} topics, NCU 8/10, NTUT 10/10")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, help="profile to check (read only)")
    args = parser.parse_args()
    check(args.root, args.out or args.root / "analysis/school_profile.json")
