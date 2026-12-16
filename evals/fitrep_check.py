#!/usr/bin/env python3
"""Deterministic evals for the fitrep skill. Exit 0 = all graded cases pass.

Fixture: a reporting senior's fictional draft of Sections B, C, and I for a motor transport maintenance chief
(inputs/rs_clean.md), the variants a manual rule must catch, and the MRO's own MROW input (inputs/mrow_good.md).
The writer writes: the edit cases run the award skill's edit_check.py, which the fitrep skill uses.
"""
import os, re, subprocess, sys

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(H, "..", "plugins", "dolan-ai", "skills")
SK = os.path.join(SKILLS, "fitrep")
SC = os.path.join(SK, "scripts")
IN = os.path.join(H, "fitrep", "inputs")
res = []


def run(path, *a):
    if not os.path.exists(path):
        return subprocess.CompletedProcess([], 9, f"{path} missing", "")
    return subprocess.run([sys.executable, path, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def i(name):
    return os.path.join(IN, name)


def case(name, ok):
    res.append((name, bool(ok)))


fc = lambda f: run(os.path.join(SC, "fitrep_check.py"), i(f))
mc = lambda f: run(os.path.join(SC, "mrow_check.py"), i(f))

r = fc("rs_clean.md")
case("fitrep: a clean B, C, and I passes with character counts", r.returncode == 0 and "clean" in r.stdout and "characters" in r.stdout)
r = fc("rs_dc_good.md")
case("fitrep: an Item 7 directed comment in the manual's words passes", r.returncode == 0)
r = fc("rs_njp.md")
case("fitrep: NJP in Section I fails as an unacceptable comment", r.returncode == 1 and "13d(1)" in r.stdout)
r = fc("rs_spouse.md")
case("fitrep: the spouse in Section I fails", r.returncode == 1 and "13d(8)" in r.stdout)
r = fc("rs_superlative.md")
case("fitrep: a superlative fails", r.returncode == 1 and "superlative" in r.stdout)
r = fc("rs_dc_malformed.md")
case("fitrep: a directed comment not in the prescribed form fails", r.returncode == 1 and "must begin 'Directed Comment. Sect A, Item Nx:'" in r.stdout)
r = fc("rs_dc_promo_wrong.md")
case("fitrep: an Item 7 comment not in one of the three statements fails", r.returncode == 1 and "three promotion statements" in r.stdout)
r = fc("rs_dc_first.md")
case("fitrep: a directed comment before the word picture fails", r.returncode == 1 and "mandatory comments" in r.stdout)
r = fc("rs_bodycomp.md")
case("fitrep: a body composition comment warns and names MARADMIN 613/25 and 066/26", r.returncode == 0 and "613/25" in r.stdout and "066/26" in r.stdout)
r = fc("rs_award_in_c.md")
case("fitrep: an award in Section C warns", "WARN" in r.stdout and "Section C" in r.stdout)
r = fc("rs_quotes.md")
case("fitrep: quotation marks fail", r.returncode == 1 and "quotation" in r.stdout)
r = fc("rs_unbulleted.md")
case("fitrep: a Section C line without a bullet fails", r.returncode == 1 and "bulleted" in r.stdout)

r = mc("mrow_good.md")
case("mrow: the MRO's own input passes", r.returncode == 0)
r = mc("mrow_family.md")
case("mrow: family matters fail", r.returncode == 1 and "13.d(11)" in r.stdout)
r = mc("mrow_award.md")
case("mrow: an award in the accomplishments fails", r.returncode == 1 and "award or commendatory" in r.stdout)
r = mc("mrow_marks.md")
case("mrow: a claim about promotion fails", r.returncode == 1 and "claim about the marks" in r.stdout)
r = mc("mrow_name.md")
case("mrow: a name in place of <MARINE> fails", r.returncode == 1 and "a name appears" in r.stdout)
r = mc("mrow_quality.md")
case("mrow: a personal quality fails", r.returncode == 1 and "personal quality" in r.stdout)
r = mc("mrow_lifted.md")
case("mrow: a line lifted from the exemplar fails", r.returncode == 1 and "lifted" in r.stdout)

EC = os.path.join(SKILLS, "award", "scripts", "edit_check.py")
r = run(EC, "--mine", i("rs_clean.md"), "--edited", i("rs_dc_good.md"), "--facts", i("facts.md"), "--allow", i("prescribed.txt"))
case("edit check: a prescribed statement added through --allow is form, not content", r.returncode == 0)
r = run(EC, "--mine", i("rs_clean.md"), "--edited", i("rs_edit_judgment.md"), "--facts", i("facts.md"))
case("edit check: a judgment word the RS did not write fails", r.returncode == 1 and "exceptional" in r.stdout)
r = run(EC, "--mine", i("rs_clean.md"), "--edited", i("rs_edit_number.md"), "--facts", i("facts.md"))
case("edit check: a number the RS did not give fails", r.returncode == 1 and "40" in r.stdout)

t = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()
fm = yaml.safe_load(t.split("---")[1])
meta = fm.get("metadata", {})
case("frontmatter: name fitrep, signed tier", fm.get("name") == "fitrep" and meta.get("tier") == "signed")
case("SKILL.md: never writes a sentence, never proposes a mark or a promotion recommendation", "It never writes a sentence of a section" in t and "never proposes an attribute mark" in t)
case("SKILL.md: the refusal line, then the intake", "I coach fitness reports rather than write them" in t)
case("SKILL.md: <MARINE> and billets, no identifiers", "<MARINE>" in t and "Never ask for a name, an EDIPI" in t)
case("SKILL.md: runs edit_check, fitrep_check, and mrow_check", all(x in t for x in ("edit_check.py", "fitrep_check.py", "mrow_check.py")))
case("SKILL.md: the four rules and the red team", "## Before you draft" in t and "Assume it already failed" in t and "red-team" in t)
refs = ("intake.md", "mrow-intake.md", "mrow-standard.md", "mrow-voice.md", "mrow-exemplar.md", "pes-manual-extract.md")
case("references: the six files are present", all(os.path.isfile(os.path.join(SK, "references", f)) for f in refs))
ext = open(os.path.join(SK, "references", "pes-manual-extract.md"), encoding="utf-8").read()
case("extract: names the changes since its edition", all(x in ext for x in ("595/24", "613/25", "066/26")))
alltext = t + "".join(open(os.path.join(SK, "references", f), encoding="utf-8").read() for f in refs)
case("no reference to the retired plugin's tools", not re.search(r"mrow-input skill|rs-profile|security-check|\baar\b", alltext))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
