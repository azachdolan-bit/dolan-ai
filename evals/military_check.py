#!/usr/bin/env python3
"""Cross-tool evals for the military writing module (award, fitrep, counseling, naval-letter). Exit 0 = all pass.

1. The leak check's military scope: in a temporary copy of the leak check, a service term passes inside a
   military tool and fails anywhere else, and a school or course term fails even inside a military tool.
2. The coach rule is the same in all three evaluative tools: the writer writes, one refusal line, labels and
   billets only, and the shared edit_check.py is where every tool points.
3. The module is named where the user meets it: disclaimer version 4, start, README, and the release version.
"""
import json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H)
PL = os.path.join(ROOT, "plugins", "dolan-ai")
SKILLS = os.path.join(PL, "skills")
res = []


def case(name, ok, detail=""):
    res.append((name, bool(ok)))
    if not ok and detail:
        print(f"  {name}: {detail.strip()[-500:]}")


def read(*p):
    return open(os.path.join(*p), encoding="utf-8").read()


# 1. Leak scope, in a temporary tree so the real repo is untouched.
T = tempfile.mkdtemp(prefix="military-scope-")
os.makedirs(os.path.join(T, "evals", "private"))
for f in ("leak_check.py", os.path.join("private", "leak_terms.txt"), "leak_allow.txt", "military_scope.txt"):
    if os.path.exists(os.path.join(H, f)):
        shutil.copy(os.path.join(H, f), os.path.join(T, "evals", f))


def leak(files):
    for d in ("plugins",):
        shutil.rmtree(os.path.join(T, d), ignore_errors=True)
    for rel, text in files.items():
        p = os.path.join(T, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(text)
    return subprocess.run([sys.executable, os.path.join(T, "evals", "leak_check.py")], capture_output=True, text=True)


r = leak({"plugins/dolan-ai/skills/award/SKILL.md": "Coaches a Marine Corps award under the MCO.\n"})
case("leak scope: a service term inside a military tool passes", r.returncode == 0, r.stdout)
r = leak({"plugins/dolan-ai/skills/letter/SKILL.md": "Writes a letter for the Marine Corps.\n"})
case("leak scope: the same term in a general tool fails", r.returncode == 1 and "letter/SKILL.md" in r.stdout, r.stdout)
# The banned terms are read from leak_terms.txt rather than typed here, so this file carries none of them.
scope, everywhere = None, []
TERMS = os.path.join(H, "private", "leak_terms.txt")
for ln in open(TERMS, encoding="utf-8") if os.path.isfile(TERMS) else []:
    ln = ln.strip()
    if ln.startswith("#! scope"):
        scope = ln.split()[-1]
    elif ln and not ln.startswith("#") and scope == "everywhere" and re.fullmatch(r"[A-Za-z ]{6,}", ln):
        everywhere.append(ln)
case("leak scope: leak_terms.txt carries terms banned everywhere", len(everywhere) >= 2)
for n, term in enumerate(everywhere[:2]):
    where = ("plugins/dolan-ai/skills/award/SKILL.md", "plugins/dolan-ai/skills/fitrep/references/x.md")[n]
    r = leak({where: f"Coaches an award. See {term} first.\n"})
    case(f"leak scope: a term banned everywhere fails even inside a military tool ({where.split('/')[3]})", r.returncode == 1 and term in r.stdout, r.stdout)
shutil.rmtree(T, ignore_errors=True)

# 2. The coach rule, the same in each evaluative tool.
EC = os.path.join(SKILLS, "award", "scripts", "edit_check.py")
case("edit_check.py exists where the tools point", os.path.isfile(EC))
for sk, product in (("award", "awards"), ("fitrep", "fitness reports"), ("counseling", "counseling records")):
    t = read(SKILLS, sk, "SKILL.md")
    desc = re.search(r"description:\s*>?\s*(.*?)\nmetadata:", t, re.S).group(1)
    case(f"{sk}: the description says it never writes the product", "It never writes the" in " ".join(desc.split()))
    case(f"{sk}: '## The writer writes' and '## Personal data' sections", "## The writer writes" in t and "## Personal data" in t)
    case(f"{sk}: the refusal line names what it coaches", f"I coach {product} rather than write them" in t)
    case(f"{sk}: never asks for a name, an EDIPI, or a social security number", re.search(r"Never ask for a name, an EDIPI,(?: or)? a social security number", t))
    case(f"{sk}: points to the shared edit_check.py", ("scripts/edit_check.py" in t) and (sk == "award" or "../award/scripts/edit_check.py" in t))
    case(f"{sk}: checks the command's AI policy first", "AI policy" in t)
    asks = re.findall(r"(?im)^\s*\d+\.\s.*\b(?:full name|name of the marine|marine's name|edipi number|ssn)\b.*\?", read(SKILLS, sk, "references", "intake.md"))
    case(f"{sk}: the intake asks no identifier question", not asks, "; ".join(asks))
nl = read(SKILLS, "naval-letter", "SKILL.md")
case("naval-letter: evaluative paragraphs follow the writer writes rule", "../award/scripts/edit_check.py" in nl or "award/scripts/edit_check.py" in nl)

# 3. Where the user meets the module.
d = read(PL, "DISCLAIMER.md")
case("disclaimer: version 4, Department of War, command policy, and the coaching section",
     re.search(r"[Vv]ersion:? 4\b", d) and "Department of War" in d and "## Awards, fitness reports, and counseling" in d and "does not write an award" in d)
case("disclaimer: says Department of War, not Department of Defense", "Department of Defense" not in d)
s = read(SKILLS, "start", "references", "tools.md")
case("start: the military writing module lists the four tools", "| military writing | award, fitrep, counseling, naval-letter |" in s)
rd = read(ROOT, "README.md")
case("README: a Military writing section with the four tools", "### Military writing" in rd and all(f"`{x}`" in rd or x in rd for x in ("award", "fitrep", "counseling", "naval-letter")))
pj = json.load(open(os.path.join(PL, ".claude-plugin", "plugin.json"), encoding="utf-8"))
mk = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
mv = [p.get("version") for p in mk.get("plugins", []) if p.get("name") == "dolan-ai"]
case("version: plugin.json and marketplace.json agree", mv and mv[0] == pj.get("version"), f"{pj.get('version')} vs {mv}")
case("version: the module ships at 0.8.0 or later", tuple(int(x) for x in pj["version"].split(".")) >= (0, 8, 0))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
