#!/usr/bin/env python3
"""Build print ready cards from a spec that passed card_check.py.

Usage: python3 build_cards.py <spec.json> --out <folder> [--source <file> ...] [--label] [--no-pdf] [--png]

Writes "<title> - cards.html" into --out: letter sheets with cut lines (mode "sheet"), or one card per page at
the card's own size (mode "stock"). A duplex sheet job starts with an alignment page and a blank back, so the page count stays even,
and lays the backs out mirrored for a long edge flip. With a Chrome or Edge browser on the computer, it prints the HTML to
"<title> - cards.pdf" and reads the PDF back: page count, page size, and every card's text on its page. With
--png it also writes one image per page into <out>/_pages/ for the visual reviewer. With no browser it says
so and leaves the HTML, which prints at actual size from any browser.
The spec is checked first. A spec that fails card_check.py builds nothing."""
import html, os, re, subprocess, sys, tempfile, pathlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card_lib import LABEL, SIZES, SMALL_PT, faces, find_browser, fits, grid, load, norm  # noqa: E402,F401
import card_check  # noqa: E402

CSS = """
@page { size: %(pw)sin %(ph)sin; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Arial, Helvetica, sans-serif; color: #000; background: #fff; }
.page { position: relative; width: %(pw)sin; height: %(ph)sin; page-break-after: always; overflow: hidden; }
.card { position: absolute; padding: 0.2in 0.25in; display: flex; flex-direction: column; }
.head { display: flex; justify-content: space-between; font-size: 9pt; line-height: 1.3; color: #333; border-bottom: 0.75pt solid #999; padding-bottom: 2pt; }
.body { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.face { line-height: 1.3; white-space: pre-wrap; text-wrap: pretty; hyphens: none; overflow-wrap: normal; }
.front .face { text-align: center; font-weight: bold; }
.nb { white-space: nowrap; }
.crop { position: absolute; background: #777; }
.foot { position: absolute; bottom: 0.2in; left: 0; right: 0; text-align: center; font-size: 9pt; color: #333; }
.note { padding: 0.75in; font-size: 14pt; line-height: 1.4; }
.note h1 { font-size: 18pt; margin-bottom: 12pt; }
.note ol { margin-left: 0.3in; }
.note li { margin-bottom: 6pt; }
@media screen { body.one .page { display: none; } body.one .page.show { display: block; } }
"""

JS = """<script>
var m = location.search.match(/page=(\\d+)/);
if (m) { document.body.className = 'one'; var ps = document.querySelectorAll('.page'); var i = parseInt(m[1]) - 1; if (ps[i]) ps[i].className += ' show'; }
</script>"""

NBSP = " "


def esc(s):
    return html.escape(str(s))


def keep_together(text):
    """Escape, then keep a number with the word after it and keep ranges and parentheses whole."""
    s = esc(text)
    s = re.sub(r"(\$?\d[\d.,]*(?:\s?%)?)\s+(?=[A-Za-z(])", lambda m: m.group(1) + NBSP, s)
    s = re.sub(r"(\S*\d[-/]\d\S*|\([^()\n]{1,24}\))", r'<span class="nb">\1</span>', s)
    return s


def face_size(spec, card, side, pt):
    """The largest of 1.5, 1.25, and 1 times the body size at which this face still fits (fronts only grow)."""
    if spec["type"] != "flash" or side != "front":
        return pt
    text = dict(faces(spec, card))["front"]
    for k in (1.5, 1.25, 1.0):
        if fits(text, spec["size"], pt * k, 1)[0]:
            return round(pt * k)
    return pt


def crops(x, y, w, h):
    """Short marks outside each corner of a card, on the margin, so a slightly shifted back shows no stray line."""
    L, G, T = 0.18, 0.06, 0.01
    out = []
    for cx, dx in ((x, -1), (x + w, 1)):
        for cy, dy in ((y, -1), (y + h, 1)):
            hx = cx + G if dx > 0 else cx - G - L
            out.append(f'<div class="crop cut" style="left:{hx:.3f}in;top:{cy - T / 2:.3f}in;width:{L}in;height:{T}in"></div>')
            vy = cy + G if dy > 0 else cy - G - L
            out.append(f'<div class="crop cut" style="left:{cx - T / 2:.3f}in;top:{vy:.3f}in;width:{T}in;height:{L}in"></div>')
    return "".join(out)


def build_html(spec, label):
    t, size, pt = spec["type"], spec["size"], spec.get("font_pt", 12)
    cw, ch = SIZES[size]
    mode = spec.get("mode", "sheet")
    cards = spec["cards"]
    total = len(cards)
    duplex = t == "flash" and spec.get("duplex", True)
    pages = []
    foot = f'<div class="foot">{esc(LABEL)}</div>' if label else ""

    def face_html(k, card, side, pos):
        d = dict(faces(spec, card))
        txt = d[side if side in d else "front"]
        tag = ("Q" if side == "front" else "A") if t == "flash" else str(k + 1)
        num = f"{tag} {k + 1}/{total}" if t == "flash" else f"{k + 1} of {total}"
        fs = face_size(spec, card, side, pt)
        return (f'<div class="card {side}" style="{pos}"><div class="head"><span>{esc(card.get("locator", ""))}</span><span>{num}</span></div>'
                f'<div class="body"><div class="face" style="font-size:{fs}pt">{keep_together(txt)}</div></div></div>')

    if mode == "stock":
        pw, ph = cw, ch
        full = f"left:0;top:0;width:{cw}in;height:{ch}in"
        for i, c in enumerate(cards):
            pages.append(f'<div class="page" data-page="front-{i + 1}" data-order="{i}">{face_html(i, c, "front", full)}{foot}</div>')
            if duplex:
                pages.append(f'<div class="page" data-page="back-{i + 1}" data-order="{i}">{face_html(i, c, "back", full)}{foot}</div>')
    else:
        pw, ph = 8.5, 11.0
        cols, rows = grid(size)
        per = cols * rows
        mx, my = (pw - cols * cw) / 2, (ph - rows * ch) / 2
        sheets = -(-total // per)
        if duplex:
            last = 2 + 2 * sheets
            pages.append('<div class="page" data-page="align-1" data-order=""><div class="note"><h1>Alignment test: before you print the cards</h1><ol>'
                         '<li>Set the printer to actual size (100 percent), with fit to page off.</li>'
                         '<li>Print pages 3 and 4 on plain paper, two sided, flip on long edge.</li>'
                         '<li>Hold that sheet to a light. Card Q 1 must sit behind card A 1. If it does not, switch to flip on short edge and print pages 3 and 4 again.</li>'
                         f'<li>Print pages 3 to {last} on card stock with the setting that worked. Cut on the corner marks.</li>'
                         '<li>This page and the blank page after it keep every front and its back on one sheet when the whole file prints two sided.</li>'
                         '</ol></div></div>')
            pages.append('<div class="page" data-page="align-2" data-order=""></div>')
        for s in range(0, total, per):
            chunk = cards[s:s + per]
            fr, bk, order_f, order_b = [], [], [], []
            for r in range(rows):
                row = chunk[r * cols:(r + 1) * cols]
                if not row:
                    break
                for c, card in enumerate(row):
                    k = s + r * cols + c
                    x, y = mx + c * cw, my + r * ch
                    fr.append(face_html(k, card, "front", f"left:{x}in;top:{y}in;width:{cw}in;height:{ch}in") + crops(x, y, cw, ch))
                    order_f.append(str(k))
                    if duplex:
                        bx = mx + (cols - 1 - c) * cw
                        bk.append(face_html(k, card, "back", f"left:{bx}in;top:{y}in;width:{cw}in;height:{ch}in"))
                if duplex:
                    padded = [str(s + r * cols + c) for c in range(len(row))] + [""] * (cols - len(row))
                    order_b += list(reversed(padded))
            n = s // per + 1
            pages.append(f'<div class="page" data-page="front-{n}" data-order="{",".join(order_f)}">{"".join(fr)}{foot}</div>')
            if duplex:
                pages.append(f'<div class="page" data-page="back-{n}" data-order="{",".join(order_b)}">{"".join(bk)}{foot}</div>')
    css = CSS % {"pw": "%g" % pw, "ph": "%g" % ph}
    title = esc(spec.get("title", "Cards"))
    meta = f'<meta name="description" content="{esc(LABEL)}">' if label else ""
    return f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>{meta}<style>{css}</style></head><body>{"".join(pages)}{JS}</body></html>', pw, ph, len(pages)


def to_pdf(browser, html_path, pdf_path):
    url = pathlib.Path(html_path).resolve().as_uri()
    pdf_path = os.path.abspath(pdf_path)  # the browser resolves a relative path against its own folder
    with tempfile.TemporaryDirectory() as prof:
        r = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
                            f"--print-to-pdf={pdf_path}", url], capture_output=True, text=True, timeout=120)
    return os.path.exists(pdf_path)


def to_png(browser, html_path, out_dir, n, pw, ph):
    os.makedirs(out_dir, exist_ok=True)
    url = pathlib.Path(html_path).resolve().as_uri()
    made = 0
    with tempfile.TemporaryDirectory() as prof:
        for i in range(1, n + 1):
            p = os.path.join(out_dir, f"page {i:02d}.png")
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                            f"--window-size={int(pw * 96)},{int(ph * 96)}", f"--screenshot={p}", f"{url}?page={i}"],
                           capture_output=True, text=True, timeout=120)
            made += os.path.exists(p)
    return made


def read_back(pdf_path, spec, n_pages, pw, ph):
    from pypdf import PdfReader
    rd = PdfReader(pdf_path)
    probs = []
    if len(rd.pages) != n_pages:
        probs.append(f"the PDF has {len(rd.pages)} pages, the build made {n_pages}")
    for k, p in enumerate(rd.pages, 1):
        w, h = round(float(p.mediabox.width)), round(float(p.mediabox.height))
        if (w, h) != (round(pw * 72), round(ph * 72)):
            probs.append(f"page {k} is {w} by {h} points, want {round(pw * 72)} by {round(ph * 72)}")
    text = norm(" ".join(p.extract_text() or "" for p in rd.pages))
    squash = lambda s: re.sub(r"[^a-z0-9$]", "", s)
    whole = squash(text)
    for i, c in enumerate(spec["cards"], 1):
        for side, t in faces(spec, c):
            if squash(norm(t)) not in whole:
                probs.append(f"card {i} {side} text not found in the PDF")
    return probs


def main():
    a = sys.argv[1:]
    if not a or "--out" not in a:
        sys.exit(__doc__)
    spec_p = a[0]
    out = a[a.index("--out") + 1]
    srcs = []
    if "--source" in a:
        i = a.index("--source") + 1
        while i < len(a) and not a[i].startswith("--"):
            srcs.append(a[i])
            i += 1
    label, no_pdf, png = "--label" in a, "--no-pdf" in a, "--png" in a
    spec = load(spec_p)
    src = norm(" ".join(open(p, encoding="utf-8", errors="ignore").read() for p in srcs)) if srcs else None
    if src is not None:
        fails, _, _ = card_check.check(spec, src)
    else:  # without sources, check everything but the trace
        fails = [f for f in card_check.check(spec, norm(" ".join(str(v) for c in spec.get("cards", []) for v in c.values())))[0]]
    if fails:
        print("Not built. The spec fails the card check:")
        for f in fails:
            print(f"- {f}")
        sys.exit(1)
    os.makedirs(out, exist_ok=True)
    doc, pw, ph, n = build_html(spec, label)
    name = re.sub(r'[\\/:*?"<>|]', "", spec.get("title", "Cards")).strip()
    hp = os.path.join(out, f"{name} - cards.html")
    open(hp, "w", encoding="utf-8").write(doc)
    print(f"wrote {hp} ({n} pages)")
    if no_pdf:
        return
    browser = find_browser()
    if not browser:
        print("No PDF made: no Chrome or Edge found. Open the HTML in a browser and print at actual size (100 percent), with fit to page off.")
        return
    pp = os.path.join(out, f"{name} - cards.pdf")
    if not to_pdf(browser, hp, pp):
        print("No PDF made: the browser did not print. Open the HTML and print at actual size (100 percent), with fit to page off.")
        sys.exit(1)
    probs = read_back(pp, spec, n, pw, ph)
    if probs:
        print("PDF read back found problems:")
        for p in probs:
            print(f"- {p}")
        sys.exit(1)
    print(f"wrote {pp}. Read back: {n} pages, every card found.")
    if png:
        k = to_png(browser, hp, os.path.join(out, "_pages"), n, pw, ph)
        print(f"wrote {k} page images to {os.path.join(out, '_pages')} for the visual reviewer")


if __name__ == "__main__":
    main()
