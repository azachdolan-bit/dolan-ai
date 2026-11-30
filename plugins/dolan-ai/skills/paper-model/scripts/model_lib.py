"""Shared code for paper-model: the spec, the scale fit, the one piece net, the fold in three dimensions, the sheet
layout, the PDF read back, and finding a browser to print with.

The net (one piece, no tabs, corners taped):
  bottom row: left end | front wall | right end   (the two corners are folds)
  roof hinged to the top of the front wall (two slopes for a gable, one lid for a flat roof)
  back wall hinged to the far edge of the roof, printed upside down
All units inside are millimeters on paper. Net coordinates have y up. Page coordinates have y down from the top left.
"""
import json, math, os, re, shutil

UNIT_MM = {"ft": 304.8, "m": 1000.0, "in": 25.4}
NAMED = [12, 16, 20, 24, 32, 48, 50, 64, 72, 87, 96, 100, 120, 144, 150, 160, 200, 250, 300, 400, 500, 1000]
SCALES = sorted(set(NAMED) | set(range(20, 1001, 5)))   # named scales and every round 1:N in steps of 5
LETTER = (215.9, 279.4)        # portrait, mm
MARGIN = 6.35                  # 0.25 in printer safe margin
TAG_H = 9.0                    # name, scale, line key, and scale bar band at the top
FOOT_H = 5.0                   # label band at the foot, reserved when the spec carries label: true
STROKE_PAD = 0.5               # room for the cut line's stroke
MIN_FOLD_MM = 10.0             # smallest wall or slope that can be folded and taped
LABEL_MAX = 12
FACES = ("front", "back", "left", "right")
KINDS = ("door", "window")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
TOL = 0.05                     # closure tolerance, mm
READ_TOL = 0.25                # read back tolerance, mm


def load_spec(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def parse_scale(s):
    m = re.fullmatch(r"\s*1\s*:\s*(\d+)\s*", str(s))
    return int(m.group(1)) if m and int(m.group(1)) > 0 else None


# ---------- text on the sheet, shared by the gate and the build ----------

BOLD_EM, PLAIN_EM = 0.78, 0.56     # generous average character widths for Arial bold capitals and mixed text
LABEL_MIN_MM, LABEL_CLEAR = 4.0, 9.0
TITLE_MM, KEY_MM, CAPTION_MM = 3.2, 2.6, 2.4
CAPTION = "this bar is 2 in (50.8 mm) at actual size"


def roof_label(spec):
    v = spec.get("roof_label")
    return "" if v is None else str(v).strip()


def label_size(net, lab):
    """The label's type size in mm on each roof panel, kept clear of the seam letters, or None if it cannot be
    LABEL_MIN_MM tall there."""
    sizes = []
    for n in net["roofs"]:
        poly = net["panels"][n]["poly"]
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        span, depth = max(xs) - min(xs) - 2 * LABEL_CLEAR, max(ys) - min(ys)
        sizes.append(min(30.0, depth / 2.2, span / (BOLD_EM * max(1, len(lab)))))
    s = min(sizes) if sizes else 0
    return s if s >= LABEL_MIN_MM else None


def plain_scale(units, denom):
    if units == "ft":
        return f"1 in = {denom / 12:.3g} ft"
    if units == "in":
        return f"1 in = {denom:g} in"
    return f"1 cm = {denom / 100:g} m"


def fmt(v):
    return f"{v:g}"


def title_line(spec, denom):
    u = spec["units"]
    size = f"{fmt(spec['length'])} x {fmt(spec['width'])} {u}, walls {fmt(spec['wall_height'])} {u}"
    if spec["roof"] == "gable":
        size += f", ridge {fmt(spec['ridge_height'])} {u}"
    return f"{spec['name']}    {size}    1:{denom} ({plain_scale(u, denom)})"


def key_line(spec):
    k = "Cut solid. Fold dash dot, printed side out."
    return k + (" Tape each edge to the edge with the same letter." if spec.get("seam_letters", True) else " Tape the corners.")


def text_mm(s, size, em):
    return len(s) * size * em


def dims(spec, denom):
    k = UNIT_MM[spec["units"]] / denom
    L, W, E = spec["length"] * k, spec["width"] * k, spec["wall_height"] * k
    if spec["roof"] == "gable":
        R = spec["ridge_height"] * k
        sl = math.hypot(W / 2, R - E)
        return dict(k=k, L=L, W=W, E=E, R=R, sl=sl, roof_h=2 * sl, pitch=math.atan2(R - E, W / 2))
    return dict(k=k, L=L, W=W, E=E, R=E, sl=W, roof_h=W, pitch=0.0)


def layouts(spec):
    """Net layouts this roof allows. strip: the ends hinged to the front wall. cross: a flat roof in the middle with
    all four walls hinged to its edges, which fits a larger scale on a deep building."""
    return ["strip", "cross"] if spec.get("roof") == "flat" else ["strip"]


def build_net(spec, denom, layout=None):
    if layout is None:
        layout = choose_layout(spec, denom)
    if layout == "cross":
        return _cross_net(spec, denom)
    g = dims(spec, denom)
    L, W, E, R, sl = g["L"], g["W"], g["E"], g["R"], g["sl"]
    gable = spec["roof"] == "gable"
    P = {}
    P["left"] = [(0, 0), (W, 0), (W, E)] + ([(W / 2, R)] if gable else []) + [(0, E)]
    P["front"] = [(W, 0), (W + L, 0), (W + L, E), (W, E)]
    P["right"] = [(W + L, 0), (2 * W + L, 0), (2 * W + L, E)] + ([(W + L + W / 2, R)] if gable else []) + [(W + L, E)]
    hinges = [("front", "left", (W, 0), (W, E), math.pi / 2), ("front", "right", (W + L, 0), (W + L, E), math.pi / 2)]
    if gable:
        t = g["pitch"]
        P["roof 1"] = [(W, E), (W + L, E), (W + L, E + sl), (W, E + sl)]
        P["roof 2"] = [(W, E + sl), (W + L, E + sl), (W + L, E + 2 * sl), (W, E + 2 * sl)]
        top = E + 2 * sl
        hinges += [("front", "roof 1", (W, E), (W + L, E), math.pi / 2 - t),
                   ("roof 1", "roof 2", (W, E + sl), (W + L, E + sl), 2 * t),
                   ("roof 2", "back", (W, top), (W + L, top), math.pi / 2 - t)]
    else:
        P["roof"] = [(W, E), (W + L, E), (W + L, E + W), (W, E + W)]
        top = E + W
        hinges += [("front", "roof", (W, E), (W + L, E), math.pi / 2), ("roof", "back", (W, top), (W + L, top), math.pi / 2)]
    P["back"] = [(W, top), (W + L, top), (W + L, top + E), (W, top + E)]
    frames = {"left": ((0, 0), (1, 0), (0, 1)), "front": ((W, 0), (1, 0), (0, 1)),
              "right": ((W + L, 0), (1, 0), (0, 1)), "back": ((W + L, top + E), (-1, 0), (0, -1))}
    panels = {n: {"poly": [tuple(map(float, p)) for p in pts]} for n, pts in P.items()}
    for n, fr in frames.items():
        panels[n]["frame"] = fr
    xs = [p[0] for q in P.values() for p in q]
    ys = [p[1] for q in P.values() for p in q]
    return {"panels": panels, "hinges": hinges, "bbox": (min(xs), min(ys), max(xs), max(ys)), "dims": g,
            "roofs": [n for n in P if n.startswith("roof")], "layout": "strip"}


def _cross_net(spec, denom):
    g = dims(spec, denom)
    L, W, E = g["L"], g["W"], g["E"]
    P = {"front": [(E, 0), (E + L, 0), (E + L, E), (E, E)],
         "roof": [(E, E), (E + L, E), (E + L, E + W), (E, E + W)],
         "back": [(E, E + W), (E + L, E + W), (E + L, 2 * E + W), (E, 2 * E + W)],
         "left": [(0, E), (E, E), (E, E + W), (0, E + W)],
         "right": [(E + L, E), (2 * E + L, E), (2 * E + L, E + W), (E + L, E + W)]}
    q = math.pi / 2
    hinges = [("front", "roof", (E, E), (E + L, E), q), ("roof", "back", (E, E + W), (E + L, E + W), q),
              ("roof", "left", (E, E), (E, E + W), q), ("roof", "right", (E + L, E), (E + L, E + W), q)]
    frames = {"front": ((E, 0), (1, 0), (0, 1)), "back": ((E + L, 2 * E + W), (-1, 0), (0, -1)),
              "left": ((0, E + W), (0, -1), (1, 0)), "right": ((2 * E + L, E), (0, 1), (-1, 0))}
    panels = {n: {"poly": [tuple(map(float, p)) for p in pts]} for n, pts in P.items()}
    for n, fr in frames.items():
        panels[n]["frame"] = fr
    return {"panels": panels, "hinges": hinges, "bbox": (0.0, 0.0, 2 * E + L, 2 * E + W), "dims": g,
            "roofs": ["roof"], "layout": "cross"}


# ---------- the fold, in three dimensions ----------

def _mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _apply(m, p):
    v = (p[0], p[1], p[2] if len(p) > 2 else 0.0, 1.0)
    return tuple(sum(m[i][k] * v[k] for k in range(4)) for i in range(3))


def _rot_about(p, q, a):
    """4x4 rotation by a about the line p to q in the net's z = 0 plane."""
    ux, uy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(ux, uy)
    ux, uy, uz = ux / n, uy / n, 0.0
    c, s, C = math.cos(a), math.sin(a), 1 - math.cos(a)
    r = [[c + ux * ux * C, ux * uy * C - uz * s, ux * uz * C + uy * s],
         [uy * ux * C + uz * s, c + uy * uy * C, uy * uz * C - ux * s],
         [uz * ux * C - uy * s, uz * uy * C + ux * s, c + uz * uz * C]]
    px, py = p
    t = [px - (r[0][0] * px + r[0][1] * py), py - (r[1][0] * px + r[1][1] * py), -(r[2][0] * px + r[2][1] * py)]
    return [r[0] + [t[0]], r[1] + [t[1]], r[2] + [t[2]], [0, 0, 0, 1]]


def fold(net):
    """World transform per panel. The front stands on the ground facing the viewer. Every fold is a mountain fold:
    each panel turns away from the printed side, so the print ends up outside."""
    base = [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]   # net (x, y, z) to world (x, -z, y)
    T = {"front": base}
    pending = list(net["hinges"])
    while pending:
        rest = []
        for par, ch, p, q, a in pending:
            if par not in T:
                rest.append((par, ch, p, q, a))
                continue
            poly = net["panels"][ch]["poly"]
            cx, cy = sum(x for x, _ in poly) / len(poly), sum(y for _, y in poly) / len(poly)
            pick = None
            for sgn in (1, -1):
                m = _rot_about(p, q, sgn * a)
                if _apply(m, (cx, cy))[2] < 0:
                    pick = m
                    break
            T[ch] = _mat_mul(T[par], pick)
        if len(rest) == len(pending):
            raise ValueError("a panel is not joined to the net")
        pending = rest
    return T


def _hinge_edges(net):
    return [(p, q) for _, _, p, q, _ in net["hinges"]]


def _same(a, b, tol):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def cut_edges(net):
    """Every panel edge that is not a fold: (panel, p, q) in net coordinates."""
    hs = _hinge_edges(net)
    out = []
    for n, pan in net["panels"].items():
        poly = pan["poly"]
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            if any((_same(a, p, 1e-6) and _same(b, q, 1e-6)) or (_same(a, q, 1e-6) and _same(b, p, 1e-6)) for p, q in hs):
                continue
            out.append((n, a, b))
    return out


def seams(net, tol=TOL):
    """(open, pairs): cut edges that meet nothing or more than one edge, and the matched pairs. Each pair is
    ((panel, a, b), (panel, c, d)) in net coordinates. Ground edges are in neither."""
    T = fold(net)
    raw = cut_edges(net)
    edges = [(n, _apply(T[n], a), _apply(T[n], b)) for n, a, b in raw]
    zmin = min(min(p[2], q[2]) for _, p, q in edges)
    bad, pairs, seen = [], [], set()
    for i, (n, p, q) in enumerate(edges):
        if abs(p[2] - zmin) <= tol and abs(q[2] - zmin) <= tol:
            continue
        mates = [j for j, (m, r, s) in enumerate(edges) if j != i and m != n and
                 ((_same(p, r, tol) and _same(q, s, tol)) or (_same(p, s, tol) and _same(q, r, tol)))]
        if len(mates) != 1:
            bad.append((n, math.dist(p, q), len(mates)))
        elif i not in seen:
            seen.update((i, mates[0]))
            pairs.append((raw[i], raw[mates[0]]))
    return bad, pairs


def closure(net, tol=TOL):
    """Problems with the folded model. Every cut edge either sits on the ground or meets exactly one cut edge of
    another panel, end to end, in three dimensions. An empty list means the box closes."""
    bad, _ = seams(net, tol)
    return [f"the {n} edge of {ln:.1f} mm meets {k} edges when folded, want 1" for n, ln, k in bad]


def outward(net):
    """Panels whose printed side faces into the model when folded."""
    T = fold(net)
    pts = {n: [_apply(T[n], p) for p in pan["poly"]] for n, pan in net["panels"].items()}
    allp = [p for v in pts.values() for p in v]
    c = tuple(sum(p[i] for p in allp) / len(allp) for i in range(3))
    bad = []
    for n, pan in net["panels"].items():
        o, z = _apply(T[n], (0, 0, 0)), _apply(T[n], (0, 0, 1))
        nrm = tuple(z[i] - o[i] for i in range(3))
        cen = tuple(sum(p[i] for p in pts[n]) / len(pts[n]) for i in range(3))
        if sum(nrm[i] * (cen[i] - c[i]) for i in range(3)) <= 0:
            bad.append(n)
    return bad


# ---------- the sheet ----------

def usable(orient, label=False):
    pw, ph = LETTER if orient == "portrait" else LETTER[::-1]
    foot = FOOT_H if label else 0.0
    return pw, ph, (MARGIN + STROKE_PAD, MARGIN + TAG_H + STROKE_PAD, pw - MARGIN - STROKE_PAD, ph - MARGIN - foot - STROKE_PAD)


def placement(spec, denom, net=None):
    """(orientation, turned, ox, oy) for the first orientation the net fits, or None. A net wider than tall goes on a
    landscape sheet first. turned means the net is turned 90 degrees on the sheet."""
    net = net or build_net(spec, denom)
    x0, y0, x1, y1 = net["bbox"]
    w, h = x1 - x0, y1 - y0
    tries = [("landscape", False), ("portrait", False), ("landscape", True), ("portrait", True)] if w >= h else \
            [("portrait", False), ("landscape", False), ("portrait", True), ("landscape", True)]
    for orient, turned in tries:
        pw, ph, (ax, ay, bx, by) = usable(orient, bool(spec.get("label")))
        nw, nh = (h, w) if turned else (w, h)
        if nw <= bx - ax and nh <= by - ay:
            ox = ax + (bx - ax - nw) / 2
            oy = ay + (by - ay - nh) / 2
            return orient, turned, ox, oy
    return None


def to_page(pt, net, place):
    """Net mm (y up) to page mm (y down from the top left)."""
    x0, y0, x1, y1 = net["bbox"]
    _, turned, ox, oy = place
    x, y = pt[0] - x0, pt[1] - y0
    w, h = x1 - x0, y1 - y0
    if not turned:
        return (ox + x, oy + (h - y))
    return (ox + (h - y), oy + (w - x))


def choose_layout(spec, denom):
    """The first layout that fits the sheet at this scale (cross first for a flat roof), else strip."""
    for lay in reversed(layouts(spec)):
        if placement(spec, denom, build_net(spec, denom, lay)) is not None:
            return lay
    return "strip"


def fits(spec, denom):
    return any(placement(spec, denom, build_net(spec, denom, lay)) is not None for lay in layouts(spec))


def resolve_scale(spec):
    """The denominator to build at: the stated one, or for fit the largest round scale that fits the sheet."""
    s = spec.get("scale", "fit")
    if str(s).strip().lower() != "fit":
        return parse_scale(s)
    for d in SCALES:
        if fits(spec, d):
            return d
    return None


def largest_fit(spec):
    for d in SCALES:
        if fits(spec, d):
            return d
    return None


def min_fold(spec, denom):
    g = dims(spec, denom)
    parts = {"walls": g["E"], "width": g["W"], "length": g["L"]}
    if spec["roof"] == "gable":
        parts["roof slope"] = g["sl"]
    n = min(parts, key=parts.get)
    return n, parts[n]


def face_poly(spec, face):
    """The face outline in its own frame, real units: x to the right seen from outside, z up."""
    L, W, E = spec["length"], spec["width"], spec["wall_height"]
    if face in ("front", "back"):
        return [(0, 0), (L, 0), (L, E), (0, E)]
    if spec["roof"] == "gable":
        return [(0, 0), (W, 0), (W, E), (W / 2, spec["ridge_height"]), (0, E)]
    return [(0, 0), (W, 0), (W, E), (0, E)]


def inside(poly, pt, eps=1e-9):
    x, y = pt
    for i in range(len(poly)):   # on an edge counts as inside
        a, b = poly[i], poly[(i + 1) % len(poly)]
        cr = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        if abs(cr) <= eps * max(1, math.dist(a, b)) and min(a[0], b[0]) - eps <= x <= max(a[0], b[0]) + eps and min(a[1], b[1]) - eps <= y <= max(a[1], b[1]) + eps:
            return True
    c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


def on_edge(poly, pt, eps=1e-9):
    x, y = pt
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        cr = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        if abs(cr) <= eps * max(1, math.dist(a, b)) and min(a[0], b[0]) - eps <= x <= max(a[0], b[0]) + eps and min(a[1], b[1]) - eps <= y <= max(a[1], b[1]) + eps:
            return True
    return False


def feature_rect(f):
    x, z = float(f["from_left"]), float(f.get("sill", 0))
    return [(x, z), (x + f["width"], z), (x + f["width"], z + f["height"]), (x, z + f["height"])]


def face_to_net(net, face, spec, pt, k):
    (ox, oy), (ux, uy), (vx, vy) = net["panels"][face]["frame"]
    return (ox + ux * pt[0] * k + vx * pt[1] * k, oy + uy * pt[0] * k + vy * pt[1] * k)


# ---------- the PDF read back ----------

def read_pdf(path):
    """Strokes and text from a PDF the browser printed. Tracks the graphics state, so every segment comes back in
    page millimeters (y down). Each segment is (kind, a, b): kind is 'fold' for a dashed stroke, else the stroke
    width in millimeters as 'w<width>'."""
    from pypdf import PdfReader
    from pypdf.generic import ContentStream
    rd = PdfReader(path)
    page = rd.pages[0]
    W, Hh = float(page.mediabox.width), float(page.mediabox.height)
    out = {"pages": len(rd.pages), "page_in": (W / 72, Hh / 72), "segments": [], "text": ""}
    try:
        out["text"] = " ".join((p.extract_text() or "") for p in rd.pages)
    except Exception:
        pass
    ops = ContentStream(page.get_contents(), rd).operations
    try:
        gstates = page["/Resources"]["/ExtGState"]
    except Exception:
        gstates = {}

    def mul(a, b):
        return [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2],
                a[2] * b[1] + a[3] * b[3], a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5]]

    ctm, lw, dash, fill = [1, 0, 0, 1, 0, 0], 1.0, False, None
    stack, path, cur, start = [], [], None, None

    def tx(x, y):
        X = ctm[0] * x + ctm[2] * y + ctm[4]
        Y = ctm[1] * x + ctm[3] * y + ctm[5]
        return (X / 72 * 25.4, (Hh - Y) / 72 * 25.4)

    for args, op in ops:
        op = op.decode() if isinstance(op, bytes) else op
        if op == "q":
            stack.append((ctm[:], lw, dash, fill))
        elif op == "Q":
            if stack:
                ctm, lw, dash, fill = stack.pop()
        elif op == "cm":
            ctm = mul([float(v) for v in args], ctm)
        elif op == "w":
            lw = float(args[0])
        elif op == "d":
            dash = len(args[0]) > 0
        elif op == "gs":
            try:
                gd = gstates[args[0]].get_object()
                if "/LW" in gd:
                    lw = float(gd["/LW"])
                if "/D" in gd:
                    dash = len(gd["/D"][0]) > 0
            except Exception:
                pass
        elif op == "rg":
            fill = tuple(round(float(v), 3) for v in args)
        elif op == "g":
            fill = (round(float(args[0]), 3),) * 3
        elif op == "m":
            cur = start = tx(float(args[0]), float(args[1]))
            path.append((cur, cur))
        elif op == "l":
            p = tx(float(args[0]), float(args[1]))
            path.append((cur, p))
            cur = p
        elif op == "h":
            if cur and start and cur != start:
                path.append((cur, start))
            cur = start
        elif op == "re":
            x, y, w, h = (float(v) for v in args)
            c = [tx(x, y), tx(x + w, y), tx(x + w, y + h), tx(x, y + h)]
            path += [(c[i], c[(i + 1) % 4]) for i in range(4)]
        elif op in ("S", "s", "B", "b", "B*", "b*"):
            sc = math.sqrt(abs(ctm[0] * ctm[3] - ctm[1] * ctm[2]))
            kind = "fold" if dash else "w%.3f" % (lw * sc / 72 * 25.4)
            out["segments"] += [(kind, a, b) for a, b in path if a != b]
            path = []
        elif op in ("f", "F", "f*"):
            # a dashed line the browser printed as filled dashes: black fill, recovered as one segment end to end
            if fill == (0.0, 0.0, 0.0) and path:
                xs = [p[0] for s_ in path for p in s_]
                ys = [p[1] for s_ in path for p in s_]
                if max(xs) - min(xs) >= max(ys) - min(ys):
                    ym = (min(ys) + max(ys)) / 2
                    out["segments"].append(("fold", (min(xs), ym), (max(xs), ym)))
                else:
                    xm = (min(xs) + max(xs)) / 2
                    out["segments"].append(("fold", (xm, min(ys)), (xm, max(ys))))
            path = []
        elif op == "n":
            path = []
    out["scale_bar_mm"] = scale_bar_mm(out)
    return out


def _match(segs, want, tol=READ_TOL):
    left = list(segs)
    missing = 0
    for a, b in want:
        hit = None
        for i, (p, q) in enumerate(left):
            if (_same(a, p, tol) and _same(b, q, tol)) or (_same(a, q, tol) and _same(b, p, tol)):
                hit = i
                break
        if hit is None:
            missing += 1
        else:
            left.pop(hit)
    return missing, len(left)


CUT_W, FOLD_W, BAR_W = 0.35, 0.3, 0.5


def _width(kind, want):
    return kind.startswith("w") and abs(float(kind[1:]) - want) < 0.03


def compare_readback(rb, spec, denom, net):
    """Problems found reading the PDF back against the net that passed the closure check."""
    probs = []
    place = placement(spec, denom, net)
    if place is None:
        return ["the net does not fit the sheet"]
    pw, ph, _ = usable(place[0])
    if (round(rb["page_in"][0] * 25.4, 1), round(rb["page_in"][1] * 25.4, 1)) != (round(pw, 1), round(ph, 1)):
        probs.append(f"page is {rb['page_in'][0]:.2f} by {rb['page_in'][1]:.2f} in, want {pw / 25.4:.2f} by {ph / 25.4:.2f}")
    for kind, a, b in rb["segments"]:
        for x, y in (a, b):
            if not (MARGIN - 0.01 <= x <= pw - MARGIN + 0.01 and MARGIN - 0.01 <= y <= ph - MARGIN + 0.01):
                probs.append(f"a {kind} stroke reaches {x:.1f}, {y:.1f} mm, outside the {MARGIN} mm printer margin")
                break
    cuts = [(to_page(a, net, place), to_page(b, net, place)) for _, a, b in cut_edges(net)]
    folds = [(to_page(p, net, place), to_page(q, net, place)) for _, _, p, q, _ in net["hinges"]]
    got_cut = [(a, b) for k, a, b in rb["segments"] if _width(k, CUT_W)]
    got_fold = [(a, b) for k, a, b in rb["segments"] if k == "fold"]
    m, extra = _match(got_cut, cuts)
    if m or extra:
        probs.append(f"cut lines: {m} of {len(cuts)} not found at the built size, {extra} extra")
    m, extra = _match(got_fold, folds)
    if m or extra:
        probs.append(f"fold lines: {m} of {len(folds)} not found at the built size, {extra} extra")
    return probs


def scale_bar_mm(rb):
    bars = [math.dist(a, b) for k, a, b in rb["segments"] if _width(k, BAR_W)]
    return max(bars) if bars else 0.0


def find_browser():
    env = os.environ.get("PAPER_MODEL_BROWSER")
    if env and os.path.exists(env):
        return env
    for n in ("google-chrome", "chrome", "chromium", "chromium-browser", "msedge", "microsoft-edge"):
        p = shutil.which(n)
        if p:
            return p
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"):
        if os.path.exists(p):
            return p
    return None
