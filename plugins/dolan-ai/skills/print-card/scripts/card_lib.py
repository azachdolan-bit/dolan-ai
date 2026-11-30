"""Shared code for print-card: sizes, the fit estimate, text normalizing, and finding a browser to print with."""
import json, math, os, re, shutil

SIZES = {"3x5": (5.0, 3.0), "4x6": (6.0, 4.0), "wallet": (3.5, 2.0)}  # width, height in inches, landscape
TYPES = ("flash", "cue", "reference")
FORMATS = ("steps", "checklist", "decision")
PAD_IN = 0.2
SMALL_PT = 9  # locator and label lines
LEAD = 1.3
CHAR_W = 0.52  # average sans serif character width, in ems
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    s = str(s).lower().replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub(r"[*_`]", "", s)
    return re.sub(r"\s+", " ", s).strip().rstrip(".")


def wrap_lines(text, cpl):
    n = 0
    for para in str(text).split("\n"):
        line = 0
        count = 1
        for w in para.split():
            add = len(w) + (1 if line else 0)
            if line + add > cpl:
                count += 1
                line = len(w)
            else:
                line += add
        n += count
    return n


def capacity(size, font_pt, small_lines=0):
    w, h = SIZES[size]
    inner_w = (w - 2 * PAD_IN) * 72
    inner_h = (h - 2 * PAD_IN) * 72 - small_lines * SMALL_PT * LEAD
    cpl = max(1, math.floor(inner_w / (font_pt * CHAR_W)))
    max_lines = max(0, math.floor(inner_h / (font_pt * LEAD)))
    return cpl, max_lines


def fits(text, size, font_pt, small_lines=0):
    cpl, mx = capacity(size, font_pt, small_lines)
    need = wrap_lines(text, cpl)
    return need <= mx, need, mx


def grid(size):
    w, h = SIZES[size]
    cols = max(1, math.floor(7.5 / w))
    rows = max(1, math.floor(10.0 / h))
    return cols, rows


def faces(spec, card):
    """The text blocks a card prints, as (side, text)."""
    t = spec.get("type")
    if t == "flash":
        return [("front", card.get("front", "")), ("back", card.get("back", ""))]
    if t == "cue":
        return [("front", card.get("text", ""))]
    lines = card.get("lines", [])
    if spec.get("format") == "decision":
        body = "\n".join(f"If {a}: {b}" for a, b in lines)
    elif spec.get("format") == "checklist":
        body = "\n".join(f"[ ] {x}" for x in lines)
    else:
        body = "\n".join(f"{i}. {x}" for i, x in enumerate(lines, 1))
    return [("front", (card.get("heading", "") + "\n" + body).strip())]


def find_browser():
    env = os.environ.get("PRINT_CARD_BROWSER")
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
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              "/opt/pw-browsers/chromium"):
        if os.path.exists(p):
            return p
    return None
