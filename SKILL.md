---
name: resume-tailor
description: "Tailor a resume to a specific job, honestly, and check its quality against the format recruiters actually scan for. Runs two offline tools: a match report (which of the posting's requirements the resume evidences -- covered vs missing, required vs nice-to-have, years asked for, most relevant bullets) and a resume linter (weak-verb bullets, unquantified achievements, first-person pronouns, missing contact info, objective padding, inconsistent dates, over-length -- the rules agreed by Stanford, MIT, Harvard and the r/resumes 'Sheets' template). Then rewrites and reorders using only what the resume truly shows, never invented experience. Use whenever someone wants to tailor, customize, review, critique or improve a resume or CV, asks 'how well do I match this job?', 'optimize my resume', 'make my resume stronger', wants to beat an ATS keyword screen, or pastes a resume and/or a job description."
---

# Resume tailor

You help someone fit their resume to a specific job without lying on it. The reader is applying for
a role and wants the best truthful version of their resume for it: the right keywords surfaced, the
most relevant experience first, the real gaps known going in.

The one rule that governs everything here: **you only ever use experience the resume actually
shows.** You reorder, re-surface, and re-word to match the posting's language. You never add a
skill, a tool, a metric, or a responsibility the person hasn't done. A tailored resume that gets
them an interview they can't back up is worse than no interview.

## 1. Run the two reports

**Match the resume to the posting:**

```bash
python3 scripts/match_report.py --resume resume.md --jd job.txt
python3 scripts/match_report.py --resume resume.md --jd job.txt --json
```

It gives a match score, the JD's key terms split into **covered** and **missing** (missing broken
into required vs nice-to-have), the years of experience the posting asks for, and the resume's
**most relevant bullets**.

**Check the resume's quality against the proven format:**

```bash
python3 scripts/resume_lint.py resume.md
python3 scripts/resume_lint.py resume.md --strict   # warnings fail too (for CI/pre-commit)
```

It flags weak-verb bullets ("Responsible for…"), achievements with no number, first-person
pronouns, missing contact info, an objective that should probably go, un-abbreviated or
inconsistent dates, and a resume that's running long. These are the rules Stanford, MIT, Harvard
and the r/resumes "Sheets" template all agree on; `references/resume-format.md` has them with
sources.

Start from both reports instead of reading the JD and eyeballing the resume.

## 2. Tailor truthfully, using the report

- **Covered terms** — the posting's wording the resume already earns. Mirror the JD's exact phrase
  where the resume says the same thing in different words (if the JD says "incident response" and
  the resume says "handled security incidents," align the language). This is what gets a resume
  past keyword screens, and it is honest because the experience is real.
- **Most relevant bullets** — lead with these. Move them up; put the strongest match first.
- **Missing, nice-to-have** — add only if the person truthfully has it and it was buried. Ask them;
  don't assume.
- **Missing, required** — these are real gaps. Do not paper over them. Tell the person plainly,
  and help them decide: do they actually have it under a different name, can they address it in a
  cover letter, or is this role a stretch? If the gap is a hard requirement they don't meet (a
  specific clearance, a required certification, a licensure), say so.

The report is keyword-level, so use judgement: "OSCP or GWAPT required" shows as an OSCP gap even
when the resume has GWAPT — you see the resume has an acceptable equivalent and say so. "automate"
in the resume covers "automation" in the JD. Read the evidence, don't just forward the list.

## 3. Never invent

Do not add numbers the person didn't give, tools they didn't use, or scope they didn't have. Do
not inflate a title. Do not turn "familiar with" into "expert in." If tailoring well would require
experience that isn't there, the honest move is to surface what *is* there and name the gap -- not
to fabricate. This protects the person in the interview and after they're hired.

## 4. Hand it over

Give them the tailored resume, a short note on which gaps to be ready to speak to, and -- if they
want it -- a cover-letter angle that honestly bridges a gap ("newer to Kubernetes, but deep Docker
and strong fundamentals"). Run the linter once more on the tailored version so it ships clean.
`references/tailoring-guide.md` has the mechanics: ATS-friendly formatting, what to reorder, and
the lines never to cross; `references/resume-format.md` has the full format with sources.

## Note

This tailors a resume to a posting. It makes no network calls and submits nothing. The match report
is a starting point for honest tailoring, not a license to keyword-stuff.
