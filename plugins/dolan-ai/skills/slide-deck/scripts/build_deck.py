#!/usr/bin/env python3
"""Build a slide deck from a spec that passed deck_check.py.

Usage: python3 build_deck.py <deck.json> --out <folder> [--script <script.md>] [--label] [--no-pdf] [--png]

Writes "<title> - slides.html" into --out: one 16:9 page (13.333 by 7.5 inches) per slide, the title and its
bullets, one image embedded with its alt text, the slide number in the footer, and the label line on every
slide with --label. With a Chrome or Edge browser on the computer, it prints the HTML to "<title> - slides.pdf"
and reads the PDF back: page count, page size, and every slide's text on its own page. With --png it also
writes one image per slide into <out>/_slides/ for the visual reviewer. With no browser it says so and leaves
the HTML. A spec that fails deck_check.py builds nothing."""
import base64, glob, html, os, pathlib, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_lib as L  # noqa: E402
import deck_check  # noqa: E402

NBSP = " "
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp"}

CSS = """
@page { size: %(w)sin %(h)sin; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: %(bg)s; }
body { font-family: Arial, Helvetica, sans-serif; color: %(fg)s; }
.slide { position: relative; width: %(w)sin; height: %(h)sin; overflow: hidden; page-break-after: always; break-after: page; background: %(bg)s; }
.frame { position: absolute; left: %(mx)sin; right: %(mx)sin; top: %(mt)sin; bottom: %(fz)sin; display: flex; flex-direction: column; }
.ttl { font-size: %(tpt)spt; line-height: %(tlead)s; font-weight: bold; text-wrap: balance; }
.rule { height: 0.06in; width: 1.6in; background: %(accent)s; margin-top: 0.14in; }
.content { flex: 1 1 0; min-height: 0; margin-top: %(gap)sin; display: flex; gap: 0.4in; align-items: stretch; }
.col { flex: 1 1 0; min-width: 0; }
.col.txt { flex: 0 0 %(txtw)sin; }
.pts { list-style: none; }
.pt { font-size: %(bpt)spt; line-height: %(blead)s; padding-left: %(ind)sin; text-indent: -%(ind)sin; margin-bottom: %(bgap)sin; text-wrap: pretty; }
.pt::before { content: ""; display: inline-block; width: 0.16in; height: 0.16in; background: %(accent)s; margin-right: 0.29in; vertical-align: 0.06em; }
.pic { display: flex; align-items: flex-start; justify-content: center; height: 100%%; }
.pic img { max-width: 100%%; max-height: 100%%; border: 1pt solid #8A8A8A; }
.fig { display: flex; flex-direction: column; justify-content: flex-start; }
.fv { font-size: %(figpt)spt; line-height: 1.05; font-weight: bold; color: %(fg)s; }
.fl { font-size: %(bpt)spt; line-height: 1.25; margin-top: 0.1in; }
.chart { display: flex; flex-direction: column; justify-content: flex-start; gap: 0.3in; padding-top: 0.1in; }
.brow { display: flex; align-items: center; gap: 0.25in; }
.bl { font-size: %(bpt)spt; flex: 0 0 2.4in; text-align: right; }
.track { flex: 1 1 0; height: 0.7in; display: flex; align-items: center; }
.fill { height: 100%%; background: %(accent)s; flex: none; }
.bv { font-size: %(bpt)spt; font-weight: bold; margin-left: 0.2in; white-space: nowrap; }
.cover { position: absolute; left: %(mx)sin; right: %(mx)sin; top: 2.2in; }
.cttl { font-size: %(cpt)spt; line-height: 1.12; font-weight: bold; }
.sub { font-size: %(bpt)spt; line-height: 1.3; margin-top: 0.3in; }
.foot { position: absolute; left: %(mx)sin; right: %(mx)sin; bottom: 0.22in; display: flex; justify-content: space-between; font-size: %(fpt)spt; color: %(fg)s; }
@media screen { body.one .slide { display: none; } body.one .slide.show { display: block; } }
"""

JS = """<script>
var m = location.search.match(/page=(\\d+)/);
if (m) { document.body.className = 'one'; var ps = document.querySelectorAll('.slide'); var i = parseInt(m[1]) - 1; if (ps[i]) ps[i].className += ' show'; }
</script>"""


def esc(s):
    return html.escape(str(s))


def keep_together(text):
    """Escape, then keep a number with the word after it (9 a.m., $40 a season, 18 percent)."""
    s = esc(text)
    return re.sub(r"(\$?\d[\d.,:]*%?)\s+(?=[A-Za-z(])", lambda m: m.group(1) + NBSP, s)


def data_uri(path):
    ext = os.path.splitext(path)[1].lower()
    with open(path, "rb") as f:
        return f"data:{MIME.get(ext, 'image/png')};base64,{base64.b64encode(f.read()).decode()}"


def build_html(spec, spec_dir, label):
    tpt, bpt = spec.get("title_pt", L.TITLE_PT), spec.get("body_pt", L.BODY_PT)
    colors = dict(L.COLORS, **(spec.get("colors") or {}))
    slides = spec["slides"]
    total = len(slides)
    css = CSS % {"w": "%g" % L.SLIDE_W, "h": "%g" % L.SLIDE_H, "mx": L.MARGIN_X, "mt": L.MARGIN_TOP, "fz": L.FOOT_ZONE + 0.1, "gap": L.GAP,
                 "tpt": tpt, "tlead": L.TITLE_LEAD, "bpt": bpt, "blead": L.BODY_LEAD, "bgap": L.BULLET_GAP,
                 "ind": L.BULLET_INDENT, "fpt": L.FOOT_PT, "cpt": max(tpt + 8, 48), "bg": colors["background"],
                 "fg": colors["text"], "accent": colors["accent"], "figpt": L.FIGURE_PT,
                 "txtw": round(L.content_width() * (1 - L.IMAGE_SHARE), 3)}
    pages = []
    for n, sl in enumerate(slides, 1):
        foot = f'<div class="foot"><span>{esc(L.LABEL) if label else ""}</span><span>{n} of {total}</span></div>'
        if sl.get("kind") == "title":
            sub = f'<div class="sub">{keep_together(sl["subtitle"])}</div>' if sl.get("subtitle") else ""
            body = f'<div class="cover"><div class="cttl">{keep_together(sl["title"])}</div><div class="rule"></div>{sub}</div>'
        else:
            head = f'<div class="head"><div class="ttl">{keep_together(sl["title"])}</div><div class="rule"></div></div>'
            bl = sl.get("bullets") or []
            txt = "".join(f'<li class="pt">{keep_together(b)}</li>' for b in bl)
            cols = ""
            side = any(sl.get(k) for k in L.EVIDENCE)
            if bl:
                cols += f'<div class="col{" txt" if side else ""}"><ul class="pts">{txt}</ul></div>'
            fig, bars = sl.get("figure"), sl.get("bars")
            if fig:
                cols += (f'<div class="col fig"><div class="fv">{esc(fig["value"])}</div>'
                         f'<div class="fl">{keep_together(fig["label"])}</div></div>')
            if bars:
                top = max(deck_check.bar_value(b["value"]) for b in bars) or 1
                rows = "".join(f'<div class="brow"><div class="bl">{keep_together(b["label"])}</div>'
                               f'<div class="track"><div class="fill" style="width:{max(deck_check.bar_value(b["value"]) / top * 70, 0.5):.1f}%%"></div>'
                               f'<div class="bv">{esc(b["value"])}</div></div></div>' for b in bars).replace("%%", "%")
                cols += f'<div class="col chart">{rows}</div>'
            img = sl.get("image")
            if img:
                f = img["file"] if os.path.isabs(img["file"]) else os.path.join(spec_dir, img["file"])
                tl = min(2, L.wrap_lines(sl["title"], L.title_cpl(tpt)))
                dens = img.get("density", 1)
                scale, px = L.image_scale(f, bool(bl), tl, tpt, dens), L.image_pixels(f)
                size = f' style="width:{px[0] / dens * scale / 96:.2f}in;height:{px[1] / dens * scale / 96:.2f}in"' if scale and px else ""
                cols += f'<div class="col pic"><img src="{data_uri(f)}" alt="{esc(img["alt"])}"{size}></div>'
            body = f'<div class="frame">{head}<div class="content">{cols}</div></div>'
        pages.append(f'<section class="slide" data-n="{n}">{body}{foot}</section>')
    meta = f'<meta name="description" content="{esc(L.LABEL)}">' if label else ""
    title = esc(spec.get("title", "Slides"))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>{meta}<style>{css}</style></head>'
            f'<body>{"".join(pages)}{JS}</body></html>')


def to_pdf(browser, html_path, pdf_path):
    url = pathlib.Path(html_path).resolve().as_uri()
    pdf_path = os.path.abspath(pdf_path)  # the browser resolves a relative path against its own folder
    if os.path.exists(pdf_path):
        os.remove(pdf_path)  # an old PDF must never pass as this build's
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
                        f"--print-to-pdf={pdf_path}", url], capture_output=True, text=True, timeout=180)
    return os.path.exists(pdf_path)


def to_png(browser, html_path, out_dir, n):
    out_dir = os.path.abspath(out_dir)  # the browser resolves a relative path against its own folder
    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, "slide *.png")):
        os.remove(old)  # images from an earlier build never reach the reviewer
    url = pathlib.Path(html_path).resolve().as_uri()
    made = 0
    with tempfile.TemporaryDirectory() as prof:
        for i in range(1, n + 1):
            p = os.path.join(out_dir, f"slide {i:02d}.png")
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                            f"--window-size={round(L.SLIDE_W * 96)},{round(L.SLIDE_H * 96)}", f"--screenshot={p}", f"{url}?page={i}"],
                           capture_output=True, text=True, timeout=180)
            made += os.path.exists(p)
    return made


def read_back(pdf_path, spec):
    from pypdf import PdfReader
    rd = PdfReader(pdf_path)
    probs = []
    n = len(spec["slides"])
    if len(rd.pages) != n:
        probs.append(f"the PDF has {len(rd.pages)} pages, the deck has {n} slides")
    want = (round(L.SLIDE_W * 72), round(L.SLIDE_H * 72))
    squash = lambda s: re.sub(r"[^a-z0-9$]", "", str(s).lower())
    for k, p in enumerate(rd.pages):
        size = (round(float(p.mediabox.width)), round(float(p.mediabox.height)))
        if size != want:
            probs.append(f"page {k + 1} is {size[0]} by {size[1]} points, want {want[0]} by {want[1]}")
        if k < n:
            text = squash(p.extract_text() or "")
            for where, t in deck_check.slide_texts(spec["slides"][k]):
                if squash(t) not in text:
                    probs.append(f"slide {k + 1} {where} not found on page {k + 1}")
    return probs


def main():
    a = sys.argv[1:]
    if not a or "--out" not in a or a[0].startswith("--"):
        sys.exit(__doc__)
    spec_p, out = a[0], a[a.index("--out") + 1]
    script = a[a.index("--script") + 1] if "--script" in a else None
    label, no_pdf, png = "--label" in a, "--no-pdf" in a, "--png" in a
    spec = L.load(spec_p)
    spec_dir = os.path.dirname(os.path.abspath(spec_p))
    fails, _, _, _ = deck_check.check(spec, spec_dir, script)
    if fails:
        print("Not built. The spec fails the deck check:")
        for f in fails:
            print(f"- {f}")
        sys.exit(1)
    os.makedirs(out, exist_ok=True)
    name = re.sub(r'[\\/:*?"<>|]', "", spec.get("title", "Slides")).strip() or "Slides"
    hp = os.path.join(out, f"{name} - slides.html")
    open(hp, "w", encoding="utf-8").write(build_html(spec, spec_dir, label))
    n = len(spec["slides"])
    print(f"wrote {hp} ({n} slides)")
    if no_pdf:
        return
    browser = L.find_browser()
    if not browser:
        print("No PDF made: no Chrome or Edge found. Open the HTML in a browser to present it, or print it to PDF with margins set to none.")
        return
    pp = os.path.join(out, f"{name} - slides.pdf")
    if not to_pdf(browser, hp, pp):
        print("No PDF made: the browser did not print. Open the HTML in a browser and print it to PDF with margins set to none.")
        sys.exit(1)
    probs = read_back(pp, spec)
    if probs:
        print("PDF read back found problems:")
        for p in probs:
            print(f"- {p}")
        sys.exit(1)
    print(f"wrote {pp}. Read back: {n} pages at 16:9, every slide's text on its own page.")
    if png:
        k = to_png(browser, hp, os.path.join(out, "_slides"), n)
        print(f"wrote {k} slide images to {os.path.join(out, '_slides')} for the visual reviewer")


if __name__ == "__main__":
    main()
