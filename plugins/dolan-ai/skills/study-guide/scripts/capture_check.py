#!/usr/bin/env python3
"""Completeness report for a captured source (markdown).

Reports chapter inventory and words per chapter. Blocks on: a header without the exact TEXT ONLY line,
an empty chapter (headings and the figure inventory do not count as content), a consecutive duplicate
block (a paste that ran twice), and no '## ' chapter headings unless --single. Warns on thin chapters,
chapters with no '### Figures' block, and headings that follow a list (platforms that print a block's
title after its body). Headings inside code fences are ignored.

Usage:  python3 capture_check.py capture.md [--min-words 40] [--single]
Exit 0 = nothing blocking, 1 = a blocking issue.
"""
import re
import sys

THIN_DEFAULT = 40
TEXT_ONLY = ("TEXT ONLY: figures are not captured. Any claim that something is absent from this source "
             "must be checked against the rendered source.")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    thin = THIN_DEFAULT
    if "--min-words" in sys.argv:
        thin = int(sys.argv[sys.argv.index("--min-words") + 1])
    single = "--single" in sys.argv
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()

    # mark lines inside code fences
    fenced, inside = [], False
    for ln in lines:
        if re.match(r"^\s*(```|~~~)", ln):
            fenced.append(True)
            inside = not inside
        else:
            fenced.append(inside)

    # chapters: level 2 headings outside fences
    chapters, header, cur = [], [], None
    for i, ln in enumerate(lines):
        if not fenced[i] and re.match(r"^##\s+\S", ln):
            cur = {"title": ln[2:].strip(), "words": 0, "figures": False}
            chapters.append(cur)
            sub = None
            continue
        if cur is None:
            header.append(ln)
            continue
        if not fenced[i] and re.match(r"^#{3,6}\s", ln):
            sub = ln.lstrip("#").strip().lower()
            if sub == "figures":
                cur["figures"] = True
            continue
        if sub == "figures":
            continue
        cur["words"] += len(ln.split())

    blocking = 0
    print(f"CAPTURE CHECK: {path}")
    print(f"  chapters: {len(chapters)}   total words: {len(text.split())}")
    if TEXT_ONLY not in "\n".join(header):
        print("  MISSING the TEXT ONLY line in the header")
        blocking += 1
    for c in chapters:
        flag = ""
        if c["words"] == 0:
            flag = "  EMPTY"
            blocking += 1
        elif c["words"] < thin:
            flag = f"  thin (<{thin})"
        if not c["figures"]:
            flag += "  no figure inventory"
        print(f"  {c['words']:6d}  {c['title'][:70]}{flag}")

    # consecutive duplicate blocks (paragraph level, ignoring blanks)
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    dups = [(i, b) for i, b in enumerate(blocks[1:], start=1) if b == blocks[i - 1] and len(b) > 40]
    for i, b in dups:
        print(f"  DUPLICATE block {i}: {b[:60]!r}")
    blocking += len(dups)

    # headings that follow a list: possible title after content
    tac = 0
    for i in range(1, len(lines)):
        if not fenced[i] and re.match(r"^#{2,4}\s", lines[i]):
            j = i - 1
            while j >= 0 and not lines[j].strip():
                j -= 1
            if j >= 0 and re.match(r"^\s*([-*]|\d+[.)])\s", lines[j]):
                tac += 1
    if tac:
        print(f"  note: {tac} heading(s) directly follow a list. Check whether the platform prints titles after content.")

    if not chapters:
        if single:
            print("  note: no '## ' chapter headings, accepted with --single")
        else:
            print("  NO '## ' chapter headings. Add one per chapter or section, or pass --single for a one page source.")
            blocking += 1
    print(f"  -> {'blocking issues: ' + str(blocking) if blocking else 'nothing blocking'}")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
