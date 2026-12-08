#!/usr/bin/env python3
"""Lint a resume against the rules that make the 'Sheets' / r/resumes format work.

Offline, standard library only. Checks the things recruiters skim for in six
seconds: strong action-verb bullets with measurable results (not duties), the
most impressive experience first (no objective/summary padding), first-person
pronouns removed, consistent abbreviated dates, and a length that fits.

It flags; it does not rewrite. Pair the flags with the resume's real facts to
strengthen bullets truthfully -- never invent a number to clear a check.

Usage:
    python3 scripts/resume_lint.py resume.md
    python3 scripts/resume_lint.py resume.md --json
    python3 scripts/resume_lint.py resume.md --strict   # warnings fail too
"""
import argparse
import json
import re
import sys

WEAK_OPENERS = (
    "responsible for", "responsibilities included", "duties included", "worked on",
    "helped", "assisted", "assisted with", "participated in", "involved in",
    "tasked with", "in charge of", "handled", "worked with", "contributed to",
)
ACTION_VERBS = set("""led built designed developed created launched shipped delivered implemented
engineered architected automated migrated optimized reduced increased improved grew cut saved
drove scaled streamlined managed owned directed coordinated mentored trained spearheaded
established founded launched negotiated closed won secured generated produced analyzed
researched investigated discovered identified resolved fixed debugged tested deployed
maintained refactored integrated standardized consolidated redesigned rebuilt accelerated
boosted expanded launched championed founded authored published presented delivered facilitated
organized planned executed oversaw supervised recruited hired coached onboarded forecasted
modeled quantified measured tracked reported audited secured hardened remediated detected
prevented mitigated accomplished achieved administered chaired consolidated allocated appraised
audited budgeted computed calculated taught presented awarded earned ranked selected initiated
launched pioneered overhauled transformed unified simplified translated wrote edited devised
formulated instituted introduced orchestrated piloted revamped synthesized validated verified""".split())
PRONOUNS = re.compile(r"\b(i|me|my|myself|we|our)\b", re.I)
QUANT = re.compile(r"(\d|\$|%|\bx\d|\b\d+[kkmb]\b)", re.I)
LONG_MONTH = re.compile(r"\b(January|February|March|April|June|July|August|September|October|November|December)\b")
OBJECTIVE = re.compile(r"^\s*(career\s+)?(objective|summary|professional summary|profile)\s*:?\s*$", re.I)
DATE_RANGE = re.compile(r"\b(19|20)\d{2}\b")


def is_bullet(raw):
    return raw.lstrip().startswith(("-", "*", "•", "·", "●"))


def bullet_text(raw):
    return raw.lstrip().lstrip("-*•·● \t").strip()


def first_word(s):
    m = re.match(r"[A-Za-z][A-Za-z'/-]*", s)
    return m.group(0) if m else ""


def lint(text):
    lines = text.splitlines()
    findings = []

    def add(sev, rule, msg):
        findings.append({"severity": sev, "rule": rule, "message": msg})

    bullets = [(i, bullet_text(ln)) for i, ln in enumerate(lines) if is_bullet(ln) and len(bullet_text(ln)) > 2]

    # objective / summary near the top — optional, but many guides say lead with experience
    head = lines[:12]
    for ln in head:
        if OBJECTIVE.match(ln):
            add("info", "objective",
                "An objective/summary is optional — consider leading with your most impressive "
                "experience instead (Stanford/Sheets).")
            break

    # contact info at the top (Harvard lists missing contact info as a top-5 mistake)
    top = "\n".join(lines[:10])
    if "@" not in top:
        add("warn", "contact-info", "No email found near the top — add your contact info (email, phone).")

    # "References available upon request" — drop it (Stanford, Tufts)
    if re.search(r"references\s+available\s+upon\s+request", text, re.I):
        add("warn", "references-line",
            'Remove "References available upon request" — it wastes a line; provide references separately.')

    # per-bullet checks
    weak_verb = no_metric = 0
    for _, b in bullets:
        low = b.lower()
        if any(low.startswith(w) for w in WEAK_OPENERS):
            weak_verb += 1
            add("warn", "weak-opener",
                f'Weak opener — start with an action verb and an outcome, not "{first_word(b)}…": "{b[:70]}"')
        elif first_word(b).lower() not in ACTION_VERBS and first_word(b)[:1].isupper() is False:
            add("info", "action-verb",
                f'Consider leading with a strong past-tense verb: "{b[:70]}"')
        if not QUANT.search(b):
            no_metric += 1

    if bullets and no_metric / len(bullets) > 0.5:
        add("warn", "quantify",
            f"{no_metric} of {len(bullets)} bullets have no number. Quantify results "
            "(%, $, time saved, scale) wherever it's true.")

    # first-person pronouns
    pro_lines = [bullet_text(ln) for ln in lines if is_bullet(ln) and PRONOUNS.search(bullet_text(ln))]
    if pro_lines:
        add("warn", "no-pronouns",
            f'Remove first-person pronouns ("I", "my", "we") from bullets ({len(pro_lines)} found).')

    # inconsistent / un-abbreviated dates
    if LONG_MONTH.search(text):
        add("info", "date-format",
            'Abbreviate months for consistency ("Jul." not "July"), e.g. "Jan 2023 – Present".')

    # length heuristic (roughly one page)
    words = len(re.findall(r"\S+", text))
    if len(bullets) > 28 or words > 900:
        add("warn", "length",
            f"Looks long for one page ({len(bullets)} bullets, ~{words} words). "
            "Trim obvious-duty bullets and anything irrelevant to the target role.")

    # bullet grouping: a role with too many bullets
    group = 0
    for ln in lines:
        if is_bullet(ln) and len(bullet_text(ln)) > 2:
            group += 1
        else:
            if group > 6:
                add("info", "bullets-per-role",
                    "A role has more than 6 bullets — keep the 3–5 strongest, cut the rest.")
            group = 0
    if group > 6:
        add("info", "bullets-per-role", "A role has more than 6 bullets — keep the 3–5 strongest.")

    errors = sum(1 for f in findings if f["severity"] == "error")
    warns = sum(1 for f in findings if f["severity"] == "warn")
    # a simple 0-100 quality score
    penalty = 100
    penalty -= 8 * warns + 2 * sum(1 for f in findings if f["severity"] == "info")
    score = max(0, min(100, penalty))
    order = {"error": 0, "warn": 1, "info": 2}
    findings.sort(key=lambda f: order[f["severity"]])
    return {"score": score, "bullets": len(bullets), "findings": findings,
            "counts": {"error": errors, "warn": warns}}


def render(r):
    mark = {"error": "[x]", "warn": "[!]", "info": "[.]"}
    L = [f"RESUME QUALITY: {r['score']}/100   ({r['bullets']} bullets, "
         f"{r['counts']['warn']} warnings)", ""]
    if not r["findings"]:
        L.append("No issues found — strong, scannable bullets.")
        return "\n".join(L) + "\n"
    for f in r["findings"]:
        L.append(f"  {mark[f['severity']]} {f['rule']}: {f['message']}")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint a resume for the proven format's rules.")
    ap.add_argument("resume", help="path to the resume (text or markdown), or - for stdin")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="exit non-zero on warnings too")
    args = ap.parse_args(argv)
    text = sys.stdin.read() if args.resume == "-" else open(args.resume, encoding="utf-8").read()
    if not text.strip():
        ap.error("empty input")
    r = lint(text)
    print(json.dumps(r, indent=2)) if args.json else sys.stdout.write(render(r))
    bad = r["counts"]["error"] + (r["counts"]["warn"] if args.strict else 0)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
