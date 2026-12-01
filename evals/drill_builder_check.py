#!/usr/bin/env python3
"""Deterministic evals for drill-builder: the drill file gate, the run log, and the skill's wiring.
Exit 0 = all pass. Written before the skill."""
import json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "drill-builder")
SC = os.path.join(SK, "scripts")
CHECK, LOG = os.path.join(SC, "drill_check.py"), os.path.join(SC, "drill_log.py")
IN = os.path.join(H, "drill-builder", "inputs")
SRC, GOOD = os.path.join(IN, "desk-policy.md"), os.path.join(IN, "good-drill.md")
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True)


T = tempfile.mkdtemp()
good = open(GOOD, encoding="utf-8").read()


def variant(name, fn):
    p = os.path.join(T, name + ".md")
    open(p, "w", encoding="utf-8").write(fn(good))
    return p


# 1. The gate
r = run(CHECK, GOOD, "--source", SRC)
res.append(("golden drill passes the gate", r.returncode == 0))
res.append(("gate reports key points, checklist lines, and levels", r.returncode == 0 and all(w in r.stdout for w in ("key points", "checklist", "levels"))))

bad = {
    "a section missing": lambda t: re.sub(r"## Debrief.*?(?=## Run log)", "", t, flags=re.S),
    "sections out of order": lambda t: t.replace("## The scene", "## Scene moved").replace("## Role player rules", "## The scene\n\nx\n\n## Role player rules"),
    "a checklist quote not in the source": lambda t: t.replace('"Listen to the patron\'s reason without interrupting."', '"Listen carefully and nod."'),
    "a checklist line with no locator": lambda t: t.replace("(Section 1, step 3): ", ": "),
    "a key point naming a check that does not exist": lambda t: t.replace("(checks C10)", "(checks C12)"),
    "a checklist line no key point names": lambda t: t.replace("(checks C6, C7)", "(checks C6)"),
    "six key points": lambda t: t.replace("4. Two raised voices", "5. Extra point. (checks C1)\n6. Another. (checks C2)\n4. Two raised voices"),
    "one key point": lambda t: re.sub(r"\n2\. Only three.*?\n4\. Two raised voices[^\n]*", "", t, flags=re.S),
    "two levels only": lambda t: re.sub(r"- Level 3:[^\n]*\n- Level 4:[^\n]*\n", "", t),
    "no stay in character rule": lambda t: t.replace("Stay in character as the patron", "Play the patron"),
    "coaching allowed during the scene": lambda t: t.replace("Never coach during the scene.", "Give tips as you go."),
    "turns too long for voice": lambda t: t.replace("under 30 words", "under 90 words"),
    "no turn length at all": lambda t: t.replace("- Keep each turn under 30 words so it works in voice mode.\n", ""),
    "debrief without quotes": lambda t: t.replace("with a quote of what the learner said, or \"not said\"", "briefly").replace("one line, with a quote", "one line"),
    "debrief with no next run line": lambda t: t.replace("5. For the next run:", "5. Afterward:").replace("For the next run", "Afterward"),
    "no run log table": lambda t: t.replace("| Run | Date | Level | Score | One change |\n|---|---|---|---|---|", "Keep notes."),
    "a real name": lambda t: t.replace("a patron, Robin, a made up role, at the desk", "a patron, Mrs. Alvarez, at the desk"),
    "a debrief with no filled run log line": lambda t: t.replace("| 2 | 03 Dec 26 | 2 | 6 of 8 | Ask for the card before you look up the fine. |\n", ""),
    "points to a file the chat will not have": lambda t: t.replace("Facts the role player may use, and no others:", "See the attached handout for the facts:"),
    "no hint word": lambda t: t.replace('Say "hint" when you freeze', 'Ask when you freeze'),
    "no voice debrief": lambda t: t.replace(" In voice mode, say items 1, 4, and 5 and offer the rest:", ":"),
    "an em dash": lambda t: t.replace("Handle a patron who questions a fine,", "Handle a patron — who questions a fine,"),
}
for name, fn in bad.items():
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn), "--source", SRC)
    res.append((f"gate fails: {name}", r.returncode == 1))
nf = os.path.join(T, "names.txt")
open(nf, "w").write("Jordan Okafor\n")
r = run(CHECK, variant("named", lambda t: t.replace("The patron is Robin, a made up role.", "The patron is Jordan Okafor.")), "--source", SRC, "--names", nf)
res.append(("gate fails on a name from the names file", r.returncode == 1 and "Jordan Okafor" in r.stdout))

# A made up role takes an invented first name. <PERSON> is for a real person the drill is about.
r = run(CHECK, GOOD, "--source", SRC)
res.append(("golden drill (a made up role with an invented first name) draws no <PERSON> warning", "made up role" not in r.stdout.lower() or "warn" not in r.stdout.lower()))
r = run(CHECK, variant("made_up_person", lambda t: t.replace("a patron, Robin, a made up role, at the desk", "a patron, <PERSON>, at the desk").replace("The patron is Robin, a made up role.", "The patron is <PERSON>.")), "--source", SRC)
res.append(("gate warns, without blocking, when a made up role is <PERSON>", r.returncode == 0 and "<PERSON>" in r.stdout and "invented first name" in r.stdout))
r = run(CHECK, variant("real_person", lambda t: t.replace("a patron, Robin, a made up role, at the desk", "<PERSON>, the real person this drill is about, at the desk").replace("The patron is Robin, a made up role.", "The patron is <PERSON>.")), "--source", SRC)
res.append(("<PERSON> marked as the real person the drill is about draws no warning", r.returncode == 0 and "invented first name" not in r.stdout))
ROW = r"^\|\s*\d+\s*\|\s*\d{2} \w{3} \d{2}\s*\|\s*\d+\s*\|\s*\d+ of \d+\s*\|[^|]*\w[^|]*\|\s*$"
for nm, fp in (("template", os.path.join(SK, "references", "drill-template.md")), ("example", os.path.join(SK, "references", "example-drill.md"))):
    t = open(fp, encoding="utf-8").read() if os.path.exists(fp) else ""
    deb = t.split("## Debrief", 1)[-1].split("## Run log", 1)[0]
    res.append((f"the {nm}'s debrief shows a filled run log line naming the level and the one change", re.search(ROW, deb, re.M) is not None))
    log = t.split("## Run log", 1)[-1].split("## Stop rule", 1)[0]
    res.append((f"the {nm}'s run log table itself starts empty, so the first run is Level 1", re.search(ROW, log, re.M) is None))
tp = open(os.path.join(SK, "references", "drill-template.md"), encoding="utf-8").read()
res.append(("the template's scene makes an invented first name the default for a made up role", re.search(r"(?i)made up role (takes|gets) an invented first name", tp) is not None))
res.append(("the example drill names its made up role with an invented first name, not <PERSON>", "<PERSON>" not in open(os.path.join(SK, "references", "example-drill.md"), encoding="utf-8").read()))

# 2. The run log
d = variant("logged", lambda t: t)
r = run(LOG, "next", d)
res.append(("empty log: the next run is Level 1", r.returncode == 0 and "Level 1" in r.stdout))
r = run(LOG, "log", d, "--score", "9/10", "--change", "Read the due date aloud", "--date", "2026-12-01")
res.append(("log appends a row", r.returncode == 0 and "| 1 | 01 Dec 26 | 1 | 9 of 10 | Read the due date aloud |" in open(d, encoding="utf-8").read()))
res.append(("80 percent or more: up one level", "Level 2" in run(LOG, "next", d).stdout))
run(LOG, "log", d, "--score", "4/6", "--change", "Offer the form", "--date", "2026-12-02")
res.append(("50 to 79 percent: same level", "Level 2" in run(LOG, "next", d).stdout))
run(LOG, "log", d, "--score", "2/8", "--change", "Slow down", "--date", "2026-12-03")
res.append(("under 50 percent: down one level", "Level 1" in run(LOG, "next", d).stdout))
for _ in range(6):
    run(LOG, "log", d, "--score", "10/10", "--change", "none", "--date", "2026-12-04")
res.append(("never past the top level", "Level 4" in run(LOG, "next", d).stdout))
r = run(LOG, "log", d, "--score", "11/10", "--change", "x")
res.append(("a score over its total is refused", r.returncode != 0))
r = run(LOG, "log", d, "--score", "3/4", "--change", "Said — twice")
res.append(("a change with a dash is refused", r.returncode != 0))
lt = open(d, encoding="utf-8").read()
res.append(("the drill still passes the gate after logging", run(CHECK, d, "--source", SRC).returncode == 0))

# 3. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: drill-builder\n")))
res.append(("reads the standards", "../../STANDARDS.md" in txt))
res.append(("reads the override and exemplars first", "Overrides/drill-builder.md" in txt and "Reference/Exemplars/drill-builder/" in txt))
res.append(("searches INDEX.md first", "INDEX.md" in txt))
res.append(("AI policy line before school or employer material", "AI policy" in txt))
res.append(("saves through save_product.py from 00 Inbox", "save_product.py" in txt and "00 Inbox" in txt and "--move" in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("Ericsson", "Taylor", "PEARLS"))))
res.append(("the checklist comes from the user's source, never general knowledge", re.search(r"(?i)general knowledge", txt) is not None))
res.append(("names go in as <PERSON>", "<PERSON>" in txt))
res.append(("a made up role takes an invented first name by default, <PERSON> only for a real person", re.search(r"(?i)made up role takes an invented first name", txt) is not None and re.search(r"(?i)<PERSON>.{0,40}only for a real person|only for a real person.{0,60}<PERSON>", txt) is not None))
res.append(("blind test run before delivery", "fresh chat" in txt.lower() or "fresh agent" in txt.lower()))
res.append(("script calls are paths from the skill's folder", "<this skill's folder>/scripts/" in txt))
res.append(("no em or en dashes", "—" not in txt and "–" not in txt))
prose = "\n".join(l for l in re.sub(r"```.*?```", "", txt, flags=re.S).splitlines() if not l.startswith(("|", "    ")))
res.append(("no semicolons in prose", ";" not in re.sub(r"`[^`]*`", "", prose)))
tpl = os.path.join(SK, "references", "drill-template.md")
res.append(("the template ships", os.path.exists(tpl)))
ex = os.path.join(SK, "references", "example-drill.md")
exs = open(ex, encoding="utf-8").read() if os.path.exists(ex) else ""
res.append(("the example ships and is not about the library desk", exs and "library" not in exs.lower()))
cases = json.load(open(os.path.join(H, "drill-builder", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "drill-builder", "cases.json")) else []
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:drill-builder"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
