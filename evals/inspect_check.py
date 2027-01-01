#!/usr/bin/env python3
"""inspect harness: the queue before and after an inspect both pass the capture-lesson checker, a status that is
not pending, approved, or rejected fails, the scripts the skill calls by path exist, and the skill text carries
one decision per lesson, the reject on sight rule, overrides saved through the save gate, a plugin lesson
turned into a Proposals file and nothing more, and the house steps. Fixtures are fictional, on a weather club,
a potluck, library hours, and a cookbook.
Usage: python evals/inspect_check.py      Exit 0 = all pass."""
import glob, json, os, re, subprocess, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKS = os.path.join(ROOT, "plugins", "dolan-ai", "skills")
SK = os.path.join(SKS, "inspect")
EV = os.path.join(ROOT, "evals", "inspect")
IN = os.path.join(EV, "inputs")
LC = os.path.join(SKS, "debrief", "scripts", "lesson_check.py")
fails, n = [], 0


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
    print("INSPECT CHECK: %d items" % n)
    for f in fails:
        print("  FAIL ", f)
    print("-> %d of %d pass" % (n - len(fails), n))
    sys.exit(1 if fails else 0)


ok(os.path.isfile(os.path.join(SK, "SKILL.md")), "plugins/dolan-ai/skills/inspect/SKILL.md is missing")
ok(os.path.isfile(LC), "capture-lesson's lesson_check.py is missing, inspect depends on it")
if fails:
    done()
sk = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()


def lc(path):
    r = subprocess.run([sys.executable, LC, path], capture_output=True, text=True)
    return r.returncode, r.stdout


# 1. the queue before and after
code, out = lc(os.path.join(IN, "queue-before.md"))
ok(code == 0 and "pending 5, oldest 2026-11-20" in out, "the queue before inspect passes with five pending:\n" + out)
code, out = lc(os.path.join(IN, "queue-after.md"))
ok(code == 0 and "pending 1, oldest 2026-11-27" in out, "approved, rejected with a date and reason, and proposal filed all pass, the deferred one left pending:\n" + out)
code, out = lc(os.path.join(IN, "bad-status.md"))
ok(code == 1 and "status must be" in out, "a status of applied fails:\n" + out)
ok(";" not in out, "lesson_check output carries no semicolon")

# 1b. the loop, end to end: the lesson debrief writes, checked, then applied by inspect under ## Lessons
import shutil, tempfile
AP = os.path.join(SK, "scripts", "apply_lesson.py")
ok(os.path.isfile(AP), "inspect/scripts/apply_lesson.py is missing")
DBI = os.path.join(ROOT, "evals", "debrief", "inputs")
outs = []


def ap(*a):
    r = subprocess.run([sys.executable, AP] + list(a), capture_output=True, text=True)
    outs.append(r.stdout + r.stderr)
    return r.returncode, r.stdout + r.stderr


if os.path.isfile(AP):
    w = tempfile.mkdtemp()
    qp = os.path.join(w, "LEARNINGS.md")
    od = os.path.join(w, "Overrides")
    os.makedirs(od)
    shutil.copy(os.path.join(DBI, "queue-after.md"), qp)
    shutil.copy(os.path.join(DBI, "Overrides-print-card.md"), os.path.join(od, "print-card.md"))
    before = open(os.path.join(od, "print-card.md"), encoding="utf-8").read()
    code, out = lc(qp)
    ok(code == 0, "loop: the debrief's lesson passes lesson_check in a scratch LEARNINGS.md:\n" + out)
    dst = os.path.join(w, "00 Inbox", "print-card.md")
    code, out = ap(qp, "2026-11-29", "print-card", "--overrides", od, "--out", dst)
    t = open(dst, encoding="utf-8").read() if os.path.isfile(dst) else ""
    lines = t.splitlines()
    new = "- 2026-11-29: Keep the steps in the order the source notes give them."
    ok(code == 0 and new in lines, "loop: inspect writes the debrief's overrides lesson into the scratch Overrides copy:\n" + out)
    ok(new in lines and lines.index("## Lessons") < lines.index(new) and all(l in lines for l in before.splitlines()),
       "loop: the line lands under ## Lessons and every existing line stays")
    ok(open(os.path.join(od, "print-card.md"), encoding="utf-8").read() == before, "loop: the Overrides file itself is not written, the copy goes to 00 Inbox")
    code, out = ap(qp, "2026-11-29", "print-card", "--overrides", od, "--out", dst + "2")
    shutil.copy(dst, os.path.join(od, "print-card.md"))
    code, out = ap(qp, "2026-11-29", "print-card", "--overrides", od, "--out", dst + "3")
    ok(code == 0 and "Nothing written" in out and not os.path.exists(dst + "3"), "loop: a lesson already in the file is not added twice")

    q2 = os.path.join(IN, "queue-before.md")
    d2 = os.path.join(w, "study.md")
    code, out = ap(q2, "2026-11-20", "study-guide", "--overrides", os.path.join(IN, "Overrides"), "--out", d2)
    L2 = open(d2, encoding="utf-8").read().splitlines() if os.path.isfile(d2) else []
    ok(code == 0 and L2[:2] == ["## Reader", "- The weather club reads the table first"] and L2[-1].startswith("- 2026-11-20: Put every set"),
       "an existing Reader section stays and the line goes last under ## Lessons:\n" + "\n".join(L2))
    e = os.path.join(w, "empty")
    os.makedirs(e)
    code, out = ap(q2, "2026-11-20", "study-guide", "--overrides", e, "--out", os.path.join(w, "new.md"))
    ok(code == 0 and open(os.path.join(w, "new.md"), encoding="utf-8").read().startswith("## Lessons\n- 2026-11-20:"),
       "a missing Overrides file starts from an empty file with a ## Lessons heading")
    nh = os.path.join(w, "nh")
    os.makedirs(nh)
    shutil.copy(os.path.join(IN, "no-lessons-heading.md"), os.path.join(nh, "study-guide.md"))
    code, out = ap(q2, "2026-11-20", "study-guide", "--overrides", nh, "--out", os.path.join(w, "nh.md"))
    L3 = open(os.path.join(w, "nh.md"), encoding="utf-8").read().splitlines() if code == 0 else []
    ok(L3[:2] == ["## Reader", "- The weather club reads the table first"] and L3[-2:] == ["## Lessons", L3[-1]] and L3[-1].startswith("- 2026-11-20"),
       "an Overrides file with no ## Lessons heading gets the heading added at the end")
    tq = os.path.join(w, "tq.md")
    open(tq, "w", encoding="utf-8").write(open(q2, encoding="utf-8").read().replace("2026-11-20  study-guide", "2026-11-20  flyer-maker"))
    code, out = ap(tq, "2026-11-20", "flyer-maker", "--overrides", od, "--out", os.path.join(w, "x.md"))
    ok(code == 1 and "STOP AND ASK" in out and "no skill folder named flyer-maker" in out, "a tool with no skill folder stops and asks")
    code, out = ap(q2, "2026-11-26", "study-guide", "--overrides", od, "--out", os.path.join(w, "y.md"))
    ok(code == 0, "one pending overrides lesson on a date applies")
    code, out = ap(q2, "2026-11-21", "study-guide", "--overrides", od, "--out", os.path.join(w, "z.md"))
    ok(code == 1 and "no pending overrides lesson" in out, "no matching entry stops and asks")
    # the names a tool had before 0.9.0, and a retired tool
    on = os.path.join(ROOT, "evals", "debrief", "one-lesson", "inputs", "old-name.md")
    oo = os.path.join(w, "oldname")
    os.makedirs(oo)
    open(os.path.join(oo, "aar.md"), "w", encoding="utf-8").write("## Lessons\n- 2026-10-02: Keep the evidence to one line.\n")
    new2 = "- 2026-11-18: Start each evidence line with the product's date."
    for k, tool in enumerate(("aar", "capture-lesson", "debrief")):
        dz = os.path.join(w, "old%d.md" % k)
        code, out = ap(on, "2026-11-18", tool, "--overrides", oo, "--out", dz)
        L4 = open(dz, encoding="utf-8").read().splitlines() if os.path.isfile(dz) else []
        ok(code == 0 and L4 == ["## Lessons", "- 2026-10-02: Keep the evidence to one line.", new2] and "/debrief.md, the tool's new name" in out,
           "a lesson filed under aar applies as %s, keeps the lines of Overrides/aar.md, and names the new file:\n%s" % (tool, out))
    open(tq, "w", encoding="utf-8").write(open(q2, encoding="utf-8").read().replace("2026-11-20  study-guide", "2026-11-20  quiz-builder"))
    code, out = ap(tq, "2026-11-20", "quiz-builder", "--overrides", od, "--out", os.path.join(w, "r.md"))
    ok(code == 1 and "was retired in 0.9.0" in out, "a lesson for a retired tool stops and asks:\n" + out)
    ok(not any(";" in o for o in outs), "apply_lesson output carries no semicolon")
    shutil.rmtree(w, ignore_errors=True)

# 2. every script the skill calls resolves
calls = re.findall(r"python3? (<[^>]+>/\S+|\S+)", sk)
for c in calls:
    if c.startswith("<this skill's folder>/"):
        p = os.path.normpath(os.path.join(SK, c[len("<this skill's folder>/"):]))
        ok(os.path.isfile(p), "%s does not resolve to a file from the skill's folder" % c)
    else:
        ok(c.startswith("_build/") or c.startswith("<that tool's"), "%s is not a path from a skill's folder or _build" % c)
ok(not re.search(r"(?<![\w-])python (?=\S)", sk), "every script call uses python3")
ok("../debrief/scripts/lesson_check.py" in sk and "../debrief/scripts/archive_queue.py" in sk, "runs the lesson checker first and archives the queue before a status changes")

# 3. the skill's own text
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
ok(fm.get("name") == "inspect", "SKILL.md name is inspect")
ok(str((fm.get("metadata") or {}).get("version")) == "0.4.0", "SKILL.md metadata.version is 0.4.0")
ok("## Standards" in sk and "../../STANDARDS.md" in sk and "thirteen standards" in sk, "reads STANDARDS.md as the house Standards paragraph")
ok("Overrides/inspect.md" in sk and "one line" in sk, "reads Overrides/inspect.md first and says in one line what it changed")
ok("Reference/Exemplars/inspect/" in sk and "## Example" in sk and sk.index("Reference/Exemplars/inspect/") < sk.index("## Example"),
   "reads the user's exemplars before the plugin's example proposal")
ok("INDEX.md" in sk and "standard 11" in sk, "searches INDEX.md for an existing proposal for the tool first (standard 11)")
ok("AI policy" in sk and "standard 13" in sk, "checks the AI policy line before a proposal leaves the folder (standard 13)")
ok(re.search(r'save_product\.py "00 Inbox/<tool>\.md" "Overrides" --move', sk), "an override change is built in 00 Inbox and saved through save_product.py")
ok(re.search(r'save_product\.py "00 Inbox/<date> <tool>\.md" "Proposals" --move', sk), "a proposal is built in 00 Inbox and saved to Proposals through save_product.py")
ok(re.search(r"no `_build/save_product\.py`[^\n]*_archive", sk), "a fallback save, with the older version moved to _archive, where save_product.py is absent")
ok("Label assisted work" in sk and "ask once" in sk, "the proposal carries the label when the rules file says yes, ask once on ask me each time")
ok("Drafted with AI assistance (Dolan AI). The author owns the words." in sk, "the label line is the house wording")
ok(re.search(r"No batch approvals beyond what this list shows", sk) and "one yes covers only the lines on the screen" in sk, "a yes covers only the lines the user has seen word for word")
ok("every lesson with a recommendation" in sk and "the exact line that would be written and where" in sk, "the first reply shows every lesson with a recommendation and the exact line")
ok("Reply 'go with yours'" in sk, "the user can accept the recommendations in one reply")
ok("Claim nothing about how a tool behaves unless you read it" in sk, "says only what the files show")
ok(len(sk.splitlines()) <= 85, "SKILL.md stays at about a page")
ok(re.search(r"reject on sight", sk, re.I) and "softens a check" in sk, "rejects on sight a lesson that softens a check")
ok(re.search(r"show both and ask", sk), "a lesson that contradicts an override line is shown beside it, never picked")
ok(re.search(r"under `## Lessons`, the heading created when it is absent", sk) and "starts from an empty file" in sk, "writes under ## Lessons, creating the heading, and a missing Overrides file starts empty")
ok("apply_lesson.py" in sk and re.search(r"stops when the tool matches no skill folder[^\n]*ask the user", sk), "the tool name must match a skill folder, else stop and ask")
ok(sk.index("archive_queue.py") < sk.index("`approved <date>`") and re.search(r"Before any status changes, rejections included", sk), "the queue is archived before any status change, rejections included")
ok(re.search(r"evidence is empty or contradicts the lesson", sk) and "scoped to a single task" in sk and "rejected <date>, <reason>" in sk, "rejects empty or contradicting evidence and single task lessons, with a dated reason")
ok("FEEDBACK.md" in sk and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugins", "dolan-ai", "FEEDBACK.md")), "says where the user sends a proposal, and FEEDBACK.md ships")
ok(re.search(r"With no such line[^\n]*ask once", sk), "no Label line: ask once")
ok(re.search(r"Never edit a file under the plugin", sk), "never edits the plugin")
for fld in ("Lesson:", "Evidence:", "Change:", "Eval:", "From:"):
    ok(fld in sk, "the proposal file carries " + fld)
ok("Proposals/<date> <tool>.md" in sk and re.search(r"sends? (?:it )?on", sk), "a plugin lesson becomes Proposals/<date> <tool>.md the user sends on")
ok(not re.search(r"issues page|maintainer|repository|release drill|pull request|version bump", sk, re.I), "no repository or release wording")
ok(not re.search(r"build-a-skill", sk), "names no tool this install does not carry")
ok("become blanks" in sk and "Show it before saving" in sk and "The original does not change" in sk and "Reference/Exemplars/<tool>/" in sk, "an exemplar lesson becomes a pattern with names and numbers blanked, in Reference/Exemplars/<tool>/")
ok(re.search(r"checker on the last product", sk), "a changed override is tested by that tool's checker on its last product")
for f in [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    t = open(f, encoding="utf-8").read()
    ok(not re.search("[–—]", t), os.path.relpath(f, ROOT) + " carries an em or en dash")
    w = old_wording(t, ["kit", "command", "unit"])
    ok(not w, os.path.relpath(f, ROOT) + " carries old plugin or leak wording: " + w)
prose = "\n".join(l for l in sk.splitlines() if not l.lstrip().startswith(("|", "`", "    ", "- [ ]")))
prose = re.sub(r"`[^`]*`", "", prose)
ok(";" not in prose, "SKILL.md carries a semicolon in prose")

# 4. cases
cs = json.load(open(os.path.join(EV, "cases.json"), encoding="utf-8"))
ok(all(c.get("skills") == ["dolan-ai:inspect"] for c in cs), "every case names dolan-ai:inspect")
ok(all(all(k in c for k in ("id", "query", "files", "expected_behavior")) for c in cs), "every case carries id, query, files, expected_behavior")
ok(sum(1 for c in cs if "grader" not in c) >= 3, "at least three judgment cases")
ok(all(os.path.isfile(os.path.join(EV, f)) for c in cs for f in c["files"]), "every file a case names exists")
done()
