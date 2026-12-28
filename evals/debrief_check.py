#!/usr/bin/env python3
"""debrief harness: the queue a debrief writes passes the capture-lesson checker, the scripts the skill calls by
path exist where it says, and the skill text carries the sweep, the signals, the bins, the repeat rule, the
approval before any write, the rules, memory, and skill
suggestions, the files list, and the house steps. Fixtures are fictional, on a neighborhood bike
repair clinic.
Usage: python evals/debrief_check.py      Exit 0 = all pass."""
import glob, json, os, re, subprocess, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKS = os.path.join(ROOT, "plugins", "dolan-ai", "skills")
SK = os.path.join(SKS, "debrief")
EV = os.path.join(ROOT, "evals", "debrief")
IN = os.path.join(EV, "inputs")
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
    print("DEBRIEF CHECK: %d items" % n)
    for f in fails:
        print("  FAIL ", f)
    print("-> %d of %d pass" % (n - len(fails), n))
    sys.exit(1 if fails else 0)


ok(os.path.isfile(os.path.join(SK, "SKILL.md")), "plugins/dolan-ai/skills/debrief/SKILL.md is missing")
if fails:
    done()
sk = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()

# 1. every script the skill calls resolves from the skill's folder
calls = re.findall(r"python3? (<[^>]+>/\S+|\S+)", sk)
ok(calls, "the skill calls the lesson checker by path")
for c in calls:
    if c.startswith("<this skill's folder>/"):
        p = os.path.normpath(os.path.join(SK, c[len("<this skill's folder>/"):]))
        ok(os.path.isfile(p), "%s does not resolve to a file from the skill's folder" % c)
    else:
        ok(c.startswith("_build/"), "%s is not a path from the skill's folder or the working folder's _build" % c)
ok(not re.search(r"(?<![\w-])python (?=\S)", sk), "every script call uses python3")
ok("../capture-lesson/scripts/lesson_check.py" in sk and "../capture-lesson/scripts/archive_queue.py" in sk, "uses the capture-lesson checker and the queue archive")
ok("../rules-file/scripts/archive_rules.py" in sk, "archives the rules file through rules-file before a rules file change")

# 2. the queue a debrief writes passes the lesson checker
LC = os.path.join(SKS, "capture-lesson", "scripts", "lesson_check.py")
if os.path.isfile(LC):
    r = subprocess.run([sys.executable, LC, os.path.join(IN, "queue-after.md")], capture_output=True, text=True)
    ok(r.returncode == 0 and "3 entries" in r.stdout, "the fixture queue a debrief writes passes lesson_check:\n" + r.stdout)
    ok(";" not in r.stdout, "lesson_check output carries no semicolon")
    head = "## 2026-11-29  standards  high  -> plugin\nEvidence: the user said \"no, only what is in my notes\" twice in one chat\nLesson: Name the gap. Never fill a step from general knowledge.\nStatus: pending\n"
    tmp = os.path.join(IN, "_tmp_standards.md")
    open(tmp, "w", encoding="utf-8").write("# Learnings queue\n\n" + head)
    r = subprocess.run([sys.executable, LC, tmp], capture_output=True, text=True)
    os.remove(tmp)
    ok(r.returncode == 0, "a lesson for every tool, filed under the tool name standards, passes:\n" + r.stdout)
else:
    ok(False, "capture-lesson's lesson_check.py is missing, debrief depends on it")

chat = open(os.path.join(IN, "chat.md"), encoding="utf-8").read()
qa = open(os.path.join(IN, "queue-after.md"), encoding="utf-8").read()
quotes = [x for ln in qa.splitlines() if ln.startswith("Evidence:") for x in re.findall(r'"([^"]+)"', ln)]
ok(len(quotes) >= 4, "the fixture queue quotes the user")
for x in quotes:
    ok(x in chat, "evidence quote is not verbatim in the chat (no stitched or altered quotes): " + x)

# 3. the skill's own text
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
ok(fm.get("name") == "debrief", "SKILL.md name is debrief")
ok(str((fm.get("metadata") or {}).get("version")) == "0.4.1", "SKILL.md metadata.version is 0.4.1")
ok("## Standards" in sk and "../../STANDARDS.md" in sk and "thirteen standards" in sk, "reads STANDARDS.md as the house Standards paragraph")
ok("Overrides/debrief.md" in sk and "one line" in sk, "reads Overrides/debrief.md first and says in one line what it changed")
ok("Reference/Exemplars/debrief/" in sk and "## Example" in sk and sk.index("Reference/Exemplars/debrief/") < sk.index("## Example"),
   "reads the user's exemplars before the plugin's example")
ok("INDEX.md" in sk and "standard 11" in sk, "searches INDEX.md for each file the chat made (standard 11)")
ok("AI policy" in sk and "standard 13" in sk, "checks the AI policy line before school or employer material goes into the queue (standard 13)")
ok("standard 1" in sk and "NOT SAVED" in sk, "the files list flags anything that exists only in the chat (standard 1)")
ok("Label assisted work" in sk, "says how the assisted work label applies to the queue")
ok(re.search(r"second time", sk) and "most important signal" in sk, "an instruction given a second time is the most important signal")
for b in ("| Plugin |", "| Yours |", "| Pattern |", "| Personal |", "| This task only |"):
    ok(b in sk, "the bins table carries " + b.strip("| "))
for d in ("-> plugin", "-> overrides", "-> exemplar"):
    ok(d in sk, "the bins name the destination " + d)
ok("## Repeats" in sk and re.search(r"already in Overrides/<tool>\.md[^\n]*is a Repeat", sk) and re.search(r"A Repeat goes in the Plugin bin, `-> plugin`, at confidence high", sk),
   "a lesson already in an Overrides file that fired again is a Repeat, with its bin rule stated")
ex = sk.split("## Example", 1)[-1].split("##", 1)[0]
ok("`-> plugin`" in ex and "a Repeat" in ex and "Overrides/print-card.md" in ex and "| high |" in ex, "the example row follows the Repeat bin rule")
ok(re.search(r"exact diff", sk) and re.search(r"One yes covers the row exactly as shown", sk), "the exact rules file diff is in the reply the user approves, and one yes covers it as shown")
ok(sk.index("archive_rules.py") > sk.index("Nothing is written before"), "the rules file is archived and written only after the approval")
ok(not re.search(r"sustain", sk, re.I) and re.search(r"A keep goes in the Pattern bin, `-> exemplar`", sk), "keeps, not sustains, and a keep has a destination")
ok(re.search(r"Search INDEX\.md first[^\n]*standard 11[^\n]*folder only on no hit", sk), "the files list searches INDEX.md first, the folder only on no hit")
ok(re.search(r"Nothing is written before", sk), "nothing is written before the user approves the table")
ok("Proposals/" in sk and re.search(r"Never edit a plugin file", sk), "never edits the plugin, plugin lessons wait for a proposal in Proposals/")
ok(not re.search(r"issues page|maintainer|repository|release drill|pull request", sk, re.I), "no repository or release wording, the user sends a proposal on")
ok("run inspect" in sk, "queue status ends with run inspect when five or more are pending or the oldest is over seven days")
ok(re.search(r"working label|by role", sk), "people are named by role or the working label, never by name")
ok("`standards`" in sk and "kit-standards" not in sk, "a rule for every tool is filed under the tool name standards")
for tok in sorted(set(re.findall(r"`([a-z]+(?:-[a-z]+)+|inspect|library)`", sk))):
    ok(os.path.isfile(os.path.join(SKS, tok, "SKILL.md")), "names a tool this install does not carry: " + tok)
# 3b. one word starts it, and it suggests rules, memory, and skills (0.6.0)
desc = " ".join(str(fm.get("description", "")).split())
ok('whole message is "debrief"' in desc, "the description says the single word debrief starts it")
ok(desc.index('"debrief"') < 45, "the trigger word sits early in the description")
for w in ("rules file", "memory", "skill", "wrap up this project", "what did we learn"):
    ok(w in desc, "the description carries: " + w)
ok("Start the sweep at once" in sk, "the one word starts the sweep with no question first")
for h in ("## Rules file rows", "## Memory rows", "## Skill rows", "## The suggestions"):
    ok(h in sk, "SKILL.md carries the section " + h)
for b in ("| Memory |", "| Skill |"):
    ok(b in sk, "the bins table carries " + b.strip("| "))
mem = sk.split("## Memory rows", 1)[-1].split("\n## ", 1)[0]
ok("NOT SAVED to memory" in mem and "Remember that" in mem, "with no memory to write to, says so and gives the line to paste")
ok("old line and the new line" in mem, "a memory the chat proved wrong is corrected, old and new shown")
ok("inferred" in mem and "other person" in mem and "AI policy" in mem, "memory carries no guess, no other person's details, and nothing the AI policy forbids")
skl = sk.split("## Skill rows", 1)[-1].split("\n## ", 1)[0]
ok("build-a-skill" in skl and "One time through" in skl, "a skill row needs proof of repeat and is built by build-a-skill")
ok("My skills" in skl and "plugin update never touches" in skl, "personal skills live in the user's own folder, outside the plugin")
ok("new_skill.py evals" in skl, "a skill approved for later is scaffolded so the next chat can pick it up")
for phrase in ("already does the task", "A different task", "Only adds to a Dolan AI tool", "half a skill", "works with Dolan AI turned off", "by what it makes, not only by its words"):
    ok(phrase in skl, "the skill rows sort an idea by fit: " + phrase)
ok("never recorded is not a Repeat" in sk, "an instruction given twice but never recorded is not a Repeat")
ok("why it is not a skill" in sk and "after `inspect` runs" in sk, "the user is told why an idea is not a skill, and when the preference takes hold")
ok("330 characters" in skl and "400 words" in skl, "a skill row is planned inside the length limits")
ok("automatic memory is not a destination" not in sk, "the old line that ruled memory out is gone")
bsk = open(os.path.join(SKS, "build-a-skill", "SKILL.md"), encoding="utf-8").read()
ok("## When debrief hands you a task" in bsk, "build-a-skill takes the hand over from debrief")
for f in [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    t = open(f, encoding="utf-8").read()
    ok(not re.search("[–—]", t), os.path.relpath(f, ROOT) + " carries an em or en dash")
    w = old_wording(t, ["kit", "hotwash", "command", "unit"])
    ok(not w, os.path.relpath(f, ROOT) + " carries old plugin or leak wording: " + w)
prose = "\n".join(l for l in sk.splitlines() if not l.lstrip().startswith(("|", "`", "    ", "- [ ]")))
prose = re.sub(r"`[^`]*`", "", prose)
ok(";" not in prose, "SKILL.md carries a semicolon in prose")

# 4. cases
cs = json.load(open(os.path.join(EV, "cases.json"), encoding="utf-8"))
ok(all(c.get("skills") == ["dolan-ai:debrief"] for c in cs), "every case names dolan-ai:debrief")
ok(all(all(k in c for k in ("id", "query", "files", "expected_behavior")) for c in cs), "every case carries id, query, files, expected_behavior")
ok(sum(1 for c in cs if "grader" not in c) >= 3, "at least three judgment cases")
ok(all(os.path.isfile(os.path.join(EV, f)) for c in cs for f in c["files"]), "every file a case names exists")
done()
