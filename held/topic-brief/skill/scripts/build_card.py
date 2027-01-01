#!/usr/bin/env python3
"""Build a keyword cue card from a small JSON file and check it.

Usage: python3 build_card.py <card.json> <out.html> [--script <script.md>] [--pdf <out.pdf>] [--label]
       python3 build_card.py --cue-spec <print-card spec.json> --script <script.md>

card.json: {"title": "...", "size": "5x3", "faces": [{"lines": [{"t": "0:00", "text": "keywords"},
            {"quote": "exact words", "cite": "source"}]}]}
Keyword lines and quotes print at 18 point, the large print floor print-card sets for cue cards. Citations,
the face number, and the label print at 9 point.
Checks (after speaker notes guidance: key words and phrases, not sentences, large print, one side, numbered,
only an exact quotation written in full, with its citation):
  1. no keyword line over eight words      2. no face over the lines its card holds at 18 point (wrapped lines
     counted, a quote counting its citation). A face that does not fit is split, never shrunk.
  3. time marks in order across faces     4. every quote carries a citation
  5. with --script: every quote is word for word in the script's spoken sections, every card time mark is one of
     the script's marks, and no card line carries a line from the script's lines not to say
  6. no em or en dashes   7. no clock time in m:ss form in a keyword line (9:40 p.m. and 2140 are fine)
  8. a time mark on every face
--cue-spec checks a print-card cue spec before print-card's own gate: every card's text is in the script's spoken
sections, none carries a line not to say, and every locator is one of the script's section headings.
Writes the HTML (one face per page at the card size) whatever the checks say. Writes the PDF with Playwright's
Chromium when it is installed. --label prints "Drafted with AI assistance (Dolan AI). The author owns the words."
at the foot of every face. Exit 0 when every check passes, 1 otherwise."""
import argparse, html, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brief_check import TIMED, forbidden, spoken_text  # noqa: E402

PT = 18
LINE_PT = PT * 1.25
CHAR_PT = PT * 0.5
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."


def norm(t):
    t = t.replace("’", "'").replace("“", '"').replace("”", '"')
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", t.lower()).split())


def mmss(s):
    m, sec = s.split(":")
    return int(m) * 60 + int(sec)


def size_of(card):
    w, h = (float(x) for x in (card.get("size") or "5x3").lower().split("x"))
    return max(w, h), min(w, h)


def capacity(card):
    """Printed lines a face holds at 18 point, and characters on a line beside the time column."""
    w, h = size_of(card)
    lines = math.floor((h * 72 - 0.36 * 72 - 24) / LINE_PT)
    chars = math.floor((w - 0.44 - 0.8) * 72 / CHAR_PT)
    return lines, chars


def units(line, chars):
    if "quote" in line:
        return math.ceil((len(line["quote"]) + 2) / chars) + 1
    return max(1, math.ceil(len(line.get("text", "")) / chars))


def check(card, script=None):
    res = []

    def ok(c, m):
        res.append((bool(c), m))

    faces = card.get("faces", [])
    ok(faces, "the card has at least one face")
    cap, chars = capacity(card)
    long_lines, marks, uncited, all_text = [], [], [], json.dumps(card, ensure_ascii=False)
    for fi, f in enumerate(faces, 1):
        lines = f.get("lines", [])
        need = sum(units(ln, chars) for ln in lines)
        ok(need <= cap, "face %d fits: %d of %d printed lines at 18 point, a quote counting its wrap and citation" % (fi, need, cap))
        for ln in lines:
            if "quote" in ln:
                if not ln.get("cite"):
                    uncited.append(ln["quote"][:40])
                continue
            nw = len(ln.get("text", "").split())
            if nw > 8:
                long_lines.append("face %d: %s (%d words)" % (fi, ln.get("text", "")[:40], nw))
            if ln.get("t"):
                marks.append(mmss(ln["t"]))
    clock = [ln.get("text", "") for f in faces for ln in f.get("lines", []) if "quote" not in ln and re.search(r"(?<![\d:])\d{1,2}:\d{2}(?![\d:])(?!\s*[ap]\.?m\b)", ln.get("text", ""), re.I)]
    ok(not clock, "no clock time written as m:ss in a keyword line, where it reads as a pacing mark (write 0230)" + (". " + " | ".join(clock) if clock else ""))
    unmarked = [str(i) for i, f in enumerate(faces, 1) if not any(ln.get("t") for ln in f.get("lines", []))]
    ok(not unmarked, "every face carries at least one time mark" + (". Face " + ", ".join(unmarked) if unmarked else ""))
    ok(not long_lines, "every keyword line is eight words or fewer" + (". " + " | ".join(long_lines) if long_lines else ""))
    ok(marks == sorted(marks), "time marks run in order across the faces")
    ok(not uncited, "every quote carries its citation" + (". " + " | ".join(uncited) if uncited else ""))
    if script:
        s = norm(spoken_text(script))
        bad = [ln["quote"] for f in faces for ln in f.get("lines", []) if "quote" in ln and norm(ln["quote"]) not in s]
        ok(not bad, "every quote on the card is word for word in the script" + (". Not found: " + " | ".join(bad) if bad else ""))
        said = [ln.get("quote") or ln.get("text", "") for f in faces for ln in f.get("lines", [])]
        hit = [x for x in forbidden(script) if any(norm(x) in norm(c) or (len(norm(c)) > 12 and norm(c) in norm(x)) for c in said)]
        ok(not hit, "no card line carries a line from lines not to say" + (". Found: " + " | ".join(hit) if hit else ""))
        smarks = set(mmss(m) for m in re.findall(r"^##.*?(\d{1,2}:\d{2})\s*$", script, re.M))
        stray = [m for m in marks if m not in smarks]
        ok(not stray, "every time mark on the card is one of the script's section marks" + (". Stray: " + ", ".join("%d:%02d" % (m // 60, m % 60) for m in stray) if stray else ""))
    ok(not re.search("[–—]", all_text), "no em or en dashes")
    return res


def check_cue_spec(spec, script):
    """A print-card cue spec, checked against the script before print-card's own gate."""
    res = []
    s = norm(spoken_text(script))
    heads = {norm(m) for m in re.findall(r"^##\s+(.*?)\s*$", script, re.M) if TIMED.search(m)}
    bad, banned, loc = [], [], []
    for i, c in enumerate(spec.get("cards", []), 1):
        tx = c.get("text", "")
        if norm(tx) not in s:
            bad.append("card %d" % i)
        if any(norm(x) in norm(tx) or (len(norm(tx)) > 12 and norm(tx) in norm(x)) for x in forbidden(script)):
            banned.append("card %d" % i)
        if norm(c.get("locator", "")) not in heads:
            loc.append("card %d: %s" % (i, c.get("locator", "")[:40]))
    res.append((not bad, "every cue line is quoted from the script's spoken sections" + (". Not found: " + ", ".join(bad) if bad else "")))
    res.append((not banned, "no cue line carries a line from lines not to say" + (". Found: " + ", ".join(banned) if banned else "")))
    res.append((not loc, "every locator is one of the script's timed section headings" + (". Stray: " + " | ".join(loc) if loc else "")))
    res.append((spec.get("type") == "cue" and spec.get("font_pt", 0) >= 18, "the spec is type cue at 18 point or more"))
    return res


def render(card, label=False):
    w, h = size_of(card)
    pages = []
    n = len(card["faces"])
    foot = '<footer>%s</footer>' % html.escape(LABEL) if label else ""
    for i, f in enumerate(card["faces"], 1):
        rows = []
        for ln in f.get("lines", []):
            if "quote" in ln:
                rows.append('<div class="q">&ldquo;%s&rdquo;<span class="c">%s</span></div>' % (html.escape(ln["quote"]), html.escape(ln.get("cite", ""))))
            else:
                rows.append('<div class="l"><span class="t">%s</span>%s</div>' % (html.escape(ln.get("t", "")), html.escape(ln.get("text", ""))))
        pages.append('<section><header>%s<span>%d of %d</span></header>%s%s</section>' % (html.escape(card.get("title", "")), i, n, "".join(rows), foot))
    css = """@page{size:%gin %gin;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif}
section{position:relative;width:%gin;height:%gin;padding:.18in .22in;page-break-after:always;overflow:visible}
header{display:flex;justify-content:space-between;font-size:9pt;font-weight:bold;border-bottom:1.5pt solid #000;margin-bottom:.06in}
.l{font-size:18pt;line-height:1.25;margin:0;padding-left:.8in;text-indent:-.8in}.t{display:inline-block;width:.8in;text-indent:0;font-weight:bold}
.q{font-size:18pt;line-height:1.25;font-style:italic;margin:.03in 0 .03in .8in}.c{display:block;font-size:9pt;font-style:normal}
footer{position:absolute;bottom:.06in;left:.22in;right:.22in;font-size:9pt;text-align:center}""" % (w, h, w, h)
    meta = "<meta name='description' content='%s'>" % html.escape(LABEL) if label else ""
    return "<!doctype html><html><head><meta charset='utf-8'>%s<style>%s</style></head><body>%s</body></html>" % (meta, css, "".join(pages))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("card", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--script")
    ap.add_argument("--pdf")
    ap.add_argument("--label", action="store_true")
    ap.add_argument("--cue-spec")
    a = ap.parse_args()
    if a.cue_spec:
        if not a.script:
            sys.exit("--cue-spec needs --script")
        res = check_cue_spec(json.load(open(a.cue_spec, encoding="utf-8")), open(a.script, encoding="utf-8").read())
        for i, (c, m) in enumerate(res, 1):
            print("%2d. %s  %s" % (i, "PASS" if c else "FAIL", m))
        bad = sum(1 for c, _ in res if not c)
        print("-> %d of %d pass" % (len(res) - bad, len(res)))
        sys.exit(1 if bad else 0)
    if not (a.card and a.out):
        sys.exit(__doc__)
    card = json.load(open(a.card, encoding="utf-8"))
    script = open(a.script, encoding="utf-8").read() if a.script else None
    res = check(card, script)
    doc = render(card, a.label)
    open(a.out, "w", encoding="utf-8").write(doc)
    print("wrote", a.out)
    if a.pdf:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                b = p.chromium.launch()
                pg = b.new_page()
                pg.set_content(doc)
                pg.pdf(path=a.pdf, prefer_css_page_size=True, print_background=True)
                b.close()
            print("wrote", a.pdf)
        except Exception as e:
            print("PDF not written (%s). Open %s in a browser and print it at actual size, margins none." % (type(e).__name__, a.out))
    for i, (c, m) in enumerate(res, 1):
        print("%2d. %s  %s" % (i, "PASS" if c else "FAIL", m))
    bad = sum(1 for c, _ in res if not c)
    print("-> %d of %d pass" % (len(res) - bad, len(res)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
