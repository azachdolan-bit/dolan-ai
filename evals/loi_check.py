#!/usr/bin/env python3
"""Deterministic evals for the loi skill. Exit 0 = all graded cases pass.

Fixtures (inputs/, fictional): a family day letter of instruction, a rifle range one with labels, a warning order, a battalion
order, and a bulletin. The promises under test: the form's paragraphs are there and in order, no number or date is
made up, a date and its weekday agree, a live fire event carries its safety items, and the Word file is laid out right.
"""
import copy, json, os, re, subprocess, sys, tempfile

import docx
import yaml

H = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(H, "..", "plugins", "dolan-ai", "skills")
SK, NL = os.path.join(SKILLS, "loi"), os.path.join(SKILLS, "naval-letter", "scripts")
IN = os.path.join(H, "loi", "inputs")
T = tempfile.mkdtemp(prefix="loi-eval-")
res = []


def read(p):
    return open(p, encoding="utf-8").read()


def case(name, ok, detail=""):
    res.append((name, bool(ok)))
    if not ok and detail:
        print(f"  {name}: {detail.strip()[-500:]}")


def run(*a):
    return subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def build(name, spec):
    sp, out = os.path.join(T, name + ".json"), os.path.join(T, name + ".docx")
    json.dump(spec, open(sp, "w", encoding="utf-8"))
    r = run(os.path.join(NL, "build_letter.py"), sp, out)
    return out if r.returncode == 0 else ""


def tmp(name, text):
    p = os.path.join(T, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


def check(path, form, notes=None):
    return run(os.path.join(SK, "scripts", "loi_check.py"), path, "--form", form, *(["--notes", notes] if notes else []))


def says(r, level, *w):
    return any(all(x.lower() in l.lower() for x in w) for l in r.stdout.splitlines() if l.startswith(level))


def fails(r, *w):
    return r.returncode == 1 and says(r, "FAIL", *w)


SPEC = json.load(open(os.path.join(IN, "family_day.json"), encoding="utf-8"))
ORDER = json.load(open(os.path.join(IN, "order.json"), encoding="utf-8"))
BUL = json.load(open(os.path.join(IN, "bulletin.json"), encoding="utf-8"))
NOTES, WNOTES = os.path.join(IN, "family_day_notes.md"), os.path.join(IN, "warno_notes.md")
WARNO = read(os.path.join(IN, "warno.md"))


def loi(name, change, notes=NOTES):
    s = copy.deepcopy(SPEC)
    change(s)
    return check(build(name, s), "loi", notes)


def put(path, value):
    """A change to one paragraph: path (2, 1, 0) is paragraph 3b(1)."""
    def f(s):
        node = {"subs": s["paragraphs"]}
        for i in path:
            node = node["subs"][i]
        node["text"] = value
    return f


# 1. Good ones pass
good = build("good", SPEC)
r = check(good, "loi", NOTES)
case("the family day letter of instruction passes", r.returncode == 0, r.stdout + r.stderr)
case("the open blank is listed for the user", "number of cars" in r.stdout)
r = check(os.path.join(IN, "warno.md"), "warno", WNOTES)
case("the warning order passes, with 7:30am and 4pm read as 0730 and 1600", r.returncode == 0, r.stdout + r.stderr)
order = build("order", ORDER)
r = check(order, "order")
case("the battalion order passes", r.returncode == 0, r.stdout + r.stderr)
bul = build("bulletin", BUL)
r = check(bul, "bulletin")
case("the bulletin passes", r.returncode == 0, r.stdout + r.stderr)

# 2. Paragraphs
case("a missing paragraph fails and quotes the order", fails(loi("nomission", lambda s: s["paragraphs"].pop(1)), "Mission", "MCO 5215.1K"))
case("paragraphs out of order fail", fails(loi("swap", lambda s: s["paragraphs"].insert(0, s["paragraphs"].pop(1))), "order"))
case("a missing Commander's Intent fails", fails(loi("nointent", lambda s: s["paragraphs"][2]["subs"][0]["subs"].pop(0)), "Commander's Intent"))
case("one lone subparagraph fails", fails(loi("lone", lambda s: s["paragraphs"][2]["subs"][2]["subs"].pop()), "at least two"))
case("a warning order with no time schedule fails", fails(check(tmp("w1.md", WARNO.replace("c. Time Schedule", "c. Other")), "warno", WNOTES), "time"))
case("a warning order that does not say when the full order comes is warned about", says(check(tmp("w2.md", WARNO.replace("The full order comes on 7 January at 0800 in the platoon office.", "Ask the guide.")), "warno", WNOTES), "WARN", "order"))

# 3. Facts
case("a made up number fails", fails(loi("num", put((2, 1, 3), "Draw 5 grills and 12 tables no later than 15 April.")), "5"))
case("a made up time fails", fails(loi("time", put((2, 1, 0), "Be on site at 0730 on 17 April.")), "0730"))
case("a made up date fails", fails(loi("date", put((2, 2, 0), "Head count to the company gunnery sergeant no later than 9 April.")), "9 April"))
case("a proposed date in brackets passes", loi("prop", put((2, 2, 0), "Head count to the company gunnery sergeant no later than [confirm: 9 April].")).returncode == 0)
case("a date with the wrong weekday fails", fails(loi("day", put((0,), "The company will hold a family day on Friday, 17 April 2027.")), "Saturday"))
case("TBD fails", fails(loi("tbd", put((3, 0), "Transportation is TBD.")), "TBD"))
case("a Marine named by grade and name fails", fails(loi("name", put((4, 0), "Sgt Smith is in charge.")), "Smith"))
case("a phone number fails", fails(loi("phone", put((4, 1), "Call the first sergeant at 555-867-5309.")), "phone"))

case("Lt and Pfc with a name fail", fails(loi("lt", put((4, 0), "Lt Harris is in charge.")), "Harris") and fails(loi("pfc", put((4, 0), "Pfc Jones is in charge.")), "Jones"))
case("a billet that ends a paragraph is not a name", loi("billet", put((2, 1, 2), "Clean the pavilion by 1630 on 17 April and tell the First Sergeant.")).returncode == 0)
more = tmp("more.md", read(NOTES) + "Relay is 400m. Worked out: 9 April.")
case("400m in the notes covers 400 m, and a worked out date in the notes passes", loi("m", put((2, 2, 0), "The relay is 400 m. Head count no later than 9 April."), more).returncode == 0)

# 4. Tasks
case("a task with no date is warned about", says(loi("nodate", put((2, 1, 0), "Set up tables and grills.")), "WARN", "1st Platoon", "when"))
case("a task with no owner is warned about", says(loi("noowner", put((3, 0), "Water will be provided.")), "WARN", "who"))
case("soft words are warned about", says(loi("soft", put((3, 0), "Bring gear as required.")), "WARN", "as required"))

# 5. Live fire
RANGE = """1. Situation. <UNIT 1> conducts a live fire rifle range on <DATE 1>.

2. Mission. <UNIT 1> fires the rifle range on <DATE 1> in order to sustain marksmanship.

3. Execution

    a. Commander's Intent and Concept of Operations

        (1) Commander's Intent. [fill in: the commander's own words]

        (2) Concept of Operations. <COUNT 1> Marines fire in relays.

    b. Subordinate Element Missions

        (1) 1st Platoon. The platoon sergeant is the Range Safety Officer (RSO) on <DATE 1>.

        (2) 2nd Platoon. The platoon commander is the Officer in Charge (OIC) on <DATE 1>.

    c. Coordinating Instructions

        (1) The risk assessment worksheet goes to the battalion commander no later than D-14 for approval in writing.

        (2) Anyone may call a cease fire. The OIC reports it to range control by radio.

4. Administration and Logistics

    a. Ammunition is drawn by the company gunnery sergeant at 0600 and turned in no later than 1700.

    b. A corpsman and a safety vehicle stay on the range from first round to last. The evacuation route is [fill in: route and hospital].

5. Command and Signal

    a. Command. The OIC is in charge of the range.

    b. Signal. Primary is radio on [fill in: channel]. Alternate is [fill in: phone].
"""
RN = os.path.join(IN, "range_notes.md")
r = check(tmp("range.md", RANGE), "loi", RN)
case("the range letter of instruction passes", r.returncode == 0, r.stdout + r.stderr)
for word, sub, src in (("corpsman", ("A corpsman and a safety vehicle stay", "A vehicle stays"), "MCO 3550.10"), ("risk assessment", ("risk assessment worksheet", "roster"), "MCO 5100.29C"),
                       ("RSO", ("the Range Safety Officer (RSO)", "a coach"), "RSO"), ("cease fire", ("call a cease fire", "speak up"), "cease"), ("evacuation", ("evacuation route", "road"), "MCO 5100.29C")):
    case(f"a live fire event with no {word} fails and says why", fails(check(tmp("r.md", RANGE.replace(*sub)), "loi", RN), src))
case("live fire with no labels is warned about", says(check(tmp("nl.md", re.sub(r"<[A-Z]+ 1>", "it", RANGE)), "loi", RN), "WARN", "no labels"))
case("the family day is not held to the range items", "corpsman" not in check(good, "loi", NOTES).stdout.lower())

# 6. Orders and bulletins
def order_with(**k):
    return check(build("o", {**copy.deepcopy(ORDER), **k}), "order")


case("a company order on liberty fails and quotes the bar", fails(order_with(designation="COMPANY ORDER 1050.1", subj="LEAVE AND LIBERTY"), "below the battalion or squadron level"))
case("an order with a cancellation date fails", fails(order_with(canc="Canc:  Sep 2027"), "cancellation date"))
b2 = check(build("b2", {**BUL, "canc": "Canc:  Sep 2028"}), "bulletin")
case("a bulletin over 12 months fails", fails(b2, "12 months"))
case("a bulletin with no cancellation date fails", fails(check(build("b3", {k: v for k, v in BUL.items() if k != "canc"}), "bulletin"), "self-canceling"))
b4 = copy.deepcopy(BUL)
b4["canc"] = "Canc frp:  Sep 2027"
case("Canc frp with no contingency paragraph fails", fails(check(build("b4", b4), "bulletin"), "contingency"))

# 7. The Word file
D = docx.Document(order)
P = [p.text for p in D.paragraphs]
case("the order carries its number, designation line, and distribution", all(any(x in p for p in P) for x in ("BnO 4400.2", "BATTALION ORDER 4400.2", "DISTRIBUTION:")) and "(Date Signed)" in P)
case("an open blank in the designation line keeps its case", any("BATTALION ORDER [fill in: number]" in p.text for p in docx.Document(build("d", {**ORDER, "designation": "Battalion Order [fill in: number]"})).paragraphs))
sig = P.index("I. M. MARINE")
case("the order is signed on the fifth line below the text", [bool(x.strip()) for x in P[sig - 5:sig]] == [True, False, False, False, False])
case("paragraph titles are underlined", any(run_.underline and "Situation" in run_.text for p in D.paragraphs for run_ in p.runs))
G = docx.Document(good)
lit = [r_.text for p in G.paragraphs for r_ in p.runs if r_.font.highlight_color is not None]
case("open blanks are highlighted, and nothing else is", lit == ["[fill in: number of cars]"], str(lit))
H2 = docx.Document(build("lh", {**SPEC, "letterhead": ["UNITED STATES MARINE CORPS", "[fill in: company]"], "signature": "[fill in: name]"}))
case("a blank in the letterhead or signature is highlighted too", {"[fill in: company]", "[fill in: name]"} <= {r_.text for p in H2.paragraphs for r_ in p.runs if r_.font.highlight_color is not None})
case("an order is in Courier New", D.styles["Normal"].font.name == "Courier New")
case("the distribution statement is on the first page", any("DISTRIBUTION STATEMENT A" in p.text for p in D.sections[0].first_page_footer.paragraphs) or any("DISTRIBUTION STATEMENT A" in p for p in P))
for n, f, k in (("letter of instruction", good, "letter"), ("order", order, "order"), ("bulletin", bul, "bulletin")):
    q = run(os.path.join(NL, "qc_letter.py"), f, "--kind", k)
    case(f"the {n} passes the naval letter gate", q.returncode == 0, q.stdout + q.stderr)

# 8. The skill itself
s = read(os.path.join(SK, "SKILL.md"))
fm, body = yaml.safe_load(s.split("---")[1]), s.split("---", 2)[2]
low = " ".join(body.split()).lower()
case("frontmatter names the skill", fm["name"] == "loi")
case("one page: 70 lines and 900 words at most", len(s.splitlines()) <= 70 and len(body.split()) <= 900, f"{len(s.splitlines())} lines, {len(body.split())} words")
case("one script and no reference files", os.listdir(os.path.join(SK, "scripts")) == ["loi_check.py"] or sorted(x for x in os.listdir(os.path.join(SK, "scripts")) if x != "__pycache__") == ["loi_check.py"])
case("no reference folder", not os.path.exists(os.path.join(SK, "references")))
for name, pat in (("reads STANDARDS.md", r"standards\.md"), ("says no order sets the letter of instruction format", r"exempt"), ("gives the warning order format its source", r"mcrp 3-10a\.4"),
                  ("stops for a marking or a real operation", r"privacy-check"), ("labels unit details", r"<date 1>"), ("dates run back from D-Day", r"d-14"),
                  ("the intent is the commander's", r"commander's own|commander to change"), ("gaps are marked, not filled", r"\[fill in:"), ("conflicts in the notes are raised", r"disagree|conflict"),
                  ("puts a letterhead on it", r"letterhead"), ("gives the day a schedule", r"schedule:\*\* an event"), ("bars a company order on liberty", r"liberty.*5\.c"), ("works out a date in plain", r"worked out"), ("the base's range checklist wins", r"range control"), ("hands the worksheet to risk-assessment", r"risk-assessment"), ("runs the check", r"loi_check\.py"), ("the user signs or routes, never the tool", r"never (?:sign|send|publish)")):
    case("SKILL.md " + name, re.search(pat, low))
case("no em or en dashes", not re.search("[\u2013\u2014]", s))

for n, ok in res:
    print(("PASS " if ok else "FAIL ") + n)
bad = sum(not ok for _, ok in res)
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
