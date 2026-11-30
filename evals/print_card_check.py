#!/usr/bin/env python3
"""Deterministic evals for print-card: the card gate, the HTML layout, the PDF read back, the page images, and
the skill's wiring. Exit 0 = all pass. The PDF and image checks run when a Chrome or Edge browser is found and
are reported as skipped otherwise. Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "print-card")
SC = os.path.join(SK, "scripts")
CHECK, BUILD = os.path.join(SC, "card_check.py"), os.path.join(SC, "build_cards.py")
IN = os.path.join(H, "print-card", "inputs")
SRC, FLASH, REF = os.path.join(IN, "source.md"), os.path.join(IN, "flash-deck.json"), os.path.join(IN, "reference-card.json")
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=180)


T = tempfile.mkdtemp()
flash = json.load(open(FLASH, encoding="utf-8"))


def variant(name, fn, base=None):
    d = copy.deepcopy(base or flash)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"))
    return p


# 1. The gate
res.append(("golden flash deck passes the gate", run(CHECK, FLASH, "--source", SRC).returncode == 0))
res.append(("golden reference card passes the gate", run(CHECK, REF, "--source", SRC).returncode == 0))
bad = {
    "a back not in the source": lambda d: d["cards"][1].update(back="$40"),
    "a card with no locator": lambda d: d["cards"][2].update(locator=""),
    "a back too long for the card at 12 point": lambda d: d["cards"][3].update(back=" ".join(["only before 9 a.m. or after 6 p.m."] * 12)),
    "body type under 12 point": lambda d: d.update(font_pt=10),
    "an unknown size": lambda d: d.update(size="2x2"),
    "an unknown type": lambda d: d.update(type="poster"),
    "a front that prints its own answer": lambda d: d["cards"][1].update(front="Plot fee per season, $35?"),
    "an em dash": lambda d: d["cards"][0].update(front="Plot size — in feet?"),
}
for name, fn in bad.items():
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn), "--source", SRC)
    res.append((f"gate fails: {name}", r.returncode == 1))
r = run(CHECK, variant("too_long", bad["a back too long for the card at 12 point"]), "--source", SRC)
res.append(("a card that does not fit is told to split, never shrunk", "split" in r.stdout.lower() and "shrink" not in r.stdout.lower().replace("never shrink", "")))
cue = variant("cue14", lambda d: d.update(type="cue", font_pt=14, cards=[{"text": "Open with the plot fee: $35", "locator": "Section 1"}]))
res.append(("cue cards under 18 point fail", run(CHECK, cue, "--source", SRC).returncode == 1))
refbad = variant("ref_unknown_format", lambda d: d.update(format="mindmap"), json.load(open(REF, encoding="utf-8")))
res.append(("reference format outside steps, checklist, decision fails", run(CHECK, refbad, "--source", SRC).returncode == 1))
refline = variant("ref_line", lambda d: d["cards"][0]["lines"].__setitem__(1, "dig the soil to 12 inches"), json.load(open(REF, encoding="utf-8")))
res.append(("a reference line not in the source fails", run(CHECK, refline, "--source", SRC).returncode == 1))

# 2. The layout
out = os.path.join(T, "out")
r = run(BUILD, FLASH, "--out", out, "--no-pdf")
html = glob.glob(os.path.join(out, "*.html"))
h = open(html[0], encoding="utf-8").read() if html else ""
res.append(("build writes the HTML", r.returncode == 0 and bool(h)))
res.append(("letter pages sized in inches", "size: 8.5in 11in" in h))
plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h).replace(" ", " "))
res.append(("every front and back is on the sheet", all(c["front"] in plain and c["back"] in plain for c in flash["cards"])))
res.append(("duplex starts with an alignment test sheet", h.find("Alignment test") != -1 and h.find("Alignment test") < h.find(flash["cards"][0]["front"])))
res.append(("cut marks drawn on sheets", "cut" in h))
res.append(("body type is 12 point or more everywhere", all(int(x) >= 12 for x in re.findall(r"font-size:\s*(\d+)pt", h) if int(x) not in (8, 9)) and re.search(r"font-size:\s*12pt", h)))
m = re.findall(r'data-page="(\w+)-(\d+)" data-order="([^"]+)"', h)
fronts = {p: o.split(",") for k, p, o in m if k == "front"}
backs = {p: o.split(",") for k, p, o in m if k == "back"}


def mirrored(f, b, cols=2):
    rows_f = [f[i:i + cols] for i in range(0, len(f), cols)]
    rows_b = [b[i:i + cols] for i in range(0, len(b), cols)]
    return all(rb == list(reversed(rf + [""] * (cols - len(rf))))[:len(rb)] or rb == list(reversed(rf)) for rf, rb in zip(rows_f, rows_b))


res.append(("backs mirrored for a long edge flip (wallet, two across)", fronts and all(mirrored(fronts[p], backs.get(p, [])) for p in fronts)))
r = run(BUILD, FLASH, "--out", os.path.join(T, "lab"), "--no-pdf", "--label")
hl = open(glob.glob(os.path.join(T, "lab", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("label line on each sheet when asked", hl.count("Drafted with AI assistance (Dolan AI). The author owns the words.") >= 2))
stock = variant("stock", lambda d: d.update(mode="stock", size="4x6", duplex=False))
r = run(BUILD, stock, "--out", os.path.join(T, "stock"), "--no-pdf")
hs = open(glob.glob(os.path.join(T, "stock", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("stock mode: one card per page at the card's size", "size: 6in 4in" in hs and hs.count('class="page') == len(flash["cards"])))
res.append(("build refuses a spec that fails the gate", run(BUILD, variant("b_bad", bad["body type under 12 point"]), "--out", os.path.join(T, "bb"), "--no-pdf").returncode != 0))

res.append(("every face carries its card number, front Q n/N and back A n/N", "Q 1/11" in h and "A 1/11" in h and "Q 11/11" in h))
res.append(("a number stays with its unit (no break inside 10 feet)", "10 feet" in h))
res.append(("crop marks sit outside the cards, no dashed card border", 'class="crop' in h and "dashed" not in h))
res.append(("the alignment sheet has a blank back", h.count('data-page="align-') == 2))

# 3. The PDF and page images, when a browser is present
sys.path.insert(0, SC)
try:
    import build_cards as BC
    browser = BC.find_browser()
except Exception:
    browser = None
if browser:
    rel = os.path.relpath(os.path.join(T, "pdfrel"))
    r0 = run(BUILD, FLASH, "--out", rel)
    res.append(("a relative --out still makes the PDF", r0.returncode == 0 and len(glob.glob(os.path.join(T, "pdfrel", "*.pdf"))) == 1))
    r = run(BUILD, FLASH, "--out", os.path.join(T, "pdf"), "--png")
    pdfs = glob.glob(os.path.join(T, "pdf", "*.pdf"))
    res.append(("PDF built and read back", r.returncode == 0 and len(pdfs) == 1 and "read back" in r.stdout.lower()))
    try:
        from pypdf import PdfReader
        rd = PdfReader(pdfs[0])
        sizes = {(round(float(p.mediabox.width)), round(float(p.mediabox.height))) for p in rd.pages}
        res.append(("PDF pages are letter", sizes == {(612, 792)}))
        res.append(("PDF page count: alignment sheet and its blank back, then fronts and backs (even, so a whole file duplex print pairs)", len(rd.pages) == 2 + 2 * -(-len(flash["cards"]) // 10)))
    except Exception as e:
        res.append((f"PDF readable ({e})", False))
    pngs = glob.glob(os.path.join(T, "pdf", "_pages", "*.png"))
    res.append(("one page image per page for the visual reviewer", len(pngs) == 2 + 2 * -(-len(flash["cards"]) // 10)))
else:
    print("SKIP  PDF and page image checks: no Chrome or Edge found")

# 4. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: print-card\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/print-card.md", "reads the override"),
                    ("Reference/Exemplars/print-card/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("visual-reviewer", "runs the visual reviewer"), ("print/", "saves to print"), ("not blocking", "says which visual findings block"), ("<this skill's folder>/scripts/", "script paths")):
    res.append((label, need in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("Kornell", "UKAAF", "Rossett"))))
res.append(("one deck, shuffled, never small stacks", re.search(r"(?i)small stacks", txt) is not None))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("memorize inventory import", os.path.exists(os.path.join(SC, "from_inventory.py"))))
res.append(("no em or en dashes", "—" not in txt and "–" not in txt))
cases = json.load(open(os.path.join(H, "print-card", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "print-card", "cases.json")) else []
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:print-card"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

# memorize import
inv = os.path.join(H, "memorize", "inputs", "inventory.json")
fi = os.path.join(SC, "from_inventory.py")
if os.path.exists(fi):
    sp = os.path.join(T, "from_inv.json")
    r = run(fi, inv, "--out", sp, "--size", "4x6")
    d = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    whole = [x for x in json.load(open(inv, encoding="utf-8"))["items"] if not x.get("parent")]
    res.append(("inventory import: one flash card per whole item, back verbatim", len(d.get("cards", [])) == len(whole)))
    res.append(("imported deck passes the gate", run(CHECK, sp, "--source", os.path.join(H, "memorize", "inputs", "source.md")).returncode == 0))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
