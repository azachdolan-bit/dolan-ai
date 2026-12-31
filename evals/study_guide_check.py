#!/usr/bin/env python3
"""study-guide harness: the fictional example passes all three gates and builds both products, a seeded bad
spec fails each gate for the reason planted, the engine carries no leak term, and the chat exam never shows
an answer before it is locked, never repeats a question, keeps its tracker across processes, reports an
exhausted bank, and ranks sections by misses.
Usage: python3 evals/study_guide_check.py      Exit 0 = all pass."""
import copy, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "study-guide")
SC = os.path.join(SK, "scripts")
EX = os.path.join(SC, "exam.py")
sys.path.insert(0, SC)
import study_lib as L

fails, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def run(*a):
    r = subprocess.run([sys.executable] + list(a), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


good = os.path.join(SK, "references", "example-spec.json")
src = os.path.join(SK, "references", "example-source.txt")
bad = os.path.join(ROOT, "evals", "study-guide", "bad-spec.json")

# ---------------------------------------------------------------- gates
code, out = run(os.path.join(SC, "gates.py"), good, src)
ok(code == 0, "example spec should pass all gates:\n" + out)
code, out = run(os.path.join(SC, "gates.py"), bad, src)
ok(code == 1, "bad spec should fail")
ok("GATE 1 coverage" in out and "FAIL" in out.split("GATE 2")[0], "bad spec: coverage should fail on the dropped sentence")
ok(re.search(r"GATE 2 traceability: [1-9]", out) is not None, "bad spec: traceability should flag the invented answer")
ok("difficulty must be" in out, "bad spec: missing difficulty should fail")
ok("an option is empty" in out, "bad spec: empty option should fail")
ok("dash" in out, "bad spec: dash should fail")

# ---------------------------------------------------------------- builders
tmp = tempfile.mkdtemp()
h, d = os.path.join(tmp, "w.html"), os.path.join(tmp, "g.docx")
code, out = run(os.path.join(SC, "build_walkthrough.py"), good, h)
ok(code == 0 and os.path.exists(h), "walkthrough should build: " + out)
if os.path.exists(h):
    t = open(h, encoding="utf-8").read()
    ok("{{" not in t, "walkthrough has an unfilled placeholder")
    ok("const SECTIONS" in t and "renderMap" in t, "walkthrough missing engine parts")
    ok(not re.search("[–—]", t), "walkthrough carries a dash")
code, out = run(os.path.join(SC, "build_guide.py"), good, d)
ok(code == 0 and os.path.exists(d), "guide should build: " + out)
gs = json.load(open(good, encoding="utf-8"))
gs["mode"] = "guide"
gs["quiz"] = [copy.deepcopy(q) for sec in gs["sections"][1:4] for q in sec["quiz"]]
mc_only = copy.deepcopy(gs)
for sec in mc_only["sections"]:
    sec["quiz"] = []
mp = os.path.join(tmp, "mc_only.json")
json.dump(mc_only, open(mp, "w", encoding="utf-8"))
code, out = run(os.path.join(SC, "gates.py"), mp, src)
ok(code == 1 and "free recall" in out, "a guide quiz with no free recall should fail")
for q in gs["quiz"][:3]:
    ans = q["o"][q["a"]]
    for k in ("o", "a"):
        q.pop(k)
    q.update({"type": "recall", "answer": ans})
for sec in gs["sections"]:
    sec["quiz"] = []
gs["scenarios"] = [{"title": "The wet spring", "situation": "After a week of rain the pile smells of rotten eggs. What is wrong, and what do you do?",
                    "key": "The pile is too wet and short of air. Turn it and add dry leaves."}]
gp = os.path.join(tmp, "guide.json")
json.dump(gs, open(gp, "w", encoding="utf-8"))
code, out = run(os.path.join(SC, "gates.py"), gp, src)
ok(code == 0, "guide mode spec should pass the gates:\n" + out)
gd = os.path.join(tmp, "guide.docx")
code, out = run(os.path.join(SC, "build_guide.py"), gp, gd)
ok(code == 0 and "quiz 10 scenarios 1" in out, "guide mode should build quiz and scenario: " + out)
if os.path.exists(gd):
    from docx import Document
    txt = [p.text for p in Document(gd).paragraphs]
    ok("Quiz answer key" in txt and "Scenario answer key" in txt and "Skeleton" in txt, "guide missing a required part")
    ok(sum(1 for t in txt if t.startswith("____")) >= 9, "recall questions should print answer lines")
    ok(any("Where it is:" in t for t in txt), "answer key should say where each answer is taught")
    ok(txt.index("Practice quiz") < txt.index("Quiz answer key"), "answer key must follow the quiz")
code, out = run(os.path.join(SC, "build_walkthrough.py"), bad, h)
ok(code == 1, "walkthrough must refuse a spec that fails the quiz rules")
s = L.balance(L.load(good))
seq = [q["a"] for _, q in L.all_questions(s)]
ok(all(seq[i] != seq[i - 1] for i in range(1, len(seq))), "balance left adjacent repeats")
ok(all(q["o"][q["a"]] == q["_intended"] for _, q in L.all_questions(s)), "balance moved an answer")

# the public API another skill imports stays put
import inspect
ok(list(inspect.signature(L.norm).parameters) == ["s"], "study_lib.norm signature changed")
ok(list(inspect.signature(L._found).parameters) == ["ans", "body"], "study_lib._found signature changed")
ok(list(inspect.signature(L.pattern_fails).parameters) == ["seq"], "study_lib.pattern_fails signature changed")

# the engine carries no leak term
eng = open(os.path.join(SC, "engine_head.html"), encoding="utf-8").read() + open(os.path.join(SC, "engine_tail.html"), encoding="utf-8").read()
terms = [ln.strip() for ln in open(os.path.join(ROOT, "evals", "private", "leak_terms.txt"), encoding="utf-8") if ln.strip() and not ln.startswith("#")] if os.path.isfile(os.path.join(ROOT, "evals", "private", "leak_terms.txt")) else []  # private list, never committed
for term in terms:
    flags = 0 if term.isupper() else re.I
    ok(not re.search(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", eng, flags), "engine carries a leak term: " + term)

# ---------------------------------------------------------------- chat exam
ok(os.path.exists(EX), "scripts/exam.py is missing")
spec_b = L.balance(L.load(good))
key = {q["q"]: "ABCD"[q["a"]] for _, q in L.all_questions(spec_b)}
home = {q["q"]: sid for sid, q in L.all_questions(spec_b)}
expl = [q["e"] for _, q in L.all_questions(spec_b)] + [q["src"] for _, q in L.all_questions(spec_b) if q.get("src")]
bank = len(key)
wf = tempfile.mkdtemp()
os.makedirs(os.path.join(wf, "_build"))
open(os.path.join(wf, "_build", "save_product.py"), "w").write("# stand in for the working folder's save script\n")
ed = os.path.join(wf, "03 Study", "Compost")
os.makedirs(ed)
es = os.path.join(ed, "Compost.json")
shutil.copy(good, es)
tracker = os.path.join(ed, "_progress", "Compost - exam tracker.json")


def tr_load():
    try:
        return json.load(open(tracker, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def asked_q(out):
    """The question text in an ask output: the line before the blank line that precedes option A."""
    lines = out.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("A. "):
            body = [x for x in lines[:i] if x.strip() and not x.startswith("Question ") and not x.startswith("Still waiting")]
            return body[-1].strip() if body else ""
    return ""


def wrong(letter):
    return "ABCD"[("ABCD".index(letter) + 1) % 4]


code, out = run(EX, "ask", es)
q1 = asked_q(out)
ok(code == 0 and q1 in key, "exam ask should print a question from the spec: " + out)
ok(all(("\n%s. " % c) in "\n" + out for c in "ABCD"), "exam ask should print four lettered options")
ok(re.search(r"(?m)^Question 1 of %d$" % bank, out) is not None, "the question header should be only 'Question n of N': " + out)
ok(not any(e in out for e in expl), "exam ask leaks an explanation or source phrase before the answer is locked")
ok(not re.search(r"correct|answer is|why:|source line", out, re.I), "exam ask leaks the key before the answer is locked")
tr = tr_load()
ok(os.path.exists(tracker), "exam tracker should be kept as '<spec folder>/_progress/<set> - exam tracker.json'")
pend = tr.get("pending") or {}
ok(pend and not ({"a", "answer", "right", "key", "correct"} & set(pend)), "the pending question in the tracker must not hold the key")
code, out = run(EX, "ask", es)
ok(asked_q(out) == q1, "a second ask before the answer is locked should repeat the waiting question, not draw a new one")
code, out = run(EX, "answer", es, "E")
ok(code != 0 and tr_load().get("pending"), "an answer that is not A to D should be refused and the question kept waiting")
code, out = run(EX, "answer", es, key.get(q1, "A"))
ok(code == 0 and "CORRECT" in out, "a right answer should be graded correct: " + out)
ok("Section:" in out and "Source line:" in out, "the graded answer should name the section and the source line")
code, out = run(EX, "answer", es, wrong(key.get(q1, "A")))
hist = tr_load().get("history", [])
ok(code != 0 and "locked" in out.lower() and len(hist) == 1 and hist[0]["correct"], "a changed answer after locking should be refused and the first answer kept")

seen, plan = [q1], {"tend": "miss"}
missed_signs = None
for i in range(bank - 1):
    code, out = run(EX, "ask", es)
    q = asked_q(out)
    if i == 1:
        # the tracker survives a new process: the history read back from disk matches what was answered
        st = tr_load()
        ok(len(st.get("history", [])) == 2, "the tracker should hold every answer across processes")
        code2, out2 = run(EX, "status", es)
        ok(code2 == 0 and ("2 of %d" % bank) in out2, "exam status in a new process should report 2 of %d asked: %s" % (bank, out2))
    if q not in key:
        ok(False, "exam ask %d printed no question: %s" % (i + 2, out))
        break
    seen.append(q)
    miss = home[q] == "tend" or (home[q] == "signs" and missed_signs is None)
    if home[q] == "signs" and missed_signs is None:
        missed_signs = q
    run(EX, "answer", es, wrong(key[q]) if miss else key[q])
ok(len(seen) == bank and len(set(seen)) == bank, "every ask should draw a question never asked before (%d asked, %d distinct)" % (len(seen), len(set(seen))))
code, out = run(EX, "ask", es)
ok(code == 3 and "exhausted" in out.lower() and "reset" in out.lower(), "an exhausted bank should be reported with the reset offer: " + out)
ok(re.search(r'python3 ".*exam\.py" reset "', out) is not None, "the reset offer should print the full exam.py command path: " + out)

code, out = run(EX, "report", es, "--end")
rp = os.path.join(wf, "00 Inbox", "Compost - weak areas.md")
ok(code == 0 and os.path.exists(rp), "the weak area report should be written to the working folder's 00 Inbox: " + out)
ok(not [f for f in os.listdir(ed) if not f.startswith("_") and f != "Compost.json"], "the exam writes nothing into the topic folder but its underscore folder")
ok("save_product.py" in out and "--move" in out, "the report output should give the save_product.py --move line")
_sl = [l for l in out.splitlines() if "save_product.py" in l]
ok(bool(_sl) and not re.search(r"[A-Za-z]:[\\/]|\s/(?:tmp|home|Users)", _sl[0].split("save_product.py", 1)[1]), "the save line passes the file and topic folder relative to the working folder: " + (_sl[0] if _sl else out))
rep = open(rp, encoding="utf-8").read() if os.path.exists(rp) else ""
ok(rep and rep.strip() in out or "Restudy first" in out, "the report should also print in chat")
restudy = rep.split("## Restudy first")[-1] if "## Restudy first" in rep else ""
ok("Tending the pile" in restudy and "Reading the pile" in restudy and restudy.index("Tending the pile") < restudy.index("Reading the pile"),
   "restudy order should rank the section with the most misses first")
ok("What goes in" not in restudy, "a section with no misses should not be on the restudy list")
missed = rep.split("## Missed questions")[-1].split("## Restudy first")[0] if "## Missed questions" in rep else ""
ok(sum(1 for q in key if q in missed) == 5, "the report should list every missed question (5 planted)")
ok("## Accuracy by section" in rep and "What goes in" in rep.split("## Missed questions")[0], "the report should give accuracy by section")

code, out = run(EX, "reset", es)
ok(code == 0, "exam reset should start a new cycle: " + out)
code, out = run(EX, "ask", es)
q = asked_q(out)
ok(home.get(q) == "tend" or q == missed_signs, "after a reset a missed question should come first: " + q)
raw2 = L.load(good)
raw2["seed"] = int(raw2["seed"]) * 1000 + 2
spec_c2 = L.balance(raw2)
key2 = {x["q"]: "ABCD"[x["a"]] for _, x in L.all_questions(spec_c2)}
ok(any(key2[k] != key[k] for k in key), "a new cycle should reshuffle the options so a correct letter can move")
ok(not L.quiz_fails(spec_c2)[0], "the reshuffled cycle should still pass the balance and pattern rules")
code, out = run(EX, "answer", es, key2.get(q, "A"))
ok(code == 0 and "CORRECT" in out, "after a reset the cycle's own key should grade correct: " + out)
code, out = run(EX, "ask", es)
qs = asked_q(out)
code, out = run(EX, "skip", es)
last = (tr_load().get("history") or [{}])[-1]
ok(code == 0 and "SKIPPED" in out and "Section:" in out and "Source line:" in out and key2.get(qs, "?") in out.split("The answer is")[-1][:3],
   "skip should show the answer, its section, and its source line: " + out)
ok(last.get("q") == qs and last.get("correct") is False and last.get("locked") == "skipped", "skip should record the question as missed")
code, out = run(EX, "answer", es, "A")
ok(code != 0, "an answer after a skip should be refused")

ed2 = tempfile.mkdtemp()
es2 = os.path.join(ed2, "Compost.json")
r2 = tempfile.mkdtemp()
shutil.copy(good, es2)
got = []
for _ in range(6):
    code, out = run(EX, "ask", es2, "--section", "chapter 2")
    if code == 3:
        break
    q = asked_q(out)
    got.append(q)
    run(EX, "answer", es2, key.get(q, "A"))
ok(len(got) == 4 and all(home.get(q) == "tend" for q in got), "a section filter should draw only that section's questions: %s" % got)
ok(code == 3 and "exhausted" in out.lower(), "a section's bank should report exhaustion: " + out)
code, out = run(EX, "report", es2, "--root", r2)
ok(code == 0 and os.path.exists(os.path.join(r2, "00 Inbox", "Compost - weak areas.md")), "report --root should write to that folder's 00 Inbox: " + out)

# whole word section match, and a final check question counts under the section that teaches it
ed3 = tempfile.mkdtemp()
es3 = os.path.join(ed3, "Compost.json")
v = json.load(open(good, encoding="utf-8"))
next(s for s in v["sections"] if s["id"] == "signs")["eyebrow"] = "Chapter 10"
json.dump(v, open(es3, "w", encoding="utf-8"))
final_qs = {x["q"] for x in next(s for s in v["sections"] if s["id"] == "final")["quiz"]}
for words, want in (("chapter 1", 3), ("chapter 10", 5)):
    got = []
    for _ in range(8):
        code, out = run(EX, "ask", es3, "--section", words)
        if code != 0:
            break
        got.append(asked_q(out))
        run(EX, "answer", es3, "A")
    homes = {home.get(x) for x in got}
    if words == "chapter 1":
        ok(len(got) == want and homes == {"what"}, "'chapter 1' should not match chapter 10: %s" % got)
    else:
        ok(len(got) == want and final_qs <= set(got), "final check questions should count under the section that teaches them: %s" % got)

# report fallback with no _build and no --root: work/03 Study/Compost writes to work/00 Inbox
work = os.path.join(tempfile.mkdtemp(), "work")
ed4 = os.path.join(work, "03 Study", "Compost")
os.makedirs(ed4)
es4 = os.path.join(ed4, "Compost.json")
shutil.copy(good, es4)
code, out = run(EX, "report", es4, "--label")
rp4 = os.path.join(work, "00 Inbox", "Compost - weak areas.md")
ok(code == 0 and os.path.exists(rp4), "with no _build the report should land in work/00 Inbox: " + out)
ok("_archive" in out and "plain name" in out, "with no save_product.py the plain save instruction should print: " + out)
ok(os.path.exists(rp4) and open(rp4, encoding="utf-8").read().startswith(L.LABEL), "report --label should carry the AI assistance line at the top")
ok(L.LABEL not in rep, "a report without --label should carry no label")

# labeled builds
lh, ld = os.path.join(tmp, "label.html"), os.path.join(tmp, "label.docx")
code, out = run(os.path.join(SC, "build_walkthrough.py"), good, lh, "--label")
lt = open(lh, encoding="utf-8").read() if os.path.exists(lh) else ""
ok(code == 0 and ('<meta name="ai-assistance" content="%s">' % L.LABEL) in lt and "<footer" in lt and lt.count(L.LABEL) >= 2,
   "a labeled walkthrough should carry the line in a meta tag and the footer: " + out)
ok(L.LABEL not in open(h, encoding="utf-8").read(), "an unlabeled walkthrough should carry no label")
code, out = run(os.path.join(SC, "build_guide.py"), good, ld, "--label")
if os.path.exists(ld):
    from docx import Document
    dd = Document(ld)
    ok(dd.sections[0].footer.paragraphs[0].text == L.LABEL and dd.core_properties.comments == L.LABEL,
       "a labeled guide should carry the line in the footer and the document properties")
    ok(Document(d).core_properties.comments != L.LABEL, "an unlabeled guide should carry no label")
else:
    ok(False, "the labeled guide did not build: " + out)
if os.path.exists(gd):
    ok(any("Spacing the practice" in x for x in [p.text for p in Document(gd).paragraphs]), "the how to use paragraph should carry the spaced practice line")

code, out = run(EX, "ask", bad)
ok(code != 0 and "gates" in out.lower(), "exam should refuse a spec that fails the quiz gates")

print("STUDY GUIDE CHECK: %d items" % n)
for f in fails:
    print("  FAIL ", f)
print("-> %d of %d pass" % (n - len(fails), n))
sys.exit(1 if fails else 0)
