#!/usr/bin/env python3
"""Deterministic evals for memorize: the inventory gate, the chat drill, the tracker and its spacing, the weak
item report, the flashcard export, and the skill's wiring. Exit 0 = all pass. Written before the skill."""
import copy, csv, datetime, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "memorize")
SC = os.path.join(SK, "scripts")
CHECK, DRILL = os.path.join(SC, "inventory_check.py"), os.path.join(SC, "drill.py")
IN = os.path.join(H, "memorize", "inputs")
SRC, INV = os.path.join(IN, "source.md"), os.path.join(IN, "inventory.json")
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True)


T = tempfile.mkdtemp()
golden = json.load(open(INV, encoding="utf-8"))


def variant(fn, name):
    d = copy.deepcopy(golden)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"))
    return p


def item(d, i):
    return next(x for x in d["items"] if x["id"] == i)


# 1. The inventory gate
r = run(CHECK, INV, "--source", SRC)
res.append(("golden inventory passes the gate", r.returncode == 0))
res.append(("gate reports the count by kind", r.returncode == 0 and all(k in r.stdout for k in ("acronym", "list", "sequence", "distinction", "numbers", "statement"))))

bad = {
    "source line not in the source": lambda d: item(d, "N4").update(source_line="Turn the pile every 10 days."),
    "answer not in its source line": lambda d: item(d, "N2").update(answer="$40"),
    "list split missing a position": lambda d: d.update(items=[x for x in d["items"] if x["id"] != "L1.3"]),
    "split child answer not in the parent list": lambda d: item(d, "S1.2").update(answer="dig the soil"),
    "sequence positions not 1 to n": lambda d: item(d, "S1.5").update(position=7),
    "list with no split at all": lambda d: d.update(items=[x for x in d["items"] if x.get("parent") != "A1"]),
    "unknown kind": lambda d: item(d, "D1").update(kind="fact"),
    "number with no unit": lambda d: item(d, "N4").update(answer="14"),
    "distinction with no pair": lambda d: item(d, "D1").pop("pair"),
    "duplicate id": lambda d: d["items"].append(copy.deepcopy(item(d, "N1"))),
    "missing locator": lambda d: item(d, "N3").update(locator=""),
    "answer printed in its own cue": lambda d: item(d, "N2").update(cue="Plot fee per season ($35)?"),
    "statement cue that is neither a blank nor a question": lambda d: item(d, "T1").update(cue="Compost bin rule."),
    "statement cue and answer do not rebuild the source line": lambda d: item(d, "T1").update(cue="Always put ___ in the compost bins."),
}
for name, fn in bad.items():
    r = run(CHECK, variant(fn, re.sub(r"\W+", "_", name)), "--source", SRC)
    res.append((f"gate fails: {name}", r.returncode == 1))

# A source item the inventory skipped: the gate lists every number in the source that no item carries.
r = run(CHECK, variant(lambda d: d.update(items=[x for x in d["items"] if x["id"] != "N5"]), "missing_n5"), "--source", SRC)
res.append(("gate names a source number no item carries", r.returncode == 1 and "140" in r.stdout))


# An answer that drops the qualifier its source line puts right before it warns, without blocking.
qsrc = os.path.join(T, "qsource.md")
open(qsrc, "w", encoding="utf-8").write("# Storms\n\nLightning can strike more than 10 miles from the storm.\n")
def qinv(answer, cue):
    p = os.path.join(T, "qinv.json")
    json.dump({"title": "q", "items": [{"id": "Q1", "kind": "numbers", "cue": cue, "answer": answer, "source_line": "Lightning can strike more than 10 miles from the storm.", "locator": "Storms"}]}, open(p, "w", encoding="utf-8"))
    return run(CHECK, p, "--source", qsrc)
r = qinv("10 miles", "How far from the storm can lightning strike?")
res.append(("gate warns on an answer that drops 'more than' from its source line, without blocking", r.returncode == 0 and "drops \"more than\"" in r.stdout))
r = qinv("more than 10 miles", "How far from the storm can lightning strike?")
res.append(("an answer that keeps the qualifier draws no warning", r.returncode == 0 and "drops" not in r.stdout))
r = qinv("10 miles", "Lightning can strike more than how far from the storm?")
res.append(("a qualifier carried in the cue draws no warning", r.returncode == 0 and "drops" not in r.stdout))
res.append(("golden inventory draws no qualifier warning", "drops" not in run(CHECK, INV, "--source", SRC).stdout))

r = run(CHECK, variant(lambda d: d.update(items=[x for x in d["items"] if x["id"] != "T1"]), "missing_t1"), "--source", SRC)
res.append(("gate warns on a source sentence no item quotes, without blocking", r.returncode == 0 and "Never put meat or dairy" in r.stdout))
res.append(("golden inventory has no unquoted sentence warning", "no item quotes" not in run(CHECK, INV, "--source", SRC).stdout))

# 2. The chat drill
def drill(tr, *a, today=None):
    args = list(a) + ["--inventory", INV, "--tracker", tr]
    if today:
        args += ["--today", today]
    return run(DRILL, *args)


tr = os.path.join(T, "tracker.json")
r = drill(tr, "next", today="2026-12-01")
qid = (re.search(r"\[(\w+(?:\.\d+)?)\]", r.stdout) or [None, None])[1]
res.append(("next prints one cue with its id", r.returncode == 0 and qid is not None))
answers = {x["id"]: x["answer"] for x in golden["items"]}
leak = qid and any((a if isinstance(a, str) else ", ".join(a)).lower() in r.stdout.lower() for a in [answers.get(qid, "@@")])
res.append(("next never prints the answer", r.returncode == 0 and not leak))

r = drill(tr, "answer", "N2", "$40", today="2026-12-01")
res.append(("wrong answer: says so, shows the answer and the locator", r.returncode == 0 and "$35" in r.stdout and "Section 1" in r.stdout and re.search(r"(?i)not quite|wrong|miss", r.stdout)))
r = drill(tr, "answer", "N5", "140 F", today="2026-12-01")
res.append(("an accepted alternative is graded right", r.returncode == 0 and re.search(r"(?i)\bright\b|correct", r.stdout)))
r = drill(tr, "answer", "L1", "label every row, keep paths clear, remove weeds weekly, water only before 9 a.m. or after 6 p.m.", today="2026-12-01")
res.append(("an unordered list is right in any order", r.returncode == 0 and re.search(r"(?i)\bright\b|correct", r.stdout)))
r = drill(tr, "answer", "S1", "loosen the soil to 8 inches, clear the sod, mix in 2 inches of compost, rake the surface level, water deeply", today="2026-12-01")
res.append(("a sequence out of order is wrong, and names the first slip", r.returncode == 0 and re.search(r"(?i)not quite|wrong|miss", r.stdout) and "1" in r.stdout))
r = drill(tr, "answer", "N1", "10 feet by 14 feet", today="2026-12-01")
res.append(("a part right single answer is still a miss and says which part matched and which number is different",
            "Not quite." in r.stdout and "You had" in r.stdout and "feet" in r.stdout.split("You had")[1].split(".")[0] and "you typed 14" in r.stdout and "the answer has 12" in r.stdout))
r = drill(tr, "answer", "N3", "April", today="2026-12-01")
res.append(("a near miss names what is missing", "Not quite." in r.stdout and "You had april right." in r.stdout and "Missing: 15." in r.stdout))
r = drill(tr, "answer", "N2", "$40", today="2026-12-01")
res.append(("an answer that shares nothing gets no near miss line", "Not quite." in r.stdout and "You had" not in r.stdout))
r = drill(tr, "answer", "N3", "i don't know", today="2026-12-01")
res.append(("'I don't know' counts as a miss", r.returncode == 0 and re.search(r"(?i)not quite|wrong|miss", r.stdout)))
r = drill(tr, "answer", "L1", "keep paths clear, label every row, remove weeds weekly", today="2026-12-01")
res.append(("a part right list names the missing member", r.returncode == 0 and "Missing: water only before 9 a.m. or after 6 p.m." in r.stdout))
cm = variant(lambda d: d["items"].append({"id": "L9", "kind": "list", "cue": "Two tool rules?", "answer": ["clean, then oil the blades", "hang tools, never pile them"], "ordered": False, "source_line": "x", "locator": "x"}), "comma_member")
r = run(DRILL, "next", "--inventory", cm, "--tracker", os.path.join(T, "cm.json"), "--today", "2026-12-01")
r2 = run(DRILL, "answer", "L9", "hang tools, never pile them; clean, then oil the blades", "--inventory", cm, "--tracker", os.path.join(T, "cm.json"), "--today", "2026-12-01")
res.append(("members that hold commas are typed with semicolons and graded right", re.search(r"(?i)\bright\b", r2.stdout) is not None))
st = json.load(open(tr, encoding="utf-8")) if os.path.exists(tr) else {}
res.append(("tracker saved with every answered item", all(i in st.get("items", {}) for i in ("N2", "N5", "L1", "S1", "N3"))))

# Three correct answers on one day count as one session.
tr2 = os.path.join(T, "t2.json")
for _ in range(3):
    drill(tr2, "answer", "N1", "10 feet by 12 feet", today="2026-12-01")
st = json.load(open(tr2, encoding="utf-8")) if os.path.exists(tr2) else {}
n1 = st.get("items", {}).get("N1", {})
res.append(("three right on one day is one session, not learned", n1.get("sessions_correct") == 1 and not n1.get("learned")))
for day in ("2026-12-03", "2026-12-06"):
    drill(tr2, "answer", "N1", "10 feet by 12 feet", today=day)
st = json.load(open(tr2, encoding="utf-8")) if os.path.exists(tr2) else {}
n1 = st.get("items", {}).get("N1", {})
res.append(("right in three separate sessions is learned", n1.get("sessions_correct") == 3 and n1.get("learned") is True))
outs = [drill(tr2, "next", today="2026-12-06").stdout for _ in range(30)]
res.append(("a learned item is not offered again", not any("[N1]" in o for o in outs)))

# A miss resets the streak and brings the item back the next session.
tr3 = os.path.join(T, "t3.json")
drill(tr3, "answer", "N4", "14 days", today="2026-12-01")
drill(tr3, "answer", "N4", "12 days", today="2026-12-02")
st = json.load(open(tr3, encoding="utf-8")) if os.path.exists(tr3) else {}
n4 = st.get("items", {}).get("N4", {})
res.append(("a miss resets the session streak", n4.get("sessions_correct") == 0))
res.append(("a missed item is due the next day", n4.get("next_due") == "2026-12-03"))


# Spacing from the test date (Cepeda 2008): a week away gives a short gap, a year away a long one.
def gap(test_date):
    t = os.path.join(T, f"gap{test_date}.json")
    run(DRILL, "answer", "N1", "10 feet by 12 feet", "--inventory", INV, "--tracker", t, "--today", "2026-12-01", "--test-date", test_date)
    s = json.load(open(t, encoding="utf-8")) if os.path.exists(t) else {}
    nd = s.get("items", {}).get("N1", {}).get("next_due")
    return (datetime.date.fromisoformat(nd) - datetime.date(2026, 12, 1)).days if nd else None


g7, g365 = gap("2026-12-08"), gap("2027-12-01")
res.append(("test 7 days out: next review in 1 to 3 days", g7 is not None and 1 <= g7 <= 3))
res.append(("test a year out: next review in 18 to 37 days", g365 is not None and 18 <= g365 <= 37))
res.append(("tracker records the test date for the next session", json.load(open(os.path.join(T, "gap2026-12-08.json"))).get("test_date") == "2026-12-08" if os.path.exists(os.path.join(T, "gap2026-12-08.json")) else False))

# Due items come before new ones.
tr4 = os.path.join(T, "t4.json")
drill(tr4, "answer", "N4", "12 days", today="2026-12-01")
r = drill(tr4, "next", today="2026-12-02")
res.append(("a due item is offered before a new one", "[N4]" in r.stdout))

# "I don't know" gets the answer plainly, not a "not quite".
tr5 = os.path.join(T, "t5.json")
r = drill(tr5, "answer", "N3", "just tell me the answer", today="2026-12-01")
res.append(("'just tell me' shows the answer plainly and counts a miss", "Here it is" in r.stdout and "Not quite" not in r.stdout and "April 15" in r.stdout))
res.append(("a miss says it returns later in this session and again at the next review, with no contradiction", "later in this session" in r.stdout and "later today" not in r.stdout))

# The parts of a list come before the whole list, and new items per day fit before the test.
tr6 = os.path.join(T, "t6.json")
order = []
for _ in range(40):
    r = run(DRILL, "next", "--inventory", INV, "--tracker", tr6, "--today", "2026-12-01", "--test-date", "2026-12-08")
    m = re.search(r"\[(\w+(?:\.\d+)?)\]", r.stdout)
    if not m:
        break
    order.append(m[1])
    run(DRILL, "answer", m[1], "x", "--inventory", INV, "--tracker", tr6, "--today", "2026-12-01")
    if "N3" in order and order.count(m[1]) > 1:
        break
firsts = list(dict.fromkeys(order))
res.append(("a whole list is not offered before its parts", "L1" not in firsts or firsts.index("L1") > max(firsts.index(c) for c in ("L1.1", "L1.2", "L1.3", "L1.4") if c in firsts) if any(c in firsts for c in ("L1.1",)) else "L1" not in firsts))
new_today = len(firsts)
res.append(("new items a day are capped so all are introduced by the test date minus 4 days (24 items, 7 days out: 4 days, 6 a day)", new_today == 6))
r = run(DRILL, "plan", "--inventory", INV, "--tracker", os.path.join(T, "t7.json"), "--today", "2026-12-01", "--test-date", "2026-12-08")
res.append(("plan lists each day to the test with its new items", r.returncode == 0 and "Tue 01 Dec: 6 new items" in r.stdout and "Tue 08 Dec: test" in r.stdout))
res.append(("plan introduces the last new items on the test date minus 4 days and none after", "Fri 04 Dec: 6 new items" in r.stdout and not re.search(r"(?:Sat 05|Sun 06|Mon 07) Dec: \d+ new", r.stdout)))
res.append(("plan says every new item is in by four days before the test, for three separate sessions", "introduced by Fri 04 Dec" in r.stdout and "three separate sessions" in r.stdout))
r = run(DRILL, "plan", "--inventory", INV, "--tracker", os.path.join(T, "t8.json"), "--today", "2026-12-01", "--test-date", "2026-12-06")
res.append(("a test 5 days out keeps the two day rule (24 items over 3 days: 8 a day)", "Tue 01 Dec: 8 new items" in r.stdout and "Thu 03 Dec: 8 new items" in r.stdout and not re.search(r"Fri 04 Dec: \d+ new", r.stdout)))
# Every item introduced on the last new item day still gets three separate sessions before the test.
tr9 = os.path.join(T, "t9.json")
last_ok = True
for day in ("2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07"):
    st9 = json.load(open(tr9, encoding="utf-8")) if os.path.exists(tr9) else {"items": {}}
    if day == "2026-12-04" or st9["items"].get("N1", {}).get("next_due", "9") <= day:
        run(DRILL, "answer", "N1", "10 feet by 12 feet", "--inventory", INV, "--tracker", tr9, "--today", day, "--test-date", "2026-12-08")
st9 = json.load(open(tr9, encoding="utf-8")) if os.path.exists(tr9) else {"items": {}}
res.append(("an item first seen on the test date minus 4 days is learned before the test", st9["items"].get("N1", {}).get("learned") is True))
sp = os.path.join(T, "sheet.md")
r = run(DRILL, "sheet", "--inventory", INV, "--out", sp)
sh = open(sp, encoding="utf-8").read() if os.path.exists(sp) else ""
res.append(("study sheet quotes every whole item's source line under its locator", "## Section 2" in sh and "Prepare a new bed in this order" in sh and sh.count("Source:") == sum(1 for x in golden["items"] if not x.get("parent"))))

# A missed item comes back the same day under its other cue, and a miss shows the user's memory aid.
av = variant(lambda d: item(d, "N4").update(alt_cue="How often does the compost pile get turned?", aid="Two weeks: one turn per fortnight (your aid)"), "alt_aid")
ta = os.path.join(T, "ta.json")
r = run(DRILL, "answer", "N4", "12 days", "--inventory", av, "--tracker", ta, "--today", "2026-12-01")
res.append(("a miss shows the item's memory aid", "Memory aid: Two weeks" in r.stdout))
seen_alt = False
for _ in range(80):
    r = run(DRILL, "next", "--inventory", av, "--tracker", ta, "--today", "2026-12-01")
    m = re.search(r"\[(\w+(?:\.\d+)?)\]", r.stdout)
    if not m:
        break
    if m[1] == "N4":
        seen_alt = "How often does the compost pile get turned?" in r.stdout
        break
    run(DRILL, "answer", m[1], "x", "--inventory", av, "--tracker", ta, "--today", "2026-12-01")
res.append(("a missed item comes back the same day under its other cue", seen_alt))
qv = variant(lambda d: item(d, "T1").update(cue="What must never go in the compost bins?"), "q_cue")
res.append(("a statement may be asked as a question", run(CHECK, qv, "--source", SRC).returncode == 0))

# 3. The weak item report
r = drill(tr, "report", today="2026-12-01")
res.append(("report lists every missed item with its locator", r.returncode == 0 and all(i in r.stdout for i in ("N2", "S1", "N3")) and "Section" in r.stdout))
res.append(("report counts learned, in progress, and not seen", r.returncode == 0 and all(w in r.stdout.lower() for w in ("learned", "in progress", "not seen"))))
rp = os.path.join(T, "report.md")
r = drill(tr, "report", "--out", rp, today="2026-12-01")
res.append(("report saves to a file", os.path.exists(rp)))

# 4. Flashcard export
cp = os.path.join(T, "cards.csv")
r = run(DRILL, "export", "--inventory", INV, "--out", cp)
rows = list(csv.reader(open(cp, encoding="utf-8"))) if os.path.exists(cp) else []
res.append(("export writes front, back, locator for every item", len(rows) == len(golden["items"]) + 1 and rows[0][:3] == ["front", "back", "locator"]))
res.append(("export keeps commas inside one field", any("9 a.m. or after 6 p.m." in r_[1] for r_ in rows[1:])))

# 5. The skill's wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: memorize\n")))
res.append(("reads the standards", "../../STANDARDS.md" in txt))
res.append(("reads the override file first", "Overrides/memorize.md" in txt))
res.append(("searches INDEX.md first", "INDEX.md" in txt))
res.append(("saves through save_product.py from 00 Inbox", "save_product.py" in txt and "00 Inbox" in txt and "--move" in txt))
res.append(("names the six kinds", all(k in txt for k in ("acronym", "list", "sequence", "distinction", "numbers", "statement"))))
res.append(("three separate sessions rule", re.search(r"three separate sessions", txt) is not None))
res.append(("cites the research it stands on", all(n in txt for n in ("Dunlosky", "Cepeda", "Rawson", "Wozniak"))))
res.append(("memory aids from the source's own words, marked as the user's", re.search(r"(?i)source's own words", txt) and re.search(r"(?i)keyword mnemonic", txt)))
res.append(("never fills a gap from general knowledge", re.search(r"(?i)general knowledge", txt) is not None))
res.append(("script calls are paths from the skill's folder", "<this skill's folder>/scripts/" in txt))
res.append(("hands the product to source-fidelity-reviewer", "source-fidelity-reviewer" in txt))
res.append(("talks to the learner in plain words, no script names or gate words", re.search(r"(?i)plain words", txt) and re.search(r"(?i)never show .*script", txt)))
res.append(("tells the learner how to resume in a new chat", re.search(r"(?i)new chat", txt) is not None))
res.append(("cue rules: blank the words a test asks for, a second cue in other words", re.search(r"(?i)alt_cue", txt) and re.search(r"(?i)a test would ask", txt)))
res.append(("no em or en dashes", "—" not in txt and "–" not in txt))
prose = "\n".join(l for l in re.sub(r"```.*?```", "", txt, flags=re.S).splitlines() if not l.startswith(("|", "    ")))
res.append(("no semicolons in prose", ";" not in re.sub(r"`[^`]*`", "", prose)))

cases = json.load(open(os.path.join(H, "memorize", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "memorize", "cases.json")) else []
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:memorize"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
