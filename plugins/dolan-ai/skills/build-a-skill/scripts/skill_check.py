#!/usr/bin/env python3
"""Check a personal skill folder against the skill authoring best practices and its own evals.

Usage:  python3 skill_check.py <skill folder>

From the best practices page: a name over 64 characters, not lowercase letters, digits, and hyphens, or
carrying claude or anthropic, a description that is empty, over 1024 characters, carries XML tags, or is not in
the third person, a body of 500 lines or more, a reference nested more than one level deep or not linked from
SKILL.md, a reference over 100 lines with no table of contents, a backslash path, and fewer than three eval
cases or no baseline run without the skill.
House rules: a name that differs from its folder, a description that quotes fewer than two trigger phrases or
never says when to use it, a reference SKILL.md names that is missing, an em or en dash, a TODO left in, a case
with no verdict, a case lost to the baseline, and a skill that won no case.
Third person: the description fails when its first word outside the quoted phrases is I, you, your, we, our, my,
or let's, or when I, you, or we appears anywhere outside them. "Builds your chore chart" passes. "You get a
chore chart" and "I build" fail.
Warns on a body over 400 words, a reference that links another reference, and no Security section.
Exit 0 = passes (warnings allowed), 1 = a failure.
"""
import glob
import json
import os
import re
import sys

FIRST_WORD = {"i", "i'm", "i'll", "i've", "you", "you'll", "you're", "your", "we", "we'll", "we're", "our", "my", "let's"}
ANYWHERE = {"i", "i'm", "i'll", "i've", "you", "you'll", "you're", "we", "we'll", "we're"}
XML = re.compile(r"</?[A-Za-z][A-Za-z0-9_-]*(?:\s[^>]*)?>")
BACKSLASH = re.compile(r"\b[\w.-]+\\[\w.\\-]+")


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text.replace("\r\n", "\n"), re.S)
    if not m:
        return None, text
    raw, body = m.group(1), m.group(2)
    try:
        import yaml
        return yaml.safe_load(raw) or {}, body
    except ImportError:
        pass
    fm, key, buf = {}, None, []
    for line in raw.splitlines():
        top = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if top:
            if key:
                fm[key] = " ".join(buf).strip()
            key, val = top.group(1), top.group(2).strip()
            buf = [] if val in (">", "|", ">-", "|-", "") else [val.strip('"')]
        elif key:
            buf.append(line.strip())
    if key:
        fm[key] = " ".join(buf).strip()
    return fm, body


def section(text, head):
    m = re.search(r"^## " + re.escape(head) + r"\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def check(d):
    fails, warns = [], []
    d = os.path.abspath(d)
    sk = os.path.join(d, "SKILL.md")
    if not os.path.isfile(sk):
        return [f"no SKILL.md in {d}"], warns
    text = open(sk, encoding="utf-8").read()
    fm, body = frontmatter(text)
    if fm is None:
        return ["SKILL.md has no front matter between --- lines"], warns

    name = str(fm.get("name", ""))
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        fails.append(f"name '{name}' must be kebab case, 64 characters at most")
    if re.search(r"claude|anthropic", name):
        fails.append(f"name '{name}' carries a reserved word (claude or anthropic)")
    if name != os.path.basename(d):
        fails.append(f"name '{name}' does not match its folder '{os.path.basename(d)}'")

    desc = " ".join(str(fm.get("description", "")).split())
    if not desc:
        fails.append("no description")
    if len(desc) > 1024:
        fails.append(f"description is {len(desc)} characters, limit 1024")
    if XML.search(desc):
        fails.append("description carries XML tags")
    unquoted = re.sub(r'"[^"]*"', "", desc)
    words = [w.lower().strip(",.:") for w in unquoted.split()]
    if (words and words[0] in FIRST_WORD) or any(w in ANYWHERE for w in words):
        fails.append("description is not in the third person (outside the quoted phrases)")
    if len(re.findall(r'"[^"]+"', desc)) < 2:
        fails.append("description quotes fewer than two trigger phrases")
    if not re.search(r"\bwhen\b", desc, re.I):
        fails.append("description never says when to use it")

    lines = body.count("\n")
    if lines >= 500:
        fails.append(f"SKILL.md body is {lines} lines, keep it under 500 lines")
    nwords = len(re.findall(r"\S+", body))
    if nwords > 400:
        warns.append(f"SKILL.md body is {nwords} words. A personal skill reads best under 400")
    if "## Security" not in body:
        warns.append("no Security section. Keep it out only when the task is purely personal and the user said so")

    refs = os.path.join(d, "references")
    reftexts = {}
    if os.path.isdir(refs):
        for dp, dn, fn in os.walk(refs):
            if os.path.abspath(dp) != os.path.abspath(refs) and fn:
                fails.append(f"references/{os.path.relpath(dp, refs)} is nested. Keep references one level deep")
        for g in glob.glob(os.path.join(refs, "*.md")):
            t = open(g, encoding="utf-8").read()
            reftexts[os.path.basename(g)] = t
            ls = t.splitlines()
            if len(ls) > 100 and not any(re.match(r"^#+\s*(Contents|Table of contents)\b", x, re.I) for x in ls[:25]):
                fails.append(f"references/{os.path.basename(g)} is {len(ls)} lines with no table of contents in its first 25")
            if re.search(r"references/[\w.-]+\.md", t):
                warns.append(f"references/{os.path.basename(g)} links another reference. Link every reference from SKILL.md")
    for r in sorted(set(re.findall(r"references/([\w.-]+\.\w+)", body))):
        if not os.path.isfile(os.path.join(refs, r)):
            fails.append(f"SKILL.md names references/{r}, which is missing")
    if os.path.isdir(refs):
        for f in sorted(os.listdir(refs)):
            if os.path.isfile(os.path.join(refs, f)) and "references/" + f not in body:
                fails.append(f"references/{f} is never linked from SKILL.md. Link it or remove it")

    alltext = {"SKILL.md": text}
    alltext.update({"references/" + k: v for k, v in reftexts.items()})
    for k, t in alltext.items():
        m = BACKSLASH.search(t)
        if m:
            fails.append(f"{k} carries a backslash path ('{m.group(0)}'). Use forward slashes")
        if re.search("[\u2013\u2014]", t):
            fails.append(f"{k} carries an em or en dash")
        if "TODO" in t:
            fails.append(f"{k} still carries a TODO")

    ev = os.path.join(d, "evals")
    try:
        cases = json.load(open(os.path.join(ev, "cases.json"), encoding="utf-8"))
    except FileNotFoundError:
        fails.append("no evals/cases.json. The evals come before the skill")
        cases = None
    except ValueError as e:
        fails.append(f"evals/cases.json is not valid JSON ({e})")
        cases = None
    if cases is not None:
        if len(cases) < 3:
            fails.append(f"evals/cases.json has {len(cases)} cases. Write three cases or more")
        if "TODO" in json.dumps(cases):
            fails.append("evals/cases.json still carries a TODO")
        try:
            bl = open(os.path.join(ev, "baseline.md"), encoding="utf-8").read()
        except FileNotFoundError:
            bl = None
            fails.append("no evals/baseline.md. Record the run with no skill")
        if bl is not None:
            nos, run = section(bl, "Baseline, no skill"), section(bl, "Skill run")
            if "TODO" in bl:
                fails.append("evals/baseline.md still carries a TODO")
            for c in cases:
                cid = str(c.get("id", ""))
                if not re.search(r"^- " + re.escape(cid) + r":", nos, re.M):
                    fails.append(f"the no skill baseline has no line for case {cid}")
                if not re.search(r"^- " + re.escape(cid) + r":", run, re.M):
                    fails.append(f"the skill run has no line for case {cid}")
            vs = section(bl, "Verdicts")
            got = {}
            for c in cases:
                cid = str(c.get("id", ""))
                m = re.search(r"^- " + re.escape(cid) + r":\s*(\w+)", vs, re.M)
                if not m or m.group(1).lower() not in ("skill", "baseline", "tie"):
                    fails.append(f"case {cid} has no verdict (skill, baseline, or tie) under Verdicts")
                else:
                    got[cid] = m.group(1).lower()
            lost = [k for k, v in got.items() if v == "baseline"]
            if lost:
                fails.append("case " + ", ".join(lost) + " was lost to the baseline. A skill that loses a case does not ship. Revise and run both again")
            elif got and len(got) == len(cases) and "skill" not in got.values():
                fails.append("the skill won no case. A skill that does not beat the baseline does not ship")
    return fails, warns


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    fails, warns = check(sys.argv[1])
    print(f"SKILL CHECK: {sys.argv[1]}")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    if not fails and not warns:
        print("  clean")
    print(f"  -> {len(fails)} failures, {len(warns)} warnings")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
