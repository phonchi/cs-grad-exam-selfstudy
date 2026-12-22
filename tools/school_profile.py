"""Generate the public school profiles (reviews/schools/spec.md §2).

python3 tools/school_profile.py [--root REPO] [--out FILE]
With --out, use defaults in memory if absent, never edit the source repo.

coverage_slots and topics use analyze.py's denominator. Only the local side of
a preference may use cross_subjects instead. Template grades are nominations,
not verified claims. Ratios are fractions, not percentages. Years in the dots
array follow the top-level years. All published scores exclude scope != in.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import statistics


ROOT = Path(__file__).resolve().parents[1]
FORMATS = ("mc_single", "mc_multi", "tf", "fill", "short", "calc", "proof", "code", "design")
DIRECT = {"calc", "proof", "code", "design"}
SKILLS = ("calc", "concept", "proof", "trace", "code", "design")
DEFAULTS = {
    "derive_min_points": 5,
    "sample_full": 8, "sample_partial": 4,
    "preference_min_slots": 8, "other_min_slots": 20,
    "other_min_schools": 3, "other_min_slots_per_school": 5,
    "high_min_hits": 4, "high_min_gap": 0.25, "high_min_lift": 1.3,
    "low_min_baseline": 0.40, "low_min_gap": 0.25, "low_max_hits": 3,
    "preference_preview": 4, "preference_limit": 12,
    "template_min_slots": 8, "template_min_rate": 0.60,
    "template_min_hits_per_period": 2, "template_last_slots": 3,
    "template_min_last_hits": 1, "template_recurring_hits": 3,
    "template_repeated_hits": 2, "template_almost_yearly": 0.8,
    "template_display_limit": 8,
    "trend_min_slots_per_period": 4, "trend_main_gap": 4,
    "trend_detail_gap": 3, "trend_limit": 4,
    "correlation_min_slots": 3, "similar_min_subjects": 3,
    "similar_min_slots": 8, "similar_min_correlation": 0.60,
    "similar_max_subject_tv": 0.25, "similar_limit": 2,
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(path):
    if path.is_file():
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    yield json.loads(line)


def private(paper):
    return paper["school"] == "nycu" or paper.get("public") is False


def classification(n, cfg):
    if n >= cfg["sample_full"]:
        return "充足"
    return "偏少" if n >= cfg["sample_partial"] else "不足"


def share(values, keys):
    total = sum(values.values())
    return {k: values[k] / total if total else 0 for k in keys}


def points_dict(values, keys):
    return {k: round(values[k], 6) for k in keys}


def breakdown(counts, points, keys):
    ratios = share(points, keys)
    return {k: {"questions": counts[k], "points": round(points[k], 6), "share": ratios[k]}
            for k in keys}


def facts_for(papers, facts):
    """Count times once per paper, rules once per section, including unknowns."""
    segments = []
    durations, scoring, penalties = Counter(), Counter(), Counter()
    covered = 0
    public_fields = ("paper_id", "section", "qno_from", "qno_to", "time_min", "scoring",
                     "penalty", "penalty_unit", "floor", "blank_rule", "calculator", "medium", "src")
    for p in papers:
        rows = facts.get(p["paper_id"], [])
        covered += bool(rows)
        minutes = set()
        for row, restricted in rows:
            time = row.get("time_min")
            if type(time) in (int, float) and time > 0:
                minutes.add(time)
            # Never publish private free text, even as an aggregate dictionary key.
            rule = row.get("scoring") or "unknown"
            scoring[rule if rule in ("per_option", "all_or_nothing", "per_question", "unknown") else "other"] += 1
            penalty = str(row.get("penalty") or "")
            if not penalty:
                penalties["unknown"] += 1
            elif "不倒扣" in penalty:
                penalties["none"] += 1
            elif "錯" in penalty and "扣" in penalty:
                penalties["deduction"] += 1
            else:
                penalties["other"] += 1
            if not restricted and not private(p):
                segments.append({**{k: row.get(k) for k in public_fields}, "year": p["year"]})
        if len(minutes) == 1:
            durations[str(minutes.pop())] += 1
        else:
            durations["conflict" if minutes else "unknown"] += 1
    result = {"papers_with_facts": covered, "minutes_by_paper_count": dict(durations),
              "scoring_segment_counts": dict(scoring), "penalty_segment_counts": dict(penalties)}
    if segments:
        result["segments"] = segments
    return result


class School:
    """Accumulate scores at paper granularity before merging years."""

    def __init__(self, school, subjects):
        self.school = school
        self.papers = []
        self.missing = []
        self.declared = set()
        self.slots = {s: set() for s in subjects}
        self.missing_years = defaultdict(set)
        self.hits = defaultdict(set)
        self.topic_points = Counter()
        self.annual = defaultdict(Counter)
        self.subject_points = Counter()
        self.subject_counts = Counter()
        self.form_count, self.form_points = Counter(), Counter()
        self.skill_count, self.skill_points = Counter(), Counter()
        self.rows = defaultdict(list)
        self.structure = []

    def add(self, root, p, params, topic_subject):
        pid, year = p["paper_id"], p["year"]
        qs = []
        if p["status"] == "obtained" and p["tier"] in params["tiers"]:
            qs = list(lines(root / "data/questions" / (pid + ".jsonl")))
        if not qs:
            for s in p["subjects"]:
                self.missing_years[s].add(year)
            self.missing.append({"year": year, "subjects": p["subjects"],
                                 "reason": "missing" if p["status"] != "obtained" else "untagged"})
            return
        self.papers.append(p)
        self.declared.update(p["subjects"])
        manual = {}
        for row in lines(root / "data/skills" / (pid + ".jsonl")):
            if row["qno"] in manual or row["skill"] not in (*SKILLS, "pending"):
                raise ValueError(f"{self.school}: duplicate or invalid skill")
            manual[row["qno"]] = row["skill"]

        unknown = sum(q["points"] is None for q in qs)
        fill = max(0, 100 - sum(q["points"] or 0 for q in qs)) / unknown if unknown else 0
        scores, values = Counter(), Counter()
        protected = private(p)
        for q in qs:
            if q["paper_id"] != pid:
                raise ValueError(f"{self.school}: paper_id mismatch")
            if q["scope"] != "in":
                continue
            w = fill if q["points"] is None else q["points"]
            fmt, topics = q["format"], q["topics"]
            if fmt not in FORMATS or len(topics) not in (1, 2):
                raise ValueError(f"{self.school}: invalid format or topic count")
            skill = fmt if fmt in DIRECT else manual.get(q["qno"], "missing")
            self.form_count[fmt] += 1
            self.form_points[fmt] += w
            self.skill_count[skill] += 1
            self.skill_points[skill] += w
            values[w] += 1
            weights = (1,) if len(topics) == 1 else (params["primary_weight"], params["secondary_weight"])
            for tid, weight in zip(topics, weights):
                scores[topic_subject[tid]] += w * weight
                self.topic_points[tid] += w * weight
            main = topics[0]
            self.subject_counts[topic_subject[main]] += 1
            self.hits[main].add(year)
            # Drop private identifiers here, before building any public data.
            key = None if protected else pid + "#" + q["qno"]
            self.rows[main].append((year, fmt, w, key))

        self.subject_points.update(scores)
        self.annual[year].update(scores)
        derived = {s for s in params["derive_subjects"]
                   if scores[s] >= params["school_profile"]["derive_min_points"]}
        for s in set(p["subjects"]) | derived:
            self.slots[s].add(year)
        if not protected:
            self.structure.append({
                "paper_id": pid, "year": year, "name": p["subject_raw"], "subjects": p["subjects"],
                "questions": sum(values.values()), "points": round(sum(scores.values()), 6),
                "point_counts": {str(w): values[w] for w in sorted(values)},
            })

    def base(self, subjects, facts, cfg):
        years = sorted(self.annual)
        skills = self.skill_count
        missing = skills["missing"] + skills["pending"]
        total = sum(self.form_count.values())
        pending_points = self.skill_points["missing"] + self.skill_points["pending"]
        coverage = {
            "total": total, "direct": sum(self.form_count[f] for f in DIRECT),
            "missing": skills["missing"], "pending": skills["pending"], "covered": total - missing,
            "coverage": (total - missing) / total if total else None,
            "pending_points": round(self.skill_points["pending"], 6),
            "missing_points": round(self.skill_points["missing"], 6),
            "covered_points": round(sum(self.form_points.values()) - pending_points, 6),
            "complete": bool(total and not missing),
        }
        coverage["manual_required"] = total - coverage["direct"]
        coverage["manual_labeled"] = coverage["manual_required"] - missing
        data = {
            "years": years, "papers_tagged": len(self.papers), "questions": total,
            "points": round(sum(self.form_points.values()), 6),
            "sample_level": classification(len(years), cfg),
            "samples": {s: {"slots": len(y), "level": classification(len(y), cfg)}
                        for s, y in self.slots.items()},
            "missing_papers": self.missing, "facts": facts_for(self.papers, facts),
            "paper_counts": dict(sorted(Counter(p["year"] for p in self.papers).items())),
            "subject_points": points_dict(self.subject_points, subjects),
            "subject_points_share": share(self.subject_points, subjects),
            "subject_primary_questions": {s: self.subject_counts[s] for s in subjects},
            "formats": breakdown(self.form_count, self.form_points, FORMATS),
            "skills_coverage": coverage,
            "skills": breakdown(skills, self.skill_points, SKILLS) if coverage["complete"] else None,
            "trend_mode": "coverage" if self.school == "nthu" else "topics",
        }
        if self.structure:
            data["papers"] = self.structure
        # A missing paper must not be interpreted as a change of exam format.
        bundles = defaultdict(list)
        for p in self.papers:
            bundles[p["year"]].append(sorted(p["subjects"]))
        gaps = {p["year"] for p in self.missing}
        data["structure_changes"] = [
            {"year": y, "before": sorted(bundles[y - 1]), "after": sorted(bundles[y])}
            for y in years if y - 1 in bundles and not gaps.intersection((y - 1, y))
            and sorted(bundles[y - 1]) != sorted(bundles[y])
        ]
        return data


def preference(school, schools, tid, subject, cross, cfg):
    # Cross-paper content changes only this school's local denominator. The
    # baseline is always the other schools' official slots, not H - local_hits.
    local = set(school.annual) if cross else school.slots[subject]
    n = len(local)
    if n < cfg["preference_min_slots"]:
        return None
    others = [s for s in schools.values() if s is not school]
    other_n = sum(len(s.slots[subject]) for s in others)
    eligible = sum(len(s.slots[subject]) >= cfg["other_min_slots_per_school"] for s in others)
    if other_n < cfg["other_min_slots"] or eligible < cfg["other_min_schools"]:
        return None
    years = school.hits[tid] & local
    h = len(years)
    other_h = sum(len(s.hits[tid] & s.slots[subject]) for s in others)
    p, b = Fraction(h, n), Fraction(other_h, other_n)
    gap = p - b
    lift = Fraction(h + 1, n + 2) / Fraction(other_h + 1, other_n + 2)
    if (h >= cfg["high_min_hits"] and gap >= Fraction(str(cfg["high_min_gap"]))
            and lift >= Fraction(str(cfg["high_min_lift"]))):
        side = "high"
    elif (h <= cfg["low_max_hits"] and b >= Fraction(str(cfg["low_min_baseline"]))
          and -gap >= Fraction(str(cfg["low_min_gap"]))):
        side = "low"
    else:
        return None
    return side, {
        "id": tid, "subject": subject, "hits": h, "slots": n, "years": sorted(years),
        "other_hits": other_h, "other_slots": other_n,
        "rate": float(p), "baseline": float(b), "gap": float(gap), "lift": float(lift),
        "denominator": "cross_subject" if cross else "coverage_slots",
    }


def template_grade(years, slots, periods, cfg):
    m, n = len(years), len(slots)
    if (n >= cfg["template_min_slots"] and m / n >= cfg["template_min_rate"]
            and all(len(years & period) >= cfg["template_min_hits_per_period"] for period in periods)
            and len(years.intersection(sorted(slots)[-cfg["template_last_slots"]:]))
            >= cfg["template_min_last_hits"]):
        return "regular"
    if m >= cfg["template_recurring_hits"]:
        return "recurring"
    if m >= cfg["template_repeated_hits"]:
        return "repeated"
    return None


def template_candidate(school, tid, slots, periods, cfg):
    """Nominate once per topic. Break down public evidence by form and score.

    This is the maximum support a particular operation could have within that
    topic. An author still has to verify the operation in ALL eligible years.
    """
    years = school.hits[tid] & slots
    grade = template_grade(years, slots, periods, cfg)
    if not grade:
        return None
    item = {"id": tid, "grade": grade, "hits": len(years), "slots": len(slots),
            "years": sorted(years), "almost_yearly": len(years) / len(slots) >= cfg["template_almost_yearly"]}
    variants = defaultdict(list)
    for y, fmt, points, key in school.rows[tid]:
        if key is not None and y in slots:
            variants[fmt, points].append((y, key))
    if variants:
        item["variants"] = []
        for (fmt, points), rows in sorted(variants.items()):
            observed = {y for y, _ in rows}
            item["variants"].append({
                "format": fmt, "points": points, "years": sorted(observed),
                "grade": template_grade(observed, slots, periods, cfg),
                "keys": [key for _, key in sorted(rows)],
            })
    return item


def topic_profile(school, schools, topic_subject, core, years, periods, cfg):
    cross = {}
    for subject, points in sorted(school.subject_points.items()):
        if subject in school.declared or not points:
            continue
        tids = [t for t, s in topic_subject.items() if s == subject]
        cross[subject] = {
            "slots": len(school.annual), "years": sorted(school.annual),
            "annual": {y: {"points": round(vals[subject], 6),
                           "topics": [t for t in tids if y in school.hits[t]]}
                       for y, vals in sorted(school.annual.items())},
            "hits": {t: len(school.hits[t]) for t in tids if school.hits[t]},
        }

    topics, candidates = {}, []
    public_only = not any(private(p) for p in school.papers)
    preferences = {"high": [], "low": []}
    main, detail = [], []
    for tid, s in topic_subject.items():
        slots = school.slots[s]
        hits = school.hits[tid] & slots
        info = {"hits": len(hits), "slots": len(slots), "years": sorted(hits),
                "dots": ["hit" if y in hits else "miss" if y in slots
                         else "missing" if y in school.missing_years[s] else "no_slot" for y in years]}
        if public_only:
            info["points"] = round(school.topic_points[tid], 6)
        for label, period in zip(("early", "recent"), periods):
            info[label] = {"hits": len(hits & period), "slots": len(slots & period)}
        topics[tid] = info
        if s in core:
            result = preference(school, schools, tid, s, s in cross, cfg)
            if result:
                side, item = result
                preferences[side].append(item)
        candidate = template_candidate(school, tid, slots, periods, cfg)
        if candidate:
            candidates.append(candidate)
        if min(info[k]["slots"] for k in ("early", "recent")) < cfg["trend_min_slots_per_period"]:
            continue
        delta = info["recent"]["hits"] - info["early"]["hits"]
        trend = {"id": tid, "delta_hits": delta}
        if abs(delta) >= cfg["trend_main_gap"]:
            main.append(trend)
        elif abs(delta) == cfg["trend_detail_gap"]:
            detail.append(trend)

    display = {}
    for side, items in preferences.items():
        items.sort(key=lambda x: (-abs(x["gap"]), -x["slots"], x["id"]))
        ids = [item["id"] for item in items[:cfg["preference_limit"]]]
        display[side] = {"preview": ids[:cfg["preference_preview"]], "expanded": ids}
    candidates.sort(key=lambda c: (-c["hits"] / c["slots"], -c["hits"], c["id"]))
    for items in (main, detail):
        items.sort(key=lambda x: (-abs(x["delta_hits"]), x["id"]))
    return {"topics": topics, "cross_subjects": cross, "preferences": preferences,
            "preference_display": display, "template_candidates": candidates,
            "trends": {"main": main[:cfg["trend_limit"]], "detail": detail}}


def tv(left, right):
    return sum(abs(left[k] - right[k]) for k in left) / 2


def similarities(profiles, topic_subject, core, cfg):
    """Correlation includes thin samples. Eligibility uses a stricter count."""
    for school, profile in profiles.items():
        comparisons, recommended = {}, []
        for other, peer in profiles.items():
            if school == other:
                continue
            common = {s: min(profile["samples"][s]["slots"], peer["samples"][s]["slots"]) for s in core}
            eligible = sorted(s for s, n in common.items() if n >= cfg["similar_min_slots"])
            tids = [t for t, s in topic_subject.items()
                    if s in common and common[s] >= cfg["correlation_min_slots"]]
            rates = [[x["topics"][t]["hits"] / x["topics"][t]["slots"] for t in tids]
                     for x in (profile, peer)]
            corr = statistics.correlation(*rates) if all(len(set(r)) > 1 for r in rates) else None
            distance = tv(profile["subject_points_share"], peer["subject_points_share"])
            form_tv = tv(*({k: v["share"] for k, v in x["formats"].items()} for x in (profile, peer)))
            comparisons[other] = {"correlation": corr, "format_tv": form_tv, "subject_tv": distance,
                                  "common_topics": len(tids), "common_subjects": eligible}
            if ("nthu" not in (school, other) and len(eligible) >= cfg["similar_min_subjects"]
                    and corr is not None and corr >= cfg["similar_min_correlation"]
                    and distance <= cfg["similar_max_subject_tv"]):
                recommended.append(other)
        recommended.sort(key=lambda k: (-comparisons[k]["correlation"], comparisons[k]["subject_tv"], k))
        profile["similarities"] = comparisons
        profile["similar_schools"] = sorted(recommended[:cfg["similar_limit"]])


def build(root, params):
    cfg = params["school_profile"]
    tax = read(root / "data/taxonomy.json")["subjects"]
    subjects = [s["id"] for s in tax]
    core = set(subjects) - set(params["derive_subjects"])
    topic_subject = {t["id"]: s["id"] for s in tax for u in s["units"] for t in u["topics"]}
    periods = [set(range(start, end + 1)) for start, end in (params["early_years"], params["recent_years"])]
    years = sorted(set.union(*periods))
    papers = [p for p in read(root / "data/papers.json") if p["in_scope"]]
    schools = {k: School(k, subjects) for k in sorted({p["school"] for p in papers})}
    facts = defaultdict(list)
    for filename in ("facts.jsonl", "facts-nycu.jsonl"):
        for row in lines(root / "data/schools" / filename):
            facts[row["paper_id"]].append((row, filename == "facts-nycu.jsonl"))
    for p in sorted(papers, key=lambda p: p["paper_id"]):
        schools[p["school"]].add(root, p, params, topic_subject)

    profiles = {}
    for k, school in schools.items():
        profile = school.base(subjects, facts, cfg)
        profile.update(topic_profile(school, schools, topic_subject, core, years, periods, cfg))
        profiles[k] = profile
    similarities(profiles, topic_subject, core, cfg)
    return {
        "params": cfg, "years": years, "early_years": params["early_years"], "recent_years": params["recent_years"],
        "subject_share_mean": {s: statistics.mean(p["subject_points_share"][s] for p in profiles.values())
                               for s in subjects},
        "coverage_slots": {k: {s: sorted(v) for s, v in school.slots.items()} for k, school in schools.items()},
        "schools": profiles,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, help="scratch output (never modify params.json)")
    args = parser.parse_args()
    root = args.root.resolve()
    path = root / "analysis/params.json"
    params = read(path)
    initialize = "school_profile" not in params
    defaults = {**DEFAULTS, "derive_min_points": params["derive_min_points"]}
    params["school_profile"] = defaults | params.get("school_profile", {})
    data = build(root, params)
    output = args.out or root / "analysis/school_profile.json"
    body = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    if initialize and not args.out:
        path.write_text(json.dumps(params, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    output.write_text(body + "\n", encoding="utf-8")
    for code, profile in data["schools"].items():
        pref = profile["preferences"]
        regular = sum(t["grade"] == "regular" for t in profile["template_candidates"])
        similar = ",".join(profile["similar_schools"]) or "無相近學校"
        print(f"{code}: +{len(pref['high'])} -{len(pref['low'])} regular={regular} similar={similar}")


if __name__ == "__main__":
    main()
