#!/usr/bin/env python3
"""after-action harness. The good report passes clean. The bad report fails on a missing section and a name, and
warns on a topic for a fix and an incomplete row. An approved exemplar's own headings map with --sections, an
unmapped run fails, and a mapped heading that is absent fails. A fix with no matching observation warns. A name
from --names fails. --label fails a report without the assisted work line. Output carries no semicolon. The
SKILL.md carries the house steps and feeds capture-lesson when the report is about a Dolan AI product.
Usage: python3 evals/after_action_check.py      Exit 0 = all pass."""
import glob, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "after-action")
SC = os.path.join(SK, "scripts", "after_action_check.py")
EV = os.path.join(ROOT, "evals", "after-action", "inputs")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
fails, n, outs = [], 0, []


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def run(*a):
    if not os.path.exists(SC):
        return 9, "after_action_check.py missing"
    p = subprocess.run([sys.executable, SC, *a], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    outs.append(p.stdout + p.stderr)
    return p.returncode, p.stdout + p.stderr


inp = lambda f: os.path.join(EV, f)
MAP = ("--sections", "Background,Discussion,Keep doing,Recommendations")

code, o = run(inp("good.md"))
ok(code == 0 and "clean" in o, "the good report passes clean: " + o[-300:])
code, o = run(inp("bad.md"))
ok(code == 1, "the bad report exits 1")
for key in ("missing section: Sustain", "name beside a role", "topic, not a change", "Improve row incomplete", "strike list"):
    ok(key in o, "the bad report reports: " + key)
code, o = run(inp("mapped.md"), *MAP)
ok(code == 0 and "3 observations" in o, "an exemplar's headings map with --sections: " + o[-300:])
code, o = run(inp("mapped.md"))
ok(code == 1 and "missing section: Planned" in o, "the exemplar's headings fail unmapped")
code, o = run(inp("mapped.md"), "--sections", "Background,Discussion,Lessons,Recommendations")
ok(code == 1 and "missing section: Lessons (mapped to Sustain)" in o, "a mapped heading that is absent fails")
code, o = run(inp("mapped.md"), "--sections", "Background,Discussion")
ok(code != 0 and "four headings" in o, "--sections takes exactly four headings")
code, o = run(inp("untraced.md"))
ok(code == 0 and "traces to no observation" in o, "an improve row with no matching observation warns: " + o[-300:])
code, o = run(inp("good.md"), "--names", inp("names.txt"))
ok(code == 0, "a names file with no hit passes")
code, o = run(inp("bad.md"), "--names", inp("names.txt"))
ok(code == 1 and "names file" in o, "a name from the names file fails")
code, o = run(inp("good.md"), "--label")
ok(code == 1 and "assisted work line" in o, "--label fails a report without the line")
tmp = tempfile.mkdtemp()
lab = os.path.join(tmp, "labeled.md")
open(lab, "w", encoding="utf-8").write(open(inp("good.md"), encoding="utf-8").read() + "\n" + LABEL + "\n")
code, o = run(lab, "--label")
ok(code == 0, "--label passes a report that carries the line")
ssn = os.path.join(tmp, "id.md")
open(ssn, "w", encoding="utf-8").write(open(inp("good.md"), encoding="utf-8").read() + "\nRider contact: rider@example.com\n")
code, o = run(ssn)
ok(code == 1 and "blocked content" in o, "contact details are blocked content")
inj = os.path.join(tmp, "inj.md")
open(inj, "w", encoding="utf-8").write(open(inp("good.md"), encoding="utf-8").read().replace("no injuries", "1 minor injury treated with the first aid kit"))
code, o = run(inj)
ok(code == 0, "an event count of injuries is allowed in an after action report")
dash = os.path.join(tmp, "dash.md")
open(dash, "w", encoding="utf-8").write(open(inp("good.md"), encoding="utf-8").read().replace("Free repairs", "Free repairs —"))
code, o = run(dash)
ok(code == 1 and "dash" in o, "an em dash fails")
good = open(inp("good.md"), encoding="utf-8").read()


def variant(name, text, *a):
    f = os.path.join(tmp, name)
    open(f, "w", encoding="utf-8").write(text)
    return run(f, *a)


wish = good.replace("| Clinic coordinator | 1 March 2027 |", "| TBD | next time |")
code, o = variant("wish.md", wish)
ok(code == 1 and "no owner by role" in o and "no date" in o, "an Improve row with owner TBD and By next time fails, with all four sections present")
code, o = variant("blank.md", good.replace("| Clinic coordinator | 1 March 2027 |", "| | |"))
ok(code == 1 and "Improve row incomplete" in o, "an Improve row with a blank owner and date fails")
wine = good.replace("Free repairs for 40 bikes", "Free repairs for 40 bikes beside the club's alcohol free cider stand")
code, o = variant("wine.md", wine)
ok(code == 1 and "substance" in o, "an event word in a blocked kind fails by default")
code, o = variant("wine2.md", wine, "--allow", "substance")
ok(code == 0, "--allow substance releases it for an event about it")
code, o = variant("wine3.md", wine, "--allow", "email address")
ok(code != 0 and "cannot release" in o, "--allow never releases contact details or ID numbers")
code, o = variant("judge.md", good.replace("no injuries.", "no injuries. The volunteer lead was careless."))
ok("judgment about a person" in o, "a judgment about a person warns")
code, o = variant("plan.md", good.replace("Free repairs for 40 bikes, 6 volunteer mechanics, 0900 to 1300, 60 inner tubes and 20 brake cable sets on hand.", "A clinic."))
ok("Planned carries no number" in o, "a Planned section with no number warns")
code, o = variant("coffee.md", good.replace("| Paper tags on the bikes tagged at intake", "| Free coffee kept riders happy |x|y|\n| Paper tags on the bikes tagged at intake"))
ok("Sustain row traces to no observation" in o, "a Sustain row with no matching observation warns")
code, o = variant("parking.md", good.replace("| 14 bikes sat untagged at intake at 1150 |", "| 60 parking spaces were too few |"))
ok("Improve row traces to no observation" in o, "one shared number alone does not trace an Improve row")
code, o = variant("clock.md", good.replace("- 1040: the 60", "- 10:40 a.m.: the 60").replace("- 1150: 3 of", "- March 6, 3 of"))
ok("without a time" not in o, "12 hour times and month day dates count as times")
semi = [ln for x in outs for ln in x.splitlines() if ";" in ln]
ok(not semi, "user facing script output carries no semicolon: %s" % semi[:2])

# the skill's text: house steps
sk = os.path.join(SK, "SKILL.md")
t = open(sk, encoding="utf-8").read() if os.path.exists(sk) else ""
ok(t, "SKILL.md exists")
for f in [sk] + glob.glob(os.path.join(SK, "references", "*.md")):
    x = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    ok(not re.search("[–—]", x), os.path.relpath(f, ROOT) + " carries an em or en dash")
    prose = re.sub(r"```.*?```", "", x, flags=re.S)
    prose = re.sub(r"`[^`]*`", "", prose)
    ok(";" not in prose, os.path.relpath(f, ROOT) + " carries a semicolon in prose")
ok("../../STANDARDS.md" in t and "## Standards" in t and "thirteen standards" in t, "SKILL.md reads STANDARDS.md under the house Standards heading")
ok('version: "0.2.0"' in t, "metadata version is 0.2.0")
ok("Overrides/after-action.md" in t and "Say in one line what it changed" in t, "reads Overrides/after-action.md first and says what it changed")
ok("Reference/Exemplars/after-action/" in t and -1 < t.find("Reference/Exemplars/after-action/") < t.find("references/exemplar.md"), "reads the user's exemplars before the plugin's example")
ok("INDEX.md" in t and "standard 11" in t, "searches INDEX.md for an existing version first (standard 11)")
ok("AI policy" in t and "standard 13" in t, "checks the AI policy line before school or employer material (standard 13)")
ok("00 Inbox" in t and "save_product.py" in t and "--move" in t and "_archive" in t, "save gate: build in 00 Inbox, move with save_product.py, archive where it is absent")
ok("Label assisted work" in t and "--label" in t and "ask once" in t, "labeling: --label on yes, ask once")
ok(not re.search(r"python3? scripts/", t) and "<this skill's folder>/scripts/" in t, "script calls are written as a path from the skill's folder")
ok(not re.search(r"\bpython (?!3)", t), "every script call uses python3")
ok("Assume it already failed" in t and "## Before you draft" in t, "runs the four rules before drafting")
ok("`capture-lesson`" in t and "LEARNINGS.md" in t and "Dolan AI product" in t, "a report about a Dolan AI product feeds LEARNINGS.md through capture-lesson")
ok("--names" in t and "role" in t and "writes the names file" in t, "names stay out: roles only, a names file the user writes")
ok("red-team" in t, "a report that goes to a board or manager goes to the red-team agent")
ok("--allow" in t, "names the --allow route for an event about a blocked kind")
ok("recurring" in t and "last report" in t, "a recurring event checks the last report's Improve rows")
ok(os.path.isdir(os.path.join(ROOT, "plugins", "dolan-ai", "skills", "capture-lesson")), "the capture-lesson skill it hands lessons to is in this plugin")
for nm in ("standard.md", "intake.md", "exemplar.md", "voice.md"):
    ok(os.path.exists(os.path.join(SK, "references", nm)), "references/%s exists" % nm)

print("AFTER ACTION CHECK: %d items" % n)
for f in fails:
    print("  FAIL ", f)
print("-> %d of %d pass" % (n - len(fails), n))
sys.exit(1 if fails else 0)
