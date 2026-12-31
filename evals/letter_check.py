#!/usr/bin/env python3
"""Deterministic evals for the letter skill. Exit 0 = all graded cases pass.

Builds the fixture letter (a resident asking a city to repair a streetlight) and its variants with the skill's
own scripts, runs Gate 2a on the docx and Gate 2b on the rendered PDF, and checks the skill's wiring.
Rendering needs LibreOffice or Microsoft Word. With neither, the page cases print SKIP and do not pass.
"""
import copy, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "letter")
SC = os.path.join(SK, "scripts")
SPEC = json.load(open(os.path.join(H, "letter", "inputs", "sample_spec.json"), encoding="utf-8"))
ENCL = SPEC["enclosures"]
LABEL_LINE = "Drafted with AI assistance (Dolan AI). The author owns the words."
TMP = tempfile.mkdtemp(prefix="letter-eval-")
res, skips = [], []


def run(script, *a):
    p = os.path.join(SC, script)
    if not os.path.exists(p):
        return subprocess.CompletedProcess([], 9, f"{script} missing", "")
    return subprocess.run([sys.executable, p, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def build(name, spec):
    sp = os.path.join(TMP, name + ".json")
    json.dump(spec, open(sp, "w", encoding="utf-8"))
    out = os.path.join(TMP, name + ".docx")
    return run("build_letter.py", sp, out), out


def qc(docx, *a):
    return run("qc_letter.py", docx, *a)


def encl_args(titles=ENCL):
    a = []
    for t in titles:
        a += ["--encl-title", t]
    return a


RENDER = {"ok": None}


def render(docx):
    r = run("render_pdf.py", docx)
    pdf = os.path.splitext(docx)[0] + ".pdf"
    if r.returncode == 0 and os.path.exists(pdf):
        RENDER["ok"] = True
        return pdf
    if RENDER["ok"] is None:
        RENDER["ok"] = False
        print("  render_pdf.py:", (r.stdout + r.stderr).strip().splitlines()[-1:] or ["no output"])
    return None


def measure(pdf):
    return run("measure_pdf.py", pdf)


def case(name, ok, detail=""):
    res.append((name, bool(ok)))
    if not ok and detail:
        print(f"  {name}: {detail.strip()[-600:]}")


def page_case(name, fn):
    if RENDER["ok"] is False:
        skips.append(name)
        return
    try:
        ok, detail = fn()
    except Exception as e:  # a missing script or a render failure is a failure, not a crash
        ok, detail = False, repr(e)
    if RENDER["ok"] is False:
        skips.append(name)
        return
    case(name, ok, detail)


# ---- golden build ---------------------------------------------------------------
b, gold = build("golden", SPEC)
q = qc(gold, *encl_args())
case("golden: build reports no placeholder", b.returncode == 0 and "placeholders left" not in b.stdout and os.path.exists(gold), b.stdout + b.stderr)
case("golden: Gate 2a exits 0", q.returncode == 0, q.stdout)
case("golden: label <PERSON> warns, names substitute.py", "WARN" in q.stdout and "<PERSON>" in q.stdout and "substitute.py" in q.stdout, q.stdout)
case("golden: no semicolon in script output", ";" not in q.stdout + b.stdout, q.stdout)


def golden_pages():
    pdf = render(gold)
    if not pdf:
        return False, "no pdf"
    m = measure(pdf)
    need = ["date to inside address: 27.6", "salutation to body: 27.6", "close to typed name: 69.0", "signature block to enclosure line: 27.6", "left edge"]
    return m.returncode == 0 and all(n in m.stdout for n in need) and "pages: 1" in m.stdout, m.stdout


page_case("golden: Gate 2b exits 0 with the named gaps", golden_pages)

# ---- withheld identity ----------------------------------------------------------
s = copy.deepcopy(SPEC)
for k in ("return_address", "name", "date"):
    s.pop(k)
b, d = build("anon", s)
q = qc(d)
case("withheld: build names the three placeholders", all(p in b.stdout for p in ("[RETURN ADDRESS]", "[NAME]", "[DATE]")), b.stdout)
case("withheld: Gate 2a fails on each", q.returncode == 1 and all(p in q.stdout for p in ("[RETURN ADDRESS]", "[NAME]", "[DATE]")), q.stdout)

# ---- letterhead -----------------------------------------------------------------
s = copy.deepcopy(SPEC)
s.pop("return_address")
s["letterhead"] = True
b, lh = build("letterhead", s)
q = qc(lh, *encl_args())
case("letterhead: no placeholder, Gate 2a exits 0", "placeholders left" not in b.stdout and q.returncode == 0, b.stdout + q.stdout)


def letterhead_pages():
    pdf = render(lh)
    if not pdf:
        return False, "no pdf"
    m = measure(pdf)
    return m.returncode == 0 and "first line is the date" in m.stdout, m.stdout


page_case("letterhead: rendered first line is the date", letterhead_pages)

# ---- two pages --------------------------------------------------------------------
s = copy.deepcopy(SPEC)
extra = ["Neighbors on Orchard Lane walk this corner to the bus stop on Fourth Avenue each morning and evening. " * 3,
         "The crosswalk at this corner is the only marked crossing between the school and the park. " * 3,
         "The light on the opposite corner works, and the dark corner sits in its shadow after sunset. " * 3,
         "I have kept a copy of each report and each confirmation the city sent in reply. " * 3,
         "The photo log gives the date, the time, and the direction of each photo. " * 3]
s["paragraphs"] = s["paragraphs"][:3] + extra + s["paragraphs"][3:]
b, two = build("two", s)
q = qc(two, *encl_args())
case("two-page: Gate 2a exits 0", q.returncode == 0, q.stdout)


def two_pages():
    pdf = render(two)
    if not pdf:
        return False, "no pdf"
    m = measure(pdf)
    need = ["pages: 2", "p2: header recipient, page, date", "p2: body resumes 27.6 below the date", "last page carries"]
    return m.returncode == 0 and all(n in m.stdout for n in need), m.stdout


page_case("two-page: continuation header and last page measured", two_pages)

# ---- compressed signature -------------------------------------------------------
try:
    import docx as _docx
    d = _docx.Document(gold)
    P = d.paragraphs
    ci = next(i for i, p in enumerate(P) if p.text.strip() == "Sincerely,")
    P[ci + 1]._element.getparent().remove(P[ci + 1]._element)
    comp = os.path.join(TMP, "compressed.docx")
    d.save(comp)
    q = qc(comp, *encl_args())
    case("signature compressed: Gate 2a fails on the fifth line", q.returncode == 1 and "fifth line below the close" in q.stdout, q.stdout)
except Exception as e:
    case("signature compressed: Gate 2a fails on the fifth line", False, repr(e))


# ---- pitch drift ------------------------------------------------------------------
def drift_pages():
    from docx.shared import Pt
    d = _docx.Document(gold)
    d.styles["Normal"].paragraph_format.line_spacing = Pt(15)
    for p in d.paragraphs:
        p.paragraph_format.line_spacing = Pt(15)
    dr = os.path.join(TMP, "drift.docx")
    d.save(dr)
    pdf = render(dr)
    if not pdf:
        return False, "no pdf"
    m = measure(pdf)
    return m.returncode == 1 and "not a whole number of 13.8 pt lines" in m.stdout, m.stdout


page_case("pitch drift: Gate 2b fails", drift_pages)

# ---- salutation mismatch --------------------------------------------------------
s = copy.deepcopy(SPEC)
s["salutation"] = "Dear Ms. Elmwood:"
b, d = build("sal", s)
q = qc(d, *encl_args())
case("salutation mismatch fails", q.returncode == 1 and "salutation does not use the name in the inside address" in q.stdout, q.stdout)
s = copy.deepcopy(SPEC)
s["salutation"] = "To Whom It May Concern:"
b, d = build("twimc", s)
q = qc(d, *encl_args())
case("To Whom It May Concern fails", q.returncode == 1 and "To Whom It May Concern" in q.stdout, q.stdout)

# ---- enclosures ---------------------------------------------------------------------
s = copy.deepcopy(SPEC)
s.pop("enclosures")
b, d = build("noencl", s)
q = qc(d)
case("enclosed with no enclosure line fails", q.returncode == 1 and "no enclosure line" in q.stdout, q.stdout)
q = qc(gold, *encl_args([ENCL[0], "Service request confirmation"]))
case("enclosure title mismatch fails", q.returncode == 1 and "enclosure (2) title mismatch" in q.stdout, q.stdout)

# ---- close, dashes, punctuation ---------------------------------------------------
s = copy.deepcopy(SPEC)
s["close"] = "Yours Truly,"
q = qc(build("close", s)[1], *encl_args())
case("close capitals fail", q.returncode == 1 and "only its first word" in q.stdout, q.stdout)
s = copy.deepcopy(SPEC)
s["paragraphs"][1] = s["paragraphs"][1].replace("October 6 and", "October 6 — and")
q = qc(build("dash", s)[1], *encl_args())
case("em dash fails", q.returncode == 1 and "dash" in q.stdout, q.stdout)
s = copy.deepcopy(SPEC)
s["salutation"] = "Dear <PERSON>"
q = qc(build("openp", s)[1], *encl_args())
case("open punctuation on one end only fails", q.returncode == 1 and "open punctuation" in q.stdout, q.stdout)

# ---- plain language length --------------------------------------------------------
s = copy.deepcopy(SPEC)
s["paragraphs"][2] = " ".join(["The corner stays dark."] * 65)
q = qc(build("long", s)[1], *encl_args())
case("paragraph over 250 words fails", q.returncode == 1 and "over 250" in q.stdout, q.stdout)
s = copy.deepcopy(SPEC)
s["paragraphs"][2] = " ".join(["The corner stays dark."] * 40)
s["paragraphs"][4] = "Please do not hesitate to contact me at 555-0142 or sample@example.com."
q = qc(build("mid", s)[1], *encl_args())
case("paragraph over 150 words and filler warn, exit 0", q.returncode == 0 and "over 150" in q.stdout and "filler" in q.stdout, q.stdout)

# ---- assisted work label ------------------------------------------------------------
s = copy.deepcopy(SPEC)
s["label"] = True
b, lab = build("label", s)
q1 = qc(lab, "--label", *encl_args())
q2 = qc(gold, "--label", *encl_args())
try:
    foot = " ".join(p.text for p in _docx.Document(lab).sections[0].footer.paragraphs + _docx.Document(lab).sections[0].first_page_footer.paragraphs)
except Exception:
    foot = ""
case("label: footer carries the line", LABEL_LINE in foot, foot)
case("label: --label passes labeled, fails unlabeled", q1.returncode == 0 and q2.returncode == 1 and "assisted work line" in q2.stdout, q1.stdout + q2.stdout)


def label_pages():
    pdf = render(lab)
    if not pdf:
        return False, "no pdf"
    m = measure(pdf)
    return m.returncode == 0, m.stdout


page_case("label: Gate 2b ignores the footer line", label_pages)

# ---- red team regressions ----------------------------------------------------------------
def variant(fname, **kw):
    s = copy.deepcopy(SPEC)
    for k, v in kw.items():
        if v is None:
            s.pop(k, None)
        else:
            s[k] = v
    return build(fname, s)[1]


paras_no_encl = [p.replace("The enclosed photo log shows", "My photo log shows") for p in SPEC["paragraphs"]]
d = variant("cconly", enclosures=None, paragraphs=paras_no_encl, cc=["<PERSON_B>"])
q = qc(d)
case("cc with no enclosures passes, label with a suffix warns", q.returncode == 0 and "<PERSON_B>" in q.stdout, q.stdout)
q = qc(variant("p2", cc=["<PERSON2>"]), *encl_args())
case("a label with a digit is seen", "<PERSON2>" in q.stdout, q.stdout)
q = qc(variant("mixed", cc=["<Landlord>"]), *encl_args())
case("a mixed case label fails", q.returncode == 1 and "<Landlord>" in q.stdout, q.stdout)
q = qc(variant("yourname", name="[Your Name]"), *encl_args())
case("a mixed case placeholder in the signature fails", q.returncode == 1 and "[Your Name]" in q.stdout, q.stdout)
q = qc(variant("gap", paragraphs=SPEC["paragraphs"][:2] + [""] + SPEC["paragraphs"][2:]), *encl_args())
case("two blank lines between paragraphs fail", q.returncode == 1 and "blank lines before body paragraph" in q.stdout, q.stdout)
q = qc(variant("hy", paragraphs=[SPEC["paragraphs"][0].replace(", and I am", " - and I am")] + SPEC["paragraphs"][1:]), *encl_args())
case("a hyphen used as a dash fails", q.returncode == 1 and "dash" in q.stdout, q.stdout)
q = qc(variant("hello", salutation="Hello <PERSON>:"), *encl_args())
case("an informal salutation fails", q.returncode == 1 and "informal" in q.stdout, q.stdout)
r0 = ["Dr. Q. Sample"] + SPEC["recipient"][1:]
q1 = qc(variant("ct1", recipient=r0, salutation="Dear Q.:"), *encl_args())
q2 = qc(variant("ct2", recipient=r0, salutation="Dear Dr. Sample:"), *encl_args())
case("salutation must carry the courtesy title and surname", q1.returncode == 1 and q2.returncode == 0, q1.stdout + q2.stdout)
q = qc(variant("att", enclosures=None, paragraphs=SPEC["paragraphs"][:2] + ["A copy of the city standard is attached."] + SPEC["paragraphs"][3:]))
case("attached with no enclosure line fails", q.returncode == 1 and "no enclosure line" in q.stdout, q.stdout)
q = qc(gold, *encl_args([ENCL[0].lower(), ENCL[1]]))
case("enclosure titles compare exactly", q.returncode == 1 and "title mismatch" in q.stdout, q.stdout)
q = qc(gold, *encl_args([ENCL[0]]))
case("one --encl-title per enclosure", q.returncode == 1 and "--encl-title values given" in q.stdout, q.stdout)
bul = variant("bul", paragraphs=SPEC["paragraphs"][:3] + [{"text": "I ask for one of these by December 11:", "bullets": [
    "that the city repair the streetlight at the corner of Orchard Lane and Fourth Avenue, which has been dark since October 3",
    "that the city place a temporary light at the crosswalk until the repair"]}] + SPEC["paragraphs"][4:])


def bullet_pages():
    q = qc(bul, *encl_args())
    pdf = render(bul)
    if not pdf:
        return False, "no pdf"
    m = measure(pdf)
    return q.returncode == 0 and m.returncode == 0, q.stdout + m.stdout


page_case("a wrapped bullet passes both gates", bullet_pages)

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
        ("Overrides/letter.md", "reads the override first"),
        ("Reference/Exemplars/letter/", "reads exemplars"),
        ("INDEX.md", "searches the catalog (standard 11)"),
        ("AI policy", "checks the AI policy line (standard 13)"),
        ("_build/save_product.py", "saves through the save gate"),
        ("00 Inbox", "builds in the inbox"),
        ("privacy-check/scripts/substitute.py", "names go in last with substitute.py"),
        ("Label assisted work", "reads the label line"),
        ("python3 <this skill's folder>/scripts/build_letter.py", "script paths from the skill folder"),
        ("python3 <this skill's folder>/scripts/qc_letter.py", "qc path"),
        ("python3 <this skill's folder>/scripts/measure_pdf.py", "measure path"),
        ("red-team", "hands the signed letter to the red team"),
        ("Assume it already failed", "four rules"),
        ("references/standard.md", "points at the standard"),
        ("references/plain-language.md", "points at the extract")]:
    case(f"SKILL.md {why}", need in sk)
fm = sk.split("---")[1] if sk.startswith("---") else ""
case("frontmatter: name letter, version 0.2.0, tier signed", re.search(r"^name: letter$", fm, re.M) and '"0.2.0"' in fm and re.search(r"tier: signed", fm))
st = read("references", "standard.md")
case("standard.md: finding table", "| Finding | Source | What the tool does |" in st)
case("standard.md: chosen while away, for review", "for his review" in st or "for review" in st)
case("standard.md: what changed versus the old version", "Against the old version" in st)
case("standard.md: numbered standard and source URLs", re.search(r"^1\. ", st, re.M) and st.count("https://") >= 4)
pl = read("references", "plain-language.md")
for line in ["Start by stating the document's purpose and its bottom line.",
             "Express only one idea in each sentence.",
             "Paragraphs should never be longer than 250 words.",
             "Type the salutation on the second line below the address or attention line.",
             "Type correspondence with all elements flush with the left margin (flush left)."]:
    case(f"extract carries: {line[:40]}", line in pl)
allsk = sk + st + pl + "".join(open(os.path.join(SC, f), encoding="utf-8").read() for f in (os.listdir(SC) if os.path.isdir(SC) else []) if f.endswith(".py"))
TERMS = [ln.strip() for ln in open(os.path.join(H, "private", "leak_terms.txt"), encoding="utf-8") if ln.strip() and not ln.startswith("#")] if os.path.isfile(os.path.join(H, "private", "leak_terms.txt")) else []  # private list, never committed
bad = [t for t in TERMS if re.search(r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])", allsk, 0 if t.isupper() else re.I)]
case("no leak term in the skill", not bad, str(bad))
case("no em or en dash in the skill's own text", not re.search("[–—]", sk + st + pl))

shutil.rmtree(TMP, ignore_errors=True)
nbad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    nbad += 0 if k else 1
for n in skips:
    print(f"SKIP  {n} (no renderer: install LibreOffice or Microsoft Word)")
print(f"-> {len(res) - nbad} of {len(res)} pass, {len(skips)} skipped")
sys.exit(1 if nbad or skips else 0)
