#!/usr/bin/env python3
"""Deterministic evals for slide-deck: the deck gate (trace to the script, one point per slide, title, word limit,
no paragraph text, type floor, numbers in the script, real images, contrast), the HTML layout, the PDF read back,
the slide images, and the skill's wiring. Exit 0 = all pass. The PDF and image checks run when a Chrome or Edge
browser is found and are reported as skipped otherwise. Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "slide-deck")
SC = os.path.join(SK, "scripts")
CHECK, BUILD = os.path.join(SC, "deck_check.py"), os.path.join(SC, "build_deck.py")
IN = os.path.join(H, "slide-deck", "inputs")
GARDEN, SAFETY = os.path.join(IN, "garden-club-deck.json"), os.path.join(IN, "safety-meeting-deck.json")
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=240)


T = tempfile.mkdtemp()
for f in os.listdir(IN):  # variants sit beside the script and the image, as a real spec does
    shutil.copy(os.path.join(IN, f), T)
garden = json.load(open(GARDEN, encoding="utf-8"))


def variant(name, fn, base=None):
    d = copy.deepcopy(base or garden)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"))
    return p


def s(i, **kw):
    return lambda d: d["slides"][i].update(**kw)


# 1. The gate
r = run(CHECK, GARDEN)
res.append(("golden garden club deck passes the gate", r.returncode == 0))
r2 = run(CHECK, SAFETY)
res.append(("golden safety meeting deck passes the gate", r2.returncode == 0))
res.append(("a script section with no slide is listed, not failed", r2.returncode == 0 and "Close" in r2.stdout))
bad = {
    "a slide that names no section": s(1, section=""),
    "a slide whose section is not in the script": s(1, section="Budget"),
    "a slide with no title": s(1, title=""),
    "two slides with the same title": s(2, title="Plot fees from March"),
    "a title with two sentences": s(1, title="Plot fees. March"),
    "a title over 12 words": s(1, title="The plot fee for every member of the club rises to $40 a season in March"),
    "a title ending in a period": s(1, title="Plot fees from March."),
    "a title in capitals": s(1, title="PLOT FEES FROM MARCH"),
    "five bullets": s(3, bullets=["9 a.m. to noon", "20 volunteers needed", "Spread mulch", "Fix the compost bins", "Bring gloves"]),
    "a bullet over eight words": s(3, bullets=["Spread mulch with 20 volunteers on the paths today"]),
    "a slide over 40 words": s(3, figure={"value": "20", "label": "volunteers to spread mulch on the paths"},
                               bullets=["Saturday, April 12, 9 a.m. to noon", "Spread mulch on the paths and fix bins", "Bring gloves to the work day at noon", "Lunch on the club for the 20 volunteers"]),
    "a bullet with two sentences (paragraph text)": s(1, bullets=["Was $35. Now $40"]),
    "a bullet that explains": s(1, bullets=["Up $5 because the water bill went up"]),
    "a paragraph field on a slide": s(1, text="The board voted last month to raise the plot fee."),
    "speaker notes on a slide": s(1, notes="Say the water bill went up."),
    "bullet type under 24 point": lambda d: d.update(body_pt=20),
    "title type under 24 point": lambda d: d.update(title_pt=22),
    "a number not in the script": s(1, bullets=["Was $30 a season"]),
    "a number from another section": s(1, bullets=["Sign up closes March 1"]),
    "a bullet in words the section does not use": s(1, bullets=["Compost delivery moves to Thursdays"]),
    "an image file that is not on disk": lambda d: d["slides"][2]["image"].update(file="missing.png"),
    "an image with no alt text": lambda d: d["slides"][2]["image"].update(alt=""),
    "an image from a web address": lambda d: d["slides"][2]["image"].update(file="https://example.com/stock.png"),
    "an image with no source line": lambda d: d["slides"][2]["image"].pop("source"),
    "an em dash": s(1, bullets=["Was $35 " + chr(0x2014) + " a season"]),
    "a semicolon": s(1, bullets=["Was $35; now $40"]),
    "text contrast under 7 to 1": lambda d: d.update(colors={"text": "#888888", "background": "#FFFFFF"}),
    "an unknown slide kind": s(1, kind="agenda"),
    "a script file that is not on disk": lambda d: d.update(script="nowhere.md"),
    "a whole page screenshot shown smaller than its own size": lambda d: d["slides"][2]["image"].update(file="signup-page.png"),
    "slides out of the script's order": lambda d: d["slides"].insert(1, d["slides"].pop(3)),
    # red team regressions, 30 Nov 26
    "a reversed direction (down where the script says up)": s(1, bullets=["Water bill down 18 percent last year"]),
    "a negation the script does not say": s(3, bullets=["9 a.m. to noon", "Bring gloves, lunch not on the club"]),
    "a weekday the script does not say": s(3, title="Work day, Sunday, April 12"),
    "a month the section does not say": s(2, title="Online sign up by April 1"),
    "a hundred, in words": s(3, title="A hundred volunteers, April 12"),
    "a dozen, in words": s(1, bullets=["A dozen plots at $40 a season"]),
    "$40k for $40": s(1, title="Plot fees, $40k a season"),
    "a record claim the script does not make": s(1, title="Record plot fees from March"),
    "a title that explains": s(1, title="Higher fee because of water"),
    "an explaining since": s(1, bullets=["Fee rises since the water bill went up"]),
    "a bullet ending in a period": s(1, bullets=["Was $35 a season."]),
    "a bullet that starts mid sentence": s(1, bullets=["the plot fee from $35 to $40"]),
    "two sentences with no space between": s(3, bullets=["Bring gloves.Lunch is on the club"]),
    "a title in title case": s(1, title="Plot Fees From March"),
    "a double hyphen used as a dash": s(3, bullets=["9 a.m.--noon"]),
    "a working label on a slide": s(3, bullets=["9 a.m. to noon", "Bring gloves, lunch on the club <PERSON>"]),
    "a color with transparency": lambda d: d.update(colors={"text": "#1111111A"}),
    "a color carrying CSS": lambda d: d.update(colors={"background": "#FFFFFF; } .pt { font-size: 9pt"}),
    "a stock image": lambda d: d["slides"][2]["image"].update(source="Stock photo from a free picture site"),
    "a generated image": lambda d: d["slides"][2]["image"].update(source="Made with an AI image generator"),
    "a WebP image": lambda d: d["slides"][2]["image"].update(file="signup-map.webp"),
    # round 2 judge: slides that read the script aloud
    "a line that copies seven words of the script": s(2, bullets=["You pick your plot number on the map"]),
    # figures and bars
    "a figure the section does not say": s(1, figure={"value": "$45", "label": "a season, was $35"}),
    "a figure with no label": s(1, figure={"value": "$40"}),
    "bars with a value the section does not say": lambda d: (d["slides"][1].pop("figure"), d["slides"][1].update(bars=[{"label": "Last season", "value": "$35"}, {"label": "This season", "value": "$45"}])),
    "a bar value too long for the slide": lambda d: (d["slides"][1].pop("figure"), d["slides"][1].update(bars=[{"label": "Last season", "value": "$35 a season"}, {"label": "This season", "value": "$40"}])),
    "one bar alone": lambda d: (d["slides"][1].pop("figure"), d["slides"][1].update(bars=[{"label": "This season", "value": "$40"}])),
    "an image and a figure on one slide": lambda d: d["slides"][1].update(image=d["slides"][2]["image"]),
}
for name, fn in bad.items():
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn))
    res.append((f"gate fails: {name}", r.returncode == 1))
tight = variant("tight", lambda d: (d.update(body_pt=40), d["slides"][2].update(bullets=["Pick your plot number on the map", "Pay the fee and get an email back", "Paper forms still at the shed", "Sign up closes on March 1"])))
r = run(CHECK, tight)
out = r.stdout.lower()
res.append(("a slide that does not fit is told to split, never to shrink", r.returncode == 1 and "split" in out and "shrink" not in out.replace("never shrink", "")))
r = run(CHECK, GARDEN, "--json")
try:
    rep = json.loads(r.stdout)
    res.append(("--json lists each slide with its section and word count", len(rep.get("slides", [])) == 5 and all("words" in x and "section" in x for x in rep["slides"])))
except Exception:
    res.append(("--json lists each slide with its section and word count", False))
four = variant("four_words", s(1, bullets=["Was thirty-five dollars a season"]))
res.append(("a number in words matches the script's digits", run(CHECK, four).returncode == 0))
r = run(CHECK, variant("longword", s(2, bullets=["Visit plots.maplestreetgardenclubsignup.org"])))
res.append(("a word longer than its line fails, so it is never cut off", r.returncode == 1 and "longer than a line" in r.stdout))
good = {
    "9:00 a.m. where the script says 9 a.m.": s(3, bullets=["9:00 a.m. to noon", "Bring gloves, lunch on the club"]),
    "an abbreviated weekday (Sat.)": s(3, title="Work day, Sat. April 12"),
    "a high density screenshot (density 2)": lambda d: d["slides"][2]["image"].update(file="signup-page.png", density=2),
    "a photo shown smaller than its pixels (warning only)": lambda d: d["slides"][2]["image"].update(file="signup-page.png", source="Photo of the plot map, taken by the speaker"),
    "a phrasal 'sign up' is not a direction": s(4, bullets=["$40 a plot", "Sign up online by March 1"]),
    "bars drawn from the section's own numbers": lambda d: (d["slides"][1].pop("figure"), d["slides"][1].update(bars=[{"label": "Last season", "value": "$35"}, {"label": "This season", "value": "$40"}])),
}
for name, fn in good.items():
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn))
    res.append((f"gate passes: {name}", r.returncode == 0))


# Wording rules, the author's decision of 3 Dec 26: a title names the topic, a bullet starts with the verb
def fails_with(name, fn, words, base=None):
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn, base))
    return r.returncode == 1 and all(w in r.stdout for w in words)


for w in ("I", "we", "you", "our", "my", "us", "your", "let's", "We", "Our", "Let's"):
    res.append((f"gate fails: a title in the presenter's voice ('{w}')",
                fails_with(f"voice_{w}", s(1, title=f"Plot fees for {w}" if w not in ("Let's", "let's") else f"{w} plot fees"),
                           ["first or second person"])))
for name, t in (("a title over 6 words", "Plot fee and water bill for two plots"),
                ("a title with a linking verb", "Plot fees are $40 from March"),
                ("a title with a helping verb", "Plot fees will rise in March"),
                ("a title with a past tense verb", "Water bill went up 18 percent"),
                ("a title with a contraction", "Plot fees'll rise in March")):
    res.append((f"gate fails: {name}", fails_with(name, s(1, title=t), ["topic"])))
for w in ("It", "This", "We", "I", "You", "They", "He", "She", "The tool", "This tool"):
    res.append((f"gate fails: a bullet that starts with its subject ('{w}')",
                fails_with(f"subj_{w}", s(2, bullets=[f"{w} picks the plot on the map"]), ["starts with", "verb"])))
for name, fn in (("a topic title with an infinitive ('How to get the email back')", s(2, title="How to get the email back")),
                 ("a bullet that starts with These or Items", s(2, bullets=["These plots on the map", "Itemized fee by email"])),
                 ("title case when the deck sets title_style title",
                  lambda d: (d.update(title_style="title"), [x.update(title=t) for x, t in zip(d["slides"], (
                      "Spring Update", "Plot Fees From March", "Online Sign Up by March 1", "Work Day, Saturday, April 12",
                      "Plot, Sign Up, and April 12"))])),
                 ("sentence case when the deck sets title_style sentence", lambda d: d.update(title_style="sentence"))):
    res.append((f"gate passes: {name}", run(CHECK, variant(re.sub(r"\W+", "_", name), fn)).returncode == 0))
res.append(("gate fails: sentence case when the deck sets title_style title",
            fails_with("ts_title_bad", lambda d: d.update(title_style="title"), ["title case"])))
res.append(("gate fails: a title_style that is neither sentence nor title",
            fails_with("ts_unknown", lambda d: d.update(title_style="headline"), ["title_style"])))
sys.path.insert(0, SC)
try:
    import deck_lib as DL
    res.append(("'No one' carries no number", DL.numbers("No one needs new gloves") == set()))
except Exception:
    res.append(("'No one' carries no number", False))
# a gap mark left open in the script, and two year headings that must stay apart
txt0 = open(os.path.join(IN, "garden-club-script.md"), encoding="utf-8").read()
open(os.path.join(T, "gap-script.md"), "w", encoding="utf-8").write(txt0.replace("Members who garden", "[GAP: confirm the two plot price] Members who garden"))
res.append(("gate fails: a slide whose section has an open gap mark", run(CHECK, variant("gap", lambda d: d.update(script="gap-script.md"))).returncode == 1))
open(os.path.join(T, "years.md"), "w", encoding="utf-8").write("# Budget talk\n\n## 2024 budget\nIn 2024 we spent $4,860 on seed.\n\n## 2025 budget\nIn 2025 we spent $6,200 on seed.\n")
yr = {"title": "Budget", "script": "years.md", "slides": [{"section": "2024 budget", "title": "2024: $6,200 spent on seed"}]}
json.dump(yr, open(os.path.join(T, "years_bad.json"), "w", encoding="utf-8"))
yr["slides"][0]["title"] = "2024: $4,860 spent on seed"
json.dump(yr, open(os.path.join(T, "years_good.json"), "w", encoding="utf-8"))
res.append(("year headings stay apart: the other year's figure fails", run(CHECK, os.path.join(T, "years_bad.json")).returncode == 1))
res.append(("year headings stay apart: the section's own figure passes", run(CHECK, os.path.join(T, "years_good.json")).returncode == 0))
r = run(CHECK, SAFETY, "--trace")
res.append(("--trace prints each slide line beside its script sentence", r.returncode == 0 and "script: In August there were 4 break-ins" in r.stdout))

# 2. The layout
out = os.path.join(T, "out")
r = run(BUILD, GARDEN, "--out", out, "--no-pdf")
html = glob.glob(os.path.join(out, "*.html"))
h = open(html[0], encoding="utf-8").read() if html else ""
res.append(("build writes the HTML", r.returncode == 0 and bool(h)))
res.append(("16:9 slide pages, 13.333 by 7.5 inches", "size: 13.333in 7.5in" in h))
plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h).replace(" ", " "))
res.append(("every title and bullet is on its slide", all(x["title"] in plain and all(b in plain for b in x.get("bullets", [])) for x in garden["slides"])))
res.append(("one page per slide", h.count('class="slide') == len(garden["slides"])))
sizes = [(m.group(1), int(m.group(2))) for m in re.finditer(r"\.([\w-]+)\s*\{[^}]*?font-size:\s*(\d+)pt", h)]
res.append(("no slide text under 24 point except the 16 point footer", sizes and all(pt >= 24 or (cls == "foot" and pt >= 16) for cls, pt in sizes)))
res.append(("sans serif type", re.search(r"font-family:[^;]*sans-serif", h) is not None))
res.append(("the image is embedded with its alt text", "data:image/png;base64," in h and 'alt="The plot map' in h))
res.append(("slide numbers on every slide", "1 of 5" in h and "5 of 5" in h))
res.append(("a number stays with its unit", "9 a.m." in h or "9&nbsp;a.m." in h))
res.append(("no animation or transition", "animation" not in h and "transition" not in h))
res.append(("no label line unless asked", "Drafted with AI assistance" not in h))
res.append(("a figure prints its number large with its label", 'class="fv">$40<' in h and re.search(r"\.fv\s*\{[^}]*font-size:\s*96pt", h) is not None))
r = run(BUILD, SAFETY, "--out", os.path.join(T, "bars"), "--no-pdf")
hb = open(glob.glob(os.path.join(T, "bars", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("bars draw one bar per value, longest for the largest, each with its value", hb.count('class="fill"') == 2 and 'width:70.0%' in hb and 'class="bv">11<' in hb))
r = run(BUILD, GARDEN, "--out", os.path.join(T, "lab"), "--no-pdf", "--label")
hl = open(glob.glob(os.path.join(T, "lab", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("label line on every slide when asked", hl.count("Drafted with AI assistance (Dolan AI). The author owns the words.") >= len(garden["slides"])))
res.append(("build refuses a spec that fails the gate", run(BUILD, variant("b_bad", bad["a number not in the script"]), "--out", os.path.join(T, "bb"), "--no-pdf").returncode != 0
            and not glob.glob(os.path.join(T, "bb", "*.html"))))

# 3. The PDF and slide images, when a browser is present
sys.path.insert(0, SC)
try:
    import deck_lib
    browser = deck_lib.find_browser()
except Exception:
    browser = None
if browser:
    rel = os.path.relpath(os.path.join(T, "pdfrel"))
    r0 = run(BUILD, GARDEN, "--out", rel, "--png")
    res.append(("a relative --out still makes the PDF", r0.returncode == 0 and len(glob.glob(os.path.join(T, "pdfrel", "*.pdf"))) == 1))
    res.append(("a relative --out still makes every slide image", len(glob.glob(os.path.join(T, "pdfrel", "_slides", "*.png"))) == len(garden["slides"])))
    r = run(BUILD, GARDEN, "--out", os.path.join(T, "pdf"), "--png")
    pdfs = glob.glob(os.path.join(T, "pdf", "*.pdf"))
    res.append(("PDF built and read back", r.returncode == 0 and len(pdfs) == 1 and "read back" in r.stdout.lower()))
    try:
        from pypdf import PdfReader
        rd = PdfReader(pdfs[0])
        res.append(("PDF has one page per slide", len(rd.pages) == len(garden["slides"])))
        res.append(("PDF pages are 960 by 540 points", {(round(float(p.mediabox.width)), round(float(p.mediabox.height))) for p in rd.pages} == {(960, 540)}))
        res.append(("each slide's title is on its own page", all(re.sub(r"\W", "", x["title"]) in re.sub(r"\W", "", rd.pages[i].extract_text() or "") for i, x in enumerate(garden["slides"]))))
    except Exception as e:
        res.append((f"PDF readable ({e})", False))
    pngs = glob.glob(os.path.join(T, "pdf", "_slides", "*.png"))
    res.append(("one image per slide for the visual reviewer", len(pngs) == len(garden["slides"])))
    two = variant("two_slides", lambda d: d.update(slides=d["slides"][:2]))
    r = run(BUILD, two, "--out", os.path.join(T, "pdf"), "--png")
    res.append(("a later build clears the earlier build's slide images", r.returncode == 0 and len(glob.glob(os.path.join(T, "pdf", "_slides", "*.png"))) == 2))
else:
    print("SKIP  PDF and slide image checks: no Chrome or Edge found")

# 4. Wiring
p = os.path.join(SK, "SKILL.md")
txt = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: slide-deck\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/slide-deck.md", "reads the override"),
                    ("Reference/Exemplars/slide-deck/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("Format", "reads the rules file's Format line"),
                    ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("visual-reviewer", "runs the visual reviewer"), ("evidence-reviewer", "runs the evidence reviewer on the trace"), ("--trace", "prints the trace"), ("every image the spec names", "saves the images with the deck"), ("not blocking", "says which visual findings block"),
                    ("<this skill's folder>/scripts/", "script paths"), ("python3", "python3 throughout"),
                    ("Label assisted work", "labeling"), ("script first", "script first")):
    res.append((label, need.lower() in txt.lower() if label == "script first" else need in txt))
res.append(("'Ask me each time' means ask before each product", '"Ask me each time" means ask before each product, and the answer covers that product only.' in txt and "ask once" not in txt.split("Ask me each time")[1][:80]))
std = open(os.path.join(SK, "references", "standard.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "references", "standard.md")) else ""
spec_md = open(os.path.join(SK, "references", "spec.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "references", "spec.md")) else ""
res.append(("SKILL.md: titles name the topic, never a sentence in the presenter's voice", "names the slide's topic" in txt and "plain statement" not in txt))
res.append(("SKILL.md: bullets start with the verb", "start with the verb" in txt))
res.append(("SKILL.md: plain words a new user knows, no product jargon", "Plain words" in txt and "jargon" in txt))
res.append(("SKILL.md: most important first, and all of what something does", "most important" in txt and "cover all of it" in txt))
res.append(("SKILL.md and spec.md: title_style in the override", "title_style" in txt and '"title_style"' in spec_md))
res.append(("standard.md records the 3 Dec 26 change over Garner and Alley", "3 Dec 26" in std and "Garner" in std and "names the slide's topic" in std))
res.append(("cites the research it stands on", all(n in txt for n in ("Mayer", "Kosslyn", "Garner", "Digital.gov", "Accessible Slidedecks"))))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("spec reference ships", os.path.exists(os.path.join(SK, "references", "spec.md"))))
res.append(("no em or en dashes in the skill", "—" not in txt and "–" not in txt))
cases = json.load(open(os.path.join(H, "slide-deck", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "slide-deck", "cases.json")) else []
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:slide-deck"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))
res.append(("no semicolons in script output", ";" not in r.stdout + run(CHECK, variant("semi_out", bad["a number not in the script"])).stdout))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
