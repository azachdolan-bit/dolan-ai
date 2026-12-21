#!/usr/bin/env python3
"""Check a set of review comments before they go back to the writer of a draft.

Usage:  python3 review_check.py --draft draft.md --comments comments.md

The comments file:

  # Comments for the writer
  What works: "<the writer's words>" <why it works>
  Fix first: comment 1.

  ## 1 (must fix)
  Your words: "<copied from the draft>"
  Comment: <what the reader runs into>
  Rule: [ED-1] "<the rule, word for word from references/rules.md>"
  Do: <a direction or a question>

A comment on a paper that another tool has a standard for can quote that standard instead:
  Rule: [SP-IP1] "<word for word from ../memo/references/staff-papers.md>"
  Rule: [award] "<word for word from ../award/references/standard.md>", and so for fitrep and counseling

A comment that rests on the reader and not on a rule carries "Reader's question: <the question>" in place of Rule.

Exit 1 when a comment quotes words the draft does not carry, quotes a rule wrong, has neither a rule nor a reader's
question, quotes a rule that does not cover the words it is used on, hands over the rewritten sentence, or is about the person, or when must fix comments do not come first or
nothing says what works. More than ten comments warns.
"""
import argparse
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "..", "references", "rules.md")
SKILLS = os.path.join(HERE, "..", "..")
# A rule about one kind of word is only good on a sentence that has it
COVERS = {
    "ED-20": (r"\bmarines?\b", "the word Marine"), "ED-23": (r"\d(?:nd|rd)\b", "2nd, 3rd, or the like"),
    "ED-26": (r"\brank", "the word rank"), "ED-27": (r"\bw[io]n", "an award that was won"),
    "ED-28": (r"\b(?:however|moreover|meanwhile)\b", "however, moreover, or meanwhile"),
    "ED-31": (r"(?:^|[.!?]\s+)(?:who|whom|whose|which|that)\b", "a sentence that opens with who, whom, whose, which, or that"),
    "ED-43": (r"\d", "a time"), "ED-50": (r"\bshall\b", "the word shall"),
}
PERSON = r"\b(?:lazy|careless|sloppy|unprofessional|stupid|dumb|incompetent|terrible|awful|embarrassing|you always|you never|you clearly|you(?: are|'re) (?:being |too |very )?(?:vague|unclear|confusing|wrong|rambling|disorganized)|you don't know|you obviously)\b"
HANDED = r"\b(?:should read|should say|rewrite (?:it |this )?(?:as|to)|change (?:it|this|that) to|replace (?:it|this|that) with|try writing|make it say|reword (?:it |this )?(?:as|to)|better version)\b|\b(?:open|start|begin|end|close|finish)\b[^.:]{0,40}\b(?:with|like this|as):"


def flat(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    return " ".join(s.split())


def outer(s):
    """The text between the first and last quotation mark, so a quote inside a quote survives."""
    i, j = s.find('"'), s.rfind('"')
    return s[i + 1:j] if 0 <= i < j else ""


def standards():
    """Every quotable rule: this tool's by ID, other tools' by ID, and award, fitrep, and counseling by name."""
    out = {}
    for p in glob.glob(os.path.join(SKILLS, "*", "references", "*.md")):
        out.update((k, flat(v)) for k, v in re.findall(r"^- \*\*\[([A-Z]+-[A-Z]*\d+)\]\*\* ([^\n]*)", open(p, encoding="utf-8").read(), re.M))
    for tool in ("award", "fitrep", "counseling"):
        p = os.path.join(SKILLS, tool, "references", "standard.md")
        if os.path.isfile(p):
            out[tool] = flat(open(p, encoding="utf-8").read())
    return out


def main():
    ap = argparse.ArgumentParser(description="Check review comments before they go back to the writer.")
    ap.add_argument("--draft", required=True)
    ap.add_argument("--comments", required=True)
    a = ap.parse_args()
    draft = flat(open(a.draft, encoding="utf-8").read())
    text = open(a.comments, encoding="utf-8").read()
    rules = standards()
    fails, warns = [], []

    top = re.split(r"^## ", text, maxsplit=1, flags=re.M)[0]
    works = re.search(r"^What works:\s*(.+)$", top, re.M)
    if not works:
        fails.append("no \"What works:\" line. Say what the writer should keep doing, with their words quoted")
    else:
        q = re.search(r'"([^"]+)"', flat(works.group(1)))
        if not q or q.group(1).strip(".") not in draft:
            fails.append("What works: quote the writer's own words, copied from the draft")
    if not re.search(r"^Fix first:\s*\S", top, re.M):
        fails.append("no \"Fix first:\" line. Name the one comment that matters most")

    blocks = re.findall(r"^## (\d+)\s*\(?([^)\n]*)\)?\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not blocks:
        fails.append("no numbered comment")
    order = []
    for n, level, body in blocks:
        t = f"comment {n}"
        level = level.strip().lower()
        if level not in ("must fix", "should fix"):
            fails.append(f"{t}: mark it (must fix) or (should fix)")
        order.append(level)
        f = {k: flat(v) for k, v in re.findall(r"^(Your words|Comment|Rule|Reader's question|Do):\s*(.*?)(?=^(?:Your words|Comment|Rule|Reader's question|Do):|\Z)", body.replace("\u2019", "'"), re.M | re.S)}
        said = outer(f.get("Your words", ""))
        if not said:
            fails.append(f"{t}: no Your words line with the writer's words in quotation marks")
        elif said not in draft:
            fails.append(f"{t}: \"{said[:60]}\" is not in the draft. Copy the writer's words exactly")
        if not f.get("Comment"):
            fails.append(f"{t}: no Comment line")
        if not f.get("Do"):
            fails.append(f"{t}: no Do line. Give a direction or a question the writer can act on")
        rule, ask = f.get("Rule"), f.get("Reader's question")
        if not rule and not ask:
            fails.append(f"{t}: no Rule and no Reader's question. A comment with neither is a preference, so cut it")
        if rule:
            m = re.search(r"\[([\w-]+)\]", rule)
            if not m or m.group(1) not in rules:
                fails.append(f"{t}: Rule names no ID from references/rules.md or another tool's standard")
            else:
                words = outer(rule)
                if not words or words not in rules[m.group(1)]:
                    fails.append(f"{t}: {m.group(1)} is not quoted word for word. Copy it from the reference file that carries it")
                pat, what = COVERS.get(m.group(1), ("", ""))
                if said and not re.search(pat, said, re.I):
                    fails.append(f"{t}: {m.group(1)} covers {what}, and the words quoted have none. Find the rule that fits, or ask the reader's question")
        said_to = " ".join(f.get(k, "") for k in ("Comment", "Do", "Reader's question"))
        if re.search(HANDED, said_to, re.I):
            fails.append(f"{t}: hands over the rewritten words. Say what is wrong and ask the question, and the writer rewrites it [ED-X3]")
        else:
            for q in re.findall(r'"([^"]+)"', said_to):
                if len(q.split()) >= 5 and q.strip(".") not in draft and not any(q in r for r in rules.values()):
                    fails.append(f"{t}: a rewritten sentence in quotation marks: \"{q[:50]}\". The writer rewrites it [ED-X3]")
        if re.search(PERSON, said_to, re.I):
            fails.append(f"{t}: about the person, not the words. Comment on the sentence [ED-46]")
    if "should fix" in order and "must fix" in order[order.index("should fix"):]:
        fails.append("the order: every must fix comes before the first should fix")
    if len(blocks) > 10:
        warns.append(f"{len(blocks)} comments. Ten is the most a writer can work through, so keep the ones that change the reader's understanding and name the pattern once")

    print(f"REVIEW CHECK: {a.comments}, {len(blocks)} comments")
    for w in warns:
        print(f"  WARN  {w}")
    for x in fails:
        print(f"  FAIL  {x}")
    print(f"  -> {len(fails)} failures, {len(warns)} warnings")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
