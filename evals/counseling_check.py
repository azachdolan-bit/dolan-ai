#!/usr/bin/env python3
"""Deterministic evals for the counseling skill. Exit 0 = all graded cases pass.

Fixture: a supply chief's fictional event counseling of a supply clerk (inputs/event_good.md) and a platoon
sergeant's initial counseling of a radio operator (inputs/initial_good.md), with the variants the program's rules
must catch. The leader writes: the edit cases run the award skill's edit_check.py, which the counseling skill uses.
"""
import os, re, subprocess, sys

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(H, "..", "plugins", "dolan-ai", "skills")
SK = os.path.join(SKILLS, "counseling")
IN = os.path.join(H, "counseling", "inputs")
res = []


def run(path, *a):
    if not os.path.exists(path):
        return subprocess.CompletedProcess([], 9, f"{path} missing", "")
    return subprocess.run([sys.executable, path, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def i(name):
    return os.path.join(IN, name)


def case(name, ok):
    res.append((name, bool(ok)))


cc = lambda f: run(os.path.join(SK, "scripts", "counseling_check.py"), i(f))

r = cc("event_good.md")
case("counseling: a dated event record with a full plan passes", r.returncode == 0 and "clean" in r.stdout)
r = cc("initial_good.md")
case("counseling: an initial record with goals and a next date passes", r.returncode == 0 and "initial" in r.stdout)
r = cc("event_undated.md")
case("counseling: an undated incident fails", r.returncode == 1 and "undated incident" in r.stdout)
r = cc("event_medical.md")
case("counseling: a medical matter fails as blocked content", r.returncode == 1 and "medical" in r.stdout)
r = cc("event_promise.md")
case("counseling: a separation promise fails", r.returncode == 1 and "promise or punitive" in r.stdout)
r = cc("event_nomentor.md")
case("counseling: a plan with no mentor by grade and billet fails", r.returncode == 1 and "mentor by grade and billet" in r.stdout)
r = cc("event_nocadence.md")
case("counseling: a plan with no feedback cadence fails", r.returncode == 1 and "cadence" in r.stdout)
r = cc("event_trait.md")
case("counseling: a trait word in an incident warns", "WARN" in r.stdout and "lazy" in r.stdout)
r = cc("event_edipi.md")
case("counseling: an EDIPI fails", r.returncode == 1 and "EDIPI" in r.stdout)

EC = os.path.join(SKILLS, "award", "scripts", "edit_check.py")
EX = os.path.join(SK, "references", "exemplar.md")
r = run(EC, "--mine", i("event_edit_mine.md"), "--edited", i("event_good.md"), "--exemplars", EX)
case("edit check: a one word grammar edit stays the leader's", r.returncode == 0)
r = run(EC, "--mine", i("event_good.md"), "--edited", i("event_edit_rewrite.md"), "--exemplars", EX)
case("edit check: one rewritten sentence fails even in a long record", r.returncode == 1 and "sentence was rewritten" in r.stdout)

t = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()
fm = yaml.safe_load(t.split("---")[1])
meta = fm.get("metadata", {})
case("frontmatter: name counseling, signed tier", fm.get("name") == "counseling" and meta.get("tier") == "signed")
case("SKILL.md: never writes a line of the record", "It never writes a line of the record" in t)
case("SKILL.md: the refusal line, then the intake", "I coach counseling records rather than write them" in t)
case("SKILL.md: <MARINE>, <LAST>, and billets, no identifiers", "<MARINE>" in t and "<LAST>" in t and "Never ask for a name, an EDIPI" in t)
case("SKILL.md: runs edit_check and counseling_check", "edit_check.py" in t and "counseling_check.py" in t)
case("SKILL.md: the four rules and the red team", "## Before you draft" in t and "Assume it already failed" in t and "red-team" in t)
case("references: intake and exemplar are present", all(os.path.isfile(os.path.join(SK, "references", f)) for f in ("intake.md", "exemplar.md")))
alltext = t + open(EX, encoding="utf-8").read() + open(os.path.join(SK, "references", "intake.md"), encoding="utf-8").read()
case("no real looking name in the skill: the Marine is a label and others are billets", not re.search(r"\b(?:Sgt|Cpl|LCpl|SSgt|GySgt|Capt|Lt) [A-Z][a-z]+\b", alltext))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
