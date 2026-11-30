#!/usr/bin/env python3
"""Build a paper model: one letter sheet, one piece, no tabs. Writes the HTML, prints it to PDF with a local Chrome or
Edge, reads the PDF back against the net that passed the closure check, and with --png writes the page image for
the visual reviewer.

Usage: python3 build_model.py <spec.json> --out <folder> [--label] [--no-pdf] [--png]
The spec must pass model_check.py first. With no browser it writes the HTML and says so."""
import html as H, math, os, pathlib, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_lib as M
import model_check

CUT, FOLD, BAR = M.CUT_W, M.FOLD_W, M.BAR_W
DASH = "3 1 0.6 1"          # dash dot: a mountain fold
WALL_FILL, ROOF_FILL = "#f3f3f3", "#d6d6d6"
DOOR_FILL, WINDOW_FILL, FEATURE_LINE = "#b5b5b5", "#dfe9f2", "#555555"


SEAM_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
SEAM_MM, SEAM_FILL, SEAM_IN = 3.2, "#333333", 3.0


def seam_spot(poly, a, b):
    """A point SEAM_IN mm inside the panel from the middle of the edge a to b."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    for nx, ny in ((-dy / ln, dx / ln), (dy / ln, -dx / ln)):
        p = (mx + nx * SEAM_IN, my + ny * SEAM_IN)
        if M.inside(poly, p):
            return p
    return (mx, my)


def pts(poly):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in poly)


def dash_for(length):
    """A dash dot pattern stretched so the line starts and ends on a dash."""
    base = [float(v) for v in DASH.split()]
    period = sum(base)
    n = max(1, round((length - base[0]) / period))
    f = length / (n * period + base[0])
    return " ".join(f"{v * f:.4f}" for v in base)


def line(a, b, role, width, dash=None):
    d = f' stroke-dasharray="{dash_for(math.dist(a, b))}"' if dash else ""
    return (f'<line data-role="{role}" x1="{a[0]:.3f}" y1="{a[1]:.3f}" x2="{b[0]:.3f}" y2="{b[1]:.3f}" '
            f'stroke="#000" stroke-width="{width}"{d} stroke-linecap="butt"/>')


def text(x, y, s, size_mm, weight="normal", anchor="start", rot=0, fill="#000"):
    tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ""
    return (f'<text x="{x:.3f}" y="{y:.3f}" font-family="Arial, Helvetica, sans-serif" font-size="{size_mm:.2f}" '
            f'font-weight="{weight}" text-anchor="{anchor}" dominant-baseline="middle" style="white-space:pre" fill="{fill}"{tr}>{H.escape(s)}</text>')


def build_html(spec, denom, label):
    net = M.build_net(spec, denom)
    place = M.placement(spec, denom, net)
    orient, turned = place[0], place[1]
    pw, ph, _ = M.usable(orient)
    P = lambda p: M.to_page(p, net, place)
    g = net["dims"]
    u = spec["units"]
    svg = []
    for n, pan in net["panels"].items():
        fill = ROOF_FILL if n.startswith("roof") else WALL_FILL
        svg.append(f'<polygon data-panel="{H.escape(n)}" points="{pts([P(p) for p in pan["poly"]])}" fill="{fill}" stroke="none"/>')
    k = g["k"]
    for f in spec.get("features", []):
        rect = [P(M.face_to_net(net, f["face"], spec, p, k)) for p in M.feature_rect(f)]
        fill = DOOR_FILL if f["kind"] == "door" else WINDOW_FILL
        svg.append(f'<polygon data-role="{f["kind"]}" points="{pts(rect)}" fill="{fill}" stroke="{FEATURE_LINE}" stroke-width="0.2"/>')
    lab = M.roof_label(spec)
    size = M.label_size(net, lab) if lab else None
    if lab and size:
        for i, n in enumerate(net["roofs"]):
            poly = net["panels"][n]["poly"]
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            cx, cy = P(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
            rot = 180 if i == 1 else 0     # each slope reads upright from its own eave
            if turned:
                rot -= 90
            svg.append(text(cx, cy, lab, size, "bold", "middle", rot))
    for _, _, p, q, _ in net["hinges"]:
        svg.append(line(P(p), P(q), "fold", FOLD, dash=True))
    for _, a, b in M.cut_edges(net):
        svg.append(line(P(a), P(b), "cut", CUT))
    # seam letters: the two edges of each taped seam carry the same letter, from the closure check's pairs
    if spec.get("seam_letters", True):
        _, pairs = M.seams(net)
        for i, pair in enumerate(pairs):
            letter = SEAM_LETTERS[i % len(SEAM_LETTERS)]
            for n, a, b in pair:
                x, y = seam_spot(net["panels"][n]["poly"], a, b)
                px, py = P((x, y))
                svg.append(f'<text data-role="seam" x="{px:.3f}" y="{py:.3f}" font-family="Arial, Helvetica, sans-serif" '
                           f'font-size="{SEAM_MM}" font-weight="bold" text-anchor="middle" dominant-baseline="middle" '
                           f'fill="{SEAM_FILL}">{letter}</text>')
    # the tag band: name and size, the line key, the scale bar
    x0, y0 = M.MARGIN + 0.5, M.MARGIN
    svg.append(text(x0, y0 + 2.4, M.title_line(spec, denom), M.TITLE_MM, "bold"))
    svg.append(text(x0, y0 + 6.9, M.key_line(spec), M.KEY_MM))
    bx1 = pw - M.MARGIN - 0.5
    bx0 = bx1 - 50.8
    by = y0 + 7.6
    svg.append(f'<line data-role="scale-bar" x1="{bx0:.3f}" y1="{by:.3f}" x2="{bx1:.3f}" y2="{by:.3f}" stroke="#000" stroke-width="{BAR}"/>')
    for x in (bx0 + BAR / 2, bx1 - BAR / 2):
        svg.append(f'<line data-role="scale-tick" x1="{x:.3f}" y1="{by - 1.5:.3f}" x2="{x:.3f}" y2="{by:.3f}" stroke="#000" stroke-width="{BAR}"/>')
    svg.append(text(bx1, y0 + 2.4, M.CAPTION, M.CAPTION_MM, anchor="end"))
    if label:
        svg.append(text(pw / 2, ph - M.MARGIN - 2.5, M.LABEL, 2.6, anchor="middle"))
    page = "11in 8.5in" if orient == "landscape" else "8.5in 11in"
    css = (f"@page {{ size: {page}; margin: 0; }} html, body {{ margin: 0; padding: 0; background: #fff; }} "
           f"svg {{ display: block; }}")
    title = H.escape(f"{spec['name']} paper model 1:{denom}")
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title><style>{css}</style></head><body>'
           f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}mm" height="{ph}mm" viewBox="0 0 {pw} {ph}">'
           + "".join(svg) + "</svg></body></html>")
    return doc, pw, ph, net


def to_pdf(browser, html_path, pdf_path):
    url = pathlib.Path(html_path).resolve().as_uri()
    pdf_path = os.path.abspath(pdf_path)
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
                        f"--print-to-pdf={pdf_path}", url], capture_output=True, text=True, timeout=120)
    return os.path.exists(pdf_path)


def to_png(browser, html_path, png_path, pw, ph):
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    url = pathlib.Path(html_path).resolve().as_uri()
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                        "--force-device-scale-factor=2", f"--window-size={round(pw / 25.4 * 96)},{round(ph / 25.4 * 96)}",
                        f"--screenshot={os.path.abspath(png_path)}", url], capture_output=True, text=True, timeout=120)
    return os.path.exists(png_path)


def main():
    a = sys.argv[1:]
    if not a or "--out" not in a:
        sys.exit(__doc__)
    i = a.index("--out")
    if i + 1 >= len(a):
        sys.exit(__doc__)
    out = a[i + 1]
    try:
        spec = M.load_spec(a[0])
    except (OSError, ValueError) as e:
        print(f"Not built: the spec cannot be read ({e})")
        sys.exit(1)
    label, no_pdf, png = "--label" in a, "--no-pdf" in a, "--png" in a
    if label and isinstance(spec, dict):
        spec["label"] = True     # reserves the foot band for the label line
    fails, info = model_check.check(spec)
    if fails:
        print("Not built. The spec fails the model check:")
        for f in fails:
            print(f"- {f}")
        sys.exit(1)
    denom = info["scale"]
    os.makedirs(out, exist_ok=True)
    doc, pw, ph, net = build_html(spec, denom, label)
    name = re.sub(r'[\\/:*?"<>|]', "", spec["name"]).strip()
    hp = os.path.join(out, f"{name} - paper model.html")
    open(hp, "w", encoding="utf-8").write(doc)
    print(f"wrote {hp} at 1:{denom}")
    if no_pdf:
        return
    browser = M.find_browser()
    if not browser:
        print("No PDF made: no Chrome or Edge found. Open the HTML in a browser and print at actual size (100 percent), with fit to page off.")
        return
    pp = os.path.join(out, f"{name} - paper model.pdf")
    if os.path.exists(pp):
        os.remove(pp)
    if not to_pdf(browser, hp, pp):
        print("No PDF made: the browser did not print. Open the HTML and print at actual size (100 percent), with fit to page off.")
        sys.exit(1)
    rb = M.read_pdf(pp)
    probs = M.compare_readback(rb, spec, denom, net)
    if rb["pages"] != 1:
        probs.append(f"the PDF has {rb['pages']} pages, want 1")
    if abs(rb["scale_bar_mm"] - 50.8) > 0.3:
        probs.append(f"the scale bar reads {rb['scale_bar_mm']:.2f} mm, want 50.8")
    squash = lambda s: re.sub(r"\s+", "", s)
    for need in (spec["name"], f"1:{denom}", M.roof_label(spec)):
        if need and squash(need) not in squash(rb["text"]):
            probs.append(f"text not found in the PDF: {need}")
    if probs:
        print("PDF read back found problems:")
        for p in probs:
            print(f"- {p}")
        sys.exit(1)
    nc = len(M.cut_edges(net))
    print(f"wrote {pp}. Read back: one letter page, {nc} cut lines and {len(net['hinges'])} fold lines at 1:{denom}, "
          f"every stroke inside the printer margin, scale bar {rb['scale_bar_mm']:.1f} mm.")
    fu = "cm" if spec["units"] == "m" else "in"
    print(f"Scale 1:{denom}. Folded: {info['folded'][0]} {fu} long, {info['folded'][1]} {fu} deep, {info['folded'][2]} {fu} tall.")
    if png:
        pg = os.path.join(out, "_pages", f"{name} - page 01.png")
        if to_png(browser, hp, pg, pw, ph):
            print(f"wrote {pg} for the visual reviewer")


if __name__ == "__main__":
    main()
