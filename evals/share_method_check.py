#!/usr/bin/env python3
"""share-method harness: the builder template and a good builder carry every safeguard, a bad builder
fails on each missing one, the leak scan passes a clean builder and catches every planted leak in a bad
one (acronym, name, value, copied run, browser automation), whole word matching keeps "photos" from
matching HOT, allow lines need a reason and never cover browser automation, and wording shared only with
the user's own product is read as method unless it carries a term or a value. Fixtures are fictional,
on sourdough starter care and composting.
Usage: python evals/share_method_check.py      Exit 0 = all pass."""
import glob, os, re, subprocess, sys, tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "share-method")
SC = os.path.join(SK, "scripts")
EV = os.path.join(ROOT, "evals", "share-method", "inputs")
fails, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def done():
    print("SHARE METHOD CHECK: %d items" % n)
    for f in fails:
        print("  FAIL ", f)
    print("-> %d of %d pass" % (n - len(fails), n))
    sys.exit(1 if fails else 0)


need = [os.path.join(SK, "SKILL.md"), os.path.join(SC, "leak_scan.py"), os.path.join(SC, "builder_check.py"),
        os.path.join(SK, "references", "builder-template.md"), os.path.join(SK, "references", "method-inventory.md")]
for p in need:
    ok(os.path.isfile(p), os.path.relpath(p, ROOT) + " is missing")
if fails:
    done()

sys.path.insert(0, SC)
import leak_scan as L, builder_check as B


def run(*a):
    r = subprocess.run([sys.executable] + list(a), capture_output=True, text=True, cwd=EV)
    return r.returncode, r.stdout + r.stderr


rd = lambda f: open(os.path.join(EV, f), encoding="utf-8").read()
src, good, bad = rd("source.md"), rd("good-builder.md"), rd("bad-builder.md")
tpl = open(os.path.join(SK, "references", "builder-template.md"), encoding="utf-8").read().split("\n---\n", 1)[1]

# builder check
ok(all(c for c, _ in B.check(tpl, app=True)), "the builder template must pass its own check")
ok(all(c for c, _ in B.check(good)), "the good builder must pass the builder check: %s" % [m for c, m in B.check(good) if not c])
badres = dict((m, c) for c, m in B.check(bad))
for key in ("contains no source material", "only authority", "stop and ask", "browser automation"):
    ok(any(key in m and not c for m, c in badres.items()), "the bad builder must fail on: " + key)
code, out = run(os.path.join(SC, "builder_check.py"), "bad-builder.md")
ok(code == 1, "builder_check.py must exit 1 on the bad builder")

# leak scan, clean and planted
code, out = run(os.path.join(SC, "leak_scan.py"), "good-builder.md", "--source", "source.md", "--terms", "fp-terms.txt")
ok(code == 0 and "Verdict: CLEAN" in out, "the good builder must scan clean:\n" + out)
ok(re.search(r"HOT.*PAN.*TIN", out.split("Substring only")[-1]), "HOT, PAN, and TIN must be listed as substring only, not leaks")
r = L.scan(bad, [src])
hit_terms = set(h[0] for h in r["hits"])
for t in ("LFL", "Hillcrest Bread Studio", "30", "25"):
    ok(t in hit_terms, "the bad builder's %s must be a hit" % t)
ok(any("goes to the lower step never the higher" in x for x in r["runs"]), "the copied tie rule sentence must be a copied run")
ok(any(m[0].lower() == "claude in chrome" for m in r["mechanism"]), "the browser automation line must be caught")
code, out = run(os.path.join(SC, "leak_scan.py"), "bad-builder.md", "--source", "source.md")
ok(code == 1 and "NOT CLEAN" in out, "leak_scan.py must exit 1 on the bad builder")
ok(not L.wordrx("HOT").search("take clear photos"), "HOT must not match inside 'photos'")
ok(not L.wordrx("Class Handout", "name").search("a class handout"), "a capitalized name must match only as capitalized")
ok("FOLD" not in L.source_terms("FOLD the dough. Always fold twice."), "an all capitals word the source also writes in lower case is not an acronym")

# allow file
r2 = L.scan(bad, [src], allow={"Claude in Chrome": "testing", "LFL": "fictional"})
ok(r2["mechanism"] and not r2["clean"], "browser automation can never be allowed")
ok(any(a[0] == "LFL" for a in r2["allowed"]), "an allowed term must be reported as allowed")
tmp = tempfile.mkdtemp()
af = os.path.join(tmp, "allow.txt")
open(af, "w").write("LFL\n")
code, out = run(os.path.join(SC, "leak_scan.py"), "bad-builder.md", "--source", "source.md", "--allow", af)
ok(code != 0 and "no reason" in out, "an allow line with no reason must be refused")

# method wording against the user's own product
prod = "Keep every turn short and then stop and wait for the learner to answer before going on. Log the LFL count within the half hour."
r3 = L.scan("Keep every turn short and then stop and wait for the learner to answer.", [""], products=[prod])
ok(r3["method_runs"] and not r3["runs"] and r3["clean"], "wording shared only with the product and carrying no term is method wording")
r4 = L.scan("Always log the LFL count within the half hour at the counter.", [""], products=[prod])
ok(not r4["clean"], "wording shared with the product that carries a term must fail")
r5 = L.scan("Log it only when it sits on the countertop and fewer than 2 rises are seen.\n2. Next step.", [src])
ok("countertop" in r5["vocab"], "a lower case subject word shared with the source must be listed to read")
ok(r5["small"] == ["2"], "a small threshold in prose must be listed to read, and a list number must not: %s" % r5["small"])
ok("verify" not in L.scan("Verify every worked example before writing.", ["Verify the example."])["vocab"], "a word the skill's own method text uses is not listed")

# report file
rep = os.path.join(tmp, "scan.md")
run(os.path.join(SC, "leak_scan.py"), "good-builder.md", "--source", "source.md", "--report", rep)
ok(os.path.isfile(rep) and open(rep, encoding="utf-8").read().startswith("# Leak scan"), "--report writes the scan report")

# the skill's own text
sk = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
ok(fm.get("name") == "share-method", "SKILL.md name is share-method")
ok(str((fm.get("metadata") or {}).get("version")) == "0.2.0", "SKILL.md metadata.version is 0.2.0")
ok("../../STANDARDS.md" in sk and "Standard 6" in sk, "SKILL.md must read STANDARDS.md and name standard 6")
ok(all(w in sk for w in ('"policy"', '"integrity"', '"sharing"', '"confidential"')), "policy search terms stay generic")
ok(all(w in sk for w in ("Clean room design", "data loss prevention", "winnowing", "Anthropic's guidance on reducing hallucinations")),
   "Why it is built this way keeps its four named methods")
ok("03 Study/" in sk, "products live in the user's 03 Study folder")
ok(re.search(r"save_product\.py <file> \"<the product's topic folder>\" --move", sk) and not re.search(r"save_product\.py <file> \"?03 Study", sk),
   "step 9 saves beside the product's own topic folder, not a hardcoded one")
ok(re.search(r"no `_build/save_product\.py`[^\n]*_archive", sk), "a fallback save, with the older version moved to _archive, where save_product.py is absent")
ok('--report "00 Inbox/' in sk, "the leak scan report is written to 00 Inbox")
refs_text = sk + "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(SK, "references", "*.md")))
ok(not re.search(r"(?<![\w-])python (?=\S)", refs_text) and "python3 <this skill's folder>/scripts/" in sk,
   "every script call in SKILL.md and the references uses python3")
for f in [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "references", "*.md")) + glob.glob(os.path.join(SC, "*.py")):
    t = open(f, encoding="utf-8").read()
    ok(not re.search("[–—]", t), os.path.relpath(f, ROOT) + " carries an em or en dash")
for f in [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "references", "*.md")):
    prose = "\n".join(l for l in open(f, encoding="utf-8").read().splitlines() if not l.lstrip().startswith(("|", "`", "    ")))
    prose = re.sub(r"`[^`]*`", "", prose)
    ok(";" not in prose, os.path.relpath(f, ROOT) + " carries a semicolon in prose")
cases = os.path.join(ROOT, "evals", "share-method", "cases.json")
import json
cs = json.load(open(cases, encoding="utf-8"))
ok(all(c.get("skills") == ["dolan-ai:share-method"] for c in cs), "every case names dolan-ai:share-method")
ok(sum(1 for c in cs if "grader" not in c) >= 3, "at least three judgment cases")
done()
