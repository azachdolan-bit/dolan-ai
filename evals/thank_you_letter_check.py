#!/usr/bin/env python3
"""Deterministic evals for the thank-you-letter skill. Exit 0 = all graded cases pass.

Fixture: a volunteer coordinator thanks a volunteer who ran the tire station at a bike co-op's repair clinic
(inputs/clinic_notes.md). The note form is checked with the skill's thanks_check.py. The letter form is checked
with thanks_check.py and then built, checked, rendered, and measured with the letter skill's own scripts, called
in place. Rendering needs LibreOffice or Microsoft Word. With neither, the page cases print SKIP and do not pass.
"""
import copy, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(H, "..", "plugins", "dolan-ai", "skills")
SK = os.path.join(SKILLS, "thank-you-letter")
SC = os.path.join(SK, "scripts")
LETTER = os.path.join(SKILLS, "letter", "scripts")
SUB = os.path.join(SKILLS, "privacy-check", "scripts", "substitute.py")
IN = os.path.join(H, "thank-you-letter", "inputs")
NOTES = os.path.join(IN, "clinic_notes.md")
NOTE = open(os.path.join(IN, "note_good.md"), encoding="utf-8").read()
SPEC = json.load(open(os.path.join(IN, "letter_spec.json"), encoding="utf-8"))
TMP = tempfile.mkdtemp(prefix="tyl-eval-")
res, skips = [], []


def run(path, *a, stdin=None):
    if not os.path.exists(path):
        return subprocess.CompletedProcess([], 9, f"{os.path.basename(path)} missing", "")
    return subprocess.run([sys.executable, path, *a], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", input=stdin)


def check(target, *a):
    return run(os.path.join(SC, "thanks_check.py"), target, *a)


def note(name, text):
    p = os.path.join(TMP, name + ".md")
    open(p, "w", encoding="utf-8").write(text)
    return p


def spec(name, s):
    p = os.path.join(TMP, name + ".json")
    json.dump(s, open(p, "w", encoding="utf-8"))
    return p


def case(name, ok, detail=""):
    res.append((name, bool(ok)))
    if not ok and detail:
        print(f"  {name}: {detail.strip()[-700:]}")


def fails(r, *needles):
    return r.returncode == 1 and all(n in r.stdout for n in needles)


def warns(r, *needles):
    return r.returncode == 0 and all(n in r.stdout for n in needles) and "WARN" in r.stdout


SRC = ["--source", NOTES]

# ---- note form ----------------------------------------------------------------------
r = check(note("good", NOTE), *SRC)
case("good note: exit 0, no warnings", r.returncode == 0 and "0 failures, 0 warnings" in r.stdout, r.stdout)
case("good note: no semicolon in output", ";" not in r.stdout, r.stdout)
r = check(note("nosrc", NOTE))
case("no --source: warns that facts were not checked", warns(r, "not checked"), r.stdout)

GENERIC = ("Hi <PERSON>,\n\nThank you so much for all your hard work! You are amazing and truly went above and beyond. "
           "We couldn't have done it without you, and you're a rock star.\n\nThanks again,\nAvery\n")
r = check(note("generic", GENERIC), *SRC)
case("generic note fails: no act, no count", fails(r, "no sentence names what the person did", "no count"), r.stdout)
case("generic note warns on inflated and stock words", all(w in r.stdout for w in ("amazing", "above and beyond", "rock star", "couldn't have done it without you")), r.stdout)
case("generic note warns on trait praise", "trait" in r.stdout, r.stdout)

r = check(note("num", NOTE.replace("23 flats", "25 flats")), *SRC)
case("invented number fails", fails(r, "25", "not in the notes"), r.stdout)
r = check(note("month", NOTE.replace("October 24", "September 24")), *SRC)
case("month not in the notes fails", fails(r, "September", "not in the notes"), r.stdout)
r = check(note("day", NOTE.replace("Saturday", "Sunday")), *SRC)
case("weekday not in the notes fails", fails(r, "Sunday", "not in the notes"), r.stdout)
r = check(note("noun", NOTE.replace("at the fall repair clinic", "at the Riverside fall repair clinic")), *SRC)
case("invented name of a place fails", fails(r, "Riverside", "not in the sources"), r.stdout)
r = check(note("words", NOTE.replace("23 flats", "twenty three flats").replace("four kids", "4 kids")), *SRC)
case("number words and digits compare both ways", r.returncode == 0, r.stdout)
r = check(note("pct", NOTE.replace("You stayed", "The line was 50% shorter than last spring. You stayed")), *SRC)
case("a figure the notes give only as a guess fails", fails(r, "50", "not in the notes"), r.stdout)

NOCOUNT = ("Dear <PERSON>,\n\nThank you for running the tire station at the fall repair clinic on Saturday. "
           "You brought your own patch kits from home when ours ran out.\n\nWarmly,\nAvery Sample\n")
p = note("nocount", NOCOUNT)
r1, r2 = check(p, *SRC), check(p, *SRC, "--no-count")
case("no count fails, --no-count passes and says so", fails(r1, "no count") and r2.returncode == 0 and "--no-count" in r2.stdout, r1.stdout + r2.stdout)

r = check(note("nothanks", NOTE.replace("Thank you for running", "Congratulations on running").replace("I am grateful for all of it.", "It was a good day.")), *SRC)
case("no thanks fails", fails(r, "no thanks"), r.stdout)
r = check(note("thanks3", NOTE.replace("I am grateful for all of it.", "Thank you, thank you, and thanks again.")), *SRC)
case("thanks said four times warns", warns(r, "thanks said"), r.stdout)
r = check(note("ask", NOTE.replace("I am grateful for all of it.", "I am grateful for all of it. Keep up the good work, and I hope you will run the station again in the spring.")), *SRC)
case("a request warns", warns(r, "asks for nothing"), r.stdout)
r = check(note("hedge", NOTE.replace("Thank you for running", "I just wanted to say thank you for running")), *SRC)
case("a hedge warns", warns(r, "hedge"), r.stdout)
r = check(note("late", NOTE.replace("I am grateful", "Sorry this is late. I am grateful")), *SRC)
case("an apology warns", warns(r, "apolog"), r.stdout)
SELF = ("Dear <PERSON>,\n\nThank you for Saturday, October 24. I was so stressed that I did not know what I would do, and I felt "
        "my whole week was falling apart. You fixed 23 flats. I was relieved, I slept well, and my week got easier for me.\n\nAvery Sample\n")
r = check(note("self", SELF), *SRC)
case("a writer centered note warns", warns(r, "about the writer"), r.stdout)
r = check(note("knee", NOTE.replace("I am grateful", "I know your knee was bothering you by the end. I am grateful")), *SRC)
case("a health detail about the person warns", warns(r, "health"), r.stdout)
r = check(note("year", NOTE.replace("I am grateful for all of it.", "I am grateful for everything you have done all year.")), *SRC)
case("a period of service warns", warns(r, "one event"), r.stdout)
r = check(note("dash", NOTE.replace("6 wheels between", "6 wheels — between")), *SRC)
case("an em dash fails", fails(r, "dash"), r.stdout)
r = check(note("hyph", NOTE.replace("6 wheels between", "6 wheels - between")), *SRC)
case("a hyphen used as a dash fails", fails(r, "dash"), r.stdout)
r = check(note("lab", NOTE.replace("Dear <PERSON>,", "Dear <Volunteer>,")), *SRC)
case("a label not in capitals fails", fails(r, "<Volunteer>"), r.stdout)
r = check(note("ph", NOTE.replace("Avery Sample", "[Your Name]")), *SRC)
case("a bracketed placeholder fails", fails(r, "[Your Name]"), r.stdout)
r = check(note("nowhen", NOTE.replace(" on Saturday, October 24", "").replace(" that day", "")), *SRC)
case("no day or date warns", warns(r, "no day or date"), r.stdout)
r = check(note("long", NOTE.replace("I am grateful for all of it.", " ".join(["You sorted every bin by size and kind."] * 12) + " I am grateful for all of it.")), *SRC)
case("a note over 150 words warns", warns(r, "150"), r.stdout)
r = check(note("first", NOTE.replace("Thank you for running the tire station", "You ran the tire station").replace("I am grateful for all of it.", "Thank you.")), *SRC)
case("thanks only at the end warns", warns(r, "first paragraph"), r.stdout)


# ---- red team regressions ---------------------------------------------------------------
r = check(note("empty", "Dear <PERSON>,\n\nThank you indeed for the fall repair clinic on Saturday, October 24. It meant so much to all of us and to me.\n\nWarmly,\nAvery Sample\n"), *SRC)
case("an empty note fails: 'you indeed' is no act, a date is no count", fails(r, "no sentence names what the person did", "no count"), r.stdout)
r = check(note("tail", NOTE.replace("Warmly,", "You're a rock star!\n\nKeep it up!\n\nWarmly,")), *SRC)
case("short closing lines before the close are checked", fails(r, "trait") and "asks for nothing" in r.stdout, r.stdout)
r = check(note("curly", NOTE.replace("I am grateful for all of it.", "You\u2019re a gem. I hope you\u2019ll take the station again. I am grateful for all of it.")), *SRC)
case("curly apostrophes are read", fails(r, "trait") and "asks for nothing" in r.stdout, r.stdout)
UN = note("unsure_notes", open(NOTES, encoding="utf-8").read() + "- I think about 30 families came through, not sure\n- about 40 cars in the lot\n")
r1 = check(note("un1", NOTE.replace("You stayed", "Some 30 families came through. You stayed")), "--source", UN)
r2 = check(note("un2", NOTE.replace("You stayed", "There were 40 cars in the lot. You stayed")), "--source", UN)
r3 = check(note("un3", NOTE.replace("You stayed", "There were about 40 cars in the lot. You stayed")), "--source", UN)
case("a number the notes give as uncertain fails", fails(r1, "uncertain"), r1.stdout)
case("an approximate number stated exactly fails, kept approximate passes", fails(r2, "approximate") and r3.returncode == 0, r2.stdout + r3.stdout)
r = check(note("chemo", NOTE.replace("I am grateful", "I know your mom was in chemo. I am grateful")), *SRC)
case("a family health detail warns", warns(r, "health, family"), r.stdout)
r = check(note("verbs", NOTE.replace("You stayed two more hours to sort the parts bins.", "You dug out the spare tubes and rebuilt the patch kit shelf.")), *SRC)
case("dug and rebuilt read as acts", r.returncode == 0 and "could not confirm" not in r.stdout, r.stdout)
r = check(note("curlyve", NOTE.replace("You fixed 23 flats and trued 6 wheels", "You\u2019ve kept 23 flats from ending anyone\u2019s ride").replace("You also showed", "Also, four kids learned").replace("You stayed two more hours", "Two more hours went")), *SRC)
case("a curly You've reads as an act", r.returncode == 0, r.stdout)
r = check(note("labeled", "Drafted with AI assistance (Dolan AI). The author owns the words.\n" + NOTE), *SRC)
case("a note with the assisted work label passes", r.returncode == 0, r.stdout)
s = copy.deepcopy(SPEC)
s["recipient"] = ["Firstname Lastname"]
s["salutation"] = "Dear Firstname:"
s["cc"] = ["Somebody Else, District Manager"]
r = check(spec("named", s), *SRC)
case("a name in the recipient, salutation, or cc fails", fails(r, "recipient carries no label", "salutation carries no label", "Else"), r.stdout)
AN = note("annual_notes", open(NOTES, encoding="utf-8").read() + "- this was our annual clinic\n")
r = check(note("ann", NOTE.replace("You stayed two more hours", "You and Ann stayed two more hours")), "--source", AN)
case("a name is matched as a whole word, not inside another word", fails(r, "'Ann'"), r.stdout)
r = check(note("dateonly", "Dear <PERSON>,\n\nThank you for the fall repair clinic on Saturday, October 24, 2026. You ran the tire station.\n\nWarmly,\nAvery Sample\n"), *SRC)
case("a date and a year are not a count", fails(r, "no count"), r.stdout)
r = check(note("lastone", NOTE.replace("You stayed two more hours to sort the parts bins. I am grateful for all of it.", "You stayed two more hours to sort the parts bins.")), *SRC)
case("a last paragraph of one sentence with no thanks warns", warns(r, "one sentence", "no second thanks"), r.stdout)
r = check(note("recap", NOTE.replace("I am grateful for all of it.", "Thank you again for the flats, the wheels, the kits, and the bins.")), *SRC)
case("a second thanks that recaps a list warns", warns(r, "recaps a list"), r.stdout)
r = check(note("brit", NOTE.replace("sort the parts bins", "sort the colour coded parts bins")), *SRC)
case("a British spelling warns", warns(r, "British"), r.stdout)

# ---- letter form ----------------------------------------------------------------------
sp = spec("letter", SPEC)
r = check(sp, *SRC)
case("good letter spec: thanks_check exits 0", r.returncode == 0 and "letter" in r.stdout, r.stdout)
s = copy.deepcopy(SPEC)
s["paragraphs"] = [" ".join(SPEC["paragraphs"])]
r = check(spec("one", s), *SRC)
case("a letter of one paragraph fails", fails(r, "paragraphs"), r.stdout)
s = copy.deepcopy(SPEC)
s["paragraphs"] = SPEC["paragraphs"] + ["You fixed 23 flats.", "You trued 6 wheels."]
r = check(spec("five", s), *SRC)
case("a letter of five paragraphs fails", fails(r, "paragraphs"), r.stdout)
s = copy.deepcopy(SPEC)
s["paragraphs"][1] = s["paragraphs"][1].replace("41 bikes", "44 bikes")
r = check(spec("lnum", s), *SRC)
case("letter: invented number fails", fails(r, "44"), r.stdout)

RENDER = {"ok": None}


def build(name, s):
    sp = spec(name, s)
    out = os.path.join(TMP, name + ".docx")
    return run(os.path.join(LETTER, "build_letter.py"), sp, out), out


def render(docx):
    r = run(os.path.join(LETTER, "render_pdf.py"), docx)
    pdf = os.path.splitext(docx)[0] + ".pdf"
    if r.returncode == 0 and os.path.exists(pdf):
        RENDER["ok"] = True
        return pdf
    RENDER["ok"] = False
    return None


b, gold = build("golden", SPEC)
q = run(os.path.join(LETTER, "qc_letter.py"), gold)
case("letter: the letter skill's build reports no placeholder", b.returncode == 0 and "placeholders left" not in b.stdout and os.path.exists(gold), b.stdout + b.stderr)
case("letter: the letter skill's Gate 2a exits 0 and warns on the label", q.returncode == 0 and "<PERSON>" in q.stdout, q.stdout)
pdf = render(gold)
if pdf:
    m = run(os.path.join(LETTER, "measure_pdf.py"), pdf)
    case("letter: the letter skill's Gate 2b exits 0 on one page", m.returncode == 0 and "pages: 1" in m.stdout, m.stdout)
else:
    skips.append("letter: the letter skill's Gate 2b exits 0 on one page")

s = copy.deepcopy(SPEC)
s["return_address"] = ["Larkfield Bike Co-op"] + SPEC["return_address"]
s["recipient"] = ["<PERSON>", "Larkfield Bike Co-op"]
s["cc"] = ["Board chair, Larkfield Bike Co-op", "Your file"]
b, org = build("org", s)
q = run(os.path.join(LETTER, "qc_letter.py"), org)
r = check(spec("org", s), *SRC)
ok = q.returncode == 0 and r.returncode == 0
if ok:
    pdf = render(org)
    if pdf:
        m = run(os.path.join(LETTER, "measure_pdf.py"), pdf)
        ok = m.returncode == 0 and "pages: 1" in m.stdout
        q = m
    else:
        skips.append("work role letter: organization in the return and inside address, a role on the cc line, all gates pass")
        ok = None
if ok is not None:
    case("work role letter: organization in the return and inside address, a role on the cc line, all gates pass", ok, q.stdout + r.stdout)

s = copy.deepcopy(SPEC)
s["recipient"] = ["<FIRST> <SURNAME>"]
s["salutation"] = "Dear <FIRST>:"
b, fn = build("firstname", s)
q = run(os.path.join(LETTER, "qc_letter.py"), fn)
case("first name greeting: Gate 2a exits 0", q.returncode == 0, q.stdout)
r1 = run(SUB, fn, "--label", "<SURNAME>", "--out", os.path.join(TMP, "fn1.docx"), stdin="Lastname Twoword\n")
r2 = run(SUB, os.path.join(TMP, "fn1.docx"), "--label", "<FIRST>", "--out", os.path.join(TMP, "fn2.docx"), stdin="Firstname Twoword\n")
try:
    import docx as _docx
    txt = "\n".join(p.text for p in _docx.Document(os.path.join(TMP, "fn2.docx")).paragraphs)
except Exception as e:
    txt = repr(e)
case("first name greeting: substitute.py <SURNAME> and <FIRST> keep two word names whole",
     "Firstname Twoword Lastname Twoword" in txt and "Dear Firstname Twoword:" in txt and not re.search(r"<[A-Z_]+>", txt), r1.stdout + r2.stdout + txt)

# ---- skill wiring ---------------------------------------------------------------------
def read(*p):
    f = os.path.join(SK, *p)
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""


sk = read("SKILL.md")
case("SKILL.md exists and is under 500 lines", sk and sk.count("\n") < 500)
for sec in ("## Standards", "## Your own material", "## What the method stands on", "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"):
    case(f"SKILL.md has {sec}", sec in sk)
for need, why in [
        ("../../STANDARDS.md", "reads STANDARDS.md"),
        ("Overrides/thank-you-letter.md", "reads the override first"),
        ("Reference/Exemplars/thank-you-letter/", "reads exemplars"),
        ("INDEX.md", "searches the catalog (standard 11)"),
        ("AI policy", "checks the AI policy line (standard 13)"),
        ("_build/save_product.py", "saves through the save gate"),
        ("00 Inbox", "builds in the inbox"),
        ("Label assisted work", "reads the label line"),
        ('"Ask me each time" means ask before each product, and the answer covers that product only.', "ask me each time covers one product"),
        ("python3 <this skill's folder>/scripts/thanks_check.py", "content check path from the skill folder"),
        ("python3 <this skill's folder>/../letter/scripts/build_letter.py", "calls the letter build in place"),
        ("python3 <this skill's folder>/../letter/scripts/qc_letter.py", "calls the letter Gate 2a in place"),
        ("python3 <this skill's folder>/../letter/scripts/render_pdf.py", "calls the letter render in place"),
        ("python3 <this skill's folder>/../letter/scripts/measure_pdf.py", "calls the letter Gate 2b in place"),
        ("../privacy-check/scripts/substitute.py", "names go in last with substitute.py"),
        ("--source", "checks facts against the notes"),
        ("red-team", "hands the signed letter to the red team"),
        ("Assume it already failed", "four rules"),
        ("references/standard.md", "points at the standard"),
        ("references/recognition-extract.md", "points at the extract"),
        ("references/exemplar.md", "points at the exemplar")]:
    case(f"SKILL.md {why}", need in sk)
copied = [f for f in os.listdir(SC) if f in ("build_letter.py", "qc_letter.py", "render_pdf.py", "measure_pdf.py", "substitute.py")] if os.path.isdir(SC) else []
case("no copy of the letter or privacy-check scripts in the skill", not copied, str(copied))
fm = sk.split("---")[1] if sk.startswith("---") else ""
case("frontmatter: name thank-you-letter, version 0.2.0", re.search(r"^name: thank-you-letter$", fm, re.M) and '"0.2.0"' in fm)
st = read("references", "standard.md")
case("standard.md: finding table", "| Finding | Source | What the tool does |" in st)
case("standard.md: chosen while away, for review", "while the author was away" in st and "review" in st)
case("standard.md: what changed versus the old version", "Against the old version" in st)
case("standard.md: numbered standard and source URLs", re.search(r"^1\. ", st, re.M) and st.count("https://") >= 6)
ex = read("references", "recognition-extract.md")
for line in ['There are many ways to acknowledge good performance, from a sincere "Thank You!" for a specific job well done',
             "I saw what you did", "It's important",
             "give the praise about the employee to another manager or supervisor.",
             "the award should match the achievement, and the award should be given as soon as possible after the achievement."]:
    case(f"extract carries: {line[:40]}", line in ex)
eg = read("references", "exemplar.md")
case("exemplar: fictional and annotated", "Fictional" in eg and "Annotations" in eg)
ex_notes = re.findall(r"^The notes: (.*)$", eg, re.M)
ex_bodies = re.findall(r"((?:^>.*\n)+)", eg, re.M)
for k, (n, bdy) in enumerate(zip(ex_notes, ex_bodies), start=1):
    np_ = note(f"ex{k}_notes", n)
    r = check(note(f"ex{k}", "\n".join(ln[2:] if ln.startswith("> ") else "" for ln in bdy.splitlines())), "--source", np_)
    case(f"exemplar {k} passes the content gate clean against its own notes", r.returncode == 0 and "0 warnings" in r.stdout, r.stdout)
case("two exemplars found", len(ex_notes) == 2 and len(ex_bodies) == 2, str(len(ex_notes)))
own = sk + st + ex + eg + "".join(open(os.path.join(SC, f), encoding="utf-8").read() for f in (os.listdir(SC) if os.path.isdir(SC) else []) if f.endswith(".py"))
TERMS = [ln.strip() for ln in open(os.path.join(H, "private", "leak_terms.txt"), encoding="utf-8") if ln.strip() and not ln.startswith("#")] if os.path.isfile(os.path.join(H, "private", "leak_terms.txt")) else []  # private list, never committed
bad = [t for t in TERMS if re.search(r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])", own, 0 if t.isupper() else re.I)]
case("no leak term in the skill", not bad, str(bad))
case("no em or en dash in the skill's own text", not re.search("[–—]", sk + st + ex + eg))
case("no semicolon in the skill's own prose", ";" not in sk + st + eg, "")
BLIND = os.path.join(H, "thank-you-letter", "blind", "notes.md")
if os.path.exists(BLIND):
    def runs(t, n=4):
        w = re.findall(r"[a-z0-9%]+", t.lower())
        return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}
    shared = runs(open(BLIND, encoding="utf-8").read()) & runs(sk + st + eg)
    case("the skill carries no four word run from the blind test notes", not shared, str(sorted(shared)[:8]))
    hint = [t for t in ("8%", "8 percent", "midterm", "espresso", "pastries", "book sale", "new hire", "supply order") if t in (sk + st + eg).lower()]
    case("the skill carries no detail of the blind test notes", not hint, str(hint))

shutil.rmtree(TMP, ignore_errors=True)
nbad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    nbad += 0 if k else 1
for n in skips:
    print(f"SKIP  {n} (no renderer: install LibreOffice or Microsoft Word)")
print(f"-> {len(res) - nbad} of {len(res)} pass, {len(skips)} skipped")
sys.exit(1 if nbad or skips else 0)
