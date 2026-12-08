# The resume format that works

These rules are the consensus of university career centers (Stanford, MIT, Harvard, Berkeley,
Tufts, UMass) and the "Sheets" template that has sat in r/resumes' sidebar as the recommended
format since 2018. They agree almost completely. `resume_lint.py` checks the mechanical ones.

## Structure

- **Reverse-chronological** is the default: most recent role first, in every section. It is the
  most common and most skimmable format, and the right choice when your experience is relevant to
  the target. (Functional/skills-based is only for career-changers or large gaps.)
- **Section order:** Contact info → Experience → Education → Skills (move Education above
  Experience only if you're a student or new grad). Order sections to match what the posting
  prioritizes — if they lead with education, so do you.
- **Lead with your most impressive experience.** An objective or summary is optional; most guides
  say skip it and let your best bullet be the first thing read.
- **Contact info** at the very top: name, email, phone, city, and relevant links (LinkedIn,
  GitHub, portfolio). Missing contact info is one of the most common disqualifying mistakes.

## Bullets — the heart of the resume

- **Start every bullet with a strong action verb.** Past tense for past roles, present tense for
  the current one. Avoid "Responsible for," "Duties included," "Worked on," "Helped with" — they
  describe a job, not an accomplishment.
- **Write achievements, not duties, and quantify them.** The model bullet is *action verb + what
  you did + measurable result*: "Created a marketing campaign that increased membership by 25%"
  (Stanford). Numbers — %, $, time saved, scale, team size — are what make a bullet land in the
  six seconds a recruiter spends.
- **Keep every claim believable and verifiable.** Don't oversell; you will be asked about it.
- **3–5 bullets per role.** For older or less relevant jobs, use fewer or none.
- **No first-person pronouns** (I, me, my, we). "Managed a team of three," not "I managed a team."

## Formatting

- **One page** for under ~10 years of experience; two only if your experience truly fills it.
  Padding (obvious-duty bullets, an objective, references) is what bloats a one-pager to two.
- **Font** 10–12pt, clean and standard (Arial, Calibri, Times New Roman). **Margins** ≥ 1 inch.
  **Left-aligned.** Use bold for section headings, sparingly elsewhere.
- **Consistent dates:** month + year, abbreviated ("Jan 2023 – Present", not "January 2023" or
  "1/23"). Pick one style and hold it.
- **Drop** "References available upon request" — it wastes a line. Keep references in a separate
  document.
- **Single column, standard headings** — multi-column layouts, tables and text boxes can confuse
  applicant tracking systems.

## Tailoring and ATS

- **There is no general resume.** Tailor to each posting: work its exact keywords into your bullets
  where you truthfully match them — ATS screens search for those terms, and recruiters look for
  them too. (This is what `match_report.py` surfaces.)
- Spell out an acronym with its term once ("Active Directory (AD)") so either form matches.
- Save and submit in the format they ask for; keep a clean plain-text version that parses.

## Sources

Stanford Career Education; MIT CAPD and Communication Lab; Harvard FAS Mignone Center for Career
Success; UC Berkeley I School; Tufts; UMass; and the SheetsResume / r/resumes community template.
Guidance varies by country — these reflect US conventions.
