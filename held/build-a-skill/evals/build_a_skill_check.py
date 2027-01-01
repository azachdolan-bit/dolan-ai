#!/usr/bin/env python3
"""build-a-skill harness: the scaffold writes evals before the skill and refuses the skill until three cases
and a no skill baseline are recorded, the skill check passes a good personal skill and the plugin's own
example and fails each broken variant (reserved or mismatched name, first person description, no trigger
phrases, a body of 500 lines, nested references, a long reference with no contents, a missing reference, a
backslash path, an em dash, a TODO left in, fewer than three cases, a case the baseline never ran, a verdict
that is not the skill, a name or trigger phrase Dolan AI or another personal skill has, a line that needs
Dolan AI, text over the length limits), prints no semicolon, and the skill carries the house steps. Fixtures are fictional,
on a household chore chart and a weekly meal plan.
Usage: python evals/build_a_skill_check.py      Exit 0 = all pass."""
import glob, json, os, re, shutil, subprocess, sys, tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "build-a-skill")
NEW = os.path.join(SK, "scripts", "new_skill.py")
CHK = os.path.join(SK, "scripts", "skill_check.py")
EV = os.path.join(ROOT, "evals", "build-a-skill")
GOOD = os.path.join(EV, "inputs", "chore-rotation")
fails, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def done():
    print("BUILD A SKILL CHECK: %d items" % n)
    for f in fails:
        print("  FAIL ", f)
    print("-> %d of %d pass" % (n - len(fails), n))
    sys.exit(1 if fails else 0)


for p in (os.path.join(SK, "SKILL.md"), NEW, CHK, os.path.join(SK, "references", "skill-template.md"), os.path.join(SK, "references", "example.md")):
    ok(os.path.isfile(p), os.path.relpath(p, ROOT) + " is missing")
if fails:
    done()


def run(*a):
    r = subprocess.run([sys.executable] + list(a), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def check(folder):
    code, out = run(CHK, folder)
    ok(";" not in out, "skill_check.py output carries a semicolon")
    return code, out


def rd(p):
    return open(p, encoding="utf-8").read()


def wr(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(t)


tmp = tempfile.mkdtemp()

# 1. the scaffold: evals first, the skill only after three cases and a baseline
code, out = run(NEW, "evals", "porch-plants", "a weekly watering list for the porch plants", "--out", tmp)
sd = os.path.join(tmp, "porch-plants")
ok(code == 0, "new_skill.py evals must succeed:\n" + out)
ok(os.path.isfile(os.path.join(sd, "evals", "cases.json")) and os.path.isfile(os.path.join(sd, "evals", "baseline.md")), "the evals stage writes cases.json and baseline.md")
ok(not os.path.exists(os.path.join(sd, "SKILL.md")), "the evals stage writes no SKILL.md")
ok(";" not in out, "new_skill.py output carries a semicolon")
try:
    sc = json.loads(rd(os.path.join(sd, "evals", "cases.json")))
except Exception:
    sc = []
ok(len(sc) >= 3 and "TODO" in json.dumps(sc), "the scaffold writes three cases with TODO markers")
code, out = run(NEW, "skill", "porch-plants", "--out", tmp)
ok(code == 1 and not os.path.exists(os.path.join(sd, "SKILL.md")), "the skill stage refuses while the cases carry TODO:\n" + out)
cases = [{"id": "hot-week", "query": "Water list for this week, it's going to be hot.", "files": ["plants.md"], "expected_behavior": ["every plant listed with its days"]},
         {"id": "away-weekend", "query": "I'm away Saturday and Sunday.", "files": ["plants.md"], "expected_behavior": ["nothing scheduled Saturday or Sunday"]},
         {"id": "new-plant", "query": "I added a fern.", "files": ["plants.md"], "expected_behavior": ["asks how often the fern is watered"]}]
wr(os.path.join(sd, "evals", "cases.json"), json.dumps(cases, indent=1))
code, out = run(NEW, "skill", "porch-plants", "--out", tmp)
ok(code == 1 and "baseline" in out.lower(), "the skill stage refuses until the no skill baseline is recorded:\n" + out)
bl = rd(os.path.join(sd, "evals", "baseline.md"))
noskill = ("## Baseline, no skill\nRun: 29 Nov 26, a fresh chat given each case's query and files, no skill\n"
           "- hot-week: watered the cactus daily.\n- away-weekend: scheduled Sunday.\n- new-plant: guessed twice a week.\n")
bl = re.sub(r"## Baseline, no skill\n.*?(?=\n## Skill run)", noskill, bl, flags=re.S)
wr(os.path.join(sd, "evals", "baseline.md"), bl)
code, out = run(NEW, "skill", "porch-plants", "--out", tmp)
ok(code == 0 and os.path.isfile(os.path.join(sd, "SKILL.md")), "the skill stage writes SKILL.md once cases and baseline exist:\n" + out)
code, out = run(NEW, "skill", "porch-plants", "--out", tmp)
ok(code == 1, "the skill stage refuses to overwrite an existing SKILL.md")
code, out = check(sd)
ok(code == 1 and "TODO" in out, "the skill check fails a scaffold with TODO left in:\n" + out)
code, out = run(NEW, "evals", "Porch Plants", "x", "--out", tmp)
ok(code == 1, "new_skill.py refuses a name that is not kebab case")
code, out = run(NEW, "evals", "claude-helper", "x", "--out", tmp)
ok(code == 1, "new_skill.py refuses a name with a reserved word")
code, out = run(NEW, "evals", "porch-plants", "x", "--out", tmp)
ok(code == 1, "new_skill.py refuses to scaffold over existing evals")
code, out = run(NEW, "evals", "thank-you-letter", "x", "--out", tmp)
ok(code == 1 and "Dolan AI" in out and not os.path.exists(os.path.join(tmp, "thank-you-letter")), "new_skill.py refuses the name of a Dolan AI skill before any file is written:\n" + out)

# 2. the skill check on a good skill and the plugin's own example
code, out = check(GOOD)
ok(code == 0, "the good chore-rotation skill must pass:\n" + out)
ex = rd(os.path.join(SK, "references", "example.md"))
blocks = re.findall(r"^### (\S+)\n+~~~\w*\n(.*?)\n~~~", ex, re.S | re.M)
ok(len(blocks) >= 3, "the example carries SKILL.md, evals/cases.json, and evals/baseline.md as ~~~ blocks")
exd = os.path.join(tmp, "example")
for name, text in blocks:
    wr(os.path.join(exd, *name.split("/")), text + "\n")
skdirs = [os.path.dirname(os.path.join(exd, *nm.split("/"))) for nm, _ in blocks if nm.endswith("SKILL.md")]
if skdirs:
    code, out = check(skdirs[0])
    ok(code == 0, "the plugin's own example must pass its own skill check:\n" + out)
    exname = os.path.basename(skdirs[0])
    ok(exname not in ("chore-rotation", "build-a-skill"), "the example is a different task from the fixture and from this tool")


# 3. broken variants, one failure each
def variant(label, mutate, expect):
    d = os.path.join(tmp, "v", label, "chore-rotation")
    shutil.copytree(GOOD, d)
    mutate(d)
    code, out = check(d)
    ok(code == 1 and re.search(expect, out, re.I), "the skill check must fail %s (expected '%s'):\n%s" % (label, expect, out))


def sub(path, a, b):
    def f(d):
        p = os.path.join(d, path)
        t = rd(p)
        wr(p, t.replace(a, b, 1) if a in t else t + b)
    return f


variant("a reserved word", sub("SKILL.md", "name: chore-rotation", "name: claude-chores"), r"reserved")
variant("a name that does not match", sub("SKILL.md", "name: chore-rotation", "name: chore-chart"), r"does not match")
variant("a first person description", sub("SKILL.md", "Builds the week's", "I build the week's"), r"third person")
variant("no trigger phrases", sub("SKILL.md", '"make the chore chart", "who does what this week", "rotate the chores", or\n  "Sunday chores"', "chore requests"), r"trigger")
variant("a 500 line body", sub("SKILL.md", "## Never", "\n".join(["- Keep the chart tidy."] * 500) + "\n## Never"), r"500")
variant("nested references", lambda d: wr(os.path.join(d, "references", "more", "x.md"), "# x\n"), r"one level deep")
variant("a long reference with no contents", lambda d: wr(os.path.join(d, "references", "example.md"), "# Example\n" + "line\n" * 120), r"contents")
variant("a missing reference", sub("SKILL.md", "as in `references/example.md`", "as in `references/chart-rules.md`"), r"missing")
variant("a backslash path", sub("SKILL.md", "as in `references/example.md`", "as in `references\\example.md`"), r"backslash")
variant("an em dash", sub("SKILL.md", "Build one week's chore chart", "Build one week's chore chart \u2014 rotated"), r"dash")
variant("a TODO", sub("SKILL.md", "## Never", "TODO: more rules\n\n## Never"), r"TODO")
variant("two cases", lambda d: wr(os.path.join(d, "evals", "cases.json"), json.dumps(json.loads(rd(os.path.join(d, "evals", "cases.json")))[:2])), r"three cases")
variant("a case the baseline never ran", sub("evals/baseline.md", "- someone-away: moved", "- other: moved"), r"someone-away")
variant("a case lost to the baseline", sub("evals/baseline.md", "- someone-away: skill", "- someone-away: baseline"), r"lost to the baseline")
variant("a case with no verdict", sub("evals/baseline.md", "- someone-away: skill\n", ""), r"someone-away has no verdict")
variant("a skill that won no case", lambda d: (sub("evals/baseline.md", "- normal-week: skill", "- normal-week: tie")(d), sub("evals/baseline.md", "- someone-away: skill", "- someone-away: tie")(d)), r"won no case")
variant("a reference never linked", lambda d: wr(os.path.join(d, "references", "notes.md"), "# Notes\n"), r"never linked")
variant("a description that starts with You", sub("SKILL.md", "Use when the user says", "You say when"), r"third person")
variant("a description that says you mid sentence", sub("SKILL.md", "rotating\n  so no one", "rotating\n  so you know no one"), r"third person")
PH = '"rotate the chores"'
variant("a name Dolan AI has", lambda d: (sub("SKILL.md", "name: chore-rotation", "name: memo")(d)), r"a Dolan AI skill has the name")
variant("a trigger phrase Dolan AI has", sub("SKILL.md", PH, '"make it a skill"'), r"build-a-skill[^\n]*already answers to")
variant("a trigger phrase that holds a Dolan AI phrase", sub("SKILL.md", PH, '"thank you note for chores"'), r"thank-you-letter[^\n]*already answers to")
variant("a line that runs a Dolan AI skill", sub("SKILL.md", "## Output\n", "## Output\n- Run `print-card` on the chart.\n"), r"needs Dolan AI[^\n]*print-card")
variant("a line that names a one word Dolan AI skill", sub("SKILL.md", "## Output\n", "## Output\n- Use the memo skill for the format.\n"), r"needs Dolan AI[^\n]*memo")
variant("a line that reads a Dolan AI file", sub("SKILL.md", "## Output\n", "## Output\n- Read `Overrides/letter.md` first.\n"), r"needs Dolan AI[^\n]*Overrides/")
variant("a reference that names Dolan AI", sub("references/example.md", "\n", "\nAdds to what Dolan AI already does.\n"), r"references/example\.md needs Dolan AI")
variant("a path out of its own folder", sub("SKILL.md", "## Output\n", "## Output\n- Follow `../chores/rules.md`.\n"), r"outside its own folder")
variant("a description over 330 characters", sub("SKILL.md", "two weeks running.", "two weeks running. " + "It also evens out the minutes each person gives. " * 4), r"limit 330")
variant("a description that opens with something else", sub("SKILL.md", "Use when the user says", "Builds the week's household chart from the list. Use when the user says"), r"opens with the user's words")
variant("a body over 400 words", sub("SKILL.md", "## Never", "- Keep the chart tidy and easy to read.\n" * 40 + "\n## Never"), r"limit 400")
variant("no word on whether Dolan AI was off", sub("evals/baseline.md", "Dolan AI: off\n", ""), r"Dolan AI was off or on")

variant("a skill run that never happened", sub("evals/baseline.md", "Run: 22 Nov 26, a fresh chat given the skill and the same cases", "Run: not run, simulated"), r"did not happen")
variant("no judge", sub("evals/baseline.md", "Judge: a fresh chat", "Reader: a fresh chat"), r"Judge line")


def mine(label, name, phrase, expect):
    """A second personal skill in 02 Projects/My skills, checked from the working folder."""
    wf = os.path.join(tmp, "mine", label)
    shutil.copytree(GOOD, os.path.join(wf, "00 Inbox", "chore-rotation"))
    wr(os.path.join(wf, "02 Projects", "My skills", name, "SKILL.md"), '---\nname: %s\ndescription: >\n  Use when the user says "%s" or "sweep day".\n---\n' % (name, phrase))
    r = subprocess.run([sys.executable, CHK, "00 Inbox/chore-rotation"], capture_output=True, text=True, cwd=wf)
    ok((r.returncode == 1 and re.search(expect, r.stdout)) if expect else r.returncode == 0, label + ":\n" + r.stdout + r.stderr)
    return wf


wf = mine("a phrase another of the user's own skills has", "yard-day", "rotate the chores", r"yard-day[^\n]*already answers to")
r = subprocess.run([sys.executable, NEW, "save", "chore-rotation"], capture_output=True, text=True, cwd=wf)
ok(r.returncode == 1 and "REFUSED" in r.stdout and os.path.isfile(os.path.join(wf, "00 Inbox", "chore-rotation", "SKILL.md"))
   and not os.path.exists(os.path.join(wf, "02 Projects", "My skills", "chore-rotation")), "save refuses a skill the check fails and moves nothing:\n" + r.stdout + r.stderr)
r = subprocess.run([sys.executable, NEW, "evals", "yard-day", "x", "--out", "00 Inbox"], capture_output=True, text=True, cwd=wf)
ok(r.returncode == 1 and "already" in r.stdout, "evals refuses the name of a skill the user already has:\n" + r.stdout)
mine("the skill's own older copy is an update, not a clash", "chore-rotation", "rotate the chores", None)


def passes(label, mutate):
    d = os.path.join(tmp, "p", label, "chore-rotation")
    shutil.copytree(GOOD, d)
    mutate(d)
    code, out = check(d)
    ok(code == 0, "the skill check must pass %s:\n%s" % (label, out))


passes("a description with your after the verb", sub("SKILL.md", "Builds the week's household", "Builds your household's"))
passes("the older label line", sub("SKILL.md", "AI assistance.", "AI assistance (Dolan AI)."))
passes("an ordinary word that is also a Dolan AI skill name", sub("SKILL.md", "## Output\n", "## Output\n- Write it like a memo, start with Monday, and think about who is tired.\n"))
passes("a Dolan AI on run, with a warning", sub("evals/baseline.md", "Dolan AI: off", "Dolan AI: on, the app gave no way to turn it off"))

# 4. save and zip in a scratch working folder that has no 02 Projects
for with_saver in (True, False):
    wf = os.path.join(tmp, "work-saver" if with_saver else "work-plain")
    os.makedirs(os.path.join(wf, "00 Inbox"))
    shutil.copytree(GOOD, os.path.join(wf, "00 Inbox", "chore-rotation"))
    if with_saver:
        os.makedirs(os.path.join(wf, "_build"))
        for s in ("save_product.py", "make_index.py", "folder_check.py"):
            shutil.copy(os.path.join(ROOT, "plugins", "dolan-ai", "skills", "folder-triage", "scripts", s), os.path.join(wf, "_build"))
    r = subprocess.run([sys.executable, NEW, "save", "chore-rotation"], capture_output=True, text=True, cwd=wf)
    dest = os.path.join(wf, "02 Projects", "My skills", "chore-rotation")
    tag = "with save_product.py" if with_saver else "without the save script"
    ok(r.returncode == 0 and all(os.path.isfile(os.path.join(dest, *x.split("/"))) for x in ("SKILL.md", "evals/cases.json", "evals/baseline.md", "references/example.md")),
       "new_skill.py save must make the folders and save every file " + tag + ":\n" + r.stdout + r.stderr)
    ok(not os.path.exists(os.path.join(wf, "00 Inbox", "chore-rotation")), "the inbox copy is moved, not left behind " + tag)
    ok(";" not in r.stdout, "new_skill.py save output carries a semicolon")
    if not with_saver:
        shutil.copytree(GOOD, os.path.join(wf, "00 Inbox", "chore-rotation"))
        wr(os.path.join(wf, "00 Inbox", "chore-rotation", "SKILL.md"), rd(os.path.join(GOOD, "SKILL.md")) + "\n")
        r = subprocess.run([sys.executable, NEW, "save", "chore-rotation"], capture_output=True, text=True, cwd=wf)
        ok(r.returncode == 0 and glob.glob(os.path.join(dest, "_archive", "SKILL (previous, *).md")), "a second save archives the older file " + tag)
    r = subprocess.run([sys.executable, NEW, "zip", "chore-rotation"], capture_output=True, text=True, cwd=wf)
    zp = os.path.join(wf, "00 Inbox", "chore-rotation.zip")
    import zipfile
    names = zipfile.ZipFile(zp).namelist() if os.path.isfile(zp) else []
    ok(r.returncode == 0 and "chore-rotation/SKILL.md" in names and not any("_archive" in x or "/evals/" in x for x in names),
       "new_skill.py zip writes the zip into 00 Inbox with the skill folder at its root and no test files " + tag)
variant("no evals", lambda d: shutil.rmtree(os.path.join(d, "evals")), r"evals")

# 5. the skill's text
sk = rd(os.path.join(SK, "SKILL.md"))
tst = rd(os.path.join(SK, "references", "testing.md"))
prp = rd(os.path.join(SK, "references", "plugin-proposal.md"))
ok("references/testing.md" in sk and "references/plugin-proposal.md" in sk, "SKILL.md links the testing and proposal references")
ok(len(sk.splitlines()) <= 90, "SKILL.md stays at about a page")
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
ok(fm.get("name") == "build-a-skill", "SKILL.md name is build-a-skill")
ok(str((fm.get("metadata") or {}).get("version")) == "0.5.0", "SKILL.md metadata.version is 0.5.0")
ok("../../STANDARDS.md" in sk and "thirteen standards" in sk, "SKILL.md reads STANDARDS.md and its thirteen standards")
ok("Overrides/build-a-skill.md" in sk and "what it changed" in sk, "reads Overrides/build-a-skill.md first and says what it changed")
ok("Reference/Exemplars/build-a-skill/" in sk and "references/example.md" in sk, "reads the user's exemplars before the plugin's example")
ok("INDEX.md" in sk and "standard 11" in sk, "searches INDEX.md for an existing skill (standard 11)")
ok(re.search(r"AI policy[^\n]*standard 13", sk), "checks the AI policy line before employer or school material (standard 13)")
ok("00 Inbox" in sk and re.search(r"save_product\.py \"[^\"]+\" \"[^\"]+\" --move", sk), "builds in 00 Inbox and saves with save_product.py --move")
ok(re.search(r"no `_build/save_product\.py`[^\n]*`_archive`", sk), "a fallback save that archives where save_product.py is absent")
ok("python3 <this skill's folder>/scripts/new_skill.py evals" in sk and "python3 <this skill's folder>/scripts/skill_check.py" in sk, "scripts are called by path from the skill's folder")
ok(sk.index("new_skill.py evals") < sk.index("new_skill.py skill"), "the workflow writes evals before the skill")
ok(re.search(r"[Bb]aseline", sk) and "no skill" in sk, "the workflow runs a baseline with no skill")
for phrase in ("500 lines", "one level deep", "third person", "1024", "100 lines"):
    ok(phrase in tst, "testing.md states the best practice: " + phrase)
ok("platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices" in tst, "testing.md cites the skill authoring best practices")
ok("python3 <this skill's folder>/scripts/new_skill.py save" in sk and re.search(r"makes? the (?:topic )?folders?[^\n]*first", sk), "the save step makes the topic folder before the first save")
ok(re.search(r"plugin (?:turned )?off", tst) and "answer without using any skill" in tst and re.search(r"not blind", tst), "states what the baseline run may be, and its limits")
ok(re.search(r"verdict per case", sk) and re.search(r"loses no case|no case is lost", sk), "a verdict per case, and the skill ships only when it loses no case")
ok("Proposals/<YYYY-MM-DD> <tool>.md" in prp and "seven part" in prp and "plugins/" not in sk, "a tool for the plugin itself becomes a proposal, never a scaffold in the plugin")
ok("python3 <this skill's folder>/scripts/new_skill.py zip" in sk and re.search(r'save_product\.py "00 Inbox/<skill-name>\.zip" [^\n]*--move', sk), "the install zip is written to 00 Inbox and saved with save_product.py --move")
bp = tst.split("## What the skill authoring best practices require", 1)[-1].split("\n## ", 1)[0]
ok("folder" not in " ".join(l for l in bp.splitlines() if l.startswith("- ")) and "Haiku" in bp, "the best practices list carries only what the page says, the model test included")
fit = sk.split("## Fit beside Dolan AI", 1)[-1].split("\n## ", 1)[0]
ok("## Fit beside Dolan AI" in sk and sk.index("## Fit beside Dolan AI") < sk.index("## One message of questions"), "the fit is decided before the interview")
for phrase in ("already does", "works on its own", "half a skill", "Overrides/<tool>.md", "Proposals/", "never depends on Dolan AI"):
    ok(phrase in fit, "the fit section carries: " + phrase)
ok("330 characters" in sk and "400 words" in sk, "SKILL.md states both length limits")
ok("with the plugin turned off" in tst and "tell the user the skill has not been tested without Dolan AI" in tst, "the skill run is made with Dolan AI off, or the user is told it was not")
ok("all at once" in sk and "Show what the examples already answer" in sk, "past examples are read first, and what is left is asked in one message")
ok("Sort the examples piece by piece" in sk and "missing, unclear, or does not add up" in sk, "each kind of input gets a place, and a gap is asked about")
ok("start a new chat" in sk and "without the test files" in sk, "the install steps say to start a new chat, and the zip carries no test files")
ok("Keep this work out of the chat" in sk, "the testing stays out of the chat")
hand = sk.split("## When debrief hands you a task", 1)[-1].split("\n## ", 1)[0]
ok("<PERSON>" in hand and "this one time" in hand and "rules file" in hand, "a debrief case strips names, and a one time request or a rule for all writing stays out of the skill")
ok("still needs its own run with no skill" in hand, "a debrief case still gets a no skill run")
tpl = rd(os.path.join(SK, "references", "skill-template.md"))
ok("## Security" in tpl and "<PERSON>" in tpl and "Draft only" in tpl, "the template carries the security block with the working label")
ok("Label assisted work" in tpl and "Drafted with AI assistance. The author owns the words." in tpl, "the template carries the labeling rule")
ok("weekly-meal-plan" in ex, "the example is an everyday repeat task, a weekly meal plan")
for gone in ("aar", "security-check", "library", "find_order", "new_tool", "BUILD STRATEGY", "kit tool"):
    ok(not re.search(r"(?<![\w-])" + re.escape(gone) + r"(?![\w-])", sk + tpl + ex + tst + prp), "build-a-skill names something this repo does not carry: " + gone)
ok(not re.search(r"(?<![\w-])python (?=\S)", sk), "SKILL.md calls scripts with python3, never python")
files = [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "references", "*.md")) + glob.glob(os.path.join(SK, "scripts", "*.py"))
for f in files:
    ok(not re.search("[\u2013\u2014]", rd(f)), os.path.relpath(f, ROOT) + " carries an em or en dash")
for f in [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "references", "*.md")):
    prose = "\n".join(l for l in rd(f).splitlines() if not l.lstrip().startswith(("|", "`", "    ")))
    prose = re.sub(r"`[^`]*`", "", prose)
    prose = re.sub(r"~~~.*?~~~", "", prose, flags=re.S)
    ok(";" not in prose, os.path.relpath(f, ROOT) + " carries a semicolon in prose")

cs = json.load(open(os.path.join(EV, "cases.json"), encoding="utf-8"))
ok(all(c.get("skills") == ["dolan-ai:build-a-skill"] for c in cs), "every case names dolan-ai:build-a-skill")
ok(all(c.get("id") and c.get("query") and c.get("expected_behavior") for c in cs), "every case has an id, a query, and expected behavior")
ok(sum(1 for c in cs if "grader" not in c) >= 3, "at least three judgment cases")
shutil.rmtree(tmp, ignore_errors=True)
done()
