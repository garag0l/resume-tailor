# Resume Tailor

**Match your resume to a job post, honestly. See which of the posting's requirements you actually cover, which you're missing (required vs nice-to-have), and your most relevant bullets — then tailor using only what's true.**

[![CI](https://github.com/garag0l/resume-tailor/actions/workflows/ci.yml/badge.svg)](https://github.com/garag0l/resume-tailor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Works with Claude Code](https://img.shields.io/badge/works%20with-Claude%20Code-d97757)](https://claude.com/claude-code)
[![Works with Claude.app](https://img.shields.io/badge/works%20with-Claude.app-d97757)](https://claude.ai)
[![GitHub stars](https://img.shields.io/github/stars/garag0l/resume-tailor?style=flat)](https://github.com/garag0l/resume-tailor/stargazers)

A Claude skill for tailoring a resume to a specific role the right way: surface the experience the job cares about, mirror the posting's language where you truthfully match it, fix the bullets against the format recruiters actually scan for, and know the real gaps before you apply — without inventing anything.

**1. Match your resume to the posting:**

![match_report.py comparing a resume to a job description](docs/demo.svg)

**2. Check it against the proven format:**

![resume_lint.py flagging weak bullets and missing metrics](docs/demo-lint.svg)

## Why this exists

Tailoring a resume is good advice that quietly invites a bad habit. Ask a language model to "optimize my resume for this job" and it will cheerfully add skills you never mentioned, inflate "familiar with" into "expert in," and invent a metric to make a bullet pop. That gets you an interview you can't survive.

This skill splits the work so the honest version is the easy version. Two offline tools do the mechanical parts in code — matching the posting's requirements to your real experience, and checking your bullets against the format every major career center agrees on. Claude does the judgement around a hard rule — **only experience the resume truly shows** — reordering, re-surfacing and re-wording to fit the role, never fabricating. You get a resume that's tuned for the job, strong on its own terms, and true to you.

## What you get

**Match report** (`match_report.py`):
- **Match score** — how much of the posting's key language your resume already earns.
- **Covered** — the terms to mirror, because you genuinely have them.
- **Missing** — split into **required** (real gaps to address or speak to) and **nice-to-have**.
- **Experience asked for**, and your **most relevant bullets** to lead with.

**Resume linter** (`resume_lint.py`) — the rules Stanford, MIT, Harvard, Berkeley and the r/resumes "Sheets" template all agree on:
- Weak-verb bullets ("Responsible for…", "Worked on…") that describe duties, not achievements.
- Achievements with no number to quantify them.
- First-person pronouns, missing contact info, an objective that should probably go.
- Un-abbreviated or inconsistent dates, and a resume running past one page.
- A 0–100 quality score, so you can see it improve.

## Install

The skill sits at the repository root, so a clone drops straight into your skills directory.

### Claude Code

```bash
# all projects
git clone https://github.com/garag0l/resume-tailor.git ~/.claude/skills/resume-tailor
# one project, from inside it
git clone https://github.com/garag0l/resume-tailor.git .claude/skills/resume-tailor
```

### Claude.app and Claude Desktop

Download this repository as a ZIP (**Code → Download ZIP**) and upload it as a skill under **Settings → Capabilities → Skills**.

### Other agents

Open Agent Skills format: a folder with `SKILL.md`, a Markdown reference and one dependency-free Python script. Copy it into your agent's skills directory.

## Usage

Paste your resume and the job post and ask:

```
Tailor my resume to this job. <resume> <job description>
How well do I match this role, and what am I missing?
```

Both tools also run on their own, with Python 3 and no packages (CI tests 3.11 and 3.13):

```bash
python3 scripts/match_report.py --resume resume.md --jd job.txt
python3 scripts/resume_lint.py resume.md            # quality score + fixes
python3 scripts/resume_lint.py resume.md --strict   # warnings fail (CI / pre-commit)
```

## What's inside

| File | Purpose |
|---|---|
| [`SKILL.md`](SKILL.md) | The workflow: run both reports, tailor truthfully, never invent, hand over |
| [`references/resume-format.md`](references/resume-format.md) | The proven format with sources (Stanford, MIT, Harvard, r/resumes) |
| [`references/tailoring-guide.md`](references/tailoring-guide.md) | What tailoring is, the lines not to cross, ATS formatting, handling a real gap |
| [`scripts/match_report.py`](scripts/match_report.py) | Resume-to-JD match analyzer |
| [`scripts/resume_lint.py`](scripts/resume_lint.py) | Resume quality linter |
| [`examples/`](examples) | A strong sample resume, a deliberately weak one, and a job description |

## How it's tested

32 tests across both tools. The match analyzer: keyword extraction (multiword skills like "penetration testing," aliases like AWS → amazon web services and k8s → kubernetes, stopword and trailing-punctuation cleanup), section-aware requirement levels (a skill under "Nice to have" is nice, under "Requirements" is required), the match math (covered + missing = total), years extraction, bullet ranking from real lines, and — importantly — that a skill only in the job description is never reported as covered. The linter: weak-opener detection, the quantify check, pronouns, the references line, contact-info, objective-as-info-not-error, date format, and that the strong sample scores 90+ while the weak one scores under 50. CI runs the suite on Linux and Windows.

```bash
python3 -m unittest discover -s tests
```

Limits: matching is keyword-level, so apply judgement — an "OR" requirement shows the missing half as a gap even when you have the other, and a near-synonym ("automate" vs "automation") can read as missing. The linter checks what it can see in text; it can't judge whether a claim is true or whether the layout fits one page once rendered. Both are English-oriented and read plain text or markdown; export a PDF resume to text first. The format rules reflect US conventions (guidance varies by country). These tools tailor and check; they submit nothing.

## Authorized and honest use

This helps you present your own real experience in the best truthful light for a specific role. It makes no network calls and submits nothing. It is not for fabricating experience — the entire design is built to make the honest version the easy one.

## Contributing

Issues and pull requests welcome: a skill to add to the lexicon, a better requirement-section parser, an alias it should know. Keep the script standard-library-only and offline.

## License

[MIT](LICENSE). By [Murat Bekgi](https://muratbekgi.com).

If this helped you land an interview you could stand behind, a star helps other people find it.
