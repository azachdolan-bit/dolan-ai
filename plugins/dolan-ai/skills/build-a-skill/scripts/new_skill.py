#!/usr/bin/env python3
"""Scaffold, save, and package a personal skill, evals first. Run it from the user's working folder.

Usage:
  python3 new_skill.py evals <skill-name> "<one line: what it produces>" [--out "00 Inbox"]
  python3 new_skill.py skill <skill-name> [--out "00 Inbox"]
  python3 new_skill.py save  <skill-name> [--from "00 Inbox"] [--to "02 Projects/My skills"]
  python3 new_skill.py zip   <skill-name> [--from "02 Projects/My skills"] [--out "00 Inbox"]

evals  writes <out>/<skill-name>/evals/cases.json (three cases with TODO markers) and evals/baseline.md, the
       record of the run with no skill, the skill run, and one verdict per case. It writes no SKILL.md. It
       refuses a name a Dolan AI skill or a skill in 02 Projects/My skills already has.
skill  refuses until cases.json holds three or more cases with no TODO and baseline.md records the no skill
       run for every case. Then it writes <out>/<skill-name>/SKILL.md from references/skill-template.md. It never
       overwrites a SKILL.md.
save   refuses a skill that skill_check.py fails. Then it makes <to>/<skill-name>/ and each subfolder first, then moves every file there through
       _build/save_product.py --move. Without the save script it moves each file itself, and an older file of the
       same name goes to _archive in its folder with "(previous, DD Mon YY)" appended.
zip    writes <out>/<skill-name>.zip with the skill's folder at the root of the zip, leaving out _archive and evals.
       Save the zip with save_product.py --move.
Exit 0 = done, 1 = refused.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True     # leave no cache folder inside the plugin
import skill_check  # noqa: E402

TEMPLATE = os.path.join(HERE, "..", "references", "skill-template.md")

BASELINE = """# Baseline: {name}
Produces: {what}

## Baseline, no skill
Run: TODO (the date, and how: a new chat with no rules file and the plugin off, or the same chat told to answer without using any skill)
{lines}
## Skill run
Run: TODO (the date, a fresh chat or agent given the SKILL.md and the same cases)
Dolan AI: TODO (off, or on and why it could not be turned off)
{lines}Judge: TODO (a fresh chat or agent shown both outputs as A and B in random order, with each case's expected behavior)

## Verdicts
{vlines}"""


def refuse(msg):
    print("REFUSED  " + msg)
    sys.exit(1)


def section(text, head):
    m = re.search(r"^## " + re.escape(head) + r"\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def opt(args, key, default):
    if key in args:
        i = args.index(key)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


def stage_evals(name, what, out):
    d = os.path.join(out, name)
    ev = os.path.join(d, "evals")
    if os.path.exists(os.path.join(ev, "cases.json")):
        refuse(f"{ev} already has cases.json")
    if name in skill_check.skills_in(skill_check.PLUGIN_SKILLS):
        refuse(f"Dolan AI already has a skill named {name}. When the task is the same, save a preference for it instead. When it is not, pick another name")
    if name in skill_check.skills_in(skill_check.MINE):
        refuse(f"{skill_check.MINE} already has a skill named {name}. Change that one, or pick another name")
    os.makedirs(ev, exist_ok=True)
    cases = [{"id": f"case-{k}", "query": "TODO: what the user said that time, in their words",
              "files": ["TODO: the input file, labeled"], "expected_behavior": ["TODO: what a good output did"]}
             for k in (1, 2, 3)]
    with open(os.path.join(ev, "cases.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(cases, f, indent=1)
        f.write("\n")
    lines = "".join(f"- case-{k}: TODO\n" for k in (1, 2, 3))
    vlines = "".join(f"- case-{k}: TODO (skill, baseline, or tie)\n" for k in (1, 2, 3))
    with open(os.path.join(ev, "baseline.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(BASELINE.format(name=name, lines=lines, vlines=vlines, what=what.strip()))
    print(f"WROTE  {os.path.join(ev, 'cases.json')}")
    print(f"WROTE  {os.path.join(ev, 'baseline.md')}")
    print("Next: fill the three cases from the last three times the task was done. Run each with no skill and record what it missed. Then run the skill stage.")


def stage_skill(name, out):
    d = os.path.join(out, name)
    ev = os.path.join(d, "evals")
    sk = os.path.join(d, "SKILL.md")
    if os.path.exists(sk):
        refuse(f"{sk} already exists")
    try:
        cases = json.load(open(os.path.join(ev, "cases.json"), encoding="utf-8"))
    except FileNotFoundError:
        refuse("no evals/cases.json. Run the evals stage first")
    except ValueError as e:
        refuse(f"evals/cases.json is not valid JSON ({e})")
    if len(cases) < 3:
        refuse(f"evals/cases.json has {len(cases)} cases. Write three or more first")
    if "TODO" in json.dumps(cases):
        refuse("evals/cases.json still carries TODO. Fill every case first")
    bad = [c.get("id", "?") for c in cases if not (c.get("id") and c.get("query") and c.get("expected_behavior"))]
    if bad:
        refuse("a case needs an id, a query, and expected behavior: " + ", ".join(bad))
    try:
        bl = open(os.path.join(ev, "baseline.md"), encoding="utf-8").read()
    except FileNotFoundError:
        refuse("no evals/baseline.md. Run the cases with no skill and record what they missed first")
    nos = section(bl, "Baseline, no skill")
    if not nos.strip() or "TODO" in nos:
        refuse("the no skill baseline is not recorded in evals/baseline.md. Run every case with no skill first")
    missing = [c["id"] for c in cases if not re.search(r"^- " + re.escape(c["id"]) + r":", nos, re.M)]
    if missing:
        refuse("the no skill baseline has no line for " + ", ".join(missing))
    tpl = open(TEMPLATE, encoding="utf-8").read()
    m = re.search(r"~~~markdown\n(.*?)\n~~~", tpl, re.S)
    if not m:
        refuse("references/skill-template.md has no ~~~markdown block")
    pm = re.search(r"^Produces:\s*(.+)$", bl, re.M)
    what = pm.group(1).strip() if pm else ""
    what = what[:1].upper() + what[1:] if what else "TODO: one line on what it produces"
    if not what.endswith("."):
        what += "."
    title = name.replace("-", " ").capitalize()
    body = m.group(1).replace("[skill-name]", name).replace("[Skill Title]", title).replace("[What it produces]", what)
    with open(sk, "w", encoding="utf-8", newline="\n") as f:
        f.write(body + "\n")
    print(f"WROTE  {sk}")
    print("Next: write the least instruction that fixes each miss in the baseline. Then run the skill on the same cases and have a blind judge give a verdict per case.")


def stage_save(name, src_root, dst_root):
    src = os.path.join(src_root, name)
    if not os.path.isdir(src):
        refuse(f"{src} does not exist")
    fails, _ = skill_check.check(src)
    if fails:
        for f in fails:
            print(f"  FAIL  {f}")
        refuse("the skill check fails, so nothing was saved. Fix each line above")
    saver = os.path.join("_build", "save_product.py")
    use_saver = os.path.isfile(saver)
    code = 0
    for dp, dn, fn in os.walk(src):
        dn[:] = [x for x in dn if not x.startswith("_")]
        rel = os.path.relpath(dp, src)
        dest = os.path.normpath(os.path.join(dst_root, name, rel)) if rel != "." else os.path.join(dst_root, name)
        os.makedirs(dest, exist_ok=True)
        for f in sorted(fn):
            p = os.path.join(dp, f)
            if use_saver:
                r = subprocess.run([sys.executable, saver, p, dest.replace(os.sep, "/"), "--move"], capture_output=True, text=True)
                out = (r.stdout + r.stderr).strip()
                print(out)
                if r.returncode == 1:
                    code = 1
            else:
                target = os.path.join(dest, f)
                if os.path.exists(target):
                    stem, ext = os.path.splitext(f)
                    stamp = time.strftime("%d %b %y", time.localtime(os.path.getmtime(target)))
                    arch = os.path.join(dest, "_archive")
                    os.makedirs(arch, exist_ok=True)
                    a = os.path.join(arch, f"{stem} (previous, {stamp}){ext}")
                    os.replace(target, a)
                    print(f"ARCHIVED {a}")
                shutil.move(p, target)
                print(f"SAVED    {target}")
    for dp, dn, fn in sorted(os.walk(src, topdown=False), key=lambda x: -len(x[0])):
        if not os.listdir(dp):
            os.rmdir(dp)
    if code:
        refuse("save_product.py refused a file. Read its line above")
    print(f"Skill folder: {os.path.join(dst_root, name)}")


def stage_zip(name, src_root, out):
    src = os.path.join(src_root, name)
    if not os.path.isfile(os.path.join(src, "SKILL.md")):
        refuse(f"no SKILL.md in {src}")
    os.makedirs(out, exist_ok=True)
    z = os.path.join(out, name + ".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for dp, dn, fn in os.walk(src):
            dn[:] = [x for x in dn if not x.startswith("_") and not (dp == src and x == "evals")]
            for f in fn:
                p = os.path.join(dp, f)
                zf.write(p, (name + "/" + os.path.relpath(p, src).replace(os.sep, "/")))
    print(f"WROTE  {z}")
    print(f'Next: python3 _build/save_product.py "{z}" "{src_root}" --move')


def main():
    args = sys.argv[1:]
    out = opt(args, "--out", None)
    src_root = opt(args, "--from", None)
    dst_root = opt(args, "--to", "02 Projects/My skills")
    if len(args) < 2 or args[0] not in ("evals", "skill", "save", "zip"):
        sys.exit(__doc__)
    stage, name = args[0], args[1]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        refuse("the name must be kebab case, lowercase letters, digits, and hyphens, 64 characters at most")
    if re.search(r"claude|anthropic", name):
        refuse("the name may not contain claude or anthropic")
    if stage == "evals":
        if len(args) < 3:
            sys.exit(__doc__)
        stage_evals(name, args[2], out or "00 Inbox")
    elif stage == "skill":
        stage_skill(name, out or "00 Inbox")
    elif stage == "save":
        stage_save(name, src_root or "00 Inbox", dst_root)
    else:
        stage_zip(name, src_root or "02 Projects/My skills", out or "00 Inbox")
    return 0


if __name__ == "__main__":
    sys.exit(main())
