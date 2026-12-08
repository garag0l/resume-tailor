#!/usr/bin/env python3
"""Regenerate docs/demo.svg from a real run of the match report.

    python3 docs/make_demo.py

Standard library only. The SVG shows exactly what the command prints.
"""
import os
import subprocess
import sys
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMD = ["scripts/match_report.py", "--resume", "examples/resume.md", "--jd", "examples/job-description.txt"]
RED, GREEN, BLUE, AMBER = "#ff7b72", "#56d364", "#79c0ff", "#e3b341"
FG, MUTED, BG, BAR = "#e6edf3", "#8b949e", "#0d1117", "#161b22"
CHAR_W, LINE_H, PAD, FONT = 8.1, 20, 18, 13.5
WRAP = 100


def colour_for(line, state):
    s = line.strip()
    if s.startswith("MATCH SCORE:"):
        return BLUE
    if s.endswith(":") and not s.startswith("-"):
        if "REQUIRED" in s:
            return RED
        if "Covered" in s:
            return GREEN
        return BLUE
    if state == "required" and s.startswith("- "):
        return RED
    return None


def wrap(line):
    out, indent = [], "    "
    while len(line) > WRAP:
        cut = line.rfind(" ", 0, WRAP)
        cut = cut if cut > 24 else WRAP
        out.append(line[:cut])
        line = indent + line[cut:].lstrip()
    out.append(line)
    return out


def main():
    res = subprocess.run([sys.executable] + CMD, cwd=ROOT, capture_output=True, text=True)
    rows = [("$ python3 scripts/match_report.py --resume resume.md --jd job.txt", None, True)]
    state = None
    for raw in res.stdout.rstrip("\n").split("\n"):
        s = raw.strip()
        if s.startswith("Gaps in REQUIRED"):
            state = "required"
        elif s.endswith(":"):
            state = None
        col = colour_for(raw, state)
        for i, piece in enumerate(wrap(raw)):
            rows.append((piece, col if i == 0 else None, False))

    width = int(PAD * 2 + CHAR_W * max(len(r[0]) for r in rows))
    top = 44
    height = top + LINE_H * len(rows) + PAD
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" role="img" '
        'aria-label="match_report.py comparing a resume to a job description: score, gaps and relevant bullets">' % (width, height, width),
        '<rect width="100%%" height="100%%" rx="10" fill="%s"/>' % BG,
        '<rect width="100%%" height="32" rx="10" fill="%s"/><rect y="20" width="100%%" height="12" fill="%s"/>' % (BAR, BAR),
        '<circle cx="20" cy="16" r="6" fill="#ff5f56"/><circle cx="40" cy="16" r="6" fill="#ffbd2e"/><circle cx="60" cy="16" r="6" fill="#27c93f"/>',
        '<g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,\'Liberation Mono\',monospace" font-size="%g" xml:space="preserve">' % FONT,
    ]
    for i, (text, col, prompt) in enumerate(rows):
        y = top + LINE_H * i + FONT
        if prompt:
            out.append('<text x="%d" y="%d" fill="%s" font-weight="bold">%s</text>' % (PAD, y, FG, escape(text)))
        elif col:
            bold = ' font-weight="bold"' if text.strip().startswith("MATCH SCORE:") else ""
            out.append('<text x="%d" y="%d" fill="%s"%s>%s</text>' % (PAD, y, col, bold, escape(text)))
        elif text:
            out.append('<text x="%d" y="%d" fill="%s">%s</text>' % (PAD, y, FG, escape(text)))
    out.append("</g></svg>")
    path = os.path.join(ROOT, "docs", "demo.svg")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("wrote %s (%d rows, %dx%d)" % (os.path.relpath(path, ROOT), len(rows), width, height))


if __name__ == "__main__":
    main()
