#!/usr/bin/env python3
"""Deterministic evals for the think skill: the precision checker, the coverage claim ban, and the wiring that
puts the four rules on every tool whose product someone signs or submits. Exit 0 = all pass."""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(H, "..", "plugins", "dolan-ai", "skills")
PC = os.path.join(S, "think", "scripts", "precision_check.py")
res = []


def run(path, *a):
    if not os.path.exists(PC):
        return subprocess.CompletedProcess([], 9, "", "precision_check.py missing")
    return subprocess.run([sys.executable, PC, path, *a], capture_output=True, text=True)


def body(text, *a):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(text)
    r = run(f.name, *a)
    os.unlink(f.name)
    return r


r = run(os.path.join(H, "think", "inputs", "loose.md"), "--directive")
need = ["center embedded", "soft quantifier", "passive with no actor", "vague deadline", "and/or", "hidden verb", "mixed modals", "pronoun and no noun"]
res.append(("precision loose fails in a directive", r.returncode == 1 and all(n in r.stdout for n in need)))
missing = [n for n in need if n not in r.stdout]
if missing:
    print("  not found:", missing)
r = run(os.path.join(H, "think", "inputs", "tight.md"), "--directive")
res.append(("precision tight is clean", r.returncode == 0 and "clean" in r.stdout))
r = run(os.path.join(H, "think", "inputs", "loose.md"))
res.append(("precision advisory when not directive", r.returncode == 0 and "WARN" in r.stdout and "FAIL" not in r.stdout))
r = body("# X\n\n<!-- prescribed -->\nThe hoses will be checked as required and reported as soon as possible.\n<!-- /prescribed -->\n\nThe watering volunteer checks the three hoses each Saturday.\n", "--directive")
res.append(("prescribed text skipped", r.returncode == 0 and "as required" not in r.stdout))
r = body("# List\n\nThe head count is not filled in. Each missing item is a gap rather than an omission.\n")
res.append(("coverage claim fails without --directive", r.returncode == 1 and "coverage claim" in r.stdout))
r = body("# List\n\nChecked against the venue's booking email. Nothing here confirms the guest list is complete.\n")
res.append(("naming what was checked passes", r.returncode == 0))
r = body("# Plan\n\n" + " ".join(["The volunteer waters the beds"] * 9) + " today.\n")
res.append(("a sentence over 40 words warns", "over 40" in r.stdout or "40 word" in r.stdout))
pc = open(PC, encoding="utf-8").read() if os.path.exists(PC) else ""
res.append(("precision check cites plain language guidance, not a service manual", "plainlanguage.gov" in pc and "AR 25-50" not in pc))

th = open(os.path.join(S, "think", "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(S, "think", "SKILL.md")) else ""
res.append(("think states all four rules", all(x in th for x in [
    "Assume it already failed, before you draft", "Ask what you cannot answer",
    "Never say you covered the rest", "Hand anything that gets signed to the red team"])))
res.append(("think carries no template", not glob.glob(os.path.join(S, "think", "references", "*"))))
fm = yaml.safe_load(th.split("---")[1]) if th.startswith("---") else {}
res.append(("think frontmatter well formed", fm.get("name") == "think" and 0 < len(str(fm.get("description", ""))) < 1024))

# every tool whose product is signed or submitted carries the block; routine tools carry none
missing, extra = [], []
for f in glob.glob(os.path.join(S, "*", "SKILL.md")):
    t = open(f, encoding="utf-8").read()
    meta = (yaml.safe_load(t.split("---")[1]) or {}).get("metadata", {}) if t.startswith("---") else {}
    has = "## Before you draft" in t and "Assume it already failed" in t
    if meta.get("tier") == "signed" and not has:
        missing.append(os.path.basename(os.path.dirname(f)))
    if meta.get("tier") == "routine" and "## Before you draft" in t:
        extra.append(os.path.basename(os.path.dirname(f)))
res.append(("every signed tool runs the four rules", not missing))
res.append(("routine tools carry no ceremony", not extra))
if missing or extra:
    print("  missing:", missing, "unexpected:", extra)

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
