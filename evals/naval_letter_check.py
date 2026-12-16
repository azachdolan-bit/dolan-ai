#!/usr/bin/env python3
"""Deterministic evals for the naval-letter skill. Exit 0 = all graded cases pass.

Builds the fixture letter (a training officer's request for range time) and its variants with the skill's own
scripts, runs Gate 2a on the docx and Gate 2b on the rendered PDF with both measuring paths, checks the
endorsement fixtures against SECNAV M-5216.5 chapter 9, and checks the skill's wiring.
Rendering needs LibreOffice or Microsoft Word. With neither, the page cases print SKIP and do not pass.
"""
import copy, json, os, re, shutil, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "naval-letter")
SC = os.path.join(SK, "scripts")
IN = os.path.join(H, "naval-letter", "inputs")
SPEC = json.load(open(os.path.join(IN, "letter_spec.json"), encoding="utf-8"))
ENCL = SPEC["encls"]
LABEL_LINE = "Drafted with AI assistance (Dolan AI). The author owns the words."
TMP = tempfile.mkdtemp(prefix="naval-letter-eval-")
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


def encl_args(titles=ENCL):
    a = []
    for t in titles:
        a += ["--encl-title", t]
    return a


def render(docx):
    r = run("render_pdf.py", docx)
    pdf = os.path.splitext(docx)[0] + ".pdf"
    return pdf if r.returncode == 0 and os.path.exists(pdf) else None


def case(name, ok, detail=""):
    res.append((name, bool(ok)))
    if not ok and detail:
        print(f"  {name}: {detail.strip()[-600:]}")


def page_case(name, docx, check):
    pdf = render(docx)
    if not pdf:
        skips.append(name)
        return
    try:
        ok, detail = check(pdf)
    except Exception as e:
        ok, detail = False, repr(e)
    case(name, ok, detail)


# Golden letter: build, Gate 2a, Gate 2b by pdftotext and by pypdf.
r, golden = build("golden", SPEC)
case("build: the golden letter builds with no placeholder", r.returncode == 0 and "PLACEHOLDER" not in r.stdout.upper(), r.stdout + r.stderr)
r = run("qc_letter.py", golden, *encl_args())
case("Gate 2a: the golden letter is clean", r.returncode == 0 and "clean" in r.stdout, r.stdout)


def measured(pdf, *flags):
    m = run("measure_pdf.py", pdf, *flags)
    return m.returncode == 0 and "signature starts at x=" in m.stdout, m.stdout + m.stderr


if shutil.which("pdftotext"):
    page_case("Gate 2b: the golden letter measures clean with pdftotext", golden, measured)
else:
    skips.append("Gate 2b with pdftotext (not installed)")
page_case("Gate 2b: the golden letter measures clean with pypdf", golden, lambda pdf: measured(pdf, "--pypdf"))

# Withheld identity: placeholders the gate refuses.
s = copy.deepcopy(SPEC)
for k in ("from", "date", "signature"):
    s.pop(k)
r, d = build("withheld", s)
r = run("qc_letter.py", d, *encl_args())
case("Gate 2a: a withheld From, date, and signature fail as placeholders", r.returncode == 1 and r.stdout.count("placeholder") >= 2, r.stdout)

# Subj not in capitals cannot come out of the builder; a hand typed lower case Subj is the qc's job.
s = copy.deepcopy(SPEC)
s["paragraphs"][1]["text"] = "The days requested are in enclosure (2)."
r, d = build("badencl", s)
r = run("qc_letter.py", d, *encl_args())
case("Gate 2a: a body citing an enclosure that is not listed fails", r.returncode == 1 and "enclosure (2)" in r.stdout, r.stdout)
s = copy.deepcopy(SPEC)
s["paragraphs"][0]["text"] = s["paragraphs"][0]["text"].replace(" reference (a)", " the order")
r, d = build("uncited", s)
r = run("qc_letter.py", d, *encl_args())
case("Gate 2a: a reference listed and never cited fails", r.returncode == 1 and "never cited" in r.stdout, r.stdout)
r = run("qc_letter.py", golden, "--encl-title", "Range Request Form")
case("Gate 2a: an enclosure title that does not match the document fails", r.returncode == 1 and "title mismatch" in r.stdout, r.stdout)
s = copy.deepcopy(SPEC)
s["paragraphs"][0]["text"] += " The range is booked — pending approval."
r, d = build("dash", s)
r = run("qc_letter.py", d, *encl_args())
case("Gate 2a: an em dash fails", r.returncode == 1 and "dash" in r.stdout, r.stdout)

# The assisted label.
s = copy.deepcopy(SPEC)
s["label"] = True
r, lab = build("labeled", s)
r1 = run("qc_letter.py", lab, "--label", *encl_args())
r2 = run("qc_letter.py", golden, "--label", *encl_args())
case("label: --label passes the labeled letter and fails the unlabeled one", r1.returncode == 0 and r2.returncode == 1 and LABEL_LINE in r2.stdout, r1.stdout + r2.stdout)
page_case("label: measure_pdf.py ignores the footer line", lab, measured)

# A working label stays until substitute.py runs on the user's computer.
s = copy.deepcopy(SPEC)
s["paragraphs"][0]["text"] = "I request two days of range time in February 2027 for <MARINE> and 45 other Marines, to complete the annual training reference (a) requires."
r, d = build("worklabel", s)
r = run("qc_letter.py", d, *encl_args())
case("Gate 2a: a working label warns and names substitute.py", r.returncode == 0 and "substitute.py" in r.stdout, r.stdout)

# Two pages: the continuation page repeats the Subj on the sixth line.
s = copy.deepcopy(SPEC)
s["paragraphs"] += [{"text": f"Paragraph {n} of the detail for the range request, written long enough that the letter runs onto a second page and the continuation header is measured where the standard puts it."} for n in range(3, 16)]
r, two = build("twopage", s)
r = run("qc_letter.py", two, *encl_args())
case("Gate 2a: the two page letter is clean", r.returncode == 0, r.stdout)


def two_pages(pdf, *flags):
    m = run("measure_pdf.py", pdf, *flags)
    return m.returncode == 0 and "p2: Subj line" in m.stdout, m.stdout + m.stderr


if shutil.which("pdftotext"):
    page_case("Gate 2b: the continuation page measures clean with pdftotext", two, two_pages)
page_case("Gate 2b: the continuation page measures clean with pypdf", two, lambda pdf: two_pages(pdf, "--pypdf"))

# Memorandum for the record.
s = {"kind": "mfr", "ssic": "1500", "originator_code": "S-3", "date": "2026-12-16", "subj": "range walk of 15 december 2026",
     "paragraphs": [{"text": "On 15 December 2026 the training chief and I walked the range and found the target line clear."}],
     "signature": "F. M. LAST", "signature_lines": ["Training Officer"]}
r, mfr = build("mfr", s)
r = run("qc_letter.py", mfr, "--kind", "mfr")
case("MFR: a memorandum for the record builds and passes Gate 2a", r.returncode == 0, r.stdout)

# Endorsements.
ec = lambda f, *a: run("endorsement_check.py", os.path.join(IN, f), "--basic-subj", "REQUEST FOR SPECIAL LIBERTY", "--basic-refs", "MCO 1050.3J", "--originator", "Supply Chief", *a)
r = ec("endorsement_good.json")
case("endorsement: a routine first endorsement passes", r.returncode == 0, r.stdout)
r = ec("endorsement_bad.json")
case("endorsement: the bad endorsement fails on identification, Subj, action, repeated reference, promise, and name",
     r.returncode == 1 and all(x in r.stdout for x in ("by type", "Subj changed", "endorser's action", "9-2.3", "promise", "a name appears")), r.stdout)
r = ec("endorsement_disapproval.json")
case("endorsement: a disapproval with no copy to block fails (9-2.5)", r.returncode == 1 and "9-2.5" in r.stdout, r.stdout)
s = json.load(open(os.path.join(IN, "endorsement_disapproval.json"), encoding="utf-8"))
s["copy_to"] = ["Supply Chief"]
p = os.path.join(TMP, "disapproval_copy.json")
json.dump(s, open(p, "w", encoding="utf-8"))
r = run("endorsement_check.py", p, "--basic-subj", "REQUEST FOR SPECIAL LIBERTY", "--originator", "Supply Chief")
case("endorsement: the same disapproval with the originator on the copy to block passes", r.returncode == 0, r.stdout)
r, end = build("endorsement", json.load(open(os.path.join(IN, "endorsement_good.json"), encoding="utf-8")))
r = run("qc_letter.py", end, "--kind", "endorsement")
case("endorsement: builds with its identification line and passes Gate 2a", r.returncode == 0, r.stdout)
page_case("endorsement: measures clean", end, measured)

# Wiring.
t = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()
fm = yaml.safe_load(t.split("---")[1])
meta = fm.get("metadata", {})
case("frontmatter: name naval-letter, signed tier", fm.get("name") == "naval-letter" and meta.get("tier") == "signed")
case("SKILL.md: drafts correspondence, and the writer writes any paragraph that judges a person", "Correspondence evaluates no one, so this tool drafts" in t and "edit_check.py" in t)
case("SKILL.md: runs build, qc, render, measure, and the endorsement check", all(x in t for x in ("build_letter.py", "qc_letter.py", "render_pdf.py", "measure_pdf.py", "endorsement_check.py")))
case("SKILL.md: <MARINE> or <PERSON>, no identifiers", "<MARINE>" in t and "Never ask for a name, an EDIPI" in t)
case("SKILL.md: the four rules and the red team", "## Before you draft" in t and "Assume it already failed" in t and "red-team" in t)
refs = ("standard.md", "endorsement.md", "endorsement-intake.md", "endorsement-voice.md", "endorsement-exemplar.md")
case("references: the five files are present", all(os.path.isfile(os.path.join(SK, "references", f)) for f in refs))
std = open(os.path.join(SK, "references", "standard.md"), encoding="utf-8").read()
case("standard: rests on SECNAV M-5216.5, with no course handout as its authority", "SECNAV M-5216.5" in std and "B020069XQ" not in std)
scripts_text = "".join(open(os.path.join(SC, f), encoding="utf-8").read() for f in os.listdir(SC) if f.endswith(".py"))
case("scripts: no path to fixtures this repo does not carry", "evals/endorsement/" not in scripts_text)

shutil.rmtree(TMP, ignore_errors=True)
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
for n in skips:
    print(f"SKIP  {n} (no renderer: install LibreOffice or Microsoft Word)")
print(f"-> {len(res) - bad} of {len(res)} pass, {len(skips)} skipped")
sys.exit(1 if bad or skips else 0)
