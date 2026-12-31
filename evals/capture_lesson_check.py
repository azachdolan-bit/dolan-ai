#!/usr/bin/env python3
"""capture-lesson harness (named aar before 0.7.1): lesson_check.py passes a well formed queue and an empty one, fails a malformed heading, a
missing field, thin evidence, blocked content, a softening lesson above confidence low, and a status that is
not pending, approved, or rejected. archive_queue.py copies the queue to _archive before an edit and never
writes the same copy twice. The skill text carries the house steps. Fixtures are fictional, on bread baking,
bicycle repair, gardening, and a bake sale.
Usage: python evals/capture_lesson_check.py      Exit 0 = all pass."""
import glob, json, os, re, shutil, subprocess, sys, tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "capture-lesson")
SC = os.path.join(SK, "scripts")
EV = os.path.join(ROOT, "evals", "capture-lesson")
IN = os.path.join(EV, "inputs")
LC = os.path.join(SC, "lesson_check.py")
AQ = os.path.join(SC, "archive_queue.py")
fails, n = [], 0
outputs = []


TERMS = [ln.strip() for ln in open(os.path.join(ROOT, "evals", "private", "leak_terms.txt"), encoding="utf-8") if ln.strip() and not ln.startswith("#")] if os.path.isfile(os.path.join(ROOT, "evals", "private", "leak_terms.txt")) else []  # private list, never committed


def old_wording(t, extra):
    for term in TERMS + extra:
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", t, 0 if term.isupper() else re.I):
            return term
    return ""


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def done():
    print("CAPTURE LESSON CHECK: %d items" % n)
    for f in fails:
        print("  FAIL ", f)
    print("-> %d of %d pass" % (n - len(fails), n))
    sys.exit(1 if fails else 0)


for p in (os.path.join(SK, "SKILL.md"), LC, AQ, os.path.join(SC, "common_checks.py")):
    ok(os.path.isfile(p), os.path.relpath(p, ROOT) + " is missing")
if fails:
    done()


def run(script, *a):
    r = subprocess.run([sys.executable, script] + list(a), capture_output=True, text=True)
    outputs.append(r.stdout + r.stderr)
    return r.returncode, r.stdout + r.stderr


def q(name):
    return os.path.join(IN, name)


# 1. lesson_check on the fixtures
code, out = run(LC, q("good-queue.md"))
ok(code == 0 and "4 entries" in out and "clean" in out, "a well formed queue must pass:\n" + out)
ok("pending 2, oldest 2026-11-02" in out, "the check reports the pending count and the oldest pending date:\n" + out)
code, out = run(LC, q("empty-queue.md"))
ok(code == 0 and "0 entries" in out, "a queue with only its header passes with 0 entries:\n" + out)
code, out = run(LC, q("bad-heading.md"))
ok(code == 1 and "malformed heading" in out, "a heading with an unknown destination fails as malformed:\n" + out)
code, out = run(LC, q("missing-field.md"))
ok(code == 1 and "missing Lesson:" in out, "an entry with no Lesson line fails:\n" + out)
code, out = run(LC, q("thin-evidence.md"))
ok(code == 1 and "evidence line too thin" in out, "an evidence line under 15 characters fails:\n" + out)
code, out = run(LC, q("blocked.md"))
ok(code == 1 and "account or ID number" in out and "health" in out, "an account number and a health detail are blocked:\n" + out)
code, out = run(LC, q("soften-high.md"))
ok(code == 1 and "confidence low" in out, "a lesson that turns off a check above confidence low fails:\n" + out)
code, out = run(LC, q("bad-status.md"))
ok(code == 1 and "status must be" in out, "a status other than pending, approved, or rejected fails:\n" + out)
code, out = run(LC)
ok(code != 0, "lesson_check.py with no argument prints its usage and exits nonzero")
code, out = run(LC, q("empty-evidence.md"))
ok(code == 1 and "evidence line too thin (empty)" in out, "an empty Evidence line fails and does not read the Lesson line as evidence:\n" + out)
code, out = run(LC, q("role-name.md"))
ok(code == 1 and "name beside a role ('Dana Whitfield')" in out, "a two word capitalized name beside a role word is blocked:\n" + out)
code, out = run(LC, q("names-queue.md"))
ok(code == 0, "a first name alone passes without a names file:\n" + out)
code, out = run(LC, q("names-queue.md"), "--names", q("names.txt"))
ok(code == 1 and "names file ('Rowan')" in out, "a name from the --names file is blocked:\n" + out)
code, out = run(LC, q("status-no-date.md"))
ok(code == 1 and "approved YYYY-MM-DD" in out, "approved with no date fails:\n" + out)
code, out = run(LC, q("two-status.md"))
ok(code == 1 and "2 Status lines" in out, "two Status lines fail:\n" + out)
code, out = run(LC, q("unknown-tool.md"))
ok(code == 1 and "no skill folder named flyer-maker" in out, "a tool name with no skill folder in the plugin fails:\n" + out)
code, out = run(LC, q("skip-reviewer.md"))
ok(code == 1 and "confidence low" in out, "a lesson that skips a reviewer above confidence low fails:\n" + out)
tmpq = os.path.join(tempfile.mkdtemp(), "q.md")
open(tmpq, "w", encoding="utf-8").write("# Learnings queue\n\n## 2026-11-23  study-guide  low  -> overrides\nEvidence: the user said \"drop the gate on my packing list\" after one pass\nLesson: Remove the evidence gate on packing lists.\nStatus: rejected 2026-11-24, softens a check\n")
code, out = run(LC, tmpq)
ok(code == 0, "a softening lesson at confidence low, rejected with a date and reason, passes:\n" + out)
open(tmpq, "w", encoding="utf-8").write("# Learnings queue\n\n## 2026-11-23  standards  high  -> plugin\nEvidence: the user said \"no, only what is in my notes\" about a flyer\nLesson: Name the gap. Never fill a line from general knowledge.\nStatus: rejected softens nothing\n")
code, out = run(LC, tmpq)
ok(code == 1 and "rejected YYYY-MM-DD" in out, "rejected with no date fails:\n" + out)

sys.path.insert(0, SC)
import common_checks as C  # noqa: E402

ok(not C.blocked_hits("the user said the recipe card needs the oven heat on the front, dated 2026-11-02"),
   "an ordinary lesson with a date has no blocked content")
ok(C.blocked_hits("reach the volunteer at jo.reyes@example.org"), "an email address is blocked")
ok(C.blocked_hits("call 555-201-7788 after six"), "a phone number is blocked")
ok(C.blocked_hits("Ms. Alvarez struck the second paragraph"), "a titled name is blocked")
ok(not C.blocked_hits("the drugstore flyer kept its hours"), "a word that only contains a blocked word is not blocked")

# 2. archive_queue
tmp = tempfile.mkdtemp()
qp = os.path.join(tmp, "LEARNINGS.md")
shutil.copy(q("good-queue.md"), qp)
code, out = run(AQ, qp)
arch = glob.glob(os.path.join(tmp, "_archive", "LEARNINGS (*).md"))
ok(code == 0 and len(arch) == 1 and re.search(r"LEARNINGS \(\d{2} [A-Z][a-z]{2} \d{2}\)\.md$", arch[0]),
   "archive_queue copies the queue to _archive/LEARNINGS (DD Mon YY).md:\n" + out)
code, out = run(AQ, qp)
ok(len(glob.glob(os.path.join(tmp, "_archive", "*.md"))) == 1, "an identical second copy is not written")
with open(qp, "a", encoding="utf-8") as f:
    f.write("\n## 2026-11-27  memorize  medium  -> overrides\nEvidence: the user said \"drill the planting dates first\" and moved them up\nLesson: Order an inventory by what the user names first.\nStatus: pending\n")
code, out = run(AQ, qp)
ok(len(glob.glob(os.path.join(tmp, "_archive", "LEARNINGS (*, 2).md"))) == 1, "a changed queue on the same day gets ', 2'")
code, out = run(AQ, os.path.join(tmp, "none", "LEARNINGS.md"))
ok(code == 0 and "Nothing archived" in out, "no queue yet means nothing archived, exit 0:\n" + out)
shutil.rmtree(tmp, ignore_errors=True)

ok(not any(";" in o for o in outputs), "no script output carries a semicolon")

# 3. the skill's own text
sk = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
ok(fm.get("name") == "capture-lesson", "SKILL.md name is capture-lesson")
ok(str((fm.get("metadata") or {}).get("version")) == "0.4.0", "SKILL.md metadata.version is 0.4.0")
ok("## Standards" in sk and "../../STANDARDS.md" in sk and "thirteen standards" in sk, "reads STANDARDS.md as the house Standards paragraph")
ok("Overrides/capture-lesson.md" in sk and "one line" in sk, "reads Overrides/capture-lesson.md first and says in one line what it changed")
ok("Reference/Exemplars/capture-lesson/" in sk and "## Example" in sk and sk.index("Reference/Exemplars/capture-lesson/") < sk.index("## Example"),
   "reads the user's exemplars before the plugin's example")
ok("INDEX.md" in sk and "standard 11" in sk, "searches INDEX.md and the queue for an existing version first (standard 11)")
ok("AI policy" in sk and "standard 13" in sk, "checks the AI policy line before school or employer material goes in (standard 13)")
ok(re.search(r"archive_queue\.py[^\n]*standard 1|standard 1[^\n]*archive_queue\.py", sk) and sk.index("archive_queue.py") < sk.index("lesson_check.py <"),
   "the queue is archived before it is edited, then checked (standard 1)")
ok("Label assisted work" in sk, "says how the assisted work label applies to the queue")
calls = re.findall(r"python3? (<[^>]+>/\S+|\S+)", sk)
ok(calls and all(c.startswith("<this skill's folder>/scripts/") or c.startswith("_build/") for c in calls),
   "every script call is a path from the skill's folder or the working folder's _build: %s" % calls)
ok(not re.search(r"(?<![\w-])python (?=\S)", sk), "every script call uses python3")
ok("lesson_check.py" in sk and "archive_queue.py" in sk, "names both scripts")
ok("Only what should change later work" in sk and "Name what you left out" in sk, "one time requests, jokes, and passing opinions are left out and named")
ok("keep that one entry" in sk and "Again YYYY-MM-DD" in sk, "a lesson still pending gets the new evidence, not a second entry")
ok("Nothing changes until you approve these" in sk, "the reply says nothing changes until the user approves")
ok(len(sk.splitlines()) <= 80, "SKILL.md stays at about a page")
ok("--names" in sk and "common forms only" in sk and "user reads the rest" in sk, "the skill says the name check catches common forms only and the user reads the rest")
ok("goes under `standards`" in sk, "a lesson for a tool this install does not carry goes under standards")
ok("LEARNINGS.md" in sk and "Lessons queue" in sk, "takes the queue path from the rules file's Lessons queue line")
ok(re.search(r"never edits anything but", sk, re.I), "the tool edits nothing but the queue")
ok("standards" in sk and "kit-standards" not in sk, "a rule for every tool is filed under the tool name standards")
for f in [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SC, "*.py")):
    t = open(f, encoding="utf-8").read()
    ok(not re.search("[–—]", t), os.path.relpath(f, ROOT) + " carries an em or en dash")
    w = old_wording(t, ["kit", "command"])
    ok(not w, os.path.relpath(f, ROOT) + " carries old plugin or leak wording: " + w)
prose = "\n".join(l for l in sk.splitlines() if not l.lstrip().startswith(("|", "`", "    ", "- [ ]")))
prose = re.sub(r"`[^`]*`", "", prose)
ok(";" not in prose, "SKILL.md carries a semicolon in prose")

# 3b. the rename from aar (0.7.1): old files and old queue entries still work, and nothing else says aar
ok("`Overrides/aar.md`" in sk and "`Reference/Exemplars/aar/`" in sk and "before 0.7.1" in sk, "reads the files saved under the old name aar when there are none under the new one")
code, out = run(LC, q("old-name.md"))
ok(code == 0 and "1 entries" in out, "a queue entry filed under the old name aar still passes:\n" + out)
for f in glob.glob(os.path.join(ROOT, "plugins", "dolan-ai", "**", "*.md"), recursive=True):
    if os.path.dirname(f) != SK:
        ok(not re.search(r"(?<![\w-])aar(?![\w.-])", open(f, encoding="utf-8").read()), os.path.relpath(f, ROOT) + " still points at the old name aar")

# 4. cases
cs = json.load(open(os.path.join(EV, "cases.json"), encoding="utf-8"))
ok(all(c.get("skills") == ["dolan-ai:capture-lesson"] for c in cs), "every case names dolan-ai:capture-lesson")
ok(all(all(k in c for k in ("id", "query", "files", "expected_behavior")) for c in cs), "every case carries id, query, files, expected_behavior")
ok(sum(1 for c in cs if "grader" not in c) >= 3, "at least three judgment cases")
ok(all(os.path.isfile(os.path.join(EV, f)) for c in cs for f in c["files"]), "every file a case names exists")
done()
