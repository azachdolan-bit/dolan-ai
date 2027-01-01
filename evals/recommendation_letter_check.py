#!/usr/bin/env python3
"""Deterministic evals for the recommendation-letter skill. Exit 0 = all graded cases pass.

Fixture: a branch library manager recommends a page for a garden club horticulture scholarship
(inputs/strong_spec.json, inputs/notes.md). The candidate is the label <PERSON>. The content gate is the
skill's own rec_check.py. The page is built and measured by the letter skill's scripts, called by relative
path. Rendering needs LibreOffice or Microsoft Word. With neither, the page case prints SKIP and does not pass.
"""
import copy, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SKS = os.path.join(H, "..", "plugins", "dolan-ai", "skills")
SK = os.path.join(SKS, "recommendation-letter")
RC = os.path.join(SK, "scripts", "rec_check.py")
LS = os.path.join(SKS, "letter", "scripts")
IN = os.path.join(H, "recommendation-letter", "inputs")
NOTES = os.path.join(IN, "notes.md")
STRONG = json.load(open(os.path.join(IN, "strong_spec.json"), encoding="utf-8"))
WEAK = os.path.join(IN, "weak_spec.json")
TMP = tempfile.mkdtemp(prefix="rec-eval-")
res, skips = [], []


def run(path, *a):
    if not os.path.exists(path):
        return subprocess.CompletedProcess([], 9, f"{os.path.basename(path)} missing", "")
    return subprocess.run([sys.executable, path, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def check(spec_path, *a):
    return run(RC, spec_path, "--notes", NOTES, *a)


def write(name, spec):
    p = os.path.join(TMP, name + ".json")
    json.dump(spec, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


def variant(name, para=None, text=None, rec=None, **top):
    s = copy.deepcopy(STRONG)
    if para is not None:
        s["paragraphs"][para] = text
    for k, v in (rec or {}).items():
        if v is None:
            s["rec"].pop(k, None)
        else:
            s["rec"][k] = v
    for k, v in top.items():
        s[k] = v
    return check(write(name, s))


def case(name, ok, detail=""):
    res.append((name, bool(ok)))
    if not ok and detail:
        print(f"  {name}: {detail.strip()[-700:]}")


# ---- strong fixture --------------------------------------------------------------
sp = write("strong", STRONG)
r = check(sp)
case("strong: rec_check exits 0", r.returncode == 0, r.stdout + r.stderr)
case("strong: ranking with a denominator found", "ranking: " in r.stdout and "16" in r.stdout, r.stdout)
case("strong: every criterion addressed", r.stdout.count("criterion addressed") == 3, r.stdout)
case("strong: every numeral traced to the notes", "numbers traced: " in r.stdout and "not in the notes" not in r.stdout, r.stdout)
case("strong: label warning names substitute.py", "substitute.py" in r.stdout, r.stdout)
case("strong: no semicolon in script output", ";" not in r.stdout, r.stdout)

# ---- weak fixture ------------------------------------------------------------------
r = check(WEAK)
need = ["does not recommend", "opportunity", "period", "among the best", "3.9", "GPA", "family", "health",
        "contact", "interest in horticulture", "dash", "age or appearance"]
miss = [n for n in need if n not in r.stdout]
case("weak: exits 1 and names each defect", r.returncode == 1 and not miss, f"missing {miss}\n" + r.stdout)
wneed = ["effort word", "hedge", "faint praise", "pronoun", "minimal assurance", "cliche", "standout word"]
miss = [n for n in wneed if n not in r.stdout]
case("weak: warns on effort, hedge, faint praise, pronoun, length, cliche, bare praise", not miss, f"missing {miss}\n" + r.stdout)
case("weak: no semicolon in script output", ";" not in r.stdout, r.stdout)

# ---- trace -------------------------------------------------------------------------
p = STRONG["paragraphs"][2].replace("340", "350")
r = variant("untraced", 2, p)
case("a number not in the notes fails", r.returncode == 1 and "350" in r.stdout and "not in the notes" in r.stdout, r.stdout)
p = STRONG["paragraphs"][2].replace("340 seed packets", "1,200 seed packets")
r = variant("comma", 2, p)
case("a number with a comma is traced as written", r.returncode == 1 and "1,200" in r.stdout, r.stdout)
p = STRONG["paragraphs"][3].replace("3 seed saving", "three seed saving")
r = variant("word", 3, p)
case("a number word found in the notes as a numeral passes", r.returncode == 0, r.stdout)
p = STRONG["paragraphs"][3] + " Twelve of them came back for a second session."
r = variant("word2", 3, p)
case("a number word not in the notes warns", "twelve" in r.stdout.lower() and "WARN" in r.stdout, r.stdout)
p = STRONG["paragraphs"][5] + ' He calls it "the best thing I have ever made."'
r = variant("quote", 5, p)
case("a quotation not verbatim in the notes fails", r.returncode == 1 and "quotation" in r.stdout, r.stdout)
p = STRONG["paragraphs"][5] + ' He calls it "the best thing I have built."'
r = variant("quote2", 5, p)
case("a verbatim quotation passes", r.returncode == 0, r.stdout)

# ---- ranking ----------------------------------------------------------------------
r = variant("among", 1, "<PERSON> is among the best pages I have supervised.")
case("'among the best' with no denominator fails", r.returncode == 1 and "among the best" in r.stdout, r.stdout)
r = variant("norank", 1, "<PERSON> starts work on his own and sees it through.")
case("no ranking warns, exits 0", r.returncode == 0 and "no ranking" in r.stdout, r.stdout)
r = variant("rank17", 1, "Of the 17 pages I have supervised in 9 years, <PERSON> is the strongest at starting something on his own.")
case("an invented denominator fails the trace", r.returncode == 1 and "17" in r.stdout, r.stdout)
r = variant("rankyear", 1, "Of the pages I have supervised since 2024, <PERSON> is the strongest at starting something on his own.")
case("a year is not a ranking denominator", "no ranking" in r.stdout and "ranking: " not in r.stdout, r.stdout)
r = variant("rankword", 1, "Of the sixteen pages I have supervised, <PERSON> is the strongest at starting something on his own.")
case("a ranking denominator written as a word is traced", "number word 'sixteen'" not in r.stdout, r.stdout)
r = variant("rankfake", 1, "Of the twelve pages I have supervised, <PERSON> is the strongest at starting something on his own.")
case("an invented denominator written as a word fails", r.returncode == 1 and "twelve" in r.stdout, r.stdout)
r = variant("hyph", 3, STRONG["paragraphs"][3] + " He shelved sixty-one carts of returns.")
case("a hyphenated number word not in the notes fails", r.returncode == 1 and "sixty-one" in r.stdout, r.stdout)
r = variant("among2", 3, STRONG["paragraphs"][3] + " He is among the best workshop leaders we have had.")
case("'among the best' fails even when another sentence ranks", r.returncode == 1 and "among the best" in r.stdout, r.stdout)

# ---- strength, negation, subject, salutation -------------------------------------------
r = variant("nostr", rec={"strength": None})
case("no recorded strength fails", r.returncode == 1 and "rec.strength" in r.stdout, r.stdout)
r = variant("str2", rec={"strength": "strongly"})
case("paragraph 1 without the recorded strength fails", r.returncode == 1 and "strength the writer chose" in r.stdout, r.stdout)
r = variant("neg", 0, STRONG["paragraphs"][0].replace("I recommend <PERSON> without reservation", "I cannot recommend <PERSON> without reservation"))
case("a negated recommendation fails", r.returncode == 1 and "negates" in r.stdout, r.stdout)
r = variant("subj", subject="Recommendation of <PERSON> for the Horticulture Scholarship")
case("the candidate label in the subject line fails", r.returncode == 1 and "subject line" in r.stdout, r.stdout)
r = variant("sal", salutation="Dear Ms. <LAST>:", recipient=["<PERSON_B>", "Larkfield Garden Club", "88 Elm Court", "Larkfield, OR 97999"])
case("<LAST> in the salutation fails", r.returncode == 1 and "salutation" in r.stdout, r.stdout)
r = variant("many", 0, STRONG["paragraphs"][0].replace("since September 2024", "for many years"))
case("'for many years' is not a period of observation", r.returncode == 1 and "period" in r.stdout, r.stdout)
r = variant("contact2", 6, "Please contact me with any questions.")
case("a contact line with no phone or email fails", r.returncode == 1 and "contact" in r.stdout, r.stdout)

# ---- paragraph 1 -------------------------------------------------------------------
r = variant("p1opp", 0, "I recommend <PERSON> without reservation. I have supervised him as a page at the Maple Hill Branch Library since September 2024.")
case("paragraph 1 without the opportunity fails", r.returncode == 1 and "opportunity" in r.stdout, r.stdout)
r = variant("p1per", 0, "I recommend <PERSON> without reservation for the Larkfield Garden Club Horticulture Scholarship. He works as a page at the branch.")
case("paragraph 1 without the period of observation fails", r.returncode == 1 and "period" in r.stdout, r.stdout)
r = variant("p1lab", 0, STRONG["paragraphs"][0].replace("<PERSON>", "him"))
case("paragraph 1 without the candidate label fails", r.returncode == 1 and "label" in r.stdout, r.stdout)

# ---- evidence and scene --------------------------------------------------------------
s = copy.deepcopy(STRONG)
s["paragraphs"] = [s["paragraphs"][0], s["paragraphs"][1], "He proposed a seed library and cares about community gardens and horticulture, and he taught workshops.", s["paragraphs"][5], s["paragraphs"][6]]
r = check(write("thin", s))
case("fewer than three numbers in the evidence fails", r.returncode == 1 and "numbers" in r.stdout, r.stdout)
case("no scene dated to the day warns", "no scene dated to the day" in r.stdout, r.stdout)

# ---- criteria ------------------------------------------------------------------------
crit = STRONG["rec"]["criteria"] + [{"name": "knowledge of plant science", "terms": ["botany"]}]
r = variant("crit", rec={"criteria": crit})
case("a criterion the letter never addresses fails", r.returncode == 1 and "knowledge of plant science" in r.stdout, r.stdout)
crit2 = STRONG["rec"]["criteria"] + [{"name": "knowledge of plant science", "terms": ["botany"], "skip": "the writer has not seen his coursework"}]
r = variant("crit2", rec={"criteria": crit2})
case("a criterion skipped with a reason warns, exits 0", r.returncode == 0 and "skipped" in r.stdout, r.stdout)

# ---- what stays out ---------------------------------------------------------------------
p = STRONG["paragraphs"][3] + " He carries a 3.8 GPA."
r = variant("gpa", 3, p)
case("a GPA without consent fails", r.returncode == 1 and "education record" in r.stdout, r.stdout)
r = variant("gpa2", 3, STRONG["paragraphs"][3] + " He carries a 3.8 GPA.", rec={"education_record_consent": True})
case("a GPA with recorded consent warns and passes the content check", "consent recorded" in r.stdout and "education record" not in [ln for ln in r.stdout.splitlines() if "FAIL" in ln], r.stdout)
r = variant("hard", 3, STRONG["paragraphs"][3] + " He overcame real hardship to finish school.")
case("hardship without the candidate's request fails", r.returncode == 1 and "circumstances" in r.stdout, r.stdout)
r = variant("hard2", 3, STRONG["paragraphs"][3] + " He overcame real hardship to finish school.", rec={"circumstances_from_candidate": True})
case("hardship the candidate asked for warns, exits 0", r.returncode == 0 and "circumstances" in r.stdout, r.stdout)
for word, cat in (("after her surgery", "health"), ("a devoted father", "family"), ("at his church", "protected trait"), ("a 19 year old", "age or appearance")):
    r = variant("blk", 3, STRONG["paragraphs"][3] + f" He did it {word}.")
    case(f"blocked: '{word}' fails as {cat}", r.returncode == 1 and cat in r.stdout, r.stdout)

for text, cat in (("He did it from a wheelchair.", "disability"), ("His partner of 9 years helped.", "family"),
                  ("Being Black never slowed him.", "protected trait"), ("At 19, he ran it alone.", "age or appearance"),
                  ("He has been through a lot this year with his family.", "family")):
    r = variant("blk2", 3, STRONG["paragraphs"][3] + " " + text)
    case(f"blocked: '{text[:28]}' fails as {cat}", r.returncode == 1 and cat in r.stdout, r.stdout)
for text in ("His grades rose every term.", "He made the dean's list.", "He earned an A in biology."):
    r = variant("edu", 3, STRONG["paragraphs"][3] + " " + text)
    case(f"education record: '{text[:24]}' fails without consent", r.returncode == 1 and "education record" in r.stdout, r.stdout)
r = variant("sat", 3, STRONG["paragraphs"][3] + " He sat with me on the 3 planning days.")
case("'sat' in lowercase is not a test score", "education record" not in r.stdout, r.stdout)
r = variant("allow", 3, STRONG["paragraphs"][3] + " He ran the Health Fair seed table.")
case("a blocked word fails before it is allowed", r.returncode == 1 and "health" in r.stdout, r.stdout)
r = variant("allow2", 3, STRONG["paragraphs"][3] + " He ran the Health Fair seed table.", rec={"allow": [{"text": "Health Fair", "reason": "the event's name"}]})
case("an allowed term with a reason warns and passes", r.returncode == 0 and "allowed by the user" in r.stdout, r.stdout)

# ---- notes in other formats ------------------------------------------------------------
try:
    import docx as _docx
    src = open(NOTES, encoding="utf-8").read()
    d = _docx.Document()
    for ln in src.splitlines():
        d.add_paragraph(ln)
    nd = os.path.join(TMP, "notes.docx")
    d.save(nd)
    r = run(RC, sp, "--notes", nd)
    case("notes as a .docx are read", r.returncode == 0, r.stdout + r.stderr)
    cp = os.path.join(TMP, "notes_cp.txt")
    open(cp, "w", encoding="cp1252").write(src.replace("<PERSON>'s", "<PERSON>’s"))
    r = run(RC, sp, "--notes", cp)
    case("notes in a Windows encoding are read", r.returncode == 0, r.stdout + r.stderr)
    nw = os.path.join(TMP, "notes_words.md")
    open(nw, "w", encoding="utf-8").write(src.replace("16 pages", "sixteen pages"))
    r = run(RC, sp, "--notes", nw)
    case("a numeral in the letter matches a number word in the notes", r.returncode == 0, r.stdout)
except Exception as e:
    case("notes in other formats", False, repr(e))

# ---- names and pronouns ---------------------------------------------------------------------
r = variant("pron", 3, STRONG["paragraphs"][3] + " She taught every one of them.")
case("a pronoun that does not match warns", "pronoun" in r.stdout and "WARN" in r.stdout, r.stdout)
r = variant("cand", rec={"candidate": "Jordan"})
case("a candidate that is not a working label fails", r.returncode == 1 and "working label" in r.stdout, r.stdout)
r = variant("last", 5, STRONG["paragraphs"][5].replace("He plans", "Mr. <LAST> plans"), cc=["<PERSON_B>"])
case("<LAST> beside a second label warns on substitute order", "first" in r.stdout and "<LAST>" in r.stdout, r.stdout)

# ---- language ------------------------------------------------------------------------------
r = variant("lang", 5, STRONG["paragraphs"][5] + " He is hardworking, cheerful, and truly exceptional. He seems ready.")
need = ["effort word 'hardworking'", "warmth word 'cheerful'", "standout word 'exceptional'", "hedge 'seems'", "cliche 'truly'"]
miss = [n for n in need if n not in r.stdout]
case("language: effort, warmth, bare standout, hedge, cliche warn, exit 0", r.returncode == 0 and not miss, f"missing {miss}\n" + r.stdout)
r = variant("lang2", 3, "He taught 3 seed saving workshops at the branch, an excellent series with 52 attendees in all, for the community.")
case("a standout word beside a number does not warn", "standout word" not in r.stdout, r.stdout)
r = variant("contact", 6, "I would be glad to answer any questions about him.")
case("no contact line in the last paragraph fails", r.returncode == 1 and "contact" in r.stdout, r.stdout)
r = variant("dash", 3, STRONG["paragraphs"][3].replace(", with 52", " – with 52"))
case("an en dash fails", r.returncode == 1 and "dash" in r.stdout, r.stdout)
s = copy.deepcopy(STRONG)
s["paragraphs"] = [s["paragraphs"][0], s["paragraphs"][1], s["paragraphs"][2], s["paragraphs"][6]]
r = check(write("short", s))
case("a body under 200 words warns of minimal assurance", "minimal assurance" in r.stdout, r.stdout)

# ---- the page, through the letter skill's scripts ---------------------------------------------
docx = os.path.join(TMP, "strong.docx")
b = run(os.path.join(LS, "build_letter.py"), sp, docx)
q = run(os.path.join(LS, "qc_letter.py"), docx)
case("letter build_letter.py builds the spec with no placeholder", b.returncode == 0 and "placeholders left" not in b.stdout and os.path.exists(docx), b.stdout + b.stderr)
case("letter qc_letter.py exits 0 on the built letter", q.returncode == 0, q.stdout)
rp = run(os.path.join(LS, "render_pdf.py"), docx)
pdf = os.path.splitext(docx)[0] + ".pdf"
if rp.returncode == 0 and os.path.exists(pdf):
    m = run(os.path.join(LS, "measure_pdf.py"), pdf)
    case("letter measure_pdf.py exits 0, one page", m.returncode == 0 and "pages: 1" in m.stdout, m.stdout)
else:
    skips.append("letter measure_pdf.py exits 0, one page")


# ---- skill wiring ------------------------------------------------------------------------------
def read(*p):
    f = os.path.join(SK, *p)
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""


sk = read("SKILL.md")
case("SKILL.md exists and is under 500 lines", sk and sk.count("\n") < 500)
for sec in ("## Standards", "## Your own material", "## What the method stands on", "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"):
    case(f"SKILL.md has {sec}", sec in sk)
for need, why in [
        ("../../STANDARDS.md", "reads STANDARDS.md"),
        ("Overrides/recommendation-letter.md", "reads the override first"),
        ("Reference/Exemplars/recommendation-letter/", "reads exemplars"),
        ("INDEX.md", "searches the catalog (standard 11)"),
        ("AI policy", "checks the AI policy line (standard 13)"),
        ("_build/save_product.py", "saves through the save gate"),
        ("00 Inbox", "builds in the inbox"),
        ("Label assisted work", "reads the label line"),
        ('"Ask me each time" means ask before each product, and the answer covers that product only.', "ask me each time, exact wording"),
        ("python3 <this skill's folder>/scripts/rec_check.py", "content gate path from the skill folder"),
        ("python3 <this skill's folder>/../letter/scripts/build_letter.py", "calls the letter build by relative path"),
        ("python3 <this skill's folder>/../letter/scripts/qc_letter.py", "calls Gate 2a by relative path"),
        ("python3 <this skill's folder>/../letter/scripts/render_pdf.py", "calls the render by relative path"),
        ("python3 <this skill's folder>/../letter/scripts/measure_pdf.py", "calls Gate 2b by relative path"),
        ("python3 <this skill's folder>/../privacy-check/scripts/substitute.py", "names go in last with substitute.py"),
        ("python3 <this skill's folder>/../qc-gates/scripts/precision_check.py", "runs the precision check"),
        ("evidence-reviewer", "hands the claims to the evidence reviewer"),
        ("red-team", "hands the signed letter to the red team"),
        ("Assume it already failed", "four rules"),
        ("references/standard.md", "points at the standard"),
        ("references/intake.md", "points at the intake"),
        ("references/exemplar.md", "points at the exemplar"),
        ("pronoun", "runs the pronoun swap read")]:
    case(f"SKILL.md {why}", need in sk)
fm = sk.split("---")[1] if sk.startswith("---") else ""
case("frontmatter: name recommendation-letter, version 0.2.0, tier signed",
     re.search(r"^name: recommendation-letter$", fm, re.M) and '"0.2.0"' in fm and re.search(r"tier: \"?signed", fm))
own = sorted(os.listdir(os.path.join(SK, "scripts"))) if os.path.isdir(os.path.join(SK, "scripts")) else []
case("the letter scripts are called, not copied", not set(own) & {"build_letter.py", "qc_letter.py", "render_pdf.py", "measure_pdf.py"}, str(own))
st = read("references", "standard.md")
case("standard.md: finding table", "| Finding | Source | What the tool does |" in st)
case("standard.md: chosen while away, for review", "for his review" in st)
case("standard.md: what changed versus the old version", "Against the old version" in st and "The research changed" in st)
case("standard.md: numbered standard and source URLs", re.search(r"^1\. ", st, re.M) and st.count("https://") >= 8)
case("standard.md: cites the doubt raiser and grindstone research", all(x in st for x in ("Trix", "Madera", "Schmader", "doubt raiser", "grindstone")))
ex = read("references", "exemplar.md")
case("exemplar.md: a strong and a weak letter, annotated", "## Strong" in ex and "## Weak" in ex and "Annotations" in ex)
case("intake.md exists", bool(read("references", "intake.md")))
allsk = sk + st + ex + read("references", "intake.md") + "".join(open(os.path.join(SK, "scripts", f), encoding="utf-8").read() for f in own if f.endswith(".py"))
TERMS = [ln.strip() for ln in open(os.path.join(H, "private", "leak_terms.txt"), encoding="utf-8") if ln.strip() and not ln.startswith("#")] if os.path.isfile(os.path.join(H, "private", "leak_terms.txt")) else []  # private list, never committed
bad = [t for t in TERMS if re.search(r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])", allsk, 0 if t.isupper() else re.I)]
case("no leak term in the skill", not bad, str(bad))
case("no em or en dash in the skill's own text", not re.search("[–—]", allsk))

shutil.rmtree(TMP, ignore_errors=True)
nbad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    nbad += 0 if k else 1
for n in skips:
    print(f"SKIP  {n} (no renderer: install LibreOffice or Microsoft Word)")
print(f"-> {len(res) - nbad} of {len(res)} pass, {len(skips)} skipped")
sys.exit(1 if nbad or skips else 0)
