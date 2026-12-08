#!/usr/bin/env python3
"""Match a resume against a job description, honestly.

Offline, standard library only. Pulls the key requirements out of a job post,
checks which ones the resume actually evidences, and reports the gaps -- so you
tailor truthfully (reorder, surface, mirror real language) instead of inventing
experience you don't have.

Usage:
    python3 scripts/match_report.py --resume resume.txt --jd job.txt
    python3 scripts/match_report.py --resume resume.md --jd job.txt --json

It never writes the resume for you and never claims a skill is present that the
resume doesn't show. Missing means missing.
"""
import argparse
import json
import re
import sys

STOP = set("""a an the and or but if then else for of to in on at by with from as is are was were
be been being this that these those it its it's you your we our they their he she his her i me my
will would can could should shall may might must have has had do does did not no yes so than too
very just more most some any all each other such own same about into over under out up down off
who whom which what when where why how also per via etc using use used uses role team work working
years year experience experiences strong excellent ability able including include includes required
preferred plus bonus nice looking seeking join candidate candidates position opportunity company
business across within while during both either neither many much few several new high low key
certification certifications proficiency proficient familiarity familiar hands-on partner
partnering efforts effort content responsibilities responsibility qualifications""".split())

# multi-word skills we want matched as a unit, plus their aliases
LEXICON = {
    "machine learning": ["ml"], "deep learning": [], "data science": [],
    "penetration testing": ["pentesting", "pentest", "pen testing"],
    "incident response": ["ir"], "threat hunting": [], "red team": ["red teaming"],
    "active directory": ["ad"], "burp suite": ["burp"], "web application": ["web app", "webapp"],
    "source code": [], "ci/cd": ["cicd", "continuous integration"], "unit testing": [],
    "project management": [], "product management": [], "customer success": [],
    "public speaking": [], "account management": [], "business development": [],
    "financial modeling": [], "data analysis": ["data analytics"], "user research": [],
    "kubernetes": ["k8s"], "javascript": ["js"], "typescript": ["ts"], "postgresql": ["postgres"],
    "amazon web services": ["aws"], "google cloud": ["gcp"], "microsoft azure": ["azure"],
    "rest api": ["rest apis", "restful"], "graphql": [], "terraform": [], "docker": [],
    "python": [], "golang": ["go"], "java": [], "sql": [], "react": [], "node.js": ["nodejs", "node"],
    "cissp": [], "oscp": [], "ceh": [], "gpen": [], "gwapt": [], "pmp": [], "cpa": [],
}
# build a reverse alias map: any surface form -> canonical
ALIAS = {}
for canon, aliases in LEXICON.items():
    ALIAS[canon] = canon
    for a in aliases:
        ALIAS[a] = canon

YEARS = re.compile(r"(\d{1,2})\s*\+?\s*years?", re.I)
MUST_CUES = ("require", "must", "minimum", "at least", "essential", "mandatory")
NICE_CUES = ("prefer", "bonus", "plus", "nice to have", "a plus", "ideal", "desirable")


def normalize(text):
    return re.sub(r"[^a-z0-9+#./ -]", " ", text.lower())


def terms_in(text):
    """Return the set of meaningful terms (lexicon multiword + single tokens) present."""
    norm = normalize(text)
    found = set()
    for surface, canon in ALIAS.items():
        if re.search(r"(?<![a-z0-9])" + re.escape(surface) + r"(?![a-z0-9])", norm):
            found.add(canon)
    for tok in re.findall(r"[a-z0-9][a-z0-9+#.]{1,}", norm):
        tok = tok.strip(".")
        if tok in STOP or tok.isdigit() or len(tok) < 3:
            continue
        found.add(ALIAS.get(tok, tok))
    return found


def jd_keywords(jd_text, limit=25):
    """Rank JD terms by frequency, with a boost for lexicon skills and requirement context."""
    norm = normalize(jd_text)
    lines = [ln.strip() for ln in jd_text.splitlines() if ln.strip()]
    counts = {}
    # count lexicon multiword hits
    for surface, canon in ALIAS.items():
        n = len(re.findall(r"(?<![a-z0-9])" + re.escape(surface) + r"(?![a-z0-9])", norm))
        if n:
            counts[canon] = counts.get(canon, 0) + n * 2  # lexicon boost
    # count single tokens
    for tok in re.findall(r"[a-z0-9][a-z0-9+#.]{1,}", norm):
        tok = tok.strip(".")
        if tok in STOP or tok.isdigit() or len(tok) < 3:
            continue
        c = ALIAS.get(tok, tok)
        counts[c] = counts.get(c, 0) + 1

    # assign each line a level: its own cue if present, else the current section's.
    line_level = {}
    section = "neutral"
    for ln in lines:
        low = ln.lower()
        is_header = low.rstrip().endswith(":") or len(low) < 40
        if any(c in low for c in NICE_CUES):
            lvl = "nice"
        elif any(c in low for c in MUST_CUES):
            lvl = "must"
        else:
            lvl = None
        if is_header and lvl:
            section = lvl
        line_level[ln] = lvl or section

    # which canonical terms each line actually contains (alias- and word-boundary-aware)
    line_terms = {ln: terms_in(ln) for ln in lines}

    def requirement_level(term):
        levels = {line_level[ln] for ln in lines if term in line_terms[ln]}
        if "must" in levels:
            return "must"
        if "nice" in levels:
            return "nice"
        return "neutral"

    # drop single words that are components of a multiword term we already have
    multiword = [t for t in counts if " " in t]
    component_words = set()
    for mw in multiword:
        component_words.update(mw.split())
    for w in component_words:
        counts.pop(w, None)

    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
    out = []
    for term, score in ranked:
        out.append({"term": term, "weight": score, "level": requirement_level(term)})
    return out


def rank_bullets(resume_text, jd_terms, top=5):
    key = {t["term"] for t in jd_terms}
    bullets = []
    for raw in resume_text.splitlines():
        if raw.lstrip().startswith("#"):
            continue  # markdown heading, not a bullet
        ln = raw.strip().lstrip("-*• \t").strip()
        if len(ln) < 20 or ln.endswith(":"):
            continue
        hit = terms_in(ln) & key
        if hit:
            bullets.append((len(hit), sorted(hit), ln))
    bullets.sort(key=lambda b: -b[0])
    return [{"matches": b[1], "bullet": b[2]} for b in bullets[:top]]


def years_required(jd_text):
    out = []
    for ln in jd_text.splitlines():
        if "year" in ln.lower():
            m = YEARS.search(ln)
            if m:
                out.append({"years": int(m.group(1)), "context": ln.strip()[:120]})
    return out


def analyse(resume_text, jd_text):
    jd_terms = jd_keywords(jd_text)
    have = terms_in(resume_text)
    covered, missing = [], []
    for t in jd_terms:
        (covered if t["term"] in have else missing).append(t)
    must_missing = [t for t in missing if t["level"] == "must"]
    score = round(100 * len(covered) / len(jd_terms)) if jd_terms else 0
    return {
        "match_score": score,
        "covered": covered,
        "missing": missing,
        "missing_must_have": must_missing,
        "years_required": years_required(jd_text),
        "relevant_bullets": rank_bullets(resume_text, jd_terms),
        "counts": {"jd_keywords": len(jd_terms), "covered": len(covered), "missing": len(missing)},
    }


def render(r):
    L = []
    L.append(f"MATCH SCORE: {r['match_score']}%  "
             f"({r['counts']['covered']}/{r['counts']['jd_keywords']} key terms covered)")
    L.append("")
    if r["missing_must_have"]:
        L.append("Gaps in REQUIRED skills (address or be ready to explain):")
        for t in r["missing_must_have"]:
            L.append(f"  - {t['term']}")
        L.append("")
    other_missing = [t for t in r["missing"] if t["level"] != "must"]
    if other_missing:
        L.append("Other missing keywords (add if you truthfully have them):")
        L.append("  " + ", ".join(t["term"] for t in other_missing))
        L.append("")
    if r["years_required"]:
        L.append("Experience the posting asks for:")
        for y in r["years_required"]:
            L.append(f"  - {y['years']}+ years: {y['context']}")
        L.append("")
    L.append("Covered — mirror this JD's wording where your resume already earns it:")
    L.append("  " + ", ".join(t["term"] for t in r["covered"]) if r["covered"] else "  (none matched)")
    L.append("")
    if r["relevant_bullets"]:
        L.append("Your most relevant bullets (lead with these):")
        for b in r["relevant_bullets"]:
            L.append(f"  - [{', '.join(b['matches'])}] {b['bullet']}")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Honest resume-to-job-description match report.")
    ap.add_argument("--resume", required=True, help="path to the resume (text or markdown)")
    ap.add_argument("--jd", required=True, help="path to the job description (text)")
    ap.add_argument("--json", action="store_true", help="print the full report as JSON")
    args = ap.parse_args(argv)
    resume = open(args.resume, encoding="utf-8").read()
    jd = open(args.jd, encoding="utf-8").read()
    if not resume.strip() or not jd.strip():
        ap.error("resume and jd must both be non-empty")
    report = analyse(resume, jd)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        sys.stdout.write(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
