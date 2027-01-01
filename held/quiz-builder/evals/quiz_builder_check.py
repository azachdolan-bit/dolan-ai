#!/usr/bin/env python3
"""quiz-builder harness. Builds a stand in template with the official layout's features (instruction
rows, merged cells, header on row 8, time dropdown) because Kahoot's own file is not redistributed,
then checks: refusal without a template, a clean build and read back of the example, every planted
rule failure in a bad spec, numeric ordering, placement, the cue checks on a recorded deck, the host
key, and the skill's own wiring.
Usage: python3 evals/quiz_builder_check.py      Exit 0 = all pass."""
import copy, json, os, re, subprocess, sys, tempfile

import yaml
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, "evals", "quiz-builder")
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "quiz-builder")
SC = os.path.join(SK, "scripts")
SRC = os.path.join(H, "inputs", "tire-care.txt")
DECK = os.path.join(H, "inputs", "test-deck-composting.txt")
fails, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def run(*a):
    if not os.path.exists(a[0]):
        return 9, os.path.basename(a[0]) + " missing"
    r = subprocess.run([sys.executable] + list(a), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


try:
    sys.path.insert(0, SC)
    import quiz_lib as Q
except Exception as e:
    print("QUIZ BUILDER CHECK: quiz_lib not importable (%s)" % e)
    sys.exit(1)

tmp = tempfile.mkdtemp()
tpl = os.path.join(tmp, "StandInTemplate.xlsx")
wb = Workbook(); ws = wb.active
ws["B2"] = "Quiz template (stand in for tests)"; ws["B3"] = "instructions"; ws.merge_cells("B3:H3")
ws.append([]); ws.append([]); ws.append([]); ws.append([])
hdr = ["", "Question - max 120 characters", "Answer 1", "Answer 2", "Answer 3", "Answer 4", "Time limit (sec)", "Correct answer(s)"]
for c, v in enumerate(hdr, 1):
    ws.cell(8, c).value = v
ws.cell(9, 1).value = 1; ws.cell(9, 2).value = "Example question"; ws.cell(9, 3).value = "A"; ws.cell(9, 4).value = "B"; ws.cell(9, 7).value = 60; ws.cell(9, 8).value = "1,2"
for r in range(10, 30):
    ws.cell(r, 1).value = r - 8
dv = DataValidation(type="list", formula1='"5,10,20,30,60,120"'); dv.add("G9"); ws.add_data_validation(dv)
wb.save(tpl)

good = os.path.join(SK, "references", "example-spec.json")
BK = os.path.join(SC, "build_kahoot.py")
out = os.path.join(tmp, "out")

# 1. no template, no build
code, o = run(BK, good, "--out", out)
ok(code == 1 and "NOT BUILT: no template" in o, "must refuse without a template")

# 2. the example builds clean and reads back
code, o = run(BK, good, "--template", tpl, "--out", out, "--source", SRC, "--report", os.path.join(out, "gates.md"))
ok(code == 0 and "RESULT: CLEAN" in o, "example should build clean:\n" + o)
ok(o.count("READ BACK") == 2 and "FAIL" not in o, "both decks should read back clean")
ok(os.path.exists(os.path.join(out, "gates.md")), "gate report not written")
f1 = os.path.join(out, "Bike tires 1, pressure and valves.xlsx")
ok(os.path.exists(f1), "deck 1 file not written under its deck name")
if os.path.exists(f1):
    w = load_workbook(f1).active
    ok(w["B3"].value == "instructions" and any(str(r) == "B3:H3" for r in w.merged_cells.ranges), "template rows or merges lost")
    ok(any(str(d.sqref) == "G9:G16" for d in w.data_validations.dataValidation), "time dropdown not extended to every question")
    ok(w.cell(9, 2).value != "Example question", "example row not overwritten")
    ok(w.cell(9, 8).value in ("1", "2", "3", "4"), "slot not written as a string number")
    rows = [[w.cell(r, c).value for c in range(2, 9)] for r in range(9, 17)]
    num = [r for r in rows if str(r[0]).startswith("Mountain bike tires")]
    ok(num and num[0][1:5] == ["25", "35", "80", "100"] and num[0][6] == "2", "numeric options should be ascending with the slot following the value")

# 3. placement
s = Q.place(Q.load(good))
for d in s["decks"]:
    seq = [q["a"] for q in d["questions"]]
    ok(all(seq[i] != seq[i - 1] for i in range(1, len(seq))), "adjacent slots repeat in " + d["name"])
    ok(all(q["o"][q["a"]] == q["_intended"] for q in d["questions"]), "placement moved an answer in " + d["name"])

# 4. a bad spec fails every planted rule and writes nothing
bad = copy.deepcopy(Q.load(good))
qs = bad["decks"][0]["questions"]
qs[0]["q"] = "x" * 130
qs[1]["o"][3] = "All of the above"
qs[2]["q"] = "Which of these is not a sign of low tire pressure?"
qs[4]["o"][2] = ""
qs[5]["o"][0] = "When the moon is full"; qs[5]["a"] = 0; qs[5].pop("src", None)
qs[6]["time"] = 45
qs[7]["q"] = qs[3]["q"]
long_deck = {"name": "Length cue", "questions": []}
for i in range(10):
    long_deck["questions"].append({"q": "Length cue question %d about a sidewall bulge?" % i,
                                   "o": ["A tire that bulges at the sidewall must be replaced before the next ride", "Patch it", "Lower it", "Ride on"],
                                   "a": 0, "e": "x", "d": "medium", "src": "must be replaced before the next ride"})
bad["decks"].append(long_deck)
bp = os.path.join(tmp, "bad.json"); json.dump(bad, open(bp, "w"))
code, o = run(BK, bp, "--template", tpl, "--out", os.path.join(tmp, "bad"), "--source", SRC)
ok(code == 1 and "NOT BUILT" in o, "bad spec must not build")
for needle, why in (("characters, limit 120", "long question"), ("of the above", "all of the above"), ("negative stem", "lower case not"),
                    ("an option is empty", "empty option"), ("not found in the source", "untraceable answer"), ("time 45", "time not in template"),
                    ("duplicate", "duplicate question"), ("longest option", "length cue")):
    ok(needle in o, "bad spec should fail on " + why)
ok(not os.path.exists(os.path.join(tmp, "bad")) or not os.listdir(os.path.join(tmp, "bad")), "nothing may be written when rules fail")
ok(";" not in o, "user facing output carries no semicolon")

# 5. answer order patterns and cue warnings
stair = {"decks": [{"name": "Stair", "questions": [
    {"q": "Stair question %d?" % i, "o": ["red %d" % i, "green %d" % i, "blue %d" % i, "gold %d" % i], "a": i % 4, "e": "x", "d": "medium"} for i in range(6)]}]}
f, w = Q.check(stair)
ok(any("next tile" in x or "cycle" in x for x in f), "a 1,2,3,4 answer staircase should fail")
cue = {"decks": [{"name": "Cue", "questions": [
    {"q": "In a valve first check, what is the main focus?", "o": ["The valve first", "The spokes", "The chain", "The saddle"], "a": 0, "e": "x", "d": "easy"}]}]}
f, w = Q.check(cue)
ok(any("repeats a stem word" in x for x in w), "a stem that gives away the answer should warn")
long_q = {"q": "x" * 110, "o": ["y" * 60, "z" * 60, "w" * 20], "a": 0, "d": "easy"}
ok(Q.time_for(long_q) == 30, "a long question should get at least 30 seconds")


def parse_deck(path):
    qs, cur = [], None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^(\d+)\. (.+)$", line.rstrip())
        if m:
            cur = {"q": m.group(2), "o": [], "e": "x", "d": "medium"}; qs.append(cur); continue
        m = re.match(r"^\s+\d+\. (.+)$", line.rstrip())
        if m and cur is not None:
            cur["o"].append(m.group(1)); continue
        m = re.match(r"^\s+Marked correct: (\d)$", line.rstrip())
        if m and cur is not None:
            cur["a"] = int(m.group(1)) - 1
    return {"decks": [{"name": "Recorded deck", "questions": qs}]}


rec = parse_deck(DECK)
ok(len(rec["decks"][0]["questions"]) == 12, "recorded deck should parse to twelve questions")
f, w = Q.check(rec)
ok(any("next tile" in x for x in f), "the recorded deck's stepping run (Q5 to Q8) should fail")
ok(any("Q3" in x and "repeats a stem word" in x for x in w), "the recorded deck's Q3 stem giveaway should warn")
ok(any("Q8" in x and "already appeared on screen in Q5" in x for x in w), "the recorded deck's Q8 answer shown in Q5 should warn")

# 5a. recall questions from a study-guide spec are refused with a rule message, not a traceback
srctxt = open(SRC, encoding="utf-8").read()
rc = copy.deepcopy(Q.load(good))
rc["decks"][1]["questions"].append({"type": "recall", "q": "Name the two common valve types.", "answer": "Schrader and Presta", "e": "x", "d": "easy"})
rp = os.path.join(tmp, "recall.json"); json.dump(rc, open(rp, "w"))
code, o = run(BK, rp, "--template", tpl, "--out", os.path.join(tmp, "recall"), "--source", SRC)
ok(code == 1 and "recall question" in o and "Traceback" not in o, "a recall question must fail with a rule message:\n" + o[-400:])
code, o = run(os.path.join(SC, "build_host_key.py"), rp, os.path.join(tmp, "rkey.docx"))
ok(code == 1 and "recall question" in o and "Traceback" not in o, "the host key must refuse a recall question with a rule message")

# 5b. the source check: whole words, and the answer's words inside its src
def one(q):
    return {"decks": [{"name": "Trace", "questions": [dict({"e": "x", "d": "medium"}, **q)]}]}
f, w = Q.check(one({"q": "How many psi?", "o": ["8", "30", "50"], "a": 0}), [srctxt])
ok(any("not found in the source" in x or "numeric answer with no 'src'" in x for x in f), "'8' must not be found inside '80'")
f, w = Q.check(one({"q": "Which page covers valves?", "o": ["2", "6", "9"], "a": 0}), [srctxt])
ok(any("numeric answer with no 'src'" in x for x in f), "a bare numeric answer must carry src, so 'page 2' cannot prove it")
f, w = Q.check(one({"q": "Road tires usually run up to how many psi?", "o": ["8", "30", "50"], "a": 0, "src": "between 80 and 100 psi"}), [srctxt])
ok(any("words are not all in its 'src'" in x for x in f), "an answer whose words are not in its src must fail")
f, w = Q.check(one({"q": "What lifts the bead?", "o": ["A screwdriver", "Two tire levers", "Pliers"], "a": 0, "src": "use two tire levers"}), [srctxt])
ok(any("words are not all in its 'src'" in x for x in f), "a wrong answer with a true src must fail")
ok(Q.found("by hand", Q.norm(srctxt)) and not Q.found("8", Q.norm(srctxt)), "found() matches whole words only")

# 5c. a short numeric answer inside an earlier question's options is a giveaway
gv = {"decks": [{"name": "Giveaway", "questions": [
    {"q": "Usual road tire range?", "o": ["80 to 100 psi", "25 to 35 psi", "40 to 60 psi"], "a": 0, "e": "x", "d": "medium"},
    {"q": "Mountain tires run up to how many psi?", "o": ["25", "35", "80"], "a": 1, "e": "x", "d": "medium"}]}]}
f, w = Q.check(gv)
ok(any("Q2" in x and "already appeared on screen in Q1" in x for x in w), "a numeric answer shown in an earlier question's options should warn")
f, w = Q.check(Q.place(Q.load(good)), [srctxt])
ok(not f and not any("already appeared on screen" in x for x in w), "the shipped example must pass rule 8a: %s" % (f + w))

# 6. host key, plain and labeled
code, o = run(os.path.join(SC, "build_host_key.py"), good, os.path.join(tmp, "key.docx"))
ok(code == 0 and os.path.exists(os.path.join(tmp, "key.docx")), "host key should build")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
from docx import Document
if os.path.exists(os.path.join(tmp, "key.docx")):
    kd = Document(os.path.join(tmp, "key.docx"))
    ok(LABEL not in kd.sections[0].footer.paragraphs[0].text, "an unlabeled key carries no label")
code, o = run(os.path.join(SC, "build_host_key.py"), good, os.path.join(tmp, "lkey.docx"), "--label")
ok(code == 0 and os.path.exists(os.path.join(tmp, "lkey.docx")), "labeled host key should build")
if os.path.exists(os.path.join(tmp, "lkey.docx")):
    kd = Document(os.path.join(tmp, "lkey.docx"))
    ok(all(LABEL in s.footer.paragraphs[0].text for s in kd.sections) and kd.core_properties.comments == LABEL,
       "--label writes the line in the footer and the document properties")

# 7. the skill's wiring
sk = os.path.join(SK, "SKILL.md")
t = open(sk, encoding="utf-8").read() if os.path.exists(sk) else ""
fm = yaml.safe_load(t.split("---")[1]) if t.startswith("---") else {}
ok(fm.get("name") == "quiz-builder" and str(fm.get("metadata", {}).get("version")) == "0.2.0", "frontmatter name or version 0.2.0")
ok("## Standards" in t and "../../STANDARDS.md" in t and "thirteen standards" in t, "house Standards paragraph missing")
ok("never build the layout yourself" in t.lower(), "the skill must refuse to build Kahoot's layout itself")
ok("03 Study/" in t, "suggests 03 Study/<topic>/ for coursework")
ok("00 Inbox" in t and "save_product.py" in t and "--move" in t, "save step builds in 00 Inbox and moves with save_product.py (standard 1)")
ok("INDEX.md" in t and "standard 11" in t, "searches INDEX.md for an existing version first (standard 11)")
ok("AI policy" in t and "standard 13" in t, "checks the AI policy line before school or employer material (standard 13)")
ok(not re.search(r"python3? scripts/", t) and "<skill>/scripts/" in t, "script calls are written as a path from the skill's folder")
ok(not re.search(r"\bpython (?!3)", t) and not re.search(r"`python ", t), "every script call uses python3")
ok("Reference/Exemplars/quiz-builder/" in t and t.index("Reference/Exemplars/quiz-builder/") < t.index("example-spec.json"), "reads the user's exemplars before the plugin's example")
ok("--label" in t and "Label assisted work" in t and "ask once" in t, "labeling: --label on yes, tell the user to label hosted decks, ask once")
ok("multiple choice questions" in t and "recall" in t, "copies only multiple choice questions from a study-guide spec")
ok(re.search(r"the decks, the spec, the gate report, and the host key together in that one folder", t), "step 6 saves the whole set together in one topic folder")
rd = open(os.path.join(H, "README.md"), encoding="utf-8").read() if os.path.exists(os.path.join(H, "README.md")) else ""
ok("PyYAML" in rd and "python3 evals/quiz_builder_check.py" in rd, "README names python3 and PyYAML")
cases = json.load(open(os.path.join(H, "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "cases.json")) else []
ok(all(c.get("skills") == ["dolan-ai:quiz-builder"] and c.get("id") and c.get("query") and "files" in c and c.get("expected_behavior") for c in cases) and cases,
   "cases.json malformed")
ok(sum(1 for c in cases if not c.get("grader")) >= 3, "cases.json needs at least three judgment cases")

print("QUIZ BUILDER CHECK: %d items" % n)
for f in fails:
    print("  FAIL ", f)
print("-> %d of %d pass" % (n - len(fails), n))
sys.exit(1 if fails else 0)
