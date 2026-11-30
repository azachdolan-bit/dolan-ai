#!/usr/bin/env python3
"""Shared code for the trainer-game scripts: load and check a game spec against its sources, the reference
scoring that the playtest judges the page by, the coached stages, and finding a browser."""
import json, math, os, re, shutil

DASHES = ("\u2014", "\u2013")
STOP = set("""a an the and or but if then than that this these those of to in on at by for from with as is are was were be been
being it its it's into onto over under up down out off per each every any all some such so do does did done have has had you your
yours we our us they their them he she his her i me my what which who whom when where why how can could would will shall
should must may might not no never nor yes also just only very more most less least before after while until about
again same other another own too there here""".split())
NEG = ("not", "never", "no", "nor", "cannot", "without")
MODAL = ("should", "must", "shall", "never", "always")
NUMWORDS = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
            "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12", "half": "0.5"}
LEVEL_KEYS = ("correct", "wrong", "time_limit", "time_bonus", "levels")
STEP_KEYS = {"id", "section", "situation", "question", "options", "answer", "rule", "source", "locator", "evidence", "think"}


def find_browser():
    env = os.environ.get("TRAINER_GAME_BROWSER")
    if env:
        return env if os.path.exists(env) else None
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


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    s = str(s)
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'), ("\u2014", "-"), ("\u2013", "-"),
                 ("\u00a0", " "), ("\u00b0", " degrees ")):
        s = s.replace(a, b)
    s = re.sub(r"(\d)\s*degrees\s*F\b", r"\1 degrees F", s)
    return re.sub(r"\s+", " ", s).strip()


def expand(s):
    s = norm(s).lower()
    s = re.sub(r"\b(can)'t\b", r"\1 not", s)
    s = re.sub(r"\bwon't\b", "will not", s)
    s = re.sub(r"n't\b", " not", s)
    return s


def stem(w):
    w = w.lower().strip("'")
    for suf in ("ings", "ing", "ies", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)] + ("y" if suf == "ies" else "")
            break
    return w.rstrip("e")


def words(s):
    return [w for w in re.findall(r"[a-z][a-z']*", expand(s))]


def content(s):
    return {stem(w) for w in words(s) if w not in STOP and len(w) >= 3 and w not in NUMWORDS}


def numbers(s):
    t = expand(s)
    out = set(re.findall(r"\d+(?:\.\d+)?", t))
    out |= {NUMWORDS[w] for w in re.findall(r"[a-z]+", t) if w in NUMWORDS}
    return out


class Source:
    """A captured source flattened to one line, with the places a sentence may start."""

    def __init__(self, text):
        parts, starts, ends, pos = [], set(), set(), 0
        for line in text.splitlines():
            ln = norm(line)
            ln = re.sub(r"^(#+\s*|[-*+]\s+|\d+[.)]\s+|>\s*)+", "", ln)
            if not ln:
                continue
            starts.add(pos)
            parts.append(ln)
            pos += len(ln) + 1
            ends.add(pos - 1)
        self.ends = ends
        self.flat = " ".join(parts)
        for m in re.finditer(r"[.!?:]\"?\s+(?=\S)", self.flat):
            starts.add(m.end())
        self.starts = starts
        self.lines = [re.sub(r"^#+\s*", "", norm(x)).lower() for x in text.splitlines() if x.strip()]
        self.headings = [re.sub(r"^#+\s*", "", norm(x)).lower() for x in text.splitlines() if x.lstrip().startswith("#")]

    def find(self, quote):
        """Position of the quote from a sentence start to a sentence end. -1 if found only mid sentence
        (cut at either end), None if absent."""
        q = norm(quote)
        if not q:
            return None
        hits = [m.start() for m in re.finditer(re.escape(q), self.flat)]
        if not hits:
            return None
        whole = lambda h: (h in self.starts and (h + len(q) in self.ends or re.search(r"[.!?][\"')]?$", q) is not None))
        good = [h for h in hits if whole(h)]
        return good[0] if good else -1

    def has_heading(self, section):
        s = norm(section).lower()
        if self.headings:
            return any(h == s or re.match(re.escape(s) + r"\s*\(", h) for h in self.headings)
        return s in self.lines


def stages(n):
    w = math.ceil(n / 3)
    rest = n - w
    h = math.ceil(rest / 2)
    return ["worked"] * w + ["hint"] * h + ["alone"] * (rest - h)


def best(spec):
    """The best score a fast learner can reach: every decision right at 1 second a decision."""
    sc = spec["scoring"]
    n = len(spec["steps"])
    return n * sc["correct"] + max(0, sc["time_limit"] - n) * sc["time_bonus"]


def neg_pairs(s):
    """(negation, next content word) pairs, so a negation that moves to another verb is seen."""
    ws, out = words(s), set()
    for i, w in enumerate(ws):
        if w in NEG or w == "never":
            nxt = next((x for x in ws[i + 1:] if x not in STOP and len(x) >= 3 and x not in ("be", "do")), None)
            if nxt:
                out.add((w, stem(nxt)))
    return out


def num_seq(s):
    return [x for x in re.findall(r"\d+(?:\.\d+)?", expand(s))]


def is_subseq(a, b):
    it = iter(b)
    return all(x in it for x in a)


def level_for(spec, total):
    name = spec["scoring"]["levels"][0][1]
    for thr, nm in spec["scoring"]["levels"]:
        if total >= thr:
            name = nm
    return name


def score(spec, picks, elapsed, factor):
    """The reference scoring. picks: one option index per step, None where the clock ran out first.
    elapsed: seconds the questions were open. factor: 1, 2, 10, or None for the clock off."""
    sc = spec["scoring"]
    steps = spec["steps"]
    correct = sum(1 for s, p in zip(steps, picks) if p is not None and p == s["answer"])
    wrong = sum(1 for s, p in zip(steps, picks) if p is not None and p != s["answer"])
    missed = len(steps) - correct - wrong
    used = round(elapsed * 10) / 10
    expired = factor is not None and used >= sc["time_limit"] * factor
    left = math.floor(sc["time_limit"] - used + 1e-9)
    full = sc["time_bonus"] * max(0, left) if (factor is not None and not expired and missed == 0) else 0
    bonus = (full * correct) // len(steps)
    raw = correct * sc["correct"] + wrong * sc["wrong"] + bonus
    total = max(0, raw)
    return {"total": total, "correct": correct, "wrong": wrong, "missed": missed, "bonus": bonus,
            "expired": expired, "level": level_for(spec, total)}


def _txt(x):
    return isinstance(x, str) and x.strip() != ""


def check(spec, source_dir):
    """Return (errors, sources) where errors name the step or field. source_dir holds the captured source files."""
    err = []
    if not isinstance(spec, dict):
        return ["the spec is not a JSON object"], {}
    for k in ("title", "procedure"):
        if not _txt(spec.get(k)):
            err.append(f"spec needs a {k}")
    srcs, texts = spec.get("sources") or [], {}
    if not srcs:
        err.append("no sources: every decision needs a captured source")
    ids = [s.get("id") for s in srcs]
    for d in sorted({i for i in ids if ids.count(i) > 1}, key=str):
        err.append(f"source id '{d}' is used twice")
    for s in srcs:
        sid = s.get("id", "?")
        for k in ("id", "title", "publisher", "license", "file"):
            if not _txt(s.get(k)):
                err.append(f"source '{sid}': needs a {k}")
        if not s.get("invented") and not _txt(s.get("url")):
            err.append(f"source '{sid}': a public source needs its address (url), or mark it invented")
        if _txt(s.get("file")):
            p = os.path.join(source_dir, s["file"])
            if not os.path.isfile(p):
                err.append(f"source '{sid}': file '{s['file']}' is not in {source_dir}")
            else:
                texts[sid] = Source(open(p, encoding="utf-8").read())
    steps = spec.get("steps") or []
    if not 4 <= len(steps) <= 60:
        err.append(f"the game needs 4 to 60 decisions, it has {len(steps)}")
    sids = [s.get("id") for s in steps]
    for d in sorted({i for i in sids if sids.count(i) > 1}, key=str):
        err.append(f"step id '{d}' is used twice")
    last = {}
    for s in steps:
        sid = s.get("id", "?")
        if not isinstance(sid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", sid):
            err.append(f"step '{sid}': id must be letters, digits, - or _")
        for k in ("section", "situation", "question", "rule", "locator", "evidence"):
            if not _txt(s.get(k)):
                err.append(f"step '{sid}': needs a {k}")
        extra_keys = set(s) - STEP_KEYS
        if extra_keys:
            err.append(f"step '{sid}': unknown field(s) {', '.join(sorted(extra_keys))}. The page shows only the fields in references/spec.md")
        fields = [s.get(k) for k in ("section", "situation", "question", "rule", "locator", "evidence", "think")] + list(s.get("options") or [])
        if any(isinstance(f, str) and any(d in f for d in DASHES) for f in fields):
            err.append(f"step '{sid}': an em or en dash. Write it as a hyphen (the source check treats them alike)")
        opts = s.get("options") or []
        if not 2 <= len(opts) <= 5 or not all(_txt(o) for o in opts):
            err.append(f"step '{sid}': needs 2 to 5 options, it has {len(opts)}")
        low = [norm(o).lower() for o in opts]
        if len(set(low)) != len(low):
            err.append(f"step '{sid}': two options are the same")
        ans = s.get("answer")
        if not isinstance(ans, int) or isinstance(ans, bool) or not 0 <= ans < len(opts):
            err.append(f"step '{sid}': answer must be the index (from 0) of the correct option")
            ans = None
        src = texts.get(s.get("source"))
        if s.get("source") not in ids:
            err.append(f"step '{sid}': unknown source '{s.get('source')}'")
        ev, rule = s.get("evidence") or "", s.get("rule") or ""
        if src and _txt(ev):
            pos = src.find(ev)
            if pos is None:
                err.append(f"step '{sid}': the evidence is not in the source word for word: '{ev}'")
            elif pos == -1:
                err.append(f"step '{sid}': the evidence starts mid sentence. Quote from the start of the sentence")
            else:
                prev = last.get(s.get("source"))
                if prev is not None and pos < prev[0]:
                    err.append(f"step '{sid}': out of the source's order (it comes before step '{prev[1]}' in the source)")
                last[s.get("source")] = (pos, sid)
            if _txt(s.get("section")) and not src.has_heading(s["section"]):
                err.append(f"step '{sid}': section '{s['section']}' is not a heading in the source")
        if _txt(ev) and _txt(rule):
            extra = content(rule) - content(ev)
            if extra:
                err.append(f"step '{sid}': the rule has words the evidence does not carry: {', '.join(sorted(extra))}")
            xn = numbers(rule) - numbers(ev)
            if xn:
                err.append(f"step '{sid}': the rule has numbers the evidence does not carry: {', '.join(sorted(xn))}")
            ew, rw = set(words(ev)), set(words(rule))
            for w in NEG + MODAL:
                if w in ew and w not in rw:
                    err.append(f"step '{sid}': the evidence says '{w}' and the rule drops it")
            moved = neg_pairs(rule) - neg_pairs(ev)
            if moved:
                err.append(f"step '{sid}': the rule puts a negation on a different word than the evidence: {', '.join(a + ' ' + b for a, b in sorted(moved))}")
            if not is_subseq(num_seq(rule), num_seq(ev)):
                err.append(f"step '{sid}': the rule's numbers are in a different order than the evidence's (a number moved to another clause)")
        if _txt(ev) and ans is not None and opts:
            right = opts[ans]
            xn = numbers(right) - numbers(ev)
            if xn:
                err.append(f"step '{sid}': the correct option has numbers the evidence does not carry: {', '.join(sorted(xn))}")
            negated = {b for a, b in neg_pairs(ev)}
            if negated and not (set(words(right)) & set(NEG)) and content(right) & negated:
                err.append(f"step '{sid}': the evidence says not to {', '.join(sorted(content(right) & negated))}, and the correct option says to do it with no negation")
            extra = content(right) - content(ev) - content(s.get("situation", "")) - content(s.get("question", ""))
            if extra:
                err.append(f"step '{sid}': the correct option has words the evidence and situation do not carry: {', '.join(sorted(extra))}")
        for k in ("think",):
            if s.get(k) is not None:
                if not _txt(s.get(k)):
                    err.append(f"step '{sid}': {k} is empty")
                elif numbers(s[k]) - numbers(ev):
                    err.append(f"step '{sid}': the {k} has numbers the evidence does not carry")
    pos = [s.get("answer") for s in steps if isinstance(s.get("answer"), int)]
    if len(pos) >= 4:
        top = max(set(pos), key=pos.count)
        if pos.count(top) * 2 > len(pos):
            err.append(f"option {top + 1} is the right answer in {pos.count(top)} of {len(pos)} decisions. No position may hold it in more than half (coached mode keeps the spec's order)")
    for k in ("gaps", "notes"):
        if k in spec and not (isinstance(spec[k], list) and all(_txt(x) for x in spec[k])):
            err.append(f"spec {k} must be a list of sentences")
    sc = spec.get("scoring") or {}
    for k in LEVEL_KEYS:
        if k not in sc:
            err.append(f"scoring needs {k}")
    if not err or all(k in sc for k in LEVEL_KEYS):
        isint = lambda v: isinstance(v, int) and not isinstance(v, bool)
        if not isint(sc.get("correct")) or sc.get("correct", 0) <= 0:
            err.append("scoring: correct must be a whole number above zero")
        if not isint(sc.get("wrong")) or sc.get("wrong", 0) > 0:
            err.append("scoring: wrong must be zero or a negative whole number")
        if not isint(sc.get("time_limit")) or sc.get("time_limit", 0) <= 0:
            err.append("scoring: time_limit must be whole seconds above zero")
        if not isint(sc.get("time_bonus")) or sc.get("time_bonus", -1) < 0:
            err.append("scoring: time_bonus must be zero or more points per second")
        lv = sc.get("levels") or []
        if not lv or not all(isinstance(x, list) and len(x) == 2 and isint(x[0]) and _txt(x[1]) for x in lv):
            err.append("scoring: levels must be a list of [points, name]")
        else:
            if lv[0][0] != 0:
                err.append("scoring: the first level starts at 0 points")
            if any(b[0] <= a[0] for a, b in zip(lv, lv[1:])):
                err.append("scoring: levels must rise in points")
            if steps and all(isint(sc.get(k)) for k in ("correct", "time_limit", "time_bonus")) and lv[-1][0] > best(spec):
                err.append(f"scoring: level '{lv[-1][1]}' needs {lv[-1][0]} points, the best score at 1 second a decision is {best(spec)}")
            if any(any(d in x[1] for d in DASHES) for x in lv):
                err.append("scoring: a level name has an em or en dash")
    for k in ("title", "procedure"):
        if isinstance(spec.get(k), str) and any(d in spec[k] for d in DASHES):
            err.append(f"spec {k} has an em or en dash")
    return err, texts
