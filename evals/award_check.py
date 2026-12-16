#!/usr/bin/env python3
"""Deterministic evals for the award skill. Exit 0 = all graded cases pass.

Fixture: a staff sergeant's maintenance chief tour, written by the recommender (inputs/soa_mine.md), with the
edits a coach may and may not make. The edit check is the rule that the writer writes: an edit that adds a
number, a judgment word, or a rewrite fails. The citation and Mast checks are the order's rules.
"""
import os, re, subprocess, sys

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "award")
SC = os.path.join(SK, "scripts")
IN = os.path.join(H, "award", "inputs")
res = []


def run(script, *a):
    p = os.path.join(SC, script)
    if not os.path.exists(p):
        return subprocess.CompletedProcess([], 9, f"{script} missing", "")
    return subprocess.run([sys.executable, p, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def i(name):
    return os.path.join(IN, name)


def case(name, ok):
    res.append((name, bool(ok)))


EX = os.path.join(SK, "references", "exemplars.md")
edit = lambda f, *more: run("edit_check.py", "--mine", i("soa_mine.md"), "--edited", i(f), "--facts", i("facts.md"), "--exemplars", EX, *more)

r = edit("soa_edit_good.md")
case("edit check: a grammar and cut edit stays the writer's", r.returncode == 0 and "clean" in r.stdout)
r = edit("soa_edit_number.md")
case("edit check: a number the writer did not give fails", r.returncode == 1 and "95" in r.stdout)
r = edit("soa_edit_judgment.md")
case("edit check: a judgment word the writer did not write fails", r.returncode == 1 and "tirelessly" in r.stdout)
r = edit("soa_edit_rewrite.md")
case("edit check: a rewrite fails as rewriting, not editing", r.returncode == 1 and "rewriting, not editing" in r.stdout)
with open(EX, encoding="utf-8") as f:
    lifted_line = next(l for l in f if "convoy missions totaling" in l)
lift = os.path.join(IN, "..", "lifted.tmp.md")
open(lift, "w", encoding="utf-8").write(open(i("soa_edit_good.md"), encoding="utf-8").read() + lifted_line)
r = run("edit_check.py", "--mine", i("soa_mine.md"), "--edited", lift, "--facts", i("facts.md"), "--exemplars", EX)
os.remove(lift)
case("edit check: a run lifted from an exemplar fails", r.returncode == 1 and "lifted from the exemplar" in r.stdout)
empty = os.path.join(IN, "..", "empty.tmp.md")
open(empty, "w").write("")
r = run("edit_check.py", "--mine", empty, "--edited", i("soa_edit_good.md"))
os.remove(empty)
case("edit check: nothing to edit until the writer drafts", r.returncode != 0 and "writer drafts first" in (r.stdout + r.stderr))
r = run("edit_check.py", "--mine", i("citation_mine.txt"), "--edited", i("citation_good.txt"), "--allow", i("standard_sentences.txt"), "--facts", i("facts.md"))
case("edit check: the manual's standard sentences count as form through --allow", r.returncode == 0)
r = run("edit_check.py", "--mine", i("citation_mine.txt"), "--edited", i("citation_good.txt"), "--facts", i("facts.md"))
case("edit check: without --allow the standard sentences read as the tool's words", r.returncode == 1)

r = run("citation_check.py", i("citation_good.txt"), "--level", "NA", "--soa", i("soa_edit_good.md"))
case("citation: the writer's citation passes and agrees with the SOA", r.returncode == 0 and "SOA agreement" in r.stdout)
r = run("citation_check.py", i("citation_badnum.txt"), "--level", "NA", "--soa", i("soa_edit_good.md"))
case("citation: a number the SOA does not carry fails", r.returncode == 1 and "97" in r.stdout)
r = run("citation_check.py", i("citation_lower.txt"), "--level", "NA")
case("citation: an Achievement Medal citation not in capitals fails", r.returncode == 1 and "capital" in r.stdout)
long = os.path.join(IN, "..", "long.tmp.txt")
open(long, "w").write(open(i("citation_good.txt")).read().strip() * 2)
r = run("citation_check.py", long, "--level", "NA")
os.remove(long)
case("citation: over 1,250 characters fails", r.returncode == 1 and "limit 1250" in r.stdout)

r = run("mast_check.py", i("mast_good.md"))
case("mast: a Meritorious Mast with the level check, facts, and routing passes", r.returncode == 0)
r = run("mast_check.py", i("mast_officer.md"))
case("mast: a Mast for an officer fails (8.g)", r.returncode == 1 and "enlisted" in r.stdout)
r = run("mast_check.py", i("mast_badnum.md"))
case("mast: a number in the text the facts do not carry fails", r.returncode == 1 and "900" in r.stdout)

t = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()
fm = yaml.safe_load(t.split("---")[1])
meta = fm.get("metadata", {})
case("frontmatter: name award, version 0.1.0, signed tier", fm.get("name") == "award" and str(meta.get("version")) == "0.1.0" and meta.get("tier") == "signed")
case("SKILL.md: the writer writes, and the tool never writes the narrative", "## The writer writes" in t and "never writes a sentence of the narrative" in t)
case("SKILL.md: asks, explains, edits, checks", all(x in t for x in ("**Asks.**", "**Explains.**", "**Edits.**", "**Checks.**")))
case("SKILL.md: answers 'just write it' once and goes to the intake", "I coach awards rather than write them" in t)
case("SKILL.md: personal data stays out", "<MARINE>" in t and "Never ask for a name, an EDIPI" in t)
case("SKILL.md: the command's AI policy comes first", "AI policy line" in t and "stop and say so" in t)
case("SKILL.md: runs edit_check, citation_check, and mast_check", all(x in t for x in ("edit_check.py", "citation_check.py", "mast_check.py")))
case("SKILL.md: the four rules and the red team", "## Before you draft" in t and "Assume it already failed" in t and "red-team" in t)
case("references: intake, voice, standard, exemplars, mast standard, mast exemplar", all(os.path.isfile(os.path.join(SK, "references", f)) for f in ("intake.md", "voice.md", "standard.md", "exemplars.md", "mast-standard.md", "mast-exemplar.md")))
case("no reference to the retired plugin's tools", not re.search(r"security-check|\baar\b|letter-of-appreciation|meritorious-mast", t + "".join(open(os.path.join(SK, "references", f), encoding="utf-8").read() for f in os.listdir(os.path.join(SK, "references")))))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
