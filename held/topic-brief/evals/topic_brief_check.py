#!/usr/bin/env python3
"""topic-brief harness. A good brief, script, and card pass. A bad brief fails on an opening that misses the
topic, a two paragraph context, an untraced number, a line not to say that is said, and a dash. A bad script
fails on run time, a time mark out of place, untraced numbers, a quote no source carries, a spoken line from
lines not to say, an element named nowhere and not quoted, and a braid strand that does not carry. A bad card
fails on a sentence where key words belong, marks out of order, an uncited quote, a quote not in the script, a
stray mark, and a dash. The print-card route passes print-card's own gate. The SKILL.md carries the house steps.
Usage: python3 evals/topic_brief_check.py      Exit 0 = all pass."""
import glob, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "topic-brief")
PC = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "print-card", "scripts", "card_check.py")
EV = os.path.join(ROOT, "evals", "topic-brief", "inputs")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
fails, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


if not os.path.exists(os.path.join(SK, "scripts", "brief_check.py")):
    print("TOPIC BRIEF CHECK: the skill's scripts are missing")
    print("-> 0 of 1 pass")
    sys.exit(1)
sys.path.insert(0, os.path.join(SK, "scripts"))
import brief_check as BC  # noqa: E402
import build_card as CD  # noqa: E402

rd = lambda f: open(os.path.join(EV, f), encoding="utf-8").read()
S = [os.path.join(EV, "source.md"), os.path.join(EV, "handbook.md")]
EL = "Collections Care Basics"
BRAIDS = "Braids: custodian | fragile first | your own shelf"


def failed(res, key):
    return any(key in m and not c for c, m in res)


# 1. brief
r = BC.check(rd("good-brief.md"), "brief", S)
ok(all(c for c, _ in r), "the good brief must pass: %s" % [m for c, m in r if not c])
r = BC.check(rd("bad-brief.md"), "brief")
for key in ("opening paragraph names the topic", "context is one paragraph", "every number is traced", "no line from lines not to say", "no em or en dashes"):
    ok(failed(r, key), "the bad brief must fail on: " + key)

# 2. script
r = BC.check(rd("good-script.md"), "script", S, EL, [0.5, 1, 0.5])
ok(all(c for c, _ in r), "the good script must pass: %s" % [m for c, m in r if not c])
r = BC.check(rd("bad-script.md"), "script", S, EL)
for key in ("run time", "every time mark is within", "every number is traced", "verbatim in a source", "no line from lines not to say",
            "the sources table names " + EL, "quotes " + EL, "strand"):
    ok(failed(r, key), "the bad script must fail on: " + key)
ok(failed(BC.check(rd("good-script.md").replace(BRAIDS + "\n", ""), "script", S), "Braids line"), "a script with no Braids line must fail")
ok(failed(BC.check(rd("good-script.md").replace(BRAIDS, "Braids: custodian"), "script", S), "Braids line"), "a braid of one strand must fail")
nofinal = rd("good-script.md").replace("So look at your own shelf tonight.", "So look around tonight.")
ok(failed(BC.check(nofinal, "script", S), "strand"), "a strand missing from the close must fail")

# 2b. red team findings: number words, numbers found only in the table, blank sources, minimum, history sections
g = rd("good-script.md")
r = BC.check(g.replace("eleven volunteers came", "twenty volunteers came"), "script", S)
ok(failed(r, "found in a source file") and failed(r, "traced to a row"), "a number said as a word is traced and checked against the sources")
r = BC.check(g.replace("Downstairs sat 214 hand drawn maps", "Downstairs sat 900 hand drawn maps").replace("214 maps, eleven volunteers", "900 maps, eleven volunteers"), "script", S)
ok(failed(r, "found in a source file") and not failed(r, "traced to a row"), "a number in the table but in no source file fails")
r = BC.check(g.replace("| Branch notes, para 5 |", "| |"), "script", S)
ok(failed(r, "names its source"), "a sources table row with a blank source fails")
r = BC.check(g.replace("Limit: 2:00   Pace: 140", "Limit: 5:00   Minimum: 4:00   Pace: 140"), "script", S)
ok(failed(r, "minimum"), "a script short of its Minimum line fails")
r = BC.check(rd("good-brief.md").replace("## The plan set the order", "## The town's long history of storms\nStorms came every spring.\n\n## The plan set the order"), "brief", S)
ok(failed(r, "exactly one Context section"), "a second history section counts against the context budget")
r = BC.check(g, "script", S, None, [0.5, 1, 1.5])
ok(failed(r, "the close runs"), "a close shorter than its part of the format fails")

# 3. parsing
ok(BC.numbers("the 3rd and 21st drawers, 1,375 feet, 2140") == ["3", "21", "1375", "2140"], "numbers read through ordinals and commas")
ok(BC.traced("1375", "| 1,375 feet |") and not BC.traced("37", "| 375 |"), "a number is traced only as a whole number")
safe = '# T\n\nTopic: x\n\n## Where every fact comes from\n| a | b |\n\n## Lines not to say\n- A count higher than "at least 4." Sources differ.\n\nBody says at least 4.\n'
ok(not failed(BC.check(safe, "brief"), "no line from lines not to say"), "a quoted safe line inside a bullet's reason is not a line not to say")


# 4. command line: exit codes, --numbers, no semicolons in output
def run(*a):
    p = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return p.returncode, p.stdout + p.stderr


BCP, CDP = os.path.join(SK, "scripts", "brief_check.py"), os.path.join(SK, "scripts", "build_card.py")
outs = []
code, o = run(BCP, os.path.join(EV, "good-script.md"), "--kind", "script", "--sources", *S, "--element", EL, "--format", "0.5,1,0.5", "--numbers")
ok(code == 0 and "Numbers to read for scope" in o and "2350" in o, "the good script exits 0 and --numbers lists each number beside its sentence")
outs.append(o)
code, o = run(BCP, os.path.join(EV, "bad-script.md"), "--kind", "script", "--sources", *S, "--element", EL)
ok(code == 1, "the bad script exits 1")
outs.append(o)
code, o = run(BCP, os.path.join(EV, "bad-brief.md"), "--kind", "brief")
ok(code == 1, "the bad brief exits 1")
outs.append(o)
code, o = run(BCP, os.path.join(EV, "good-script.md"), "--kind", "script", "--format", "1,3")
ok(code != 0 and "three parts" in o and "Traceback" not in o, "a two part --format is refused with a message, not a crash")
code, o = run(CDP, "--cue-spec", os.path.join(EV, "cue-spec.json"), "--script", os.path.join(EV, "good-script.md"))
ok(code == 0, "build_card.py --cue-spec passes the cue spec")
outs.append(o)

# 5. card
card = json.loads(rd("card.json"))
r = CD.check(card, rd("good-script.md"))
ok(all(c for c, _ in r), "the good card must pass: %s" % [m for c, m in r if not c])
r = CD.check(json.loads(rd("bad-card.json")), rd("good-script.md"))
for key in ("eight words or fewer", "time marks run in order", "carries its citation", "word for word in the script", "one of the script's section marks", "no em or en dashes"):
    ok(failed(r, key), "the bad card must fail on: " + key)
clk = {"faces": [{"lines": [{"t": "0:00", "text": "Log says 9:40, water"}]}, {"lines": [{"text": "no mark here"}]}]}
r = CD.check(clk)
ok(failed(r, "no clock time written as m:ss"), "a clock time in m:ss form on a card line must fail")
ok(failed(r, "every face carries at least one time mark"), "a face with no time mark must fail")
full = {"faces": [{"lines": [{"t": "0:00", "text": "one two three four five six"}] * 8}]}
ok(failed(CD.check(full), "fits"), "a face over the card's capacity at 18 point must fail rather than shrink")
def face(*lines):
    return {"size": "5x3", "faces": [{"lines": list(lines)}]}
r = CD.check(face({"t": "0:00", "text": "Five atlases were ruined"}), g)
ok(failed(r, "lines not to say"), "a card keyword line that says a line not to say fails")
r = CD.check(face({"t": "0:00", "text": "Water"}, {"quote": "The first maps left the basement at 2235.", "cite": "x"}), g)
ok(failed(r, "lines not to say") and failed(r, "word for word"), "a card quote taken from the lines not to say list fails")
ok(not failed(CD.check(face({"t": "0:00", "text": "Custodian calls at 9:40 p.m."})), "clock time"), "a clock time with a.m. or p.m. is allowed on a card")
ok("@page{size:5in 3in" in CD.render({"size": "3x5", "faces": [{"lines": []}]}), "a 3x5 size renders landscape, 5 by 3")
cue = json.loads(rd("cue-spec.json"))
ok(all(c for c, _ in CD.check_cue_spec(cue, g)), "the cue spec passes the topic-brief check against the script")
cue["cards"].append({"text": "The first maps left the basement at 2235.", "locator": "9 · NOT A SECTION 4:59"})
r = CD.check_cue_spec(cue, g)
ok(failed(r, "spoken sections") and failed(r, "lines not to say") and failed(r, "section headings"), "a cue line from the lines not to say list with a made up locator fails")
html = CD.render(card)
ok("@page{size:5in 3in" in html and html.count("<section>") == 2, "the card renders one page per face at 5 by 3 inches")
ok(re.search(r"\.l\{font-size:18pt", html) and re.search(r"\.q\{font-size:18pt", html), "keyword lines and quotes print at 18 point")
ok(LABEL not in html and LABEL in CD.render(card, label=True), "--label puts the assisted work line on the card, and only then")
tmp = tempfile.mkdtemp()
code, o = run(CDP, os.path.join(EV, "card.json"), os.path.join(tmp, "card.html"), "--script", os.path.join(EV, "good-script.md"))
ok(code == 0 and os.path.exists(os.path.join(tmp, "card.html")), "build_card.py writes the card and exits 0 on the good card")
outs.append(o)
code, o = run(CDP, os.path.join(EV, "bad-card.json"), os.path.join(tmp, "bad.html"), "--script", os.path.join(EV, "good-script.md"))
ok(code == 1, "build_card.py exits 1 on the bad card")
outs.append(o)
semi = [ln for x in outs for ln in x.splitlines() if ";" in ln]
ok(not semi, "user facing script output carries no semicolon: %s" % semi[:2])

# 6. the print-card route: a cue set at 18 point, quoted from the script, passes print-card's own gate
if os.path.exists(PC):
    code, o = run(PC, os.path.join(EV, "cue-spec.json"), "--source", os.path.join(EV, "good-script.md"))
    ok(code == 0, "the cue spec passes print-card's card_check against the script: " + o[-200:])
    low = json.loads(rd("cue-spec.json"))
    low["font_pt"] = 14
    p = os.path.join(tmp, "low.json")
    json.dump(low, open(p, "w", encoding="utf-8"))
    code, o = run(PC, p, "--source", os.path.join(EV, "good-script.md"))
    ok(code == 1, "print-card refuses a cue set under 18 point")
else:
    ok(False, "print-card is not in this plugin, so the cue card route cannot be checked")

# 7. the skill's text: house steps
sk = os.path.join(SK, "SKILL.md")
t = open(sk, encoding="utf-8").read() if os.path.exists(sk) else ""
for f in [sk] + glob.glob(os.path.join(SK, "references", "*.md")):
    x = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    ok(not re.search("[–—]", x), os.path.relpath(f, ROOT) + " carries an em or en dash")
    prose = re.sub(r"```.*?```", "", x, flags=re.S)
    prose = re.sub(r"`[^`]*`", "", prose)
    ok(";" not in prose, os.path.relpath(f, ROOT) + " carries a semicolon in prose")
ok("../../STANDARDS.md" in t and "## Standards" in t and "thirteen standards" in t, "SKILL.md reads STANDARDS.md under the house Standards heading")
ok('version: "0.2.0"' in t, "metadata version is 0.2.0")
ok("Overrides/topic-brief.md" in t and "Say in one line what it changed" in t, "reads Overrides/topic-brief.md first and says what it changed")
ok("Reference/Exemplars/topic-brief/" in t and -1 < t.find("Reference/Exemplars/topic-brief/") < t.find("references/brief-shape.md"), "reads the user's exemplars before the plugin's shape")
ok("INDEX.md" in t and "standard 11" in t, "searches INDEX.md for an existing version first (standard 11)")
ok("AI policy" in t and "standard 13" in t, "checks the AI policy line before school or employer material (standard 13)")
ok("00 Inbox" in t and "save_product.py" in t and "--move" in t and "_archive" in t, "save gate: build in 00 Inbox, move with save_product.py, archive where it is absent")
ok("Label assisted work" in t and "--label" in t and "ask once" in t, "labeling: --label on yes, ask once")
ok(not re.search(r"python3? scripts/", t) and "<this skill's folder>/scripts/" in t, "script calls are written as a path from the skill's folder")
ok(not re.search(r"\bpython (?!3)", t), "every script call uses python3")
ok("print-card" in t and "type cue" in t and "18 point" in t, "names the print-card route for the cue card, type cue, 18 point")
ok("Braids:" in t and "braid" in t.lower(), "names the braided script")
ok("Assume it already failed" in t and "## Before you draft" in t, "runs the four rules before drafting")
ok("--element" in t and "library/scripts" not in t, "the assigned work is read from the Reference folder, not a tool this plugin does not carry")

print("TOPIC BRIEF CHECK: %d items" % n)
for f in fails:
    print("  FAIL ", f)
print("-> %d of %d pass" % (n - len(fails), n))
sys.exit(1 if fails else 0)
