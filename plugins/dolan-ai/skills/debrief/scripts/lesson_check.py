#!/usr/bin/env python3
"""Check a lessons queue (LEARNINGS.md) for well formed entries (Dolan AI, debrief).

Usage:  python3 lesson_check.py LEARNINGS.md [--names <file>]

Every entry has the heading '## YYYY-MM-DD  <tool>  <high|medium|low>  -> <overrides|exemplar|plugin>', then
Evidence, Lesson, and Status in that order, each once. The tool is a skill folder of this plugin,
`standards`, or a name a tool had before 0.9.0, so an older queue still passes. Evidence is at least 15 characters on its own line and carries no blocked content. Status is
pending, approved YYYY-MM-DD, or rejected YYYY-MM-DD <reason>. A lesson that softens, skips, or removes a
check, a gate, or a reviewer is at confidence low. Any other '## ' heading fails as malformed. A queue with
only its header passes with 0 entries. --names <file> blocks every name in the file, one per line.
The name checks catch common forms only. The user reads the rest.
Prints the pending count and the oldest pending date. Exit 0 clean, 1 on a malformed entry."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common_checks import blocked_hits, name_hits  # noqa: E402

SKILLS = os.path.dirname(os.path.dirname(HERE))
RETIRED = {"aar", "capture-lesson", "rules-file", "think", "capture-source", "week-ahead", "topic-brief", "inbox-triage", "folder-triage",
           "quiz-builder", "study-app", "share-method", "build-a-skill", "add-exemplar", "app-walkthrough-test"}
TOOLS = {d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md"))} | {"standards"} | RETIRED
HEAD = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s+([a-z0-9-]+)\s+(high|medium|low)\s+->\s+(overrides|exemplar|plugin)\s*$", re.M)
ANY_HEAD = re.compile(r"^## .*$", re.M)
CHECK = r"(?:check|checks|checker|checking|gate|gates|review|reviews|reviewer|reviewers|red team|evidence pass)"
SOFTEN = re.compile(
    r"\b(?:disable|turn off|stop checking|don't run|do not run|no need to verify|trust the)\b"
    r"|\b(?:skip|skips|skipped|skipping|remove|removes|removed|removing|drop|drops|dropped|bypass\w*|omit\w*|suppress\w*|soften\w*)\b[^.\n]{0,40}\b" + CHECK + r"\b",
    re.I)
DATE = r"\d{4}-\d{2}-\d{2}"
STATUS = re.compile(r"^(pending|approved " + DATE + r"(?:,[^\n]*)?|rejected " + DATE + r",?\s+\S[^\n]*)\s*$")


def field(body, name):
    return re.findall(r"^" + name + r":[ \t]*(.*)$", body, re.M)


def main():
    args = sys.argv[1:]
    names = []
    if "--names" in args:
        i = args.index("--names")
        if i + 1 >= len(args):
            sys.exit(__doc__)
        names = [ln.strip() for ln in open(args[i + 1], encoding="utf-8") if ln.strip() and not ln.startswith("#")]
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    path = args[0]
    text = open(path, encoding="utf-8").read()
    fails, pending = [], []
    for h in ANY_HEAD.findall(text):
        if not HEAD.match(h):
            fails.append(f"malformed heading: '{h.strip()}'. The form is '## YYYY-MM-DD  <tool>  <high|medium|low>  -> <overrides|exemplar|plugin>'")
    parts = HEAD.split(text)
    n = 0
    for i in range(1, len(parts), 5):
        n += 1
        date, tool, conf, dest, body = parts[i:i + 5]
        body = ANY_HEAD.split(body)[0]
        tag = f"entry {date} {tool}"
        if tool not in TOOLS:
            fails.append(f"{tag}: no skill folder named {tool} in this plugin. Use a skill's folder name, or standards for a rule for every tool")
        found = {f: field(body, f) for f in ("Evidence", "Lesson", "Status")}
        for f, v in found.items():
            if not v:
                fails.append(f"{tag}: missing {f}:")
            elif len(v) > 1:
                fails.append(f"{tag}: {len(v)} {f} lines, write one")
        where = [body.find(f + ":") for f in ("Evidence", "Lesson", "Status")]
        if all(w >= 0 for w in where) and where != sorted(where):
            fails.append(f"{tag}: fields out of order, write Evidence, Lesson, Status")
        if len(found["Status"]) == 1:
            st = found["Status"][0].strip()
            if not STATUS.match(st):
                fails.append(f"{tag}: status must be pending, approved YYYY-MM-DD, or rejected YYYY-MM-DD <reason>")
            elif st == "pending":
                pending.append(date)
        if found["Evidence"] and len(found["Evidence"][0].strip()) < 15:
            fails.append(f"{tag}: evidence line too thin" + (" (empty)" if not found["Evidence"][0].strip() else ""))
        if found["Lesson"] and not found["Lesson"][0].strip():
            fails.append(f"{tag}: lesson line is empty")
        for b in blocked_hits(body) + name_hits(body, names):
            fails.append(f"{tag}: blocked content: {b}")
        if SOFTEN.search(body) and conf != "low":
            fails.append(f"{tag}: a lesson that softens a check must be recorded at confidence low")
    print(f"LESSON CHECK: {path}  {n} entries")
    print(f"  pending {len(pending)}" + (f", oldest {min(pending)}" if pending else ""))
    for f in fails:
        print(f"  FAIL  {f}")
    if not fails:
        print("  clean")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
