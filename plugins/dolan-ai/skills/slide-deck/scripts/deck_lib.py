"""Shared code for slide-deck: the slide geometry, the fit estimate, reading the script, numbers, content words,
contrast, and finding a browser to print with."""
import json, math, os, re, shutil

SLIDE_W, SLIDE_H = 13.333, 7.5          # inches, 16:9
MARGIN_X, MARGIN_TOP, FOOT_ZONE, GAP = 0.6, 0.5, 0.6, 0.35
TITLE_PT, BODY_PT, FLOOR_PT, FOOT_PT = 44, 32, 24, 16
CHAR_W = 0.55                           # average sans serif character width, in ems, on the safe side
TITLE_LEAD, BODY_LEAD, BULLET_GAP = 1.15, 1.25, 0.3
BULLET_INDENT = 0.45
RULE_H = 0.2                            # the accent rule under the title and its space
IMAGE_SHARE = 0.6                       # of the content width, when a slide has bullets and an image
MAX_BULLETS, MAX_BULLET_WORDS, MAX_TITLE_WORDS, MAX_SLIDE_WORDS = 4, 8, 12, 40
MAX_TOPIC_WORDS = 6                     # a title names its topic in a few words (author's decision, 3 Dec 26)
TITLE_STYLES = ("sentence", "title")    # sentence case by default, title case when an override sets it
MIN_TEXT_CONTRAST, MIN_ACCENT_CONTRAST = 7.0, 3.0
MIN_IMAGE_SCALE = 1.0                   # an image shown smaller than its own pixel size gets a warning
COLORS = {"text": "#111111", "background": "#FFFFFF", "accent": "#1F4E79"}
KINDS = ("title", "point")
SLIDE_KEYS = {"section", "kind", "title", "subtitle", "bullets", "image", "figure", "bars"}
EVIDENCE = ("image", "figure", "bars")           # one at most on a slide
MAX_RUN = 7                             # words in a row copied from the script that make a line the script's sentence
FIGURE_PT, MAX_FIGURE_CHARS, MAX_BARS, MAX_BAR_LABEL_WORDS = 96, 8, 5, 4
DECK_KEYS = {"title", "script", "slides", "title_pt", "body_pt", "colors", "title_style"}
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif")
IMAGE_KEYS = {"file", "alt", "source", "density"}
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."

STOP = set("""a an the and or but of to in on at by for from with as is are was were be been being it its this that these
those there here then than so if not no yes our your you we they them their his her he she i me my mine us do does did
done has have had will would can could should may might must about into over under up down out off per each every
all any some more most less few very just also only even still both either neither what when where which who whom
why how get got go goes went one""".split())

ONES = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
        "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
        "seventeen": 17, "eighteen": 18, "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
SCALES = {"hundred": 100, "thousand": 1000, "million": 1000000, "billion": 1000000000}
EXTRA_NUM = {"dozen": 12, "half": 0.5, "double": 2, "twice": 2, "triple": 3}
SUFFIX = {"k": 1000, "m": 1000000, "b": 1000000000}

# Words that set a claim's direction or truth. A slide that uses one of a group needs its section to use one of
# the same group, so "down 18 percent" cannot stand for "went up 18 percent".
POLARITY = {
    "up": "up rise rises rose risen raise raised raises raising increase increased increases higher more grew grow grows growing gain gained up double doubled triple".split(),
    "down": "down fall falls fell fallen drop dropped drops cut cuts lower lowered decrease decreased decreases less fewer shrank shrink reduce reduced half".split(),
    "not": "not no never none nothing nobody cannot can't won't don't doesn't didn't isn't aren't wasn't weren't without".split(),
    "most": "most record highest best biggest largest ever".split(),
    "least": "least lowest worst smallest".split(),
}
NAMES = ("monday tuesday wednesday thursday friday saturday sunday january february march april may june july august "
         "september october november december").split()


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def norm_heading(s):
    s = re.sub(r"^#+\s*", "", str(s)).strip()
    s = re.sub(r"^\d{1,2}\s*[.\u00b7:)]\s*", "", s)       # a leading section number, only with its separator
    s = re.sub(r"\s+\d{1,2}:\d{2}\s*$", "", s)            # a trailing time mark
    s = re.sub(r"[^\w\s']", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def read_script(path):
    """The script's H1 and its sections, as (heading, text) in order. A section is a ## heading and what follows."""
    text = open(path, encoding="utf-8", errors="ignore").read()
    h1 = ""
    secs = []
    cur = None
    for ln in text.splitlines():
        if re.match(r"^#\s+\S", ln) and not h1:
            h1 = ln[1:].strip()
        elif re.match(r"^##\s+\S", ln) and not re.match(r"^###", ln):
            cur = [ln[2:].strip(), []]
            secs.append(cur)
        elif cur is not None:
            cur[1].append(ln)
    return h1, [(h, "\n".join(b).strip()) for h, b in secs]


def words(text):
    return re.findall(r"[A-Za-z0-9$%][A-Za-z0-9$%'.,:]*", str(text))


def word_count(text):
    return len([w for w in re.split(r"\s+", str(text).strip()) if re.search(r"[A-Za-z0-9]", w)])


def _num_words_value(toks):
    total, cur = 0, 0
    for t in toks:
        if t in ONES:
            cur += ONES[t]
        elif t in TENS:
            cur += TENS[t]
        elif t in SCALES:
            cur = max(cur, 1) * SCALES[t]
            if SCALES[t] >= 1000:
                total += cur
                cur = 0
    return total + cur


def _fmt(v):
    v = float(v)
    return str(int(v)) if v == int(v) else ("%g" % v)


def numbers(text):
    """Every number in the text, normalized: $4,860 and 4860 and four thousand eight hundred sixty are the same.
    9:00 is 9, $40k is 40000, a hundred is 100, a dozen is 12. "No one" and "anyone" carry no number."""
    s = str(text).lower().replace("\u2019", "'")
    out = set()
    for m in re.finditer(r"\b(\d{1,2}):(\d{2})\b", s):
        out.add(str(int(m.group(1))) if m.group(2) == "00" else f"{int(m.group(1))}:{m.group(2)}")
    s2 = re.sub(r"\b\d{1,2}:\d{2}\b", " ", s)
    for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s*(k|m|b|thousand|million|billion)?\b", s2):
        v = float(m.group(1).replace(",", ""))
        sc = m.group(2)
        if sc:
            v *= SUFFIX.get(sc, SCALES.get(sc, 1))
        out.add(_fmt(v))
    s3 = re.sub(r"\d[\d,]*(?:\.\d+)?\s*(k|m|b|thousand|million|billion)?\b", " ", s2)
    toks = re.findall(r"[a-z']+", s3.replace("-", " "))
    run, prev = [], ""
    for t in toks + ["."]:
        numberish = t in ONES or t in TENS or t in SCALES or (t == "and" and run and run[-1] in SCALES)
        if t == "one" and prev in ("no", "every", "any", "some", "each", "this", "that", "the"):
            numberish = False
        if numberish:
            if t != "and":
                run.append(t)
        else:
            if run:
                out.add(_fmt(_num_words_value(run)))
            run = []
            if t in EXTRA_NUM and t != "half" and t not in ("double", "twice", "triple"):
                out.add(_fmt(EXTRA_NUM[t]))
        prev = t
    return out


PHRASAL = re.compile(r"\b(sign|set|pick|show|clean|line|look|make|fill|back|follow|speak|wrap|sum|turn|put|write|"
                     r"break|shut|slow|calm|sit|step|end|come|bring|hold|keep|catch|drop|write|load)(s|ed|ing)?\s+(up|down)\b")


def polarity(text):
    """The direction and truth groups a text uses. A phrasal verb (sign up, set up) is not a direction."""
    s = PHRASAL.sub(" ", str(text).lower().replace("\u2019", "'"))
    toks = set(re.findall(r"[a-z']+", s))
    return {g for g, ws in POLARITY.items() if toks & set(ws)}


def names(text):
    """Day and month names in the text, written with a capital (so the verb "may" is not a month)."""
    return {w.lower() for w in re.findall(r"[A-Za-z]+", str(text)) if w.lower() in NAMES and w[0].isupper()}


def stem(w):
    w = w.lower().strip("'.,:$%")
    w = re.sub(r"'s$", "", w)
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            break
    w = w[:-1] if len(w) > 3 and w.endswith("e") else w
    return w[:5]


def content_words(text):
    out = []
    for w in re.findall(r"[A-Za-z][A-Za-z']+", str(text)):
        lw = w.lower()
        if len(lw) < 3 or lw in STOP or lw in ONES or lw in TENS or lw in SCALES:
            continue
        out.append(lw)
    return out


def traced(text, source):
    """Share of the text's content words that the source uses, and the words it does not."""
    have = {stem(w) for w in re.findall(r"[A-Za-z][A-Za-z']+", source)}
    cw = content_words(text)
    if not cw:
        return 1.0, []
    miss = [w for w in cw if stem(w) not in have]
    return 1 - len(miss) / len(cw), miss


def _toks(text):
    return re.findall(r"[a-z0-9']+", str(text).lower().replace("’", "'").replace(",", ""))


def copied_run(text, source):
    """The longest run of words the text copies, in order, from the source."""
    a, b = _toks(text), _toks(source)
    best = 0
    for i in range(len(a)):
        for j in range(len(b)):
            k = 0
            while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]:
                k += 1
            best = max(best, k)
    return best


def wrap_lines(text, cpl):
    n, line = 1, 0
    for w in str(text).split():
        add = len(w) + (1 if line else 0)
        if line + add > cpl and line:
            n += 1
            line = len(w)
        else:
            line += add
    return n


def content_width():
    return SLIDE_W - 2 * MARGIN_X


def title_cpl(pt):
    return max(1, math.floor(content_width() * 72 / (pt * CHAR_W)))


def bullet_cpl(pt, with_image):
    colw = content_width() * (1 - IMAGE_SHARE) if with_image else content_width()
    return max(1, math.floor((colw - BULLET_INDENT) * 72 / (pt * CHAR_W)))


def body_height_available(title_lines, title_pt):
    return SLIDE_H - MARGIN_TOP - title_lines * title_pt * TITLE_LEAD / 72 - RULE_H - GAP - FOOT_ZONE - 0.1


def bullets_height(line_counts, pt):
    if not line_counts:
        return 0.0
    return sum(line_counts) * pt * BODY_LEAD / 72 + (len(line_counts) - 1) * BULLET_GAP


def image_pixels(path):
    """Width and height in pixels of a PNG, GIF, or JPEG file, or None. Reads the header only."""
    try:
        with open(path, "rb") as f:
            head = f.read(32)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
            if head[:6] in (b"GIF87a", b"GIF89a"):
                return int.from_bytes(head[6:8], "little"), int.from_bytes(head[8:10], "little")
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    m = f.read(2)
                    if len(m) < 2 or m[0] != 0xFF:
                        return None
                    if 0xC0 <= m[1] <= 0xCF and m[1] not in (0xC4, 0xC8, 0xCC):
                        f.read(3)
                        h, w = int.from_bytes(f.read(2), "big"), int.from_bytes(f.read(2), "big")
                        return w, h
                    f.seek(int.from_bytes(f.read(2), "big") - 2, 1)
    except OSError:
        return None
    return None


def image_box(with_bullets, title_lines, title_pt):
    """The width and height in inches an image may fill on its slide."""
    w_in = content_width() * (IMAGE_SHARE if with_bullets else 1.0) - (0.2 if with_bullets else 0)
    return w_in, body_height_available(title_lines, title_pt)


def image_scale(path, with_bullets, title_lines, title_pt, density=1):
    """How large the image shows on the slide against its size on the screen it was taken from (1.0 = the same).
    density is the screen's pixels per point: 2 for a high density laptop or phone screenshot."""
    px = image_pixels(path)
    if not px or not px[0] or not px[1]:
        return None
    w, h = px[0] / density, px[1] / density
    w_in, h_in = image_box(with_bullets, title_lines, title_pt)
    return min(w_in * 96 / w, h_in * 96 / h)


HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def luminance(hexc):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def find_browser():
    env = os.environ.get("SLIDE_DECK_BROWSER") or os.environ.get("PRINT_CARD_BROWSER")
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
