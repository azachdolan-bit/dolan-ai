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
Length: the description opens with the user's words and stays at 330 characters, the body at 400 words. Claude
drops descriptions when the whole list runs long, and reads the body every time the skill runs.
Fit beside Dolan AI: a name or trigger phrase that a Dolan AI skill or another skill in 02 Projects/My skills
already has (run from the working folder), a line that runs a Dolan AI skill or reads one of its files, a path
out of the skill's own folder, and no line in evals/baseline.md saying whether Dolan AI was off. The overlap
test matches words. It cannot see two skills that do one task under different words, so compare the tasks too.
Third person: the description fails when its first word outside the quoted phrases is I, you, your, we, our, my,
or let's, or when I, you, or we appears anywhere outside them. "Builds your chore chart" passes. "You get a
chore chart" and "I build" fail.
Warns on a reference that links another reference, no Security section, and a skill run with Dolan AI on.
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
DESC_MAX, FIRST_PHRASE, BODY_MAX = 330, 45, 400
HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_SKILLS = os.path.dirname(os.path.dirname(HERE))
MINE = os.path.join("02 Projects", "My skills")
LABEL = "Drafted with AI assistance (Dolan AI)"     # the label line skills built before 0.7.2 carry
DOLAN_FILES = ("STANDARDS.md", "Overrides/", "LEARNINGS.md", "Proposals/", "_build/", "Reference/Exemplars/")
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


def phrases(desc):
    return [p for p in (re.sub(r"[^a-z0-9' -]", "", x.lower()).strip() for x in re.findall(r'"([^"]+)"', desc)) if p]


def inside(a, b):
    return re.search(r"(?<![a-z0-9'-])" + re.escape(a) + r"(?![a-z0-9'-])", b) is not None


def skills_in(folder):
    """{name: its trigger phrases} for every skill folder in folder."""
    got = {}
    for f in glob.glob(os.path.join(glob.escape(folder), "*", "SKILL.md")):
        fm, _ = frontmatter(open(f, encoding="utf-8").read())
        got[os.path.basename(os.path.dirname(f))] = phrases(" ".join(str((fm or {}).get("description", "")).split()))
    return got


def fit(name, desc, texts):
    """What would make this skill compete with Dolan AI or another personal skill, or stop working without Dolan AI."""
    fails = []
    dolan = skills_in(PLUGIN_SKILLS)
    mine = {k: v for k, v in skills_in(MINE).items() if k != name}
    if name in dolan:
        fails.append(f"a Dolan AI skill has the name '{name}'. Pick another")
    for whose, group in (("Dolan AI's", dolan), ("your own skill", mine)):
        for other, theirs in sorted(group.items()):
            for p in phrases(desc):
                hit = next((t for t in theirs if inside(t, p) or inside(p, t)), None)
                if hit:
                    fails.append(f'{whose} {other} already answers to "{hit}", and this skill claims "{p}". Change the phrase, or drop the skill when the task is the same')
    for where, text in texts.items():
        t = text.replace(LABEL, "")
        needs = [f for f in DOLAN_FILES if f in t]
        needs += [s for s in sorted(dolan) if re.search(r"`(?:dolan-ai:)?" + re.escape(s) + r"`|(?<![\w-])" + re.escape(s) + r" (?:skill|tool)\b", t)]
        if re.search(r"dolan[ -]ai", t, re.I):
            needs.append("the name Dolan AI")
        if needs:
            fails.append(f"{where} needs Dolan AI ({', '.join(needs)}). Write the steps into this skill, so it works when Dolan AI is turned off")
        if re.search(r"(?<![\w.])\.\./", t):
            fails.append(f"{where} points outside its own folder (../). Copy what it needs into references/")
    return fails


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
    if len(desc) > DESC_MAX:
        fails.append(f"description is {len(desc)} characters, limit {DESC_MAX}")
    if '"' in desc and desc.index('"') > FIRST_PHRASE:
        fails.append("the description opens with something else. A good one opens with the user's words: Use when the user says ...")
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
    if nwords > BODY_MAX:
        fails.append(f"SKILL.md body is {nwords} words, limit {BODY_MAX}. Cut what no case needs, and move long detail to a file in references/")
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
    fails += fit(name, desc, alltext)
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
            dolan = re.search(r"^Dolan AI:\s*(off|on)\b", run, re.M | re.I)
            if not dolan:
                fails.append("evals/baseline.md does not say whether Dolan AI was off or on for the skill run")
            elif dolan.group(1).lower() == "on":
                warns.append("the skill run had Dolan AI on, so nothing shows the skill works without it. Tell the user")
            for part, text, word in (("no skill baseline", nos, "Run"), ("skill run", run, "Run"), ("skill run", run, "Judge")):
                m = re.search(r"^" + word + r":[ \t]*(\S.*)$", text, re.M)
                if not m:
                    fails.append(f"the {part} has no {word} line saying when and how it was done")
                elif re.search(r"\b(?:simulated|placeholder|not (?:yet )?(?:run|made|done|judged)|no (?:baseline|skill run|judge|run)\b)", m.group(1), re.I):
                    fails.append(f"the {part}'s {word} line says it did not happen. Do it before the skill ships")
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
